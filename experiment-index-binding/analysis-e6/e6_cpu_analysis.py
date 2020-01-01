"""E6, the within set split half cosine ceiling. CPU only stage 1.

WHAT THIS FILE IS AND IS NOT.

It is NOT the split half refit. The split half refit needs the 48 per cell difference
vectors d_i = mean h[slot0] - mean h[slot1], and no run in this repository writes them
to disk. Every artifact keeps only the aggregated mean. See the blocker section of
the split half ceiling note.

What it does do, entirely from files already on disk:

  A. Recompute the cross set cosine table from the stored delta.pt files, with the item
     id overlap of each pair printed next to it, so the claim "disjoint item sets" is
     checked rather than assumed.
  B. Compute the split half cosine that the cached per cell dispersion statistics
     (mean_norm, rms_deviation, n_cells, from out/label-shuffle/main) PREDICT
     under an explicit and falsifiable noise model, at L10, L12, L14.
  C. Compute what the same noise model predicts for two independent full size fits,
     which is the across set quantity that was actually measured, and compare it to the
     observed number. This is the step that can fail, and the point of running it is to
     see whether it does.

Nothing here is a verdict. The verdict is written by hand.

Run:
  python e6_cpu_analysis.py
"""

import itertools
import json
import os
import pathlib

import torch

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent  # experiment-index-binding/
OUTDIR = ROOT / "out" / "split-half-ceiling"

DELTAS = {
    "s1": "out/partB/main/delta.pt",
    "s17": "out/partB/s17-s1/delta.pt",
    "s18": "out/partB/s18-s1/delta.pt",
    "fresh-refit": "out/partB/fresh-refit/delta.pt",
    "ceiling-full": "out/partB/content-ceiling/delta.pt",
    "label-shuffle-honest": "out/label-shuffle/main/delta_honest.pt",
}
DISPERSION = "out/label-shuffle/main/label_shuffle.json"
LAYERS = ["10", "12", "14"]


def cosine(a, b):
    a = a.detach().float().reshape(-1)
    b = b.detach().float().reshape(-1)
    denom = float(torch.linalg.vector_norm(a)) * float(torch.linalg.vector_norm(b))
    if denom == 0.0:
        raise ValueError("cosine against a zero vector is undefined")
    return float(torch.dot(a, b)) / denom


def load_deltas():
    out = {}
    for name, rel in DELTAS.items():
        path = ROOT / rel
        blob = torch.load(path, map_location="cpu", weights_only=False)
        ids = list(blob["provenance"]["fit_ids"])
        # ids are "idx-NNNN-<contenthash>"; the NNNN is a position within that set's
        # own ordering and is NOT the item identity. Only the hash identifies the item.
        content = [i.split("-", 2)[2] for i in ids]
        out[name] = {
            "path": str(path),
            "delta": {str(k): v for k, v in blob["delta"].items()},
            "n_fit_items": len(ids),
            "content_hashes": content,
        }
    return out


def cross_set_table(deltas):
    rows = []
    for a, b in itertools.combinations(deltas, 2):
        overlap = sorted(
            set(deltas[a]["content_hashes"]) & set(deltas[b]["content_hashes"])
        )
        for layer in LAYERS:
            if layer in deltas[a]["delta"] and layer in deltas[b]["delta"]:
                rows.append(
                    {
                        "a": a,
                        "b": b,
                        "layer": int(layer),
                        "n_overlapping_items": len(overlap),
                        "n_items_a": deltas[a]["n_fit_items"],
                        "n_items_b": deltas[b]["n_fit_items"],
                        "cosine": cosine(
                            deltas[a]["delta"][layer], deltas[b]["delta"][layer]
                        ),
                    }
                )
    return rows


def noise_model(mean_norm, rms_deviation, n_cells):
    """Predictions from the cached per cell dispersion, under one stated model.

    MODEL. Write each per cell difference as d_i = m + e_i with sum_i e_i = 0,
    |m| = mean_norm and (1/N) sum |e_i|^2 = rms_deviation^2. ASSUME the e_i behave, for
    the purpose of a sample mean, like independent isotropic draws that are on average
    orthogonal to m. This assumption is the whole content of the prediction and it is
    exactly what step C tests.

    Disjoint half split of size N/2: the two half means are m + ebar and m - ebar
    because the deviations sum to zero over the whole set. So

        cos = (|m|^2 - |ebar|^2) / (|m + ebar| |m - ebar|)

    with, by the finite population variance of a sample mean of n = N/2 out of N,

        E|ebar|^2 = sigma^2 / n * (N - n) / (N - 1),   sigma^2 = rms^2 * N / (N - 1).

    Two INDEPENDENT full size fits (the across set case): means m + a and m + b with a, b
    independent, E|a|^2 = E|b|^2 = rms^2 / N, giving cos ~= |m|^2 / (|m|^2 + rms^2 / N).
    """
    n = int(n_cells)
    half = n // 2
    m2 = float(mean_norm) ** 2
    rms2 = float(rms_deviation) ** 2
    sigma2 = rms2 * n / (n - 1)
    e_half2 = sigma2 / half * (n - half) / (n - 1)
    # |m +- ebar|^2 = |m|^2 + |ebar|^2 when m . ebar = 0, which the model assumes.
    denom = m2 + e_half2
    predicted_half = (m2 - e_half2) / denom
    e_full2 = rms2 / n
    predicted_across = m2 / (m2 + e_full2)
    return {
        "mean_norm": float(mean_norm),
        "rms_deviation": float(rms_deviation),
        "n_cells": n,
        "half_size": half,
        "E_sq_norm_half_mean_deviation": e_half2,
        "E_sq_norm_full_mean_deviation": e_full2,
        "predicted_split_half_cosine": predicted_half,
        "predicted_two_independent_full_fits_cosine": predicted_across,
    }


def main():
    deltas = load_deltas()
    dim = int(deltas["s1"]["delta"]["12"].reshape(-1).shape[0])

    cross = cross_set_table(deltas)

    shuffle_payload = json.load(open(ROOT / DISPERSION))["payload"]
    consistency = shuffle_payload["per_cell_consistency"]
    predictions = {}
    for layer in LAYERS:
        c = consistency[layer]
        predictions[layer] = noise_model(
            c["mean_norm"], c["rms_deviation"], c["n_cells"]
        )
        predictions[layer]["mean_pairwise_cosine_between_cells"] = c[
            "mean_pairwise_cosine"
        ]
        predictions[layer]["shared_fraction"] = c["shared_fraction"]

    # The one across set pair with zero item overlap, per layer, for the comparison in C.
    observed_disjoint = {}
    for row in cross:
        if row["n_overlapping_items"] == 0 and {row["a"], row["b"]} == {
            "s1",
            "fresh-refit",
        }:
            observed_disjoint[str(row["layer"])] = row["cosine"]

    comparison = {}
    for layer in LAYERS:
        pred = predictions[layer]["predicted_two_independent_full_fits_cosine"]
        obs = observed_disjoint.get(layer)
        comparison[layer] = {
            "predicted_two_independent_full_fits_cosine": pred,
            "observed_disjoint_set_cosine_s1_vs_fresh_refit": obs,
            "observed_minus_predicted": (obs - pred) if obs is not None else None,
            "predicted_1_minus_cos": 1.0 - pred,
            "observed_1_minus_cos": (1.0 - obs) if obs is not None else None,
            "ratio_of_1_minus_cos_predicted_over_observed": (
                (1.0 - pred) / (1.0 - obs) if obs is not None and obs != 1.0 else None
            ),
        }

    artifact = {
        "what_this_is": (
            "E6 stage 1, CPU only, computed entirely from artifacts already on disk. "
            "This is NOT the split half refit. The split half refit is BLOCKED because "
            "no run writes the per cell difference vectors to disk."
        ),
        "blocker": {
            "missing": (
                "the 48 per cell vectors d_i = mean h[slot0] - mean h[slot1] for the "
                "fit cells of one set, at layers 10, 12, 14"
            ),
            "why_cache_does_not_have_it": (
                "idxbind.engine.estimate_delta accumulates into a running total and "
                "returns only the mean. run_label_shuffle.capture_fit_means does build "
                "the per cell list, but run_label_shuffle.py writes only delta_honest.pt "
                "(the aggregated mean) and summary scalars. No torch.save call in the "
                "repository persists the per cell tensors."
            ),
            "what_would_unblock_it": (
                "one forward pass over the 48 fit cells of out/sets/distinct-60 with "
                "capture_fit_means, saving the per cell tensors; every later number in "
                "E6 is then pure CPU arithmetic over that file"
            ),
        },
        "hidden_dim": dim,
        "cross_set_cosines_recomputed": cross,
        "per_cell_dispersion_source": str(ROOT / DISPERSION),
        "noise_model_predictions": predictions,
        "prediction_vs_observation": comparison,
        "matched_random_null_from_label_shuffle_artifact": shuffle_payload[
            "matched_random_null"
        ],
        "no_auto_verdict": (
            "This file deliberately emits no verdict field. The verdict is written by "
            "hand in the split half ceiling note."
        ),
    }

    out = OUTDIR / "e6_stage1.json"
    out.write_text(json.dumps(artifact, indent=2), encoding="utf-8")

    print(f"hidden dim {dim}")
    print("\n--- A. cross set cosines, recomputed, with item overlap ---")
    for row in cross:
        print(
            f"{row['a']:22s} {row['b']:22s} L{row['layer']:<3d} "
            f"overlap {row['n_overlapping_items']:2d}/{row['n_items_a']:<2d} "
            f"cos {row['cosine']:.6f}"
        )
    print("\n--- B. predicted split half ceiling from cached dispersion ---")
    for layer in LAYERS:
        p = predictions[layer]
        print(
            f"L{layer:<3s} |m| {p['mean_norm']:.4f}  rms {p['rms_deviation']:.4f}  "
            f"N {p['n_cells']}  predicted split half cos "
            f"{p['predicted_split_half_cosine']:.6f}"
        )
    print("\n--- C. does the noise model reproduce the measured across set number ---")
    for layer in LAYERS:
        c = comparison[layer]
        print(
            f"L{layer:<3s} predicted {c['predicted_two_independent_full_fits_cosine']:.6f}  "
            f"observed {c['observed_disjoint_set_cosine_s1_vs_fresh_refit']:.6f}  "
            f"(1-cos) predicted/observed "
            f"{c['ratio_of_1_minus_cos_predicted_over_observed']:.2f}x"
        )
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
