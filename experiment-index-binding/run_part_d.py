"""PART D, OPTIONAL. Three images: is the index SLOT IDENTITY or ORDINAL ORDER?

    python run_part_d.py \
        --set out/sets/three-40 --outdir out/partD/<name> --layers 14,16,18

Why this arm exists. Work on video-frame temporal identity (2601.12626) reports an
ORDINAL index. An exchange of two slots cannot tell the two accounts apart, because
under a linear ordinal code ``h[slot0] - (o0 - o2)`` lands exactly on ``o2`` as well.
Two things can tell them apart, and both are here.

1. THE GEOMETRY TEST, which is nearly free because it needs only the fitting
   forwards. Under a linear ordinal code the step between consecutive slots is one
   vector, so ``delta(0,1)`` and ``delta(1,2)`` should have cosine near 1 and equal
   norms. THE ADDITIVITY TERM IS CUT. It was ``||d01 + d12 - d02|| / ||d02||`` over
   three deltas estimated on the same fit cells, which is identically zero by
   linearity of the mean and could not fail; and categorical per-slot identities
   satisfy additivity exactly as well, so it never discriminated the accounts it was
   meant to separate. ``d01`` is now estimated on two DISJOINT halves of the fit
   items, at no extra cost, and their cosine is the split-half reliability that the
   observed cosine must be read against.
2. THE HALF-STEP TEST. Apply ``delta(0,2)`` at alpha 0.5, which under a linear
   ordinal code moves slot 0 exactly one step, onto slot 1's ordinal value, and
   should therefore pull answers for slot-0 items toward SLOT 1. Under a categorical
   code there is no metric and no reason for a specific pull toward the adjacent
   slot. The pre-registered readout is the DESTINATION HISTOGRAM of answers for
   gt-slot-0 items at alpha 0.5, not a flip rate.

Budget: this is the arm to cut first. It is written and tested so that it CAN run;
whether it runs is the operator's call, and if it is skipped that decision and its
reason go into the run log rather than being silently dropped.
"""

from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from itertools import permutations
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from idxbind import engine, hooks as hooks_mod, stimuli
from idxbind.artifacts import write_artifact
from idxbind.prompts import PromptSpec
from idxbind.scoring import Runner


def refuse_overwrite(target, force: bool) -> None:
    """Refuse to overwrite an existing artifact.

    Some runners write their output file with no uniqueness suffix and silently
    overwrite it, which can destroy an earlier result. Here the
    small preview run and the full run must use different output directories, and if
    they do not, this refuses rather than destroying the earlier one.
    """
    from pathlib import Path as _Path

    target = _Path(target)
    if target.exists() and not force:
        raise SystemExit(
            f"{target} already exists. Use a different --outdir, or pass --force if "
            "you really mean to destroy it. The small preview run and the full run "
            "must not share an output directory."
        )


def build_runner(args: argparse.Namespace) -> Dict[str, Any]:
    tokens = stimuli.tokens_per_image(args.canvas)
    if args.stub:
        from tests.stub_model import build_stub

        stub = build_stub(tokens_per_image=min(tokens, 16), seed=args.seed)
        return {
            "runner": Runner(
                model=stub.model, processor=stub.processor, canvas=args.canvas,
                tokens_per_image=min(tokens, 16), image_pad_id=stub.image_pad_id,
                n_images=3,
            ),
            "stamp": {"model_id": "STUB-random-init", "is_anchor_model": False,
                      "dtype": "float32", "device": "cpu",
                      "scope_note": "STUB RUN. Shape check only."},
        }
    from idxbind import model as model_mod

    preflight = model_mod.preflight()
    loaded = model_mod.load(args.model)
    stamp = dict(loaded.stamp())
    stamp["preflight"] = preflight
    return {
        "runner": Runner(
            model=loaded.model, processor=loaded.processor, canvas=args.canvas,
            tokens_per_image=tokens,
            image_pad_id=model_mod.image_pad_id(loaded.processor), n_images=3,
        ),
        "stamp": stamp,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run Part D end to end and write the artifact.

    Fit prompts are built over all six orderings of the three images, so every
    image occupies every slot equally often and image content cancels exactly in
    each pairwise mean difference used to estimate a delta. The slot-0-to-1 delta is
    additionally estimated on two disjoint halves of the fit items and then pooled;
    the two half estimates together cost exactly what the single pooled estimate
    would have cost, since both are computed from one pass over the fit set, and
    they are the only way to obtain a split-half reliability baseline for that
    delta, which bounds how high any cosine between deltas can go given estimation
    noise alone.
    """
    ap = argparse.ArgumentParser(description="Part D: three-image transport")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--layers", default="14,16,18")
    ap.add_argument("--alphas", default="0.5,1.0,2.0")
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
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
    refuse_overwrite(outdir / "part_d.json", args.force)
    split = stimuli.load_split(setdir)
    if split["n_images_per_item"] != 3:
        raise SystemExit("Part D needs a three_distinct set")
    items = {item.item_id: item for item in stimuli.load_items(setdir)}
    fit_ids = list(split["fit_ids"])[: args.limit_fit or None]
    test_ids = list(split["test_ids"])[: args.limit_test or None]
    layers = [int(x) for x in args.layers.split(",") if x]
    alphas = [float(x) for x in args.alphas.split(",") if x]

    built = build_runner(args)
    runner: Runner = built["runner"]
    started = time.time()

    orders = list(permutations((0, 1, 2)))
    prepared_by_item: Dict[str, List[Any]] = {}
    for item_id in fit_ids:
        item = items[item_id]
        images = engine.load_images(setdir, item)
        cells = []
        for order in orders:
            spec = PromptSpec(
                item_id=item_id, order=order, query_scene=0,
                legend_id="identity", question_kind="index",
            )
            cells.append(engine.prepare(item, spec, images))
        prepared_by_item[item_id] = cells
    prepared_fit = [cell for item_id in fit_ids for cell in prepared_by_item[item_id]]

    half_a_ids, half_b_ids = fit_ids[0::2], fit_ids[1::2]
    if not half_a_ids or not half_b_ids:
        raise SystemExit(
            "Part D needs at least two fit items so d01 can be estimated on two "
            "disjoint halves. Without the split there is no reliability baseline and "
            "the geometry numbers are unreadable."
        )
    half_a = [cell for item_id in half_a_ids for cell in prepared_by_item[item_id]]
    half_b = [cell for item_id in half_b_ids for cell in prepared_by_item[item_id]]
    d01_a = engine.estimate_delta(runner, half_a, layers, 0, 1)
    d01_b = engine.estimate_delta(runner, half_b, layers, 0, 1)
    weight_a, weight_b = len(half_a), len(half_b)
    deltas = {
        "01": {
            layer: (d01_a[layer] * weight_a + d01_b[layer] * weight_b)
            / (weight_a + weight_b)
            for layer in layers
        },
        "12": engine.estimate_delta(runner, prepared_fit, layers, 1, 2),
        "02": engine.estimate_delta(runner, prepared_fit, layers, 0, 2),
    }
    torch.save(
        {"delta": {f"{pair}:{layer}": vector
                   for pair, table in deltas.items() for layer, vector in table.items()},
         "provenance": {"fit_ids": fit_ids, "layers": layers,
                        "orders": [list(o) for o in orders],
                        "d01_half_a_ids": half_a_ids, "d01_half_b_ids": half_b_ids}},
        outdir / "delta_pairs.pt",
    )

    def cosine_of(left: Any, right: Any) -> float:
        return float(
            torch.dot(left, right)
            / (torch.linalg.vector_norm(left) * torch.linalg.vector_norm(right))
        )

    geometry = {}
    for layer in layers:
        d01, d12, d02 = deltas["01"][layer], deltas["12"][layer], deltas["02"][layer]
        reliability = cosine_of(d01_a[layer], d01_b[layer])
        observed = cosine_of(d01, d12)
        geometry[str(layer)] = {
            "cos_d01_d12": observed,
            "split_half_reliability_cos_d01": reliability,
            "cos_as_fraction_of_reliability": (
                observed / reliability if reliability > 0 else None
            ),
            "norm_d01": float(torch.linalg.vector_norm(d01)),
            "norm_d12": float(torch.linalg.vector_norm(d12)),
            "norm_d02": float(torch.linalg.vector_norm(d02)),
            "norm_ratio_d01_over_d12": (
                float(torch.linalg.vector_norm(d01))
                / float(torch.linalg.vector_norm(d12))
            ),
            "additivity_residual": None,
            "additivity_cut_reason": (
                "CUT, and the cut is the honest move rather than a repair. The three "
                "deltas were means over the SAME fit cells, so by linearity of the "
                "mean d01 + d12 equals d02 identically, for every fit set, every "
                "model and every layer: the residual was floating point noise and "
                "could not fail. It also never discriminated the two accounts even in "
                "principle, because categorical per-slot identities s0, s1, s2 give "
                "d01 = s0 - s1, d12 = s1 - s2, d02 = s0 - s2, and additivity holds "
                "exactly there too. The discriminator is now the cosine and the norm "
                "ratio, both read against the split-half reliability."
            ),
            "reading": (
                "read cos_d01_d12 AGAINST split_half_reliability_cos_d01, never "
                "against 1.0. The reliability is the ceiling that estimation noise "
                "allows, so a raw cosine of 0.9 against a reliability of 0.9 is "
                "consistent with a single shared direction, while the same 0.9 "
                "against a reliability of 0.99 is not. A linear ordinal code predicts "
                "cos_as_fraction_of_reliability near 1 and a norm ratio near 1. "
                "Categorical per-slot identities predict neither. Both remain "
                "confounded by any shared early-span versus late-span component the "
                "two deltas inherit, which this arm does not control, so an ORDINAL "
                "reading here is suggestive and never decisive."
            ),
        }

    rows: List[Dict[str, Any]] = []
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        for item_id in test_ids:
            item = items[item_id]
            images = engine.load_images(setdir, item)
            for order in orders[:2]:
                for query in (0, 1, 2):
                    spec = PromptSpec(
                        item_id=item_id, order=order, query_scene=query,
                        legend_id="identity", question_kind="index",
                    )
                    prepared = engine.prepare(item, spec, images)
                    _, spans = runner.encode(prepared.prompt_text, prepared.images)
                    clean = runner.score(
                        prepared.prompt_text, prepared.images, prepared.labels
                    )
                    clean_slot = engine.chosen_slot(clean, prepared.legend)
                    gt_slot = spec.gt_presented_position
                    for layer in layers:
                        for alpha in alphas:
                            with hooks_mod.patch_directional(
                                runner.model, layer, spans, deltas["02"][layer], alpha,
                                hooks_mod.swap_signs(3, 0, 2),
                            ):
                                patched = runner.score(
                                    prepared.prompt_text, prepared.images,
                                    prepared.labels,
                                )
                            row = {
                                "item_id": item_id,
                                "order": list(order),
                                "query_scene": query,
                                "gt_slot": gt_slot,
                                "clean_slot": clean_slot,
                                "layer": layer,
                                "alpha": alpha,
                                "patched_slot": engine.chosen_slot(
                                    patched, prepared.legend
                                ),
                                "condition": "swap_0_2",
                            }
                            rows.append(row)
                            handle.write(json.dumps(row, sort_keys=True) + "\n")
    finally:
        handle.close()

    destinations: Dict[str, Any] = {}
    for layer in layers:
        for alpha in alphas:
            subset = [
                r for r in rows
                if r["layer"] == layer and r["alpha"] == alpha
                and r["gt_slot"] == 0 and r["clean_slot"] == 0
            ]
            destinations[f"L{layer}|a{alpha}"] = {
                "n_eligible": len(subset),
                "destination_histogram": dict(
                    Counter(r["patched_slot"] for r in subset)
                ),
                "reading": (
                    "at alpha 0.5 a linear ordinal code predicts mass on slot 1; a "
                    "categorical slot identity predicts mass on slot 2 or no move"
                ),
            }

    payload = {
        "part": "D",
        "model": built["stamp"],
        "split": {"fit_ids": fit_ids, "test_ids": test_ids},
        "layers": layers,
        "alphas": alphas,
        "geometry": geometry,
        "destination_histograms": destinations,
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "rows": rows,
    }
    write_artifact(
        outdir / "part_d.json",
        payload,
        config={"part": "D", "setdir": str(setdir), "layers": layers,
                "alphas": alphas, "stub": bool(args.stub)},
        seeds={"stimulus_seed": split["seed"]},
    )
    print(json.dumps({"geometry": geometry, "destinations": destinations},
                     indent=2, sort_keys=True)[:3000])
    print(f"\nartifact: {outdir / 'part_d.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
