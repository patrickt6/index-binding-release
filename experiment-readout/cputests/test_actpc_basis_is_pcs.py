"""The substitution the energy matched control rests on, checked rather than asserted.

`run_actpc_basis.py` writes `M = diag(sqrt(lambda)) V^T` and an anchor equal to PC1, then
lets the UNCHANGED `subspaces.anchored_subspace` build the rank k basis. This test checks
that the basis it returns spans exactly the top k principal directions of the original
token matrix X, for every k the sweep uses.
"""

import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from readout import subspaces


def _principal_directions(X):
    gram = X.transpose(0, 1).double() @ X.double()
    values, vectors = torch.linalg.eigh(gram)
    order = torch.argsort(values, descending=True)
    return values[order].clamp_min(0.0), vectors[:, order]


def test_anchored_subspace_returns_the_top_k_activation_pcs():
    torch.manual_seed(20260819)
    width, tokens = 40, 300
    scale = torch.linspace(6.0, 0.2, width).double()
    X = (torch.randn(tokens, width, dtype=torch.float64) * scale.unsqueeze(0))
    values, vectors = _principal_directions(X)

    rows = 32
    M = (vectors[:, :rows] * values[:rows].sqrt().unsqueeze(0)).transpose(0, 1).contiguous().float()
    anchor = vectors[:, 0].float()

    for k in (1, 2, 4, 8, 16):
        basis = subspaces.anchored_subspace(anchor, M, k)["basis"].double()
        target = vectors[:, :k].transpose(0, 1)
        # Same span: the projector onto the returned basis equals the projector onto
        # the top k principal directions.
        p_basis = basis.transpose(0, 1) @ basis
        p_target = target.transpose(0, 1) @ target
        assert torch.allclose(p_basis, p_target, atol=1e-6), f"span differs at k={k}"
        # And it really is the HIGHEST energy k dimensional subspace of X.
        deleted = float(((X @ basis.transpose(0, 1)) ** 2).sum() / (X * X).sum())
        expected = float(values[:k].sum() / values.sum())
        assert abs(deleted - expected) < 1e-8, f"energy differs at k={k}"


if __name__ == "__main__":
    test_anchored_subspace_returns_the_top_k_activation_pcs()
    print("ok: the written basis is exactly the top k activation principal components")
