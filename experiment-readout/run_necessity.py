r"""THE NECESSITY TEST. Project the direction OUT of both image spans and score accuracy.

    python run_necessity.py ^
        --set ..\experiment-index-binding\out\sets\distinct-60-fresh-2026-08-18 ^
        --delta-in ..\experiment-index-binding\out\partB\main\delta.pt ^
        --vgrad-in out\grad\<name>\vgrad.pt ^
        --outdir out\necessity\<name> --layers 10,12,14 --scale 1.0

Every other intervention in this family ADDS a direction to the image spans and observes
the answer change, which establishes SUFFICIENCY. This driver REMOVES the component along
the direction from every token of both spans, which is the necessity test: if the model
can no longer answer which picture holds the object, it was using that subspace.

Arms, all through ``exchange.run_conditions`` and therefore through the same scoring path
as every existing arm in the package:

    remove_delta     project out the fitted exchange direction
    remove_random    project out a random direction from the harness's own seeded draw
    remove_vgrad     project out the measured read direction, carried but not decisive

The intact baseline is not an arm. It is the clean score that ``run_conditions`` already
takes on every cell before patching, so it is measured on exactly the same cells in the
same run and costs no extra forwards.

Projection removal is INVARIANT to the norm of the direction. The random arm is therefore a
matched random DIRECTION control and not a matched norm control. That was written down in
the pre-registration before this file existed.

THE PRINTED VERDICT IS A HINT. Read the per condition table.
"""

from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from readout import exchange, rig, verdicts
from idxbind.artifacts import write_artifact
import analyse as idx_analyse

BOOTSTRAP_SEED = 20260816


def parse_ints(text: str) -> List[int]:
    return [int(part) for part in text.split(",") if part.strip()]


def parse_floats(text: str) -> List[float]:
    return [float(part) for part in text.split(",") if part.strip()]


def _cell_id(row: Dict[str, Any]) -> Tuple[Any, ...]:
    return (row["item_id"], tuple(row["order"]), row["query_scene"], row["legend_id"])


def _signed_margin(slot: Any, gt: Any, margin: Any) -> Optional[float]:
    """Margin toward the CORRECT slot: positive when right, negative when wrong.

    ``scoring.score`` returns ``best - max(rest)``, which is non negative by
    construction and therefore says nothing about correctness on its own.
    """
    if slot is None or gt is None or margin is None:
        return None
    return float(margin) if int(slot) == int(gt) else -float(margin)


def clean_accuracy_by_item(rows: Sequence[Dict[str, Any]]) -> Dict[str, float]:
    """Per item intact accuracy, deduplicated over the conditions that repeat it."""
    seen: Dict[Tuple[Any, ...], Tuple[str, int]] = {}
    for row in rows:
        if row.get("gt_slot") is None:
            continue
        key = _cell_id(row)
        if key in seen:
            continue
        seen[key] = (row["item_id"], int(row["clean_slot"] == row["gt_slot"]))
    per_item: Dict[str, List[int]] = defaultdict(list)
    for item_id, correct in seen.values():
        per_item[item_id].append(correct)
    return {k: sum(v) / len(v) for k, v in sorted(per_item.items())}


def clean_margins(rows: Sequence[Dict[str, Any]]) -> List[float]:
    seen: Dict[Tuple[Any, ...], float] = {}
    for row in rows:
        key = _cell_id(row)
        if key in seen:
            continue
        value = _signed_margin(row.get("clean_slot"), row.get("gt_slot"), row.get("clean_margin"))
        if value is not None:
            seen[key] = value
    return [seen[key] for key in sorted(seen)]


def accuracy_by_item(
    rows: Sequence[Dict[str, Any]], condition: str, layer: int, alpha: float
) -> Dict[str, float]:
    """Per item patched accuracy at one cell. THE RESAMPLING UNIT IS THE ITEM.

    Unlike ``analyse.item_flip_rates`` this does NOT drop cells whose clean run was
    wrong, because the quantity of interest is accuracy and dropping the clean errors
    would make the intact baseline exactly 1.0 by construction and hide half of the
    degradation. The clean restricted view is reported alongside it.
    """
    per_item: Dict[str, List[int]] = defaultdict(list)
    for row in rows:
        if row.get("condition") != condition:
            continue
        if int(row["layer"]) != int(layer) or float(row["alpha"]) != float(alpha):
            continue
        if row.get("gt_slot") is None:
            continue
        per_item[row["item_id"]].append(int(row["patched_slot"] == row["gt_slot"]))
    return {k: sum(v) / len(v) for k, v in sorted(per_item.items())}


def accuracy_by_item_clean_correct(
    rows: Sequence[Dict[str, Any]], condition: str, layer: int, alpha: float
) -> Dict[str, float]:
    """The same, restricted to cells the model got right on its clean run."""
    per_item: Dict[str, List[int]] = defaultdict(list)
    for row in rows:
        if row.get("condition") != condition:
            continue
        if int(row["layer"]) != int(layer) or float(row["alpha"]) != float(alpha):
            continue
        if row.get("gt_slot") is None or row["clean_slot"] != row["gt_slot"]:
            continue
        per_item[row["item_id"]].append(int(row["patched_slot"] == row["gt_slot"]))
    return {k: sum(v) / len(v) for k, v in sorted(per_item.items())}


def margins_for(
    rows: Sequence[Dict[str, Any]], condition: str, layer: int, alpha: float
) -> List[float]:
    out: List[float] = []
    for row in rows:
        if row.get("condition") != condition:
            continue
        if int(row["layer"]) != int(layer) or float(row["alpha"]) != float(alpha):
            continue
        value = _signed_margin(row.get("patched_slot"), row.get("gt_slot"), row.get("patched_margin"))
        if value is not None:
            out.append(value)
    return out


def _summary(values: Sequence[float]) -> Dict[str, Any]:
    values = sorted(values)
    if not values:
        return {"n": 0}
    mid = len(values) // 2
    median = values[mid] if len(values) % 2 else 0.5 * (values[mid - 1] + values[mid])
    return {
        "n": len(values),
        "mean": sum(values) / len(values),
        "median": median,
        "p10": values[max(0, int(0.10 * (len(values) - 1)))],
        "p90": values[min(len(values) - 1, int(0.90 * (len(values) - 1)))],
        "fraction_negative": sum(1 for v in values if v < 0) / len(values),
    }


def _rate_block(per_item: Dict[str, float], label: str) -> Dict[str, Any]:
    values = [per_item[k] for k in sorted(per_item)]
    return {
        "condition": label,
        "n_items": len(values),
        "point": (sum(values) / len(values)) if values else None,
        "interval": idx_analyse.interval(values, seed=BOOTSTRAP_SEED) if len(values) >= 2 else None,
        "per_item": {k: per_item[k] for k in sorted(per_item)},
    }


def _paired(left: Dict[str, Any], right: Dict[str, Any]) -> Dict[str, Any]:
    differences = idx_analyse.paired_difference(left["per_item"], right["per_item"])
    return {
        "left": left["condition"],
        "right": right["condition"],
        "n_paired_items": len(differences),
        "point": (sum(differences) / len(differences)) if differences else None,
        "interval": idx_analyse.interval(differences, seed=BOOTSTRAP_SEED) if len(differences) >= 2 else None,
        "differences": differences,
    }


def _low(entry: Optional[Dict[str, Any]]) -> Optional[float]:
    if not entry or not entry.get("interval"):
        return None
    return float(entry["interval"]["low"])


def necessity_verdict(
    clean_minus_delta: Dict[str, Any],
    clean_minus_random: Dict[str, Any],
    random_minus_delta: Dict[str, Any],
) -> Dict[str, Any]:
    """The pre-registered reading. A HINT. The table is the answer.

    NECESSARY   removal of delta drops accuracy below intact AND below random removal,
                both paired intervals excluding zero on the low side.
    NOT_NECESSARY  the delta versus random difference does not exclude zero. The
                direction is sufficient but not necessary, the dormant or redundant
                pathway signature of 2311.17030.
    NONSPECIFIC  delta removal hurts but random removal hurts at least as much, so the
                damage is not about this direction.
    UNVERDICTED  an interval is missing.
    """
    lows = {
        "clean_minus_delta": _low(clean_minus_delta),
        "clean_minus_random": _low(clean_minus_random),
        "random_minus_delta": _low(random_minus_delta),
    }
    if lows["clean_minus_delta"] is None or lows["random_minus_delta"] is None:
        return {"verdict": "UNVERDICTED", "reason": "an interval is missing", "lows": lows}
    if lows["clean_minus_delta"] > 0.0 and lows["random_minus_delta"] > 0.0:
        return {
            "verdict": "NECESSARY",
            "reason": "delta removal drops accuracy below intact and below random removal",
            "lows": lows,
        }
    if lows["clean_minus_delta"] > 0.0 and lows["random_minus_delta"] <= 0.0:
        return {
            "verdict": "NONSPECIFIC",
            "reason": "delta removal hurts but a random direction hurts as much",
            "lows": lows,
        }
    return {
        "verdict": "NOT_NECESSARY",
        "reason": (
            "removal of the direction does not degrade the answer. Sufficient but not "
            "necessary, the dormant or redundant pathway signature of 2311.17030."
        ),
        "lows": lows,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="The necessity test: projection removal")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--delta-in", required=True)
    ap.add_argument("--vgrad-in", default=None)
    ap.add_argument("--readout", default=None)
    ap.add_argument("--layers", default="10,12,14")
    ap.add_argument("--scale", default="1.0", help="removal scale; 1.0 is full removal")
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=448)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rig.refuse_overwrite(outdir / "necessity.json", args.force)

    layers = parse_ints(args.layers)
    scales = parse_floats(args.scale)
    fit_ids, test_ids, split, items = rig.load_split(setdir, limit_test=args.limit_test)

    loaded = torch.load(args.delta_in, map_location="cpu", weights_only=False)
    delta = {int(k): v.float() for k, v in loaded["delta"].items()}
    delta_provenance = dict(loaded["provenance"])
    if delta_provenance.get("fit_ids"):
        rig.assert_disjoint(delta_provenance["fit_ids"], test_ids)

    conditions = [
        exchange.Condition("remove_delta", {l: delta[l] for l in layers}, "project_out"),
        exchange.Condition(
            "remove_random", {l: delta[l] for l in layers}, "project_out", randomise=True
        ),
    ]
    vgrad_provenance: Optional[Dict[str, Any]] = None
    if args.vgrad_in:
        vgrad_file = torch.load(args.vgrad_in, map_location="cpu", weights_only=False)
        readout = args.readout or vgrad_file.get("primary_readout")
        if readout not in vgrad_file["vgrad"]:
            raise SystemExit(
                f"vgrad.pt has no read-out {readout!r}; it has {sorted(vgrad_file['vgrad'])}"
            )
        vgrad = {int(k): v.float() for k, v in vgrad_file["vgrad"][readout].items()}
        missing = [l for l in layers if l not in vgrad]
        if missing:
            raise SystemExit(f"vgrad has no vector at layers {missing}")
        if vgrad_file.get("fit_ids"):
            rig.assert_disjoint(vgrad_file["fit_ids"], test_ids)
        conditions.append(
            exchange.Condition("remove_vgrad", {l: vgrad[l] for l in layers}, "project_out")
        )
        vgrad_provenance = {
            "file": str(args.vgrad_in),
            "readout": readout,
            "fit_ids": vgrad_file.get("fit_ids"),
        }

    built = rig.build_runner(args.canvas, args.stub, args.seed, args.model)
    runner = built["runner"]
    hidden = rig.hidden_size(runner.model)
    for layer in layers:
        if int(delta[layer].shape[-1]) != hidden:
            raise SystemExit(
                f"delta at layer {layer} has width {delta[layer].shape[-1]} but the "
                f"residual stream is {hidden} wide"
            )

    cells = exchange.test_cells(
        [items[i] for i in test_ids], setdir, args.question, args.legend
    )

    started = time.time()
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        rows = exchange.run_conditions(
            runner, cells, conditions, layers, scales, args.question, args.seed, handle
        )
    finally:
        handle.close()

    names = [c.name for c in conditions]
    clean_block = _rate_block(clean_accuracy_by_item(rows), "intact")
    results: Dict[str, Any] = {}
    for layer in layers:
        for scale in scales:
            key = f"L{layer}|s{scale}"
            blocks = {
                name: _rate_block(accuracy_by_item(rows, name, layer, scale), name)
                for name in names
            }
            restricted = {
                name: _rate_block(
                    accuracy_by_item_clean_correct(rows, name, layer, scale),
                    name + "|clean_correct",
                )
                for name in names
            }
            clean_minus_delta = _paired(clean_block, blocks["remove_delta"])
            clean_minus_random = _paired(clean_block, blocks["remove_random"])
            random_minus_delta = _paired(blocks["remove_random"], blocks["remove_delta"])
            results[key] = {
                "accuracy": {"intact": clean_block, **blocks},
                "accuracy_clean_correct_cells": restricted,
                "clean_minus_delta": clean_minus_delta,
                "clean_minus_random": clean_minus_random,
                "random_minus_delta": random_minus_delta,
                "margins": {
                    "intact": _summary(clean_margins(rows)),
                    **{n: _summary(margins_for(rows, n, layer, scale)) for n in names},
                },
                "verdict": necessity_verdict(
                    clean_minus_delta, clean_minus_random, random_minus_delta
                ),
            }

    payload = {
        "experiment": "necessity by projection removal",
        "route": "R2 of the explanation-routes note",
        "model": built["stamp"],
        "layers": layers,
        "scales": scales,
        "question": args.question,
        "legend": args.legend,
        "conditions": names,
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "fit_test_disjoint": sorted(set(fit_ids) & set(test_ids)) == [],
        "delta_provenance": delta_provenance,
        "vgrad_provenance": vgrad_provenance,
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "results": results,
        "rows": rows,
        "note": (
            "THE AUTO VERDICT IS A HINT. Read the per condition table. Projection "
            "removal is invariant to the norm of the direction, so remove_random is a "
            "matched random DIRECTION control and not a matched norm control."
        ),
    }
    write_artifact(
        outdir / "necessity.json",
        payload,
        config={
            "setdir": str(setdir),
            "layers": layers,
            "scales": scales,
            "delta_in": str(args.delta_in),
            "vgrad_in": str(args.vgrad_in) if args.vgrad_in else None,
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "random_control_seed_base": args.seed},
    )
    print(f"rows: {len(rows)}  artifact: {outdir / 'necessity.json'}")
    print(f"  intact accuracy = {clean_block['point']} over {clean_block['n_items']} items")
    for key, block in results.items():
        acc = block["accuracy"]
        line = "  ".join(
            f"{n}={acc[n]['point']:.3f}" for n in names if acc[n]["point"] is not None
        )
        print(f"  {key}  {line}  -> {block['verdict']['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
