r"""THE ENERGY MATCHED CONTROL BASIS: top k principal directions of the ACTIVATIONS.

Pre-registration: the energy matched control document.

The rank k removal run's matched random control matches DIMENSION and not ENERGY: at
layer 12 the read subspace deletes 0.0532 of the span activation energy at k = 1 while
the random subspace of the same k deletes 0.0004, and even at k = 48 the random arm
deletes less energy than the read arm does at k = 1. So a dose response that tracks k
cannot be told apart from a dose response that tracks deleted energy.

This driver builds the arm that separates them: the top k principal directions of the
layer 12 residual stream over the IMAGE TOKEN SPANS, estimated on the FIT items only.
Those are by construction the highest energy directions available at that layer, so the
removal arm built from them deletes at least as much energy as the read subspace does at
the same k. If the model's margin survives THAT and dies under the read subspace, the
specificity claim is real. If it dies under both, the dose response is an energy effect.

Nothing about the removal machinery changes. This driver only writes two files in the
formats `run_rankk_removal.py` already reads:

* `delta.pt`  -> `{"delta": {layer: PC1}, "provenance": {...}}`
* `grads.pt`  -> `{"per_cell": {readout: {layer: M}}, "primary_readout": ..., "fit_ids": ...}`

with `M = diag(sqrt(lambda_i)) V^T`, the rows being the principal directions scaled by
their singular values. `subspaces.anchored_subspace` normalises the anchor, projects it
out of every row of M and takes the top right singular directions of the residual. With
the anchor equal to PC1 and M's right singular vectors equal to the activation principal
directions, the residual's right singular vectors are PC2, PC3, ... in order, so the
returned rank k basis IS the top k activation principal components. That substitution is
exact, not an approximation: M and the raw token matrix X have identical right singular
vectors and identical singular values, because M is X's own SVD written out with the left
factor dropped, and the routine only ever uses right singular vectors.

The compression matters only for size. X is every image token of every fit cell, order
1e5 rows; M is `--rows` rows. Nothing else differs.

    python run_actpc_basis.py ^
        --set ..\experiment-index-binding\out\sets\distinct-60-fresh-2026-08-18 ^
        --outdir out\activation-pc-basis --layers 12
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from readout import exchange, rig

import run_necessity as nec

READOUT_NAME = "activation_pc"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build the activation principal component basis for the energy matched control"
    )
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--layers", default="12")
    ap.add_argument("--rows", type=int, default=128,
                    help="rows of the written per cell matrix; bounds max_k at rows + 1")
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-fit", type=int, default=0)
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
    rig.refuse_overwrite(outdir / "grads.pt", args.force)
    rig.refuse_overwrite(outdir / "delta.pt", args.force)

    layers = nec.parse_ints(args.layers)
    fit_ids, test_ids, split, items = rig.load_split(setdir, limit_fit=args.limit_fit)
    fit_items = [items[i] for i in fit_ids]
    cells = exchange.test_cells(fit_items, setdir, args.question, args.legend)

    built = rig.build_runner(args.canvas, args.stub, args.seed, args.model)
    runner = built["runner"]
    hidden = rig.hidden_size(runner.model)

    started = time.time()
    gram: Dict[int, Any] = {l: torch.zeros(hidden, hidden, dtype=torch.float64) for l in layers}
    n_tokens: Dict[int, int] = {l: 0 for l in layers}
    n_spans: Dict[int, int] = {l: 0 for l in layers}
    for index, (_item, prepared) in enumerate(cells):
        blocks = exchange.capture_span_blocks(runner, prepared, layers)
        for layer in layers:
            for block in blocks[layer]:
                X = block.double()
                if int(X.shape[-1]) != hidden:
                    raise SystemExit(
                        f"a captured span block at layer {layer} is {int(X.shape[-1])} wide "
                        f"but the residual stream is {hidden} wide"
                    )
                gram[layer] += X.transpose(0, 1) @ X
                n_tokens[layer] += int(X.shape[0])
                n_spans[layer] += 1
        if (index + 1) % 8 == 0:
            print(f"  captured {index + 1}/{len(cells)} fit cells", flush=True)

    rows = int(args.rows)
    if rows < 1 or rows > hidden:
        raise SystemExit(f"--rows must lie in 1..{hidden}, got {rows}")

    delta: Dict[str, Any] = {}
    per_cell: Dict[int, Any] = {}
    spectra: Dict[str, Any] = {}
    for layer in layers:
        # eigh of the uncentred second moment: eigenvectors ARE the right singular
        # vectors of the token matrix, eigenvalues ARE the squared singular values.
        values, vectors = torch.linalg.eigh(gram[layer])
        order = torch.argsort(values, descending=True)
        values = values[order].clamp_min(0.0)
        vectors = vectors[:, order]
        total = float(values.sum())
        keep = values[:rows]
        V = vectors[:, :rows]
        M = (V * keep.sqrt().unsqueeze(0)).transpose(0, 1).contiguous()
        delta[str(layer)] = vectors[:, 0].float().clone()
        per_cell[int(layer)] = M.float()
        cumulative = torch.cumsum(values, dim=0) / total if total > 0 else values
        spectra[str(layer)] = {
            "n_tokens": n_tokens[layer],
            "n_spans": n_spans[layer],
            "total_energy": total,
            "top_eigenvalues": [float(v) for v in values[:8]],
            "energy_fraction_cumulative": {
                str(k): float(cumulative[k - 1]) for k in (1, 2, 4, 8, 16, 32, 48)
            },
        }
        head = spectra[str(layer)]["energy_fraction_cumulative"]
        print(
            f"layer {layer}: {n_tokens[layer]} image tokens over {n_spans[layer]} spans; "
            f"activation energy in the top 1 / 8 / 48 PCs = "
            f"{head['1']:.4f} / {head['8']:.4f} / {head['48']:.4f}",
            flush=True,
        )

    provenance = {
        "fit_ids": fit_ids,
        "n_fit_cells": len(cells),
        "layers": layers,
        "question": args.question,
        "legend": args.legend,
        "setdir": str(setdir),
        "kind": "activation principal components, uncentred, image token spans, fit items only",
        "anchor": "PC1 of the layer's uncentred token second moment",
        "per_cell_rows": "diag(sqrt(eigenvalue)) times eigenvector, PC1 first",
        "rows_written": rows,
        "wall_clock_seconds": time.time() - started,
        "model": built["stamp"],
        "spectra": spectra,
    }
    torch.save({"delta": delta, "provenance": provenance}, outdir / "delta.pt")
    torch.save(
        {
            "per_cell": {READOUT_NAME: per_cell},
            "primary_readout": READOUT_NAME,
            "fit_ids": fit_ids,
            "test_ids": test_ids,
            "layers": layers,
            "convention": (
                "NOT gradients. Rows are the uncentred activation principal directions of "
                "the image token spans at this layer, scaled by their singular values, PC1 "
                "first. Written in the gradient file's format so the unchanged removal "
                "driver builds the top k activation PC subspace."
            ),
            "provenance": provenance,
        },
        outdir / "grads.pt",
    )
    (outdir / "basis.json").write_text(
        json.dumps({"provenance": provenance, "split_seed": split["seed"]}, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(f"wrote {outdir / 'delta.pt'} and {outdir / 'grads.pt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
