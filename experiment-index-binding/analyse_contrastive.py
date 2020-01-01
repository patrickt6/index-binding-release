"""Directional split for the answer-position contrastive battery. Reads only.

The harness stores a POOLED flip rate. A pooled count is exactly the failure this
project is currently documenting: it hides two opposite movements and reports a large
effect as an exact zero. This script recomputes, per condition:

  * counts BY STARTING GROUP (cells whose base choice was presented slot 0, and cells
    whose base choice was slot 1), and which way each group moved;
  * a continuous effect size, the signed shift in the SLOT MARGIN
    (logprob of the label naming presented slot 0) - (logprob of the label naming slot 1);
  * the count of EXACT TIES in that margin;
  * the count of cells within one grid step (0.125 on Qwen2-VL) of the decision boundary,
    which is the population a quantisation artefact could move for free.

No verdict is produced. The reading rule lives in the pre-registration and is applied by
a human.
"""

from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Sequence

GRID = 0.125


def slot_margin(row: Dict[str, Any]) -> float:
    """(logprob of the label naming presented slot 0) - (the one naming slot 1)."""
    labels: List[str] = row["labels"]
    if len(labels) != 2:
        raise ValueError(f"expected 2 labels, got {labels}")
    chosen_index = labels.index(row["chosen"])
    chosen_slot = int(row["chosen_slot"])
    # The chosen label maps to chosen_slot; with two labels the other maps to 1 - it.
    slot_of_index = {chosen_index: chosen_slot, 1 - chosen_index: 1 - chosen_slot}
    index_for_slot0 = 0 if slot_of_index[0] == 0 else 1
    lps = row["logprobs"]
    return float(lps[index_for_slot0] - lps[1 - index_for_slot0])


def key(row: Dict[str, Any]):
    return (row["item_id"], tuple(row["order"]), row["legend_id"])


def analyse(base_rows: Sequence[Dict[str, Any]], rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    base_by_key = {key(r): r for r in base_rows}
    groups: Dict[int, Dict[str, Any]] = {
        0: {"n": 0, "flips": 0, "shifts": [], "ties": 0, "near_boundary": 0},
        1: {"n": 0, "flips": 0, "shifts": [], "ties": 0, "near_boundary": 0},
    }
    for row in rows:
        base = base_by_key[key(row)]
        group = int(base["chosen_slot"])
        bucket = groups[group]
        bucket["n"] += 1
        if int(row["chosen_slot"]) != group:
            bucket["flips"] += 1
        base_margin = slot_margin(base)
        edited_margin = slot_margin(row)
        bucket["shifts"].append(edited_margin - base_margin)
        if edited_margin == base_margin:
            bucket["ties"] += 1
        if abs(base_margin) <= GRID:
            bucket["near_boundary"] += 1

    out: Dict[str, Any] = {}
    total_n = total_flips = 0
    for group, bucket in groups.items():
        shifts = bucket["shifts"]
        mean_shift = sum(shifts) / len(shifts) if shifts else None
        out[f"from_slot{group}"] = {
            "n": bucket["n"],
            "flips": bucket["flips"],
            "flip_rate": (bucket["flips"] / bucket["n"]) if bucket["n"] else None,
            "mean_signed_shift": mean_shift,
            "median_signed_shift": (sorted(shifts)[len(shifts) // 2] if shifts else None),
            "exact_ties": bucket["ties"],
            "near_boundary_base": bucket["near_boundary"],
        }
        total_n += bucket["n"]
        total_flips += bucket["flips"]
    out["pooled"] = {
        "n": total_n,
        "flips": total_flips,
        "flip_rate": (total_flips / total_n) if total_n else None,
    }
    # The signed shift pooled over ALL cells, in the direction "towards slot 0".
    every_shift = groups[0]["shifts"] + groups[1]["shifts"]
    out["pooled"]["mean_signed_shift_towards_slot0"] = (
        sum(every_shift) / len(every_shift) if every_shift else None
    )
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifact", required=True)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    payload = json.loads(open(args.artifact, encoding="utf-8").read())["payload"]
    causal = payload.get("causal")
    if not causal:
        raise SystemExit("this artifact has no causal stage")
    base_rows = causal["base_rows"]

    result: Dict[str, Any] = {
        "artifact": args.artifact,
        "grid_step": GRID,
        "base": {
            "n": len(base_rows),
            "accuracy": sum(1 for r in base_rows if r["chosen"] == r["gt_label"]) / len(base_rows),
            "mean_on_label_mass": sum(r["on_label_mass"] for r in base_rows) / len(base_rows),
            "chose_slot0": sum(1 for r in base_rows if int(r["chosen_slot"]) == 0),
            "chose_slot1": sum(1 for r in base_rows if int(r["chosen_slot"]) == 1),
            "near_boundary": sum(1 for r in base_rows if abs(slot_margin(r)) <= GRID),
        },
        "conditions": {},
    }
    for name, block in causal["conditions"].items():
        split = analyse(base_rows, block["rows"])
        split["mean_on_label_mass"] = block["summary"].get("mean_on_label_mass")
        split["harness_flip_rate"] = block["summary"].get("flip_rate")
        split["ci95"] = block["summary"].get("ci95")
        result["conditions"][name] = split

    text = json.dumps(result, indent=1, sort_keys=True)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(text)
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
