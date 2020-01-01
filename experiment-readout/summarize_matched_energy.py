"""Compare the read subspace arm against activation derived arms AT MATCHED ENERGY.

    python summarize_matched_energy.py

Reads the already written `rankk.json` artifacts. The reference arm is the read subspace
at k = 1 in `out/rank-k-read-subspace`. Each activation arm is a `remove_delta_k*`
condition from a run built on an offset activation PC basis. The paired difference is
computed with the SAME `run_necessity._paired` the drivers use, over the same 36 test
items, so the interval is the project's own BCa interval and not a new statistic.

Sign convention: `arm minus read` on the per item MEAN SIGNED MARGIN. A POSITIVE point
with an interval excluding zero means the activation arm keeps MORE margin than the read
arm, that is the READ ARM COSTS MORE.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any, Dict, List

import run_necessity as nec

LAYER = 12
OUT = Path("out")

ARMS: List[Dict[str, Any]] = [
    {"label": "read subspace k=1 (reference)", "dir": "rank-k-read-subspace", "k": 1},
    {"label": "activation PC1 k=1", "dir": "rank-k-activation-pc", "k": 1},
    {"label": "activation PC2 k=1", "dir": "energy-matched-pc2", "k": 1},
    {"label": "activation PC3 k=1", "dir": "energy-matched-pc3", "k": 1},
    {"label": "activation PC4 k=1", "dir": "energy-matched-pc4", "k": 1},
    {"label": "activation PC4+PC5 k=2 (matched)", "dir": "energy-matched-pc4", "k": 2},
]


def payload(name: str) -> Dict[str, Any]:
    return json.loads((OUT / name / "rankk.json").read_text(encoding="utf-8"))["payload"]


def energy(p: Dict[str, Any], k: int, arm: str = "delta_subspace") -> float:
    values = [
        float(r["removed_energy_fraction"])
        for r in p["removal_landed"]
        if int(r["layer"]) == LAYER and int(r["k"]) == k and r["arm"] == arm
        and r.get("removed_energy_fraction") is not None
    ]
    if not values:
        raise SystemExit(f"no removed_energy_fraction rows for k={k} arm={arm}")
    return statistics.fmean(values)


def main() -> int:
    loaded = {a["dir"]: payload(a["dir"]) for a in ARMS}
    ref = ARMS[0]
    ref_block = loaded[ref["dir"]]["results"][f"L{LAYER}|k{ref['k']}"]
    ref_margin = ref_block["margin_by_item"][f"remove_delta_k{ref['k']}"]
    intact = ref_block["margin_by_item"]["intact"]
    ref_energy = energy(loaded[ref["dir"]], ref["k"])
    print(f"intact mean margin {intact['point']:.4f} over {intact['n_items']} items")
    print(f"read arm realised energy {ref_energy:.5f}\n")

    rows: List[Dict[str, Any]] = []
    header = (
        f"{'arm':<36} {'energy':>8} {'margin':>8} {'cost':>8} "
        f"{'arm-read':>9}  {'BCa on arm-read':<24} {'cost/energy':>11}"
    )
    print(header)
    for a in ARMS:
        p = loaded[a["dir"]]
        blk = p["results"][f"L{LAYER}|k{a['k']}"]
        cond = f"remove_delta_k{a['k']}"
        m = blk["margin_by_item"][cond]
        e = energy(p, a["k"])
        cost = float(intact["point"]) - float(m["point"])
        paired = nec._paired(m, ref_margin)
        interval = paired.get("interval") or {}
        lo, hi = interval.get("low"), interval.get("high")
        txt = "reference" if a is ref else (
            f"[{lo:+.4f}, {hi:+.4f}]" if lo is not None else "n/a"
        )
        point = "-" if a is ref else f"{paired['point']:+.4f}"
        print(
            f"{a['label']:<36} {e:8.5f} {m['point']:8.4f} {cost:8.4f} "
            f"{point:>9}  {txt:<24} {cost / e:11.2f}"
        )
        rows.append(
            {
                "label": a["label"],
                "dir": a["dir"],
                "k": a["k"],
                "removed_energy_fraction": e,
                "random_arm_energy_fraction": energy(p, a["k"], "random_subspace"),
                "mean_margin": float(m["point"]),
                "margin_cost_vs_intact": cost,
                "cost_per_unit_energy": cost / e,
                "accuracy": blk["accuracy"][cond]["point"],
                "answers_changed": blk["answers_changed"][cond],
                "n_cells": blk["n_cells"][cond],
                "label_counts": blk["label_counts"][cond],
                "arm_minus_read_point": None if a is ref else paired["point"],
                "arm_minus_read_ci_low": None if a is ref else lo,
                "arm_minus_read_ci_high": None if a is ref else hi,
                "n_paired_items": paired["n_paired_items"],
            }
        )

    out = {
        "layer": LAYER,
        "intact_mean_margin": float(intact["point"]),
        "n_items": intact["n_items"],
        "read_arm_energy": ref_energy,
        "sign_convention": (
            "arm minus read on per item mean signed margin; positive and excluding zero "
            "means the read arm costs more"
        ),
        "rows": rows,
    }
    (OUT / "matched-energy-summary.json").write_text(
        json.dumps(out, indent=2, sort_keys=True), encoding="utf-8"
    )
    print("\nwrote out/matched-energy-summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
