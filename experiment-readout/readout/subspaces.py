"""Nested rank k subspaces ANCHORED on a given direction, for the removal test.

``gradients.read_subspace`` builds the rank k read subspace anchored on ``v_grad``. It
cannot be reused here because it restores row 0 to the stored vector BIT FOR BIT, which
is correct there (``v_grad`` is already unit norm) and wrong for ``delta``, which is not.

The object this module builds is the one the rank k removal needs: an orthonormal basis
whose row 0 is the fitted exchange direction, normalised, and whose remaining ``k - 1``
rows are the top right singular directions of the per cell gradient matrix after the
anchor has been projected out of every row. Two properties, both load bearing:

* ``k = 1`` returns exactly ``[delta / ||delta||]``, so the rank 1 arm of the sweep IS
  the rank one removal that already ran, and the two must agree cell for cell.
* the bases NEST, ``S_1 subset S_2 subset S_4 ...``, so the sweep varies one thing and a
  degradation that arrives at some k cannot be an artefact of the subspace jumping to a
  different part of the space.

The convention for the per cell matrix is the package's own, stated in
``gradients.read_subspace``: one row per fit cell, ``mean_t g[slot0] - mean_t g[slot1]``,
uncentred and unweighted. Nothing is re-centred or re-weighted here either.

A ``k`` the data cannot support is a REFUSAL. A basis padded past the rank of the
gradient matrix would be arbitrary directions wearing the label "read directions", and
the whole point of the control is that the arbitrary directions are in the OTHER arm.
"""

from __future__ import annotations

from typing import Any, Dict, List

from . import geometry as geometry_mod

__all__ = ["SubspaceError", "anchored_subspace", "energy_split"]


class SubspaceError(RuntimeError):
    """The requested subspace is not determined by the data."""


def anchored_subspace(anchor: Any, per_cell: Any, k: int) -> Dict[str, Any]:
    """The nested rank ``k`` orthonormal basis whose first row is ``anchor``.

    Returns a dict carrying ``basis`` (``[k, d]`` float32), the residual singular values
    used, and the fraction of the per cell matrix's energy the subspace captures. The
    captured fraction RISES WITH k BY CONSTRUCTION because the bases nest, so it is a
    description of the basis and never evidence about the model.
    """
    import torch

    k = int(k)
    if k < 1:
        raise SubspaceError(f"k must be at least 1, got {k}")
    M = per_cell.detach().double().cpu()
    if M.ndim != 2:
        raise SubspaceError(f"per cell matrix must be [n_cells, d], got {tuple(M.shape)}")
    n_cells, width = int(M.shape[0]), int(M.shape[1])
    a = anchor.detach().double().cpu().reshape(-1)
    if int(a.shape[0]) != width:
        raise SubspaceError(
            f"the anchor is {int(a.shape[0])} wide but the per cell matrix is {width} wide"
        )
    anchor_norm = float(torch.linalg.vector_norm(a))
    if anchor_norm == 0.0:
        raise SubspaceError("the anchor is exactly zero, so there is no rank 1 seed")
    unit = a / anchor_norm

    # The anchor is NOT one of the gradient rows, so the residual matrix can carry up to
    # n_cells independent directions and the basis can reach 1 + n_cells rows. It is still
    # bounded by the width and by the rank of the residual, both checked.
    max_k = min(1 + n_cells, width)
    if k > max_k:
        raise SubspaceError(
            f"k={k} exceeds the rank available: {n_cells} fit cells and a width of "
            f"{width} bound the anchored subspace at {max_k}. A basis padded past the "
            "data's own rank would be arbitrary directions labelled as read directions."
        )

    residual = M - torch.outer(M @ unit, unit)
    _u, singular, vh = torch.linalg.svd(residual, full_matrices=False)
    if k > 1 and float(singular[k - 2]) <= 0.0:
        raise SubspaceError(
            f"singular value {k - 2} of the residual gradient matrix is zero, so the "
            f"rank {k} subspace is not determined by the data."
        )
    extra: List[Any] = [vh[i] for i in range(k - 1)]
    basis = geometry_mod.orthonormal_basis([unit] + extra).float()

    total = float((M * M).sum())
    captured = float(((M.float() @ basis.transpose(0, 1)) ** 2).sum())
    return {
        "basis": basis,
        "k": k,
        "n_fit_cells": n_cells,
        "max_k": max_k,
        "residual_singular_values": [float(s) for s in singular[: max(0, k - 1)]],
        "smallest_used_singular_value": float(singular[k - 2]) if k > 1 else None,
        "gradient_energy_fraction_captured": (captured / total) if total > 0 else None,
        "anchor_norm": anchor_norm,
        "note": (
            "the captured fraction rises with k by construction because the bases nest. "
            "It describes the basis, not the model."
        ),
    }


def energy_split(block: Any, basis: Any) -> Dict[str, float]:
    """Component energy of one ``[n_tokens, d]`` activation block inside a basis span."""
    import torch

    B = basis.detach().float()
    X = block.detach().float()
    coefficients = X @ B.transpose(0, 1)
    total = float((X * X).sum())
    inside = float((coefficients * coefficients).sum())
    return {
        "total_energy": total,
        "energy_in_subspace": inside,
        "fraction_in_subspace": (inside / total) if total > 0 else 0.0,
        "coefficient_mean_abs": float(coefficients.abs().mean()),
        "coefficient_absmax": float(coefficients.abs().max()),
    }
