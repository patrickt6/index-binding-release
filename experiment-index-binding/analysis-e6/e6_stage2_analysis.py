"""E6 stage 2. The within set split half cosine ceiling.

Pure CPU arithmetic over the per cell difference vectors captured by
run_label_shuffle.py --save-per-cell. No model, no GPU.

Pre-registered design (the split half ceiling note section 1.4):
  200 random half splits per layer per arm, seed base 20260819, split s uses
  torch.Generator(device="cpu").manual_seed(20260819 + s). Report the
  distribution as min, p5, median, p95, max.

The 48 fit cells are 24 items times 2 presentation orders. Cell 2k is item k in
order (0,1), cell 2k+1 is item k in order (1,0).

  SLOT BALANCED arm: split the 24 ITEMS into two halves of 12; each half takes
  BOTH orders of its items, so each half is 24 cells carrying both orders.
  SLOT MATCHED arm: take only the 24 cells of order (0,1) and split those into
  two halves of 12 cells; both halves then share one presentation order.

Note the two arms differ in half SIZE (24 cells vs 12 cells), which is forced by
the design: you cannot hold both the number of cells and the order composition
fixed. A third arm, SLOT BALANCED 12, is therefore also computed: 12 cells per
half drawn balanced over orders (6 items, both orders each), which is the size
matched comparison for the slot matched arm. Any comparison between arms is read
off the size matched pair.
"""

from __future__ import annotations

import json
from pathlib import Path

import torch
import torch.nn.functional as F

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTDIR = ROOT / "out" / "split-half-ceiling"
LAYERS = ["10", "12", "14"]
N_SPLITS = 200
SEED_BASE = 20260819


def load(setname: str):
    blob = torch.load(
        ROOT / "out" / "per-cell" / setname / "per_cell_means.pt",
        map_location="cpu",
        weights_only=False,
    )
    cells = blob["cells"]
    diffs = {
        L: torch.stack([(a - b).float() for a, b in blob["per_cell_means"][L]])
        for L in LAYERS
    }
    return cells, diffs, blob["provenance"]


def cos(u, v):
    return F.cosine_similarity(u, v, dim=0).item()


def summarise(values):
    t = torch.tensor(sorted(values))
    n = len(values)
    return {
        "n": n,
        "min": t[0].item(),
        "p5": t[max(0, int(0.05 * (n - 1)))].item(),
        "median": t[n // 2].item(),
        "mean": t.mean().item(),
        "p95": t[min(n - 1, int(0.95 * (n - 1)))].item(),
        "max": t[-1].item(),
    }


def run_arm(diffs, cells, arm, n_items=24):
    """Returns layer -> list of split half cosines."""
    out = {L: [] for L in LAYERS}
    order_ab = [c["index"] for c in cells if tuple(c["order"]) == (0, 1)]
    for s in range(N_SPLITS):
        g = torch.Generator(device="cpu").manual_seed(SEED_BASE + s)
        if arm == "slot_matched":
            perm = torch.randperm(len(order_ab), generator=g).tolist()
            half_a = [order_ab[i] for i in perm[: len(order_ab) // 2]]
            half_b = [order_ab[i] for i in perm[len(order_ab) // 2 :]]
        elif arm == "slot_balanced":
            perm = torch.randperm(n_items, generator=g).tolist()
            ia, ib = perm[: n_items // 2], perm[n_items // 2 :]
            half_a = [2 * i for i in ia] + [2 * i + 1 for i in ia]
            half_b = [2 * i for i in ib] + [2 * i + 1 for i in ib]
        elif arm == "slot_balanced_12":
            # 12 items sampled, 6 to each half, both orders each: 12 cells per half
            perm = torch.randperm(n_items, generator=g).tolist()[:12]
            ia, ib = perm[:6], perm[6:]
            half_a = [2 * i for i in ia] + [2 * i + 1 for i in ia]
            half_b = [2 * i for i in ib] + [2 * i + 1 for i in ib]
        else:
            raise ValueError(arm)
        for L in LAYERS:
            out[L].append(cos(diffs[L][half_a].mean(0), diffs[L][half_b].mean(0)))
    return out


def main():
    result = {
        "design": {
            "n_splits": N_SPLITS,
            "seed_base": SEED_BASE,
            "seed_rule": "torch.Generator(device='cpu').manual_seed(20260819 + s)",
            "layers": LAYERS,
        },
        "sets": {},
        "across_set": {},
        "sanity": {},
    }

    loaded = {}
    for setname, banked in (
        ("setA", ROOT / "out" / "label-shuffle" / "main" / "delta_honest.pt"),
        ("setB", ROOT / "out" / "partB" / "fresh-refit" / "delta.pt"),
    ):
        cells, diffs, prov = load(setname)
        loaded[setname] = (cells, diffs)
        bank = torch.load(banked, map_location="cpu", weights_only=False)["delta"]
        result["sanity"][setname] = {
            "banked": str(banked),
            "n_cells": len(cells),
            "dim": diffs["10"].shape[1],
            "per_layer": {
                L: {
                    "cos_mean_vs_banked": cos(diffs[L].mean(0), bank[L].float()),
                    "rel_err": (
                        (diffs[L].mean(0) - bank[L].float()).norm() / bank[L].float().norm()
                    ).item(),
                }
                for L in LAYERS
            },
        }
        arms = {}
        for arm in ("slot_balanced", "slot_matched", "slot_balanced_12"):
            vals = run_arm(diffs, cells, arm)
            arms[arm] = {L: summarise(vals[L]) for L in LAYERS}
        result["sets"][setname] = {"provenance_setdir": prov["setdir"], "arms": arms}

    # across set cosine recomputed from these very captures, zero item overlap
    for L in LAYERS:
        result["across_set"][L] = cos(
            loaded["setA"][1][L].mean(0), loaded["setB"][1][L].mean(0)
        )

    (OUTDIR / "e6_stage2.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
