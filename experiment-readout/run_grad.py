r"""BUILD ONE, STEP 1 AND 2. Estimate v_grad and report cos(delta, v_grad) with a null.

    python run_grad.py ^
        --set ..\experiment-index-binding\out\sets\distinct-60 ^
        --delta-in ..\experiment-index-binding\out\partB\<run-name>\delta.pt ^
        --partb ..\experiment-index-binding\out\partB\<run-name>\part_b.json ^
        --outdir out\grad\<name> --layers 8,10,12,14

Writes ``vgrad.pt`` (the directions, needed by ``run_decompose.py``) and ``grad.json``
(every number, inside the idxbind provenance envelope, ``human_signed`` false).

Both read-outs are computed and both are reported. Which one is primary is fixed in
advance and is not chosen here.

The read direction is estimated on the same fit items the delta was. Estimating it on
the test items would make the decomposition a quantity fitted on the data it is scored
on, which is the defect this whole package exists to detect.

When the attention-mass read-out is requested, attention is forced to an eager
implementation: ``output_attentions`` is silently ignored by SDPA and flash-attention
kernels, which return ``None`` and would otherwise turn a genuine "not run" into a
misleading null of zeros.

The upstream artifact is deliberately loaded once, outside the layer loop. It carries
tens of thousands of rows, and re-reading it per layer roughly doubles the wall clock
time of the job for no benefit.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from readout import exchange, geometry, gradients, rig
from idxbind.artifacts import load_artifact, write_artifact


def parse_ints(text: str) -> List[int]:
    return [int(part) for part in text.split(",") if part.strip()]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Build one, steps 1 and 2: v_grad and its cosines")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--delta-in", required=True, help="delta.pt from the Part B run")
    ap.add_argument("--partb", default=None, help="part_b.json, for the matched random seeds")
    ap.add_argument("--layers", default="8,10,12,14")
    ap.add_argument("--null-alpha", type=float, default=2.0,
                    help="which Part B alpha's matched random seeds form the null")
    ap.add_argument("--readouts", default=",".join(gradients.READOUTS))
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=448)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--grad-checkpointing", action="store_true",
                    help="the memory fallback; trades about 30 percent speed for "
                         "roughly half the activation memory")
    ap.add_argument("--save-per-cell-grads", action="store_true",
                    help="also write grads.pt, the [n_fit_cells, hidden] matrix of per "
                         "cell read directions per layer per read-out. Required by "
                         "run_subspace.py: the mean alone is a rank one summary and the "
                         "rank k read subspace cannot be rebuilt from it.")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rig.refuse_overwrite(outdir / "grad.json", args.force)

    layers = parse_ints(args.layers)
    readouts = [r for r in args.readouts.split(",") if r]
    fit_ids, test_ids, split, items = rig.load_split(setdir, limit_fit=args.limit_fit)

    loaded = torch.load(args.delta_in, map_location="cpu", weights_only=False)
    delta = {int(k): v.float() for k, v in loaded["delta"].items()}
    delta_provenance = dict(loaded["provenance"])
    delta_fit_ids = list(delta_provenance.get("fit_ids") or [])
    if delta_fit_ids:
        rig.assert_disjoint(delta_fit_ids, test_ids)
        fit_ids = [i for i in delta_fit_ids if i in items]
    missing = [layer for layer in layers if layer not in delta]
    if missing:
        raise SystemExit(f"the delta file has no direction at layers {missing}")

    built = rig.build_runner(args.canvas, args.stub, args.seed, args.model)
    runner = built["runner"]
    hidden = rig.hidden_size(runner.model)
    for layer in layers:
        if delta[layer].numel() != hidden:
            raise SystemExit(
                f"delta at layer {layer} is {delta[layer].numel()} wide but the model's "
                f"residual stream is {hidden}. These are not the same model."
            )

    frozen = gradients.freeze_parameters(runner.model)
    if args.grad_checkpointing and hasattr(runner.model, "gradient_checkpointing_enable"):
        runner.model.gradient_checkpointing_enable()

    attention_note = None
    if "attn_mass" in readouts:
        try:
            if hasattr(runner.model, "set_attn_implementation"):
                runner.model.set_attn_implementation("eager")
                attention_note = "set_attn_implementation('eager')"
            else:
                runner.model.config._attn_implementation = "eager"
                attention_note = "config._attn_implementation = 'eager'"
        except Exception as error:
            attention_note = f"could not force eager attention: {error}"

    prepared_fit = exchange.fit_cells(
        [items[i] for i in fit_ids], setdir, args.question, args.legend
    )
    started = time.time()

    partb_document = load_artifact(args.partb) if args.partb else None

    results: Dict[str, Any] = {}
    saved: Dict[str, Dict[str, Any]] = {}
    per_cell_matrices: Dict[str, Dict[str, Any]] = {}
    per_cell_ids: Dict[str, Any] = {}
    for readout in readouts:
        try:
            estimate = gradients.estimate_vgrad(
                runner,
                prepared_fit,
                layers,
                readout,
                hidden,
                label_ids_for=lambda prepared: exchange.label_ids_for(runner, prepared),
                delta=delta,
                keep_per_cell_vectors=bool(args.save_per_cell_grads),
            )
        except gradients.GradientError as error:
            results[readout] = {"status": "NOT RUN", "reason": str(error)}
            continue
        vgrad = estimate.pop("vgrad")
        saved[readout] = {str(k): v for k, v in vgrad.items()}
        matrices = estimate.pop("per_cell_vectors", None)
        if matrices is not None:
            per_cell_matrices[readout] = {str(k): v for k, v in matrices.items()}
            per_cell_ids[readout] = {
                "item_ids": estimate.pop("per_cell_item_ids", None),
                "orders": estimate.pop("per_cell_orders", None),
            }
        per_layer: Dict[str, Any] = {}
        for layer in layers:
            cos = geometry.cosine(delta[layer], vgrad[layer])
            entry: Dict[str, Any] = {
                "cos_delta_vgrad": cos,
                "delta_norm": float(torch.linalg.vector_norm(delta[layer])),
                "vgrad_raw_mean_norm": estimate["raw_mean_norm_by_layer"][str(layer)],
                "mean_dT_dalpha": None,
                "null": None,
                "clears_null": None,
            }
            derivatives = [
                cell["dT_dalpha_by_layer"].get(str(layer))
                for cell in estimate["per_cell"]
                if cell["dT_dalpha_by_layer"].get(str(layer)) is not None
            ]
            if derivatives:
                entry["mean_dT_dalpha"] = sum(derivatives) / len(derivatives)
                entry["n_cells_dT_negative"] = sum(1 for v in derivatives if v < 0)
                entry["n_cells_dT"] = len(derivatives)
            if partb_document is not None:
                seeds = exchange.random_seeds_from_partb(
                    partb_document["payload"], layer, args.null_alpha
                )
                null = geometry.null_cosines(delta[layer], vgrad[layer], seeds)
                entry["null"] = null
                entry["clears_null"] = bool(abs(cos) > null["abs_p975"])
            per_layer[str(layer)] = entry
        results[readout] = {
            "status": "RUN",
            "n_fit_cells": estimate["n_cells"],
            "sign_convention": estimate["sign_convention"],
            "per_layer": per_layer,
            "per_cell": estimate["per_cell"],
        }

    if saved:
        torch.save(
            {
                "vgrad": saved,
                "layers": layers,
                "fit_ids": fit_ids,
                "test_ids": test_ids,
                "delta_in": str(args.delta_in),
                "primary_readout": gradients.PRIMARY_READOUT,
            },
            outdir / "vgrad.pt",
        )

    if per_cell_matrices:
        # The rank k read subspace is built from THIS file. vgrad.pt keeps only the
        # mean, which is a rank one summary, and no wider subspace can be recovered
        # from it afterwards.
        torch.save(
            {
                "per_cell": per_cell_matrices,
                "cells": per_cell_ids,
                "layers": layers,
                "fit_ids": fit_ids,
                "test_ids": test_ids,
                "delta_in": str(args.delta_in),
                "primary_readout": gradients.PRIMARY_READOUT,
                "convention": (
                    "row r column j is the read direction of fit cell r at that layer, "
                    "mean_t g[slot0] - mean_t g[slot1], uncentred and unweighted. The "
                    "mean of the rows, normalised, is exactly v_grad."
                ),
            },
            outdir / "grads.pt",
        )
        print(f"per cell gradients: {outdir / 'grads.pt'}")

    payload = {
        "build": "one",
        "step": "vgrad and cosines",
        "model": built["stamp"],
        "layers": layers,
        "readouts": readouts,
        "primary_readout": gradients.PRIMARY_READOUT,
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "fit_test_disjoint": sorted(set(fit_ids) & set(test_ids)) == [],
        "delta_provenance": delta_provenance,
        "parameters_frozen": frozen,
        "attention_implementation_note": attention_note,
        "gradient_checkpointing": bool(args.grad_checkpointing),
        "saved_per_cell_grads": bool(args.save_per_cell_grads),
        "peak_memory_bytes": (
            int(torch.cuda.max_memory_allocated()) if torch.cuda.is_available() else None
        ),
        "wall_clock_seconds": time.time() - started,
        "results": results,
        "note": (
            "cos(delta, v_grad) > 0 with a negative dT/dalpha is the faithful sign. The "
            "null is tight by construction in a space this wide and clearing it is a "
            "weak bar; the decomposition in run_decompose.py is the decisive test."
        ),
    }
    write_artifact(
        outdir / "grad.json",
        payload,
        config={
            "build": "one",
            "setdir": str(setdir),
            "layers": layers,
            "readouts": readouts,
            "delta_in": str(args.delta_in),
            "partb": str(args.partb) if args.partb else None,
            "null_alpha": args.null_alpha,
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "seed_base": args.seed},
    )
    print(f"artifact: {outdir / 'grad.json'}")
    for readout, block in results.items():
        if block.get("status") != "RUN":
            print(f"  {readout}: {block['status']} ({block['reason']})")
            continue
        for layer_key, entry in block["per_layer"].items():
            print(
                f"  {readout} L{layer_key}: cos={entry['cos_delta_vgrad']:+.4f} "
                f"dT/dalpha={entry['mean_dT_dalpha']} clears_null={entry['clears_null']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
