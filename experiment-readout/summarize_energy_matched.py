"""Put removed energy beside every margin cost, for the read arm and the activation PC arm.

    python summarize_energy_matched.py out/rank-k-read-subspace out/rank-k-activation-pc

Reads two `rankk.json` artifacts written by `run_rankk_removal.py`. In the first the
`delta_subspace` arm is the READ subspace; in the second it is the ACTIVATION PC subspace.
Both carry a `random_subspace` arm and both carry `removal_landed`, the per span record of
how much of the span's activation energy the projection actually deleted.
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List

KS = (1, 2, 4, 8, 16, 32, 48)
ENERGY_KEY = "removed_energy_fraction"


def load(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))["payload"]


def energy(payload: Dict[str, Any], layer: int, k: int, arm: str) -> float:
    values: List[float] = [
        float(row[ENERGY_KEY])
        for row in payload["removal_landed"]
        if int(row["layer"]) == layer and int(row["k"]) == k and row["arm"] == arm
        and row.get(ENERGY_KEY) is not None
    ]
    if not values:
        raise SystemExit(f"no {ENERGY_KEY} rows for layer {layer} k {k} arm {arm}")
    return statistics.fmean(values)


def block(payload: Dict[str, Any], layer: int, k: int) -> Dict[str, Any]:
    return payload["results"][f"L{layer}|k{k}"]


def line(name: str, cost: float, low: Any, high: Any, e: float) -> str:
    per = (cost / e) if e > 0 else float("nan")
    lo = "n/a" if low is None else f"{low:+.4f}"
    hi = "n/a" if high is None else f"{high:+.4f}"
    return f"{name:<26} {cost:8.4f}  [{lo}, {hi}]  {e:.4f}  {per:10.2f}"


def main(argv) -> int:
    if len(argv) != 3:
        raise SystemExit(__doc__)
    read_payload, pc_payload = load(Path(argv[1]) / "rankk.json"), load(Path(argv[2]) / "rankk.json")
    layer = int(read_payload["layers"][0])
    out: Dict[str, Any] = {"layer": layer, "rows": []}

    print(f"layer {layer}. Margin cost = intact mean margin minus the arm's mean margin.")
    print(f"{'arm':<26} {'cost':>8}  {'BCa interval':<22} {'energy':<7} {'cost/energy':>10}")
    for k in KS:
        rb, pb = block(read_payload, layer, k), block(pc_payload, layer, k)
        entry: Dict[str, Any] = {"k": k}
        print(f"-- k = {k}")
        for label, payload, blk, arm, cond in (
            ("read subspace", read_payload, rb, "delta_subspace", f"remove_delta_k{k}"),
            ("random (dimension) k", read_payload, rb, "random_subspace", f"remove_random_k{k}"),
            ("activation PC subspace", pc_payload, pb, "delta_subspace", f"remove_delta_k{k}"),
        ):
            paired = blk["margin_clean_minus_delta" if arm == "delta_subspace" else "margin_clean_minus_random"]
            cost = float(paired["point"])
            interval = paired.get("interval") or {}
            e = energy(payload, layer, k, arm)
            print(line(label, cost, interval.get("low"), interval.get("high"), e))
            entry[label] = {
                "margin_cost": cost,
                "ci_low": interval.get("low"),
                "ci_high": interval.get("high"),
                "removed_energy_fraction": e,
                "cost_per_unit_energy": (cost / e) if e > 0 else None,
                "condition": cond,
                "accuracy": blk["accuracy"][cond]["point"],
                "answers_changed": blk["answers_changed"][cond],
                "n_cells": blk["n_cells"][cond],
                "label_counts": blk["label_counts"][cond],
            }
        entry["read_over_actpc_cost_per_energy"] = (
            entry["read subspace"]["cost_per_unit_energy"]
            / entry["activation PC subspace"]["cost_per_unit_energy"]
            if entry["activation PC subspace"]["cost_per_unit_energy"]
            else None
        )
        out["rows"].append(entry)

    Path("out/energy-matched-summary.json").write_text(
        json.dumps(out, indent=2, sort_keys=True), encoding="utf-8"
    )
    print("\nwrote out/energy-matched-summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
