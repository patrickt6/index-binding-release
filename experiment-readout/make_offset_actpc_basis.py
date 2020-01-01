r"""Offset an already computed activation PC basis so the anchored subspace starts at PC j.

    python make_offset_actpc_basis.py --basis out\activation-pc-basis ^
        --outdir out\activation-pc-offset --start 4 --layers 12

`run_actpc_basis.py` wrote, for layer 12, a `delta.pt` whose delta is PC1 and a `grads.pt`
whose per cell rows are `diag(sqrt(lambda)) V^T`, PC1 first. `subspaces.anchored_subspace`
normalises the anchor, projects it out of every row of the per cell matrix, and takes the
top right singular directions of the residual. With anchor = PC j and the per cell rows
restricted to PC j+1 ... PC rows, the residual IS those rows (they are already orthogonal
to PC j), so the returned rank k basis is exactly {PC j, PC j+1, ..., PC j+k-1}.

This script does no model work and no new linear algebra beyond slicing and renormalising
rows of an existing eigenbasis. The removal driver, the subspace routine and the basis
itself are all unchanged, so no difference between arms can be attributed to machinery.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional, Sequence

READOUT_NAME = "activation_pc"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Offset an activation PC basis to start at PC j")
    ap.add_argument("--basis", required=True, help="directory holding delta.pt and grads.pt")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--start", type=int, required=True, help="1 based PC index for the anchor")
    ap.add_argument("--layers", default="12")
    args = ap.parse_args(argv)

    import torch

    start = int(args.start)
    if start < 1:
        raise SystemExit(f"--start must be at least 1, got {start}")
    layers = [int(x) for x in str(args.layers).split(",") if x.strip()]

    basis_dir = Path(args.basis)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for name in ("delta.pt", "grads.pt"):
        if (outdir / name).exists():
            raise SystemExit(f"{outdir / name} already exists; refusing to overwrite")

    grads = torch.load(basis_dir / "grads.pt", map_location="cpu", weights_only=False)
    per_cell_in = grads["per_cell"][READOUT_NAME]

    delta_out = {}
    per_cell_out = {}
    report = {}
    for layer in layers:
        M = per_cell_in[int(layer)].double()
        rows = int(M.shape[0])
        if start + 1 > rows:
            raise SystemExit(
                f"PC {start} leaves no rows after it: the stored basis has {rows} rows"
            )
        anchor_row = M[start - 1]
        norm = float(torch.linalg.vector_norm(anchor_row))
        if norm == 0.0:
            raise SystemExit(f"PC {start} at layer {layer} has zero norm")
        unit = (anchor_row / norm).float()
        rest = M[start:].float().contiguous()
        # Guard: the retained rows must already be orthogonal to the anchor, otherwise the
        # residual SVD would not return the PCs in order and the label would be a lie.
        overlap = float((rest.double() @ unit.double()).abs().max())
        scale = float(torch.linalg.matrix_norm(rest.double()))
        if scale > 0 and overlap / scale > 1e-6:
            raise SystemExit(
                f"retained rows are not orthogonal to PC {start} at layer {layer}: "
                f"max overlap {overlap} against a matrix norm of {scale}"
            )
        delta_out[str(layer)] = unit
        per_cell_out[int(layer)] = rest
        report[str(layer)] = {
            "start_pc": start,
            "anchor_singular_value": norm,
            "rows_retained": int(rest.shape[0]),
            "max_overlap_with_anchor": overlap,
        }
        print(
            f"layer {layer}: anchor = PC {start} (singular value {norm:.6f}), "
            f"{int(rest.shape[0])} rows retained, max overlap {overlap:.3e}",
            flush=True,
        )

    provenance = {
        "kind": f"activation principal components, anchored at PC {start}",
        "source_basis": str(basis_dir),
        "start_pc": start,
        "layers": layers,
        "fit_ids": grads.get("fit_ids"),
        "per_layer": report,
        "source_provenance": grads.get("provenance"),
    }
    torch.save({"delta": delta_out, "provenance": provenance}, outdir / "delta.pt")
    torch.save(
        {
            "per_cell": {READOUT_NAME: per_cell_out},
            "primary_readout": READOUT_NAME,
            "fit_ids": grads.get("fit_ids"),
            "test_ids": grads.get("test_ids"),
            "layers": layers,
            "convention": (
                f"NOT gradients. Rows are activation principal directions PC {start + 1} "
                "onward, scaled by their singular values, so the anchored subspace is "
                f"exactly PC {start}, PC {start + 1}, ... in order."
            ),
            "provenance": provenance,
        },
        outdir / "grads.pt",
    )
    (outdir / "offset.json").write_text(
        json.dumps(provenance, indent=2, sort_keys=True, default=str), encoding="utf-8"
    )
    print(f"wrote {outdir / 'delta.pt'} and {outdir / 'grads.pt'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
