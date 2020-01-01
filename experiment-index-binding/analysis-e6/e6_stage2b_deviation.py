"""E6 stage 2b. Is the per cell deviation structure shared across DISJOINT item sets?

Stage 1 section 5 named the one alternative it could not rule out: the per cell
scatter could be low rank and concentrated orthogonal to m, which would produce a
high across set cosine with a genuine content direction underneath. That is
distinguishable now, because the per cell vectors exist for two item sets with
ZERO item overlap.

Write d_i = m + e_i. Take the top k principal directions of the deviations {e_i}
in set A and in set B separately. If the e_i are ITEM SPECIFIC, the two subspaces
are two arbitrary k dimensional subspaces of a 3584 dimensional space and their
alignment is at the chance level. If the deviation structure belongs to the
ESTIMATOR (position, order, prompt template) it is the SAME subspace in both sets.

MATCHED CONTROL: the same alignment statistic between the set A subspace and a
random k dimensional subspace of R^3584, 200 draws. This control CAN fail: if the
observed alignment landed inside the random band the answer would be "item
specific" and the whole check would come out the other way.

Statistic: mean squared canonical correlation between the two k dimensional
subspaces, equal to (1/k) * ||U_A^T U_B||_F^2, which is 1 for identical subspaces
and about k/3584 for random ones.
"""

from __future__ import annotations

import json
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTDIR = ROOT / "out" / "split-half-ceiling"
LAYERS = ["10", "12", "14"]
KS = [1, 3, 5, 10]
N_RANDOM = 200
SEED_BASE = 20260819


def diffs(setname):
    blob = torch.load(
        ROOT / "out" / "per-cell" / setname / "per_cell_means.pt",
        map_location="cpu",
        weights_only=False,
    )
    return {
        L: torch.stack([(a - b).double() for a, b in blob["per_cell_means"][L]])
        for L in LAYERS
    }


def basis(D, k):
    """Top k left singular directions of the mean removed deviations."""
    E = D - D.mean(0, keepdim=True)
    U, S, Vh = torch.linalg.svd(E, full_matrices=False)
    return Vh[:k].T, (S ** 2 / (S ** 2).sum()).tolist()


def overlap(UA, UB):
    k = UA.shape[1]
    return (UA.T @ UB).pow(2).sum().item() / k


def main():
    A, B = diffs("setA"), diffs("setB")
    out = {"n_random": N_RANDOM, "seed_base": SEED_BASE, "layers": {}}
    for L in LAYERS:
        rec = {}
        _, specA = basis(A[L], 10)
        _, specB = basis(B[L], 10)
        rec["variance_explained_top10_A"] = [round(x, 4) for x in specA[:10]]
        rec["variance_explained_top10_B"] = [round(x, 4) for x in specB[:10]]
        # how much of each set's mean lies in the other set's deviation subspace
        mA, mB = A[L].mean(0), B[L].mean(0)
        rec["k"] = {}
        for k in KS:
            UA, _ = basis(A[L], k)
            UB, _ = basis(B[L], k)
            obs = overlap(UA, UB)
            rand = []
            for s in range(N_RANDOM):
                g = torch.Generator(device="cpu").manual_seed(SEED_BASE + 7919 * k + s)
                R = torch.randn(UA.shape[0], k, generator=g, dtype=torch.float64)
                Q, _ = torch.linalg.qr(R)
                rand.append(overlap(UA, Q))
            rt = torch.tensor(rand)
            rec["k"][str(k)] = {
                "observed_subspace_overlap_A_vs_B": obs,
                "random_control_mean": rt.mean().item(),
                "random_control_max": rt.max().item(),
                "chance_k_over_d": k / UA.shape[0],
                "frac_of_mA_in_A_deviation_subspace": (
                    (UA.T @ mA).norm() / mA.norm()
                ).item() ** 2,
                "frac_of_mA_in_B_deviation_subspace": (
                    (UB.T @ mA).norm() / mA.norm()
                ).item() ** 2,
                "frac_of_mB_in_A_deviation_subspace": (
                    (UA.T @ mB).norm() / mB.norm()
                ).item() ** 2,
            }
        rec["cos_mA_mB"] = torch.nn.functional.cosine_similarity(mA, mB, dim=0).item()
        out["layers"][L] = rec
    (OUTDIR / "e6_stage2b.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
