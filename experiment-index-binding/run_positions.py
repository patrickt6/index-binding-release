"""POSITION RESOLUTION. The same exchange, restricted to a SUBSET of positions.

    python run_positions.py \
        --set out/sets/distinct-60 --outdir out/positions/<name> \
        --delta-in out/partB/main/delta.pt \
        --layers 12 --alphas 2.5

WHY THIS EXISTS. Part B's exchange adds ``-alpha*delta`` to every token of image span 0
and ``+alpha*delta`` to every token of image span 1. At the pinned 448 pixel canvas that
is 256 positions per span, so the intervention acts on a whole region and cannot on its
own be called a localised mechanism. This driver runs the identical intervention with
the identical vector and the identical alpha, restricted to a named subset of positions
inside each span, so that the question "which positions carry the effect" can be asked.

WHAT IS NEW HERE AND WHAT IS NOT. Nothing in ``idxbind/hooks.py`` changed for this route.
``patch_directional`` already accepts any ``Sequence[Span]`` and adds the vector to
``tensor[0, span.start : span.stop, :]`` for each one, and ``Span`` is a plain frozen
start/stop dataclass, so a position subset is expressed as several short spans. The new
code is this driver plus ``idxbind/positions.py``, which only builds spans.
``run_part_b.py`` is not edited, and ``tests/test_positions.py`` pins its source hash.

THE SIGN LIST. ``hooks.swap_signs`` assumes exactly two spans and cannot be used once a
span has been split, so the pattern is built here by hand: ``-1`` on every sub span of
slot 0 and ``+1`` on every sub span of slot 1. That is the same exchange, applied to
fewer tokens.

THE MATCHED CONTROL IS MANDATORY. ``first-4`` perturbs eight tokens across the two spans
where ``all`` perturbs 512, so it is a strictly smaller perturbation and a lower flip
rate is expected even if position is irrelevant. Every positional scheme is therefore
paired automatically with ``random-k`` at the SAME k, drawn inside the same spans with a
recorded seed. THE CLAIM IS NEVER "scheme beats all". THE CLAIM IS "scheme beats matched
random at the same budget", and nothing else in this file is evidence for a localisation.

BUDGET REPORTING. Every row carries ``n_positions_total`` and ``injection_norm``, the
Frobenius norm of the perturbation actually added, ``alpha * ||delta|| * sqrt(count)``.
A reviewer can therefore read straight off the table which conditions are budget matched.

PRE-REGISTERED READING OF THE RESULT.
  PASS, a localisation: some scheme beats its matched random control, with a BCa
  interval over ITEMS on the paired per item difference that excludes zero.
  FAIL, a distributed code: no scheme beats matched random. That is also a result. It
  says the readout integrates over the span rather than reading a few privileged
  positions, and it is the honest explanation for why layer level controls behave the
  way they do.
Every scheme that ran is reported. There is no best scheme selection anywhere in this
file or in its analysis.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from idxbind import engine, hooks as hooks_mod, positions as positions_mod, stimuli
from idxbind.artifacts import write_artifact
from idxbind.scoring import Runner
from idxbind.spans import Span
from idxbind.stats import bootstrap_ci

from run_part_b import (
    base_specs,
    build_runner,
    fit_cells,
    parse_floats,
    parse_ints,
    refuse_overwrite,
)

CONDITION = "positions"


def position_seed(base_seed: int, item_id: str, layer: int, alpha: float,
                  scheme: str, slot: int) -> int:
    """Deterministic per cell draw seed, recorded on the row so it cannot be re-rolled."""
    key = f"{base_seed}|pos|{item_id}|{layer}|{alpha}|{scheme}|{slot}".encode("utf-8")
    return int(hashlib.sha256(key).hexdigest()[:8], 16)


def plans_for(scheme: str, spans: Sequence[Span], seeds: Sequence[int]):
    """One ``PositionPlan`` per image span under one scheme."""
    return [
        positions_mod.plan_for_span(scheme, span, seed)
        for span, seed in zip(spans, seeds)
    ]


def flatten(plans: Sequence[Any]) -> Tuple[List[Span], List[float]]:
    """The sub spans of both slots, plus the exchange sign on each.

    Slot 0 gets ``-1`` on every one of its sub spans and slot 1 gets ``+1``. That is
    ``swap_signs`` generalised to a split span; ``swap_signs`` itself refuses because it
    hard codes two spans.
    """
    out_spans: List[Span] = []
    out_signs: List[float] = []
    for slot, plan in enumerate(plans):
        sign = -1.0 if slot == 0 else 1.0
        for span in plan.spans:
            out_spans.append(span)
            out_signs.append(sign)
    return out_spans, out_signs


def companion_schemes(schemes: Sequence[str],
                      span_length: int) -> List[Tuple[str, Optional[str]]]:
    """``[(scheme, matched random name or None), ...]``, plus the random schemes themselves.

    The matched size is the REALISED position count after clamping, not the requested n,
    so ``first-64`` on a 16 token stub span is matched against ``random-16`` and both are
    labelled clamped.
    """
    ordered: List[Tuple[str, Optional[str]]] = []
    wanted_random: List[str] = []
    for scheme in schemes:
        kind, _ = positions_mod.parse_scheme(scheme)
        if kind == "random":
            ordered.append((scheme, None))
            if scheme not in wanted_random:
                wanted_random.append(scheme)
            continue
        if kind == "all":
            ordered.append((scheme, None))
            continue
        probe = positions_mod.plan_for_span(scheme, Span(0, span_length), 0)
        matched = positions_mod.matched_random_name(probe.n_positions)
        ordered.append((scheme, matched))
        if matched not in wanted_random:
            wanted_random.append(matched)
    present = {name for name, _ in ordered}
    for name in wanted_random:
        if name not in present:
            ordered.append((name, None))
    return ordered


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Position resolution of the index exchange")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--layers", default="12")
    ap.add_argument("--alphas", default="2.5")
    ap.add_argument(
        "--schemes",
        default=",".join(positions_mod.DEFAULT_SCHEMES),
        help="comma list; 'all', 'first-N', 'last-N', 'boundary-N', 'random-N'",
    )
    ap.add_argument(
        "--no-matched-random",
        action="store_true",
        help="DO NOT USE for a reported run. Without the matched random control a "
             "positional result is uninterpretable, because fewer positions at the "
             "same alpha is a smaller perturbation.",
    )
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--delta-in", default=None, help="transfer a delta from another run")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)
    if args.model is None:
        from idxbind.model import ANCHOR_MODEL_ID

        args.model = ANCHOR_MODEL_ID

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    refuse_overwrite(outdir / "positions.json", args.force)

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
    requested = [s.strip() for s in args.schemes.split(",") if s.strip()]
    if not requested:
        raise SystemExit("no schemes requested")
    for scheme in requested:
        positions_mod.parse_scheme(scheme)  # fail before the model loads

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
                "run's TEST set. Refusing to report a rate on items it was fitted on."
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
    missing = [layer for layer in layers if layer not in delta]
    if missing:
        raise SystemExit(f"the delta has no vector for layers {missing}")
    delta_norms = {int(layer): float(torch.linalg.vector_norm(delta[layer]))
                   for layer in layers}

    rows: List[Dict[str, Any]] = []
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    schedule: Optional[List[Tuple[str, Optional[str]]]] = None
    try:
        for item_id in test_ids:
            item = items[item_id]
            images = engine.load_images(setdir, item)
            for spec in base_specs(item, args.question, args.legend):
                prepared = engine.prepare(item, spec, images)
                _inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
                span_length = len(spans[0])
                if any(len(s) != span_length for s in spans):
                    raise SystemExit(
                        f"image spans of unequal length {[len(s) for s in spans]}; "
                        "a position scheme is not comparable across slots"
                    )
                if schedule is None:
                    schedule = (
                        [(s, None) for s in requested]
                        if args.no_matched_random
                        else companion_schemes(requested, span_length)
                    )
                clean = runner.score(
                    prepared.prompt_text, prepared.images, prepared.labels
                )
                clean_slot = engine.chosen_slot(clean, prepared.legend)
                base = {
                    "item_id": item_id,
                    "order": list(spec.order),
                    "query_scene": spec.query_scene,
                    "legend_id": spec.legend_id,
                    "question": args.question,
                    "gt_slot": (
                        spec.gt_presented_position if args.question == "index" else None
                    ),
                    "clean_slot": clean_slot,
                    "clean_label": clean.chosen,
                    "clean_margin": clean.margin,
                    "spans": [list(s) for s in clean.spans],
                    "span_length": span_length,
                    "n_tokens": clean.n_tokens,
                }
                for layer in layers:
                    for alpha in alphas:
                        for scheme, matched in schedule:
                            seeds = [
                                position_seed(args.seed, item_id, layer, alpha,
                                              scheme, slot)
                                for slot in range(len(spans))
                            ]
                            plans = plans_for(scheme, spans, seeds)
                            sub_spans, signs = flatten(plans)
                            total = sum(plan.n_positions for plan in plans)
                            with hooks_mod.patch_directional(
                                runner.model, layer, sub_spans, delta[layer],
                                alpha, signs,
                            ):
                                cell = runner.score(
                                    prepared.prompt_text, prepared.images,
                                    prepared.labels,
                                )
                            row = dict(base)
                            row.update({
                                "condition": CONDITION,
                                "scheme": scheme,
                                "scheme_kind": plans[0].kind,
                                "scheme_n": plans[0].n,
                                "matched_random_scheme": matched,
                                "layer": layer,
                                "alpha": alpha,
                                "n_positions_per_span": [p.n_positions for p in plans],
                                "n_positions_total": total,
                                "clamped": any(p.clamped for p in plans),
                                "position_seeds": seeds,
                                "sub_spans": [list(s.as_tuple()) for s in sub_spans],
                                "n_sub_spans": len(sub_spans),
                                "signs": list(signs),
                                "injection_norm": positions_mod.injection_norm(
                                    delta_norms[layer], alpha, total
                                ),
                                "patched_label": cell.chosen,
                                "patched_slot":
                                    prepared.legend.presented_position_for_label(
                                        cell.chosen
                                    ),
                                "patched_margin": cell.margin,
                            })
                            rows.append(row)
                            handle.write(json.dumps(row, sort_keys=True) + "\n")
    finally:
        handle.close()

    payload = {
        "part": "POSITIONS",
        "question": args.question,
        "model": built["stamp"],
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "delta_provenance": delta_provenance,
        "delta_norms_by_layer": delta_norms,
        "layers": layers,
        "alphas": alphas,
        "schemes_requested": requested,
        "schedule": [[s, m] for s, m in (schedule or [])],
        "matched_random_enabled": not args.no_matched_random,
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "rows": rows,
        "note": (
            "Rates are derived in analyse_positions from these rows, never here. The "
            "only comparison that supports a localisation claim is a scheme against "
            "its matched_random_scheme at the same n_positions_total."
        ),
    }
    write_artifact(
        outdir / "positions.json",
        payload,
        config={
            "part": "POSITIONS",
            "setdir": str(setdir),
            "layers": layers,
            "alphas": alphas,
            "schemes": requested,
            "matched_random_enabled": not args.no_matched_random,
            "question": args.question,
            "legend": args.legend,
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "position_seed_base": args.seed},
    )
    analysis = analyse_positions(payload, seed=args.seed)
    (outdir / "analysis.json").write_text(
        json.dumps(analysis, indent=2, sort_keys=True), encoding="utf-8"
    )
    print(f"rows: {len(rows)}  artifact: {outdir / 'positions.json'}")
    return 0


# --------------------------------------------------------------------------- #
# analysis
# --------------------------------------------------------------------------- #


def _cell_key(row: Dict[str, Any]) -> Tuple[Any, Any]:
    return (row["layer"], row["alpha"])


def item_rates(rows: Sequence[Dict[str, Any]], layer: Any, alpha: Any,
               scheme: str) -> Dict[str, float]:
    """Per item flip rate at one (layer, alpha, scheme). THE UNIT IS THE ITEM."""
    by_item: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        if _cell_key(row) == (layer, alpha) and row["scheme"] == scheme:
            by_item.setdefault(row["item_id"], []).append(row)
    out: Dict[str, float] = {}
    for item_id, cells in by_item.items():
        summary = engine.flip_summary(cells)
        if summary.flip_rate is not None:
            out[item_id] = summary.flip_rate
    return out


def analyse_positions(payload: Dict[str, Any], seed: int = 20260816) -> Dict[str, Any]:
    """Every scheme reported, each against its matched random control. No selection."""
    rows = list(payload["rows"])
    schedule = [(s, m) for s, m in payload.get("schedule", [])]
    out: Dict[str, Any] = {
        "part": "POSITIONS",
        "cells": {},
        "reading": (
            "PASS means some scheme beats its matched random control with a BCa "
            "interval over items on the PAIRED per item difference that excludes zero. "
            "FAIL means no scheme does, which is the distributed code result and is "
            "equally reportable. Both are pre-registered."
        ),
    }
    for layer in payload["layers"]:
        for alpha in payload["alphas"]:
            entries: Dict[str, Any] = {}
            for scheme, matched in schedule:
                cells = [r for r in rows
                         if _cell_key(r) == (layer, alpha) and r["scheme"] == scheme]
                if not cells:
                    continue
                summary = engine.flip_summary(cells)
                per_item = item_rates(rows, layer, alpha, scheme)
                entry: Dict[str, Any] = {
                    "flip": summary.as_dict(),
                    "n_positions_total": cells[0]["n_positions_total"],
                    "n_positions_per_span": cells[0]["n_positions_per_span"],
                    "clamped": cells[0]["clamped"],
                    "injection_norm": cells[0]["injection_norm"],
                    "matched_random_scheme": matched,
                    "flip_rate_over_items": (
                        sum(per_item.values()) / len(per_item) if per_item else None
                    ),
                    "flip_ci_over_items": (
                        bootstrap_ci(list(per_item.values()), seed=seed).as_dict()
                        if len(per_item) >= 2 else None
                    ),
                }
                if matched:
                    control = item_rates(rows, layer, alpha, matched)
                    shared = sorted(set(per_item) & set(control))
                    diffs = [per_item[i] - control[i] for i in shared]
                    control_cells = [r for r in rows
                                     if _cell_key(r) == (layer, alpha)
                                     and r["scheme"] == matched]
                    entry["budget_matched"] = bool(
                        control_cells
                        and control_cells[0]["n_positions_total"]
                        == cells[0]["n_positions_total"]
                    )
                    entry["paired_difference_over_items"] = (
                        sum(diffs) / len(diffs) if diffs else None
                    )
                    entry["paired_difference_ci"] = (
                        bootstrap_ci(diffs, seed=seed).as_dict()
                        if len(diffs) >= 2 else None
                    )
                    ci = entry["paired_difference_ci"]
                    entry["beats_matched_random"] = (
                        bool(ci and ci["low"] > 0.0) if ci else None
                    )
                entries[scheme] = entry
            if entries:
                out["cells"][f"L{layer}_a{alpha}"] = entries
    beaters = sorted({
        scheme
        for cell in out["cells"].values()
        for scheme, entry in cell.items()
        if entry.get("beats_matched_random")
    })
    out["schemes_beating_matched_random"] = beaters
    out["verdict_hint"] = (
        "LOCALISED at some scheme (see schemes_beating_matched_random). This is a hint, "
        "not the verdict; read the per condition table."
        if beaters else
        "DISTRIBUTED: no scheme beat its matched random control at any run cell. This is "
        "a hint, not the verdict; read the per condition table."
    )
    return out


if __name__ == "__main__":
    raise SystemExit(main())
