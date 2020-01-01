"""PART A. The behavioural gate and the positive control the design needs.

Run it with::

    python run_part_a.py \
        --set out/sets/distinct-60 --outdir out/partA/<name>

Eight cells per item: two legends by two presentation orders by two query objects.
The four cells within a legend are the balanced design the method description
specifies, so the correct answer and the content are exactly balanced. The second
legend exists because under one legend the letter and the slot are perfectly
confounded and a letter prior is indistinguishable from a slot prior.

THIS IS THE HEADLINE OF THE WHOLE PACKAGE. If Qwen2-VL-7B is not at or near ceiling
on "which picture contains the red circle", then the model cannot do the easiest
possible two-image index task on this harness, every mechanistic part downstream is
moot, and THAT is the finding. The verdict block is printed first and written first
into the artifact for exactly that reason.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from idxbind import engine, stimuli
from idxbind.artifacts import write_artifact
from idxbind.prompts import Legend, PromptSpec
from idxbind.scoring import Runner
from idxbind.stats import bootstrap_ci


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


LEGENDS = ("identity", "swapped")
ORDERS = ((0, 1), (1, 0))
CEILING = 0.90
NEAR_CEILING = 0.75


def build_runner(args: argparse.Namespace) -> Dict[str, Any]:
    if args.stub:
        from tests.stub_model import build_stub

        stub = build_stub(
            tokens_per_image=stimuli.tokens_per_image(args.canvas), seed=args.seed
        )
        runner = Runner(
            model=stub.model,
            processor=stub.processor,
            canvas=args.canvas,
            tokens_per_image=stimuli.tokens_per_image(args.canvas),
            image_pad_id=stub.image_pad_id,
        )
        stamp = {
            "model_id": "STUB-random-init",
            "is_anchor_model": False,
            "dtype": "float32",
            "device": "cpu",
            "scope_note": "STUB RUN. Shape check only. No number here is evidence.",
        }
        return {"runner": runner, "stamp": stamp, "is_stub": True}

    from idxbind import model as model_mod

    preflight = model_mod.preflight()
    loaded = model_mod.load(args.model)
    runner = Runner(
        model=loaded.model,
        processor=loaded.processor,
        canvas=args.canvas,
        tokens_per_image=stimuli.tokens_per_image(args.canvas),
        image_pad_id=model_mod.image_pad_id(loaded.processor),
    )
    stamp = dict(loaded.stamp())
    stamp["preflight"] = preflight
    return {"runner": runner, "stamp": stamp, "is_stub": False}


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Part A: the behavioural gate")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--limit", type=int, default=0, help="first N items only")
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--force", action="store_true", help="overwrite an existing artifact")
    ap.add_argument("--stub", action="store_true", help="CPU shape check, not a result")
    ap.add_argument(
        "--filler-mid",
        dest="filler_mid",
        default="",
        help=(
            "neutral separator text placed BETWEEN consecutive images. Empty by "
            "default, which is the canonical no-filler prompt every banked run used. "
            "It exists for families whose chat template emits adjacent image "
            "placeholders with nothing between them, where the two image spans merge "
            "into one run and span location correctly refuses the encode "
            "(see idxbind/models/llava_onevision.py, requires_separator_between_images). "
            "USING IT IS A RUN-TIME CHOICE THAT IS NOT PRE-REGISTERED: the "
            "pre-registered Part A prompt carries no filler, so any run with this set "
            "is EXPLORATORY and the artifact says so."
        ),
    )
    args = ap.parse_args(argv)
    if args.filler_mid:
        from idxbind.prompts import assert_filler_neutral

        # Refuse an answer-carrying separator BEFORE any weights are loaded.
        assert_filler_neutral(args.filler_mid)
    if args.model is None:
        from idxbind.model import ANCHOR_MODEL_ID

        args.model = ANCHOR_MODEL_ID

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    refuse_overwrite(outdir / "part_a.json", args.force)
    split = stimuli.load_split(setdir)
    items = stimuli.load_items(setdir)
    if args.limit:
        items = items[: args.limit]

    built = build_runner(args)
    runner: Runner = built["runner"]

    rows: List[Dict[str, Any]] = []
    jsonl = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        for item in items:
            images = engine.load_images(setdir, item)
            for legend_id in LEGENDS:
                for order in ORDERS:
                    for query in (0, 1):
                        spec = PromptSpec(
                            item_id=item.item_id,
                            order=order,
                            query_scene=query,
                            legend_id=legend_id,
                            question_kind="index",
                        )
                        prepared = engine.prepare(
                            item, spec, images, filler_mid=args.filler_mid
                        )
                        cell = runner.score(
                            prepared.prompt_text, prepared.images, prepared.labels
                        )
                        slot = engine.chosen_slot(cell, prepared.legend)
                        row = {
                            "item_id": item.item_id,
                            "legend_id": legend_id,
                            "order": list(order),
                            "query_scene": query,
                            "gt_slot": spec.gt_presented_position,
                            "gt_label": prepared.gt_label,
                            "chosen_label": cell.chosen,
                            "chosen_slot": slot,
                            "correct": slot == spec.gt_presented_position,
                            "margin": cell.margin,
                            "is_tie": cell.is_tie,
                            "near_tie": cell.near_tie,
                            "logits": list(cell.logits),
                            "logprobs": list(cell.logprobs),
                            "n_tokens": cell.n_tokens,
                            "spans": [list(s) for s in cell.spans],
                            "prompt_sha256": cell.prompt_sha256,
                        }
                        rows.append(row)
                        jsonl.write(json.dumps(row, sort_keys=True) + "\n")
    finally:
        jsonl.close()

    payload = summarise(rows, split, built["stamp"], args)
    write_artifact(
        outdir / "part_a.json",
        payload,
        config={
            "part": "A",
            "setdir": str(setdir),
            "canvas": args.canvas,
            "limit": args.limit,
            "stub": bool(args.stub),
            "filler_mid": args.filler_mid,
        },
        seeds={"stimulus_seed": split["seed"], "bootstrap_seed": args.seed},
    )
    print(json.dumps(payload["verdict"], indent=2, sort_keys=True))
    print(f"\nartifact: {outdir / 'part_a.json'}")
    print(f"cells:    {outdir / 'cells.jsonl'}")
    return 0


def summarise(
    rows: Sequence[Dict[str, Any]],
    split: Dict[str, Any],
    stamp: Dict[str, Any],
    args: argparse.Namespace,
) -> Dict[str, Any]:
    """Compute every number that will ever be reported from Part A, once, here.

    The tie gate is judged against ``near_tie_fraction`` (margins within two
    bfloat16 grid steps of a true tie) rather than the exact-equality
    ``tie_fraction``, because the exact-equality quantity is an order of
    magnitude rarer and would let the gate never fire.
    """
    by_item: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        by_item.setdefault(row["item_id"], []).append(row)
    item_accuracies = [
        sum(1 for row in group if row["correct"]) / len(group)
        for group in by_item.values()
    ]
    accuracy = sum(1 for row in rows if row["correct"]) / len(rows) if rows else None
    interval = bootstrap_ci(item_accuracies, seed=args.seed) if len(item_accuracies) >= 2 else None

    def rate(subset: Sequence[Dict[str, Any]], predicate) -> Optional[float]:
        subset = list(subset)
        if not subset:
            return None
        return sum(1 for row in subset if predicate(row)) / len(subset)

    verdict_label = "FAIL"
    if accuracy is not None:
        if interval is not None and interval.low >= CEILING:
            verdict_label = "PASS"
        elif accuracy >= NEAR_CEILING:
            verdict_label = "QUALIFIED"

    payload: Dict[str, Any] = {
        "verdict": {
            "headline": (
                "POSITIVE CONTROL. If this is not at or near ceiling, the model "
                "cannot do the easiest two-image index task on this harness and every "
                "mechanistic part downstream is moot."
            ),
            "verdict": verdict_label,
            "accuracy": accuracy,
            "accuracy_ci": interval.as_dict() if interval else None,
            "pass_floor_interval_low": CEILING,
            "qualified_floor_point": NEAR_CEILING,
            "chance": 0.5,
            "n_cells": len(rows),
            "n_items": len(by_item),
        },
        "model": stamp,
        "split": {
            "fit_ids": split["fit_ids"],
            "test_ids": split["test_ids"],
            "mode": split["mode"],
            "tokens_per_image_expected": split["tokens_per_image_expected"],
        },
        "accuracy_by_gt_slot": {
            "slot0": rate([r for r in rows if r["gt_slot"] == 0], lambda r: r["correct"]),
            "slot1": rate([r for r in rows if r["gt_slot"] == 1], lambda r: r["correct"]),
        },
        "answers_first_rate": rate(rows, lambda r: r["chosen_slot"] == 0),
        "by_legend": {
            legend: {
                "n_cells": len([r for r in rows if r["legend_id"] == legend]),
                "accuracy": rate(
                    [r for r in rows if r["legend_id"] == legend], lambda r: r["correct"]
                ),
                "answers_first_rate": rate(
                    [r for r in rows if r["legend_id"] == legend],
                    lambda r: r["chosen_slot"] == 0,
                ),
            }
            for legend in LEGENDS
        },
        "letter_histogram": dict(Counter(row["chosen_label"] for row in rows)),
        "slot_histogram": dict(Counter(row["chosen_slot"] for row in rows)),
        "tie_fraction": rate(rows, lambda r: r["is_tie"]),
        "near_tie_fraction": rate(rows, lambda r: r["near_tie"]),
        "near_tie_margin": 0.125,
        "item_accuracies": item_accuracies,
        "n_image_token_span_checks_passed": len(rows),
        "note": (
            "Every cell was answered by comparing the log probability of the "
            "single-token option labels at the same final prompt position. "
            "Commitment is 100 percent by construction and chance is 1/K. These "
            "numbers must never be pooled with a free-generation number, and never "
            "with the reference implementation's Qwen2.5-VL-3B numbers."
        ),
    }
    # The no-filler Part A prompt is the pre-registered one and is what every banked
    # artifact carries. A run with a separator is a DIFFERENT PROMPT, so it is marked
    # exploratory here and the key is absent, exactly as before, whenever the
    # separator is empty. That absence is what keeps the default payload hash fixed.
    if getattr(args, "filler_mid", ""):
        payload["exploratory"] = True
        payload["exploratory_reason"] = (
            "A non-empty separator was placed between the two images. The "
            "pre-registered Part A prompt carries NO filler, so the separator is a "
            "RUN-TIME CHOICE THAT WAS NOT PRE-REGISTERED and this artifact is NOT a "
            "pre-registered entry check. It exists because on some families the "
            "canonical chat template emits adjacent image placeholders, the two image "
            "spans merge into one run, and span location refuses the encode; a "
            "separator is the minimal way to make the two spans addressable at all. "
            "Which prompt becomes canonical for the paper is a human decision that "
            "this run does not make. The separator is checked by "
            "prompts.assert_filler_neutral, which refuses any string carrying a "
            "colour, shape, counting or ordinal word, so it cannot carry the answer."
        )
        payload["exploratory_separator"] = args.filler_mid
        payload["verdict"]["exploratory"] = True
        payload["verdict"]["exploratory_note"] = (
            "EXPLORATORY. Separator between images was set to "
            f"{args.filler_mid!r}; the pre-registered prompt has none. Do not report "
            "this as a pre-registered entry check."
        )
    return payload


if __name__ == "__main__":
    raise SystemExit(main())
