"""PART B. The index direction, the causal swap, and every control.

    python run_part_b.py \
        --set out/sets/distinct-60 --outdir out/partB/<name> \
        --stage 1 --layers 0,2,4,6,8,10,12,14,16,18,20,22,24,26 --alphas 0.5,1.0,2.0

The direction::

    delta[layer] = mean over FIT items and both orders of
                   ( mean h[slot0 image tokens] - mean h[slot1 image tokens] )

Every image appears once in each slot across the fit cells, so object content
cancels in the mean and what survives is slot identity. The fit ids and the test ids
come from ``split.json``, which was written before any model ran, and both lists are
copied into the artifact.

The intervention, at the OUTPUT of decoder layer L::

    h[slot0] -= alpha*delta ;  h[slot1] += alpha*delta

CONDITIONS, and what each one is for. Every one of them runs through the same
``patch_directional`` code path, differing only in the vector and the sign pattern,
because a control on its own code path can pass because of the path.

+------------+-------------------------------------------------+---------------+
| condition  | what it does                                    | expectation   |
+------------+-------------------------------------------------+---------------+
| index      | -a*delta on slot0, +a*delta on slot1            | flips         |
| random     | matched random direction, same norm and signs   | does not flip |
| sham       | -a*delta on BOTH slots, same norm per token     | does not flip |
| content    | overwrite both spans with the reversed run's    | flips (bound) |
| presence   | index-free probe under the index swap           | unchanged     |
| filler_k   | index swap with neutral filler between images   | flips, no     |
|            | at k tokens, transferring the UNREFITTED delta  | decay in k    |
| filler_pre | the same with filler before the FIRST image,    | flips         |
|            | which shifts every span                         |               |
| mrope      | exchange the two images' M-RoPE position bands  | see below     |
+------------+-------------------------------------------------+---------------+

The sham is here because 2505.22200 already cleared the matched-random bar for
WITHIN-image binding, so a matched random direction alone no longer distinguishes an
EXCHANGE of slot identity from a perturbation of the same size.

The M-RoPE condition is here because Qwen2-VL gives every image its own contiguous
position band, so filler moves the band's start but never takes an image's band away
from it. Exchanging the bands directly is the only version of the position control
that actually dissociates identity from position on this architecture. It is gated
on ``verify_position_ids_roundtrip`` and is reported as NOT RUN, never as a null, if
that gate fails.

STAGING. Stage 1 runs index and random over the whole layer by alpha grid. Stage 2
runs the expensive controls only at cells selected by a rule fixed in the run
protocol and computed by ``analyse.select_stage2``, never by eye.

A transferred delta (``--delta-in``) carries its own fit ids, and those are checked
against the current run's test ids before anything is scored: in the intended
workflow the two come from different files so they cannot collide, but the check is
cheap and its absence is exactly the class of thing a reviewer would ask about.

When the mrope condition is requested on a stub run, the position-id round trip gate
cannot be exercised without the real model, so the skip is recorded explicitly in the
artifact rather than silently emitting rows next to a null gate, which would be
indistinguishable from a dropped result.

The presence condition's content-overwrite leg draws its donor image pair from
another test item (the "foreign" item, chosen deterministically by position) rather
than from the same item's pictures in reversed order, because reversing the order of
the same two pictures leaves the set of objects on show unchanged, which is exactly
the quantity the probe asks about.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from idxbind import engine, hooks as hooks_mod, mrope, stimuli
from idxbind.artifacts import write_artifact
from idxbind.prompts import PromptSpec, filler_text
from idxbind.scoring import Runner


def refuse_overwrite(target, force: bool) -> None:
    """Refuse to overwrite an existing artifact.

    Some runners write their output file with no uniqueness suffix and silently
    overwrite it, which can destroy an earlier result. Here the small preview run
    and the full run must use different output directories, and if they do not,
    this refuses rather than destroying the earlier one.
    """
    from pathlib import Path as _Path

    target = _Path(target)
    if target.exists() and not force:
        raise SystemExit(
            f"{target} already exists. Use a different --outdir, or pass --force if "
            "you really mean to destroy it. The small preview run and the full run "
            "must not share an output directory."
        )


STAGE1_CONDITIONS = ("index", "random", "sham")
STAGE2_CONDITIONS = ("content", "presence", "filler", "mrope")
DEFAULT_FILLER_K = (0, 8, 32, 64, 128)
DEFAULT_FILLER_PRE_K = (32, 128)
CONFIDENCE_FLOOR = 0.20


def parse_ints(text: str) -> List[int]:
    return [int(part) for part in text.split(",") if part.strip()]


def parse_floats(text: str) -> List[float]:
    return [float(part) for part in text.split(",") if part.strip()]


def build_runner(args: argparse.Namespace) -> Dict[str, Any]:
    tokens = stimuli.tokens_per_image(args.canvas)
    if args.stub:
        from tests.stub_model import build_stub

        stub = build_stub(tokens_per_image=min(tokens, 16), seed=args.seed)
        runner = Runner(
            model=stub.model,
            processor=stub.processor,
            canvas=args.canvas,
            tokens_per_image=min(tokens, 16),
            image_pad_id=stub.image_pad_id,
        )
        return {
            "runner": runner,
            "stamp": {
                "model_id": "STUB-random-init",
                "is_anchor_model": False,
                "dtype": "float32",
                "device": "cpu",
                "scope_note": "STUB RUN. Shape check only. No number here is evidence.",
            },
            "is_stub": True,
        }
    from idxbind import model as model_mod

    preflight = model_mod.preflight()
    loaded = model_mod.load(args.model)
    runner = Runner(
        model=loaded.model,
        processor=loaded.processor,
        canvas=args.canvas,
        tokens_per_image=tokens,
        image_pad_id=model_mod.image_pad_id(loaded.processor),
    )
    stamp = dict(loaded.stamp())
    stamp["preflight"] = preflight
    return {"runner": runner, "stamp": stamp, "is_stub": False}


def fit_cells(
    items: Sequence[stimuli.Item], setdir: Path, question_kind: str, legend_id: str
) -> List[Any]:
    """Both orders of every fit item, so content cancels in the mean."""
    out: List[Any] = []
    for item in items:
        images = engine.load_images(setdir, item)
        for order in ((0, 1), (1, 0)):
            spec = PromptSpec(
                item_id=item.item_id,
                order=order,
                query_scene=0,
                legend_id=legend_id,
                question_kind=question_kind,
            )
            out.append(engine.prepare(item, spec, images))
    return out


def base_specs(
    item: stimuli.Item, question_kind: str, legend_id: str
) -> List[PromptSpec]:
    """The clean runs that get patched: both orders, and both query objects.

    In "ambiguous" mode the two query objects are the same object, so only the
    first query is generated for each order.
    """
    specs: List[PromptSpec] = []
    for order in ((0, 1), (1, 0)):
        for query in (0, 1):
            specs.append(
                PromptSpec(
                    item_id=item.item_id,
                    order=order,
                    query_scene=query,
                    legend_id=legend_id,
                    question_kind=question_kind,
                )
            )
            if question_kind == "ambiguous":
                break
    return specs


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Part B: the index direction")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--stage", type=int, default=1, choices=(1, 2))
    ap.add_argument("--layers", default="0,2,4,6,8,10,12,14,16,18,20,22,24,26")
    ap.add_argument("--alphas", default="0.5,1.0,2.0")
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument("--filler-k", default=",".join(str(k) for k in DEFAULT_FILLER_K))
    ap.add_argument("--filler-pre-k", default=",".join(str(k) for k in DEFAULT_FILLER_PRE_K))
    ap.add_argument("--conditions", default="", help="comma list; empty means the stage default")
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--delta-in", default=None, help="transfer a delta from another run")
    ap.add_argument("--force", action="store_true", help="overwrite an existing artifact")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)
    if args.model is None:
        from idxbind.model import ANCHOR_MODEL_ID

        args.model = ANCHOR_MODEL_ID

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    refuse_overwrite(outdir / "part_b.json", args.force)
    split = stimuli.load_split(setdir)
    items = {item.item_id: item for item in stimuli.load_items(setdir)}
    fit_ids = list(split["fit_ids"])
    test_ids = list(split["test_ids"])
    if args.limit_fit:
        fit_ids = fit_ids[: args.limit_fit]
    if args.limit_test:
        test_ids = test_ids[: args.limit_test]
    if set(fit_ids) & set(test_ids):
        raise SystemExit("fit and test ids overlap; refusing to fit on the test set")

    layers = parse_ints(args.layers)
    alphas = parse_floats(args.alphas)
    conditions = (
        [c for c in args.conditions.split(",") if c]
        or list(STAGE1_CONDITIONS if args.stage == 1 else STAGE2_CONDITIONS)
    )

    built = build_runner(args)
    runner: Runner = built["runner"]
    n_layers_present = hooks_mod.n_layers(runner.model)
    bad = [layer for layer in layers if layer >= n_layers_present]
    if bad:
        raise SystemExit(
            f"layers {bad} do not exist; this model has {n_layers_present} layers"
        )

    started = time.time()

    if args.delta_in:
        loaded = torch.load(args.delta_in, map_location="cpu")
        delta = {int(k): v for k, v in loaded["delta"].items()}
        delta_provenance = dict(loaded["provenance"])
        delta_provenance["transferred_from"] = str(args.delta_in)
        overlap = sorted(set(delta_provenance.get("fit_ids") or []) & set(test_ids))
        if overlap:
            raise SystemExit(
                f"the transferred delta was fitted on items {overlap} that are in this "
                "run's TEST set. Refusing to report a flip rate on items the direction "
                "was fitted on."
            )
    else:
        prepared_fit = fit_cells(
            [items[i] for i in fit_ids], setdir, args.question, args.legend
        )
        delta = engine.estimate_delta(runner, prepared_fit, layers)
        delta_provenance = {
            "fit_ids": fit_ids,
            "n_fit_cells": len(prepared_fit),
            "layers": layers,
            "question": args.question,
            "legend": args.legend,
            "setdir": str(setdir),
            "transferred_from": None,
        }
        torch.save(
            {"delta": {str(k): v for k, v in delta.items()},
             "provenance": delta_provenance},
            outdir / "delta.pt",
        )
    delta_norms = {int(layer): float(torch.linalg.vector_norm(vector))
                   for layer, vector in delta.items()}

    rows: List[Dict[str, Any]] = []
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    mrope_gate: Optional[Dict[str, Any]] = None
    if "mrope" in conditions and built["is_stub"]:
        mrope_gate = {
            "honoured": None,
            "skipped": (
                "stub run: verify_position_ids_roundtrip requires the real model, "
                "so the gate was not executed and no mrope row here is evidence"
            ),
        }
    try:
        for test_index, item_id in enumerate(test_ids):
            item = items[item_id]
            images = engine.load_images(setdir, item)
            foreign_item_id = test_ids[(test_index + 1) % len(test_ids)]
            if foreign_item_id == item_id:
                foreign_item_id = None
                foreign_images = None
            else:
                foreign_images = engine.load_images(setdir, items[foreign_item_id])
            for spec in base_specs(item, args.question, args.legend):
                prepared = engine.prepare(item, spec, images)
                inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
                clean = runner.score(
                    prepared.prompt_text, prepared.images, prepared.labels
                )
                clean_slot = engine.chosen_slot(clean, prepared.legend)
                clean_pref = clean.logprobs[
                    prepared.labels.index(
                        prepared.legend.label_for_presented_position(0)
                    )
                ] - clean.logprobs[
                    prepared.labels.index(
                        prepared.legend.label_for_presented_position(1)
                    )
                ]
                gt_slot = (
                    spec.gt_presented_position if args.question == "index" else None
                )

                if mrope_gate is None and "mrope" in conditions and not built["is_stub"]:
                    mrope_gate = mrope.verify_position_ids_roundtrip(
                        runner, prepared.prompt_text, prepared.images
                    )

                base = {
                    "item_id": item_id,
                    "order": list(spec.order),
                    "query_scene": spec.query_scene,
                    "legend_id": spec.legend_id,
                    "question": args.question,
                    "gt_slot": gt_slot,
                    "clean_slot": clean_slot,
                    "clean_label": clean.chosen,
                    "clean_margin": clean.margin,
                    "clean_pref": clean_pref,
                    "spans": [list(s) for s in clean.spans],
                    "n_tokens": clean.n_tokens,
                }

                for condition in conditions:
                    rows.extend(
                        run_condition(
                            condition=condition,
                            runner=runner,
                            item=item,
                            spec=spec,
                            prepared=prepared,
                            spans=spans,
                            images=images,
                            delta=delta,
                            layers=layers,
                            alphas=alphas,
                            base=base,
                            args=args,
                            handle=handle,
                            mrope_gate=mrope_gate,
                            foreign_images=foreign_images,
                            foreign_item_id=foreign_item_id,
                        )
                    )
    finally:
        handle.close()

    payload = {
        "part": "B",
        "stage": args.stage,
        "question": args.question,
        "model": built["stamp"],
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "delta_provenance": delta_provenance,
        "delta_norms_by_layer": delta_norms,
        "layers": layers,
        "alphas": alphas,
        "conditions": conditions,
        "confidence_floor": CONFIDENCE_FLOOR,
        "mrope_gate": mrope_gate,
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "rows": rows,
        "note": (
            "Flip accounting is done in analyse.py from these rows, never here, so "
            "the artifact carries the raw per-cell decisions and every reported rate "
            "can be re-derived by verify_numbers.py."
        ),
    }
    write_artifact(
        outdir / "part_b.json",
        payload,
        config={
            "part": "B",
            "stage": args.stage,
            "setdir": str(setdir),
            "layers": layers,
            "alphas": alphas,
            "conditions": conditions,
            "question": args.question,
            "legend": args.legend,
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "random_control_seed_base": args.seed},
    )
    print(f"rows: {len(rows)}  artifact: {outdir / 'part_b.json'}")
    return 0


def _random_seed_for(args: argparse.Namespace, item_id: str, layer: int, alpha: float) -> int:
    import hashlib

    key = f"{args.seed}|{item_id}|{layer}|{alpha}".encode("utf-8")
    return int(hashlib.sha256(key).hexdigest()[:8], 16)


def run_condition(
    condition: str,
    runner: Runner,
    item: stimuli.Item,
    spec: PromptSpec,
    prepared: Any,
    spans: Sequence[Any],
    images: Sequence[Any],
    delta: Dict[int, Any],
    layers: Sequence[int],
    alphas: Sequence[float],
    base: Dict[str, Any],
    args: argparse.Namespace,
    handle: Any,
    mrope_gate: Optional[Dict[str, Any]],
    foreign_images: Optional[Sequence[Any]] = None,
    foreign_item_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Run one condition over the grid and return its rows.

    The "presence" condition has two legs, both needed because neither alone can
    fail. Leg one: half the trials ask about an object that is in neither picture,
    because with present-only trials the ground truth is the constant "A" and a
    yes bias would return a perfect null under every condition. Leg two: the
    content overwrite is run on the probe itself, donated by the foreign item, so
    the pictures really do stop containing what was asked about; if the one
    intervention known to be large cannot move this readout, the probe's null
    under the index swap is worthless. Within that leg, the content ceiling is one
    measurement per (item, probe, layer), so it is attached to the row for the
    first alpha only and left unset elsewhere, to avoid counting it once per alpha.

    The "mrope" condition blocks a row only on an explicit gate failure
    (``mrope_gate["honoured"] is False``). ``honoured is None`` means the gate was
    skipped on a stub run, where the rows are shape checks only and the caller
    reports the condition as not run from the recorded skip.
    """
    from idxbind.prompts import PromptSpec as Spec

    rows: List[Dict[str, Any]] = []

    def emit(row: Dict[str, Any]) -> None:
        rows.append(row)
        handle.write(json.dumps(row, sort_keys=True) + "\n")

    def score_with(context, prepared_cell) -> Dict[str, Any]:
        with context:
            cell = runner.score(
                prepared_cell.prompt_text, prepared_cell.images, prepared_cell.labels
            )
        legend = prepared_cell.legend
        slot = legend.presented_position_for_label(cell.chosen)
        pref = cell.logprobs[
            prepared_cell.labels.index(legend.label_for_presented_position(0))
        ] - cell.logprobs[
            prepared_cell.labels.index(legend.label_for_presented_position(1))
        ]
        return {
            "patched_label": cell.chosen,
            "patched_slot": slot,
            "patched_margin": cell.margin,
            "patched_pref": pref,
        }

    if condition in ("index", "random", "sham"):
        for layer in layers:
            for alpha in alphas:
                if condition == "index":
                    vector = delta[layer]
                    signs = hooks_mod.swap_signs(len(spans), 0, 1)
                    seed = None
                elif condition == "random":
                    seed = _random_seed_for(args, item.item_id, layer, alpha)
                    vector = hooks_mod.matched_random_direction(delta[layer], seed)
                    signs = hooks_mod.swap_signs(len(spans), 0, 1)
                else:
                    vector = delta[layer]
                    signs = hooks_mod.sham_signs(len(spans), 0, 1)
                    seed = None
                context = hooks_mod.patch_directional(
                    runner.model, layer, spans, vector, alpha, signs
                )
                row = dict(base)
                row.update(
                    {
                        "condition": condition,
                        "layer": layer,
                        "alpha": alpha,
                        "signs": list(signs),
                        "random_seed": seed,
                    }
                )
                row.update(score_with(context, prepared))
                emit(row)
        return rows

    if condition == "content":
        donor_spec = Spec(
            item_id=spec.item_id,
            order=tuple(reversed(spec.order)),
            query_scene=spec.query_scene,
            legend_id=spec.legend_id,
            question_kind=spec.question_kind,
        )
        donor = engine.prepare(item, donor_spec, images)
        donor_inputs, donor_spans = runner.encode(donor.prompt_text, donor.images)
        with hooks_mod.capture_span_states(runner.model, layers, donor_spans) as store:
            runner.forward(donor_inputs)
        for layer in layers:
            context = hooks_mod.patch_overwrite(
                runner.model, layer, spans, store[layer]
            )
            row = dict(base)
            row.update({"condition": "content", "layer": layer, "alpha": None,
                        "donor_order": list(donor_spec.order)})
            row.update(score_with(context, prepared))
            emit(row)
        return rows

    if condition == "presence":
        if foreign_images is None:
            raise SystemExit(
                "the presence condition needs a foreign donor item for its content "
                "ceiling and none was supplied; refusing to run the probe without the "
                "leg that lets it fail"
            )
        for absent in (False, True):
            probe_spec = Spec(
                item_id=spec.item_id,
                order=spec.order,
                query_scene=spec.query_scene,
                legend_id=spec.legend_id,
                question_kind="presence",
                probe_absent=absent,
            )
            probe = engine.prepare(item, probe_spec, images)
            _probe_inputs, probe_spans = runner.encode(probe.prompt_text, probe.images)
            clean_probe = runner.score(probe.prompt_text, probe.images, probe.labels)
            donor_inputs, donor_spans = runner.encode(
                probe.prompt_text, list(foreign_images)
            )
            with hooks_mod.capture_span_states(
                runner.model, list(layers), donor_spans
            ) as donor_store:
                runner.forward(donor_inputs)
            for layer in layers:
                with hooks_mod.patch_overwrite(
                    runner.model, layer, probe_spans, donor_store[layer]
                ):
                    content_probe = runner.score(
                        probe.prompt_text, probe.images, probe.labels
                    )
                for alpha in alphas:
                    context = hooks_mod.patch_directional(
                        runner.model, layer, probe_spans, delta[layer], alpha,
                        hooks_mod.swap_signs(len(probe_spans), 0, 1),
                    )
                    with context:
                        patched_probe = runner.score(
                            probe.prompt_text, probe.images, probe.labels
                        )
                    row = dict(base)
                    row.update(
                        {
                            "condition": "presence",
                            "layer": layer,
                            "alpha": alpha,
                            "probe_absent": absent,
                            "probe_gt_label": probe.gt_label,
                            "probe_query": probe.query_desc,
                            "clean_probe_label": clean_probe.chosen,
                            "clean_probe_correct": clean_probe.chosen == probe.gt_label,
                            "patched_probe_label": patched_probe.chosen,
                            "probe_changed": patched_probe.chosen != clean_probe.chosen,
                            "clean_probe_margin": clean_probe.margin,
                            "clean_probe_near_tie": clean_probe.near_tie,
                            "patched_probe_margin": patched_probe.margin,
                            "content_donor_item_id": foreign_item_id,
                            "probe_content_label": (
                                content_probe.chosen if alpha == alphas[0] else None
                            ),
                            "probe_content_changed": (
                                (content_probe.chosen != clean_probe.chosen)
                                if alpha == alphas[0] else None
                            ),
                        }
                    )
                    emit(row)
        return rows

    if condition == "filler":
        for placement, ks in (
            ("mid", parse_ints(args.filler_k)),
            ("pre", parse_ints(args.filler_pre_k)),
        ):
            for k in ks:
                text = filler_text(k, runner.token_count) if k else ""
                filled = engine.prepare(
                    item,
                    spec,
                    images,
                    filler_mid=text if placement == "mid" else "",
                    filler_pre=text if placement == "pre" else "",
                )
                filled_inputs, filled_spans = runner.encode(
                    filled.prompt_text, filled.images
                )
                clean_filled = runner.score(
                    filled.prompt_text, filled.images, filled.labels
                )
                clean_filled_slot = engine.chosen_slot(clean_filled, filled.legend)
                for layer in layers:
                    for alpha in alphas:
                        context = hooks_mod.patch_directional(
                            runner.model, layer, filled_spans, delta[layer], alpha,
                            hooks_mod.swap_signs(len(filled_spans), 0, 1),
                        )
                        row = dict(base)
                        row.update(
                            {
                                "condition": f"filler_{placement}",
                                "filler_k": k,
                                "filler_placement": placement,
                                "layer": layer,
                                "alpha": alpha,
                                "clean_slot": clean_filled_slot,
                                "clean_label": clean_filled.chosen,
                                "spans": [list(s.as_tuple()) for s in filled_spans],
                                "n_tokens": clean_filled.n_tokens,
                            }
                        )
                        row.update(score_with(context, filled))
                        emit(row)
        return rows

    if condition == "mrope":
        if mrope_gate is not None and mrope_gate.get("honoured") is False:
            row = dict(base)
            row.update({"condition": "mrope", "status": "NOT RUN",
                        "reason": "position_ids roundtrip gate failed"})
            emit(row)
            return rows
        inputs, live_spans = runner.encode(prepared.prompt_text, prepared.images)
        payload = runner.to_device(inputs)
        try:
            position_ids = mrope.rope_index(runner.model, payload)
        except mrope.MropeError as error:
            row = dict(base)
            row.update({"condition": "mrope", "status": "NOT RUN", "reason": str(error)})
            emit(row)
            return rows
        swapped = mrope.swap_position_bands(position_ids, live_spans, 0, 1)
        cell = runner.score(
            prepared.prompt_text, prepared.images, prepared.labels,
            position_ids=swapped,
        )
        row = dict(base)
        row.update(
            {
                "condition": "mrope",
                "status": "RUN",
                "layer": None,
                "alpha": None,
                "patched_label": cell.chosen,
                "patched_slot": prepared.legend.presented_position_for_label(cell.chosen),
                "patched_margin": cell.margin,
            }
        )
        emit(row)
        return rows

    raise SystemExit(f"unknown condition {condition!r}")


if __name__ == "__main__":
    raise SystemExit(main())
