"""The between class mean difference whitened by the within class covariance.

Motivated by the following observation about magnitude:

    "The mean difference is the between-class signal; what moves the model is that
    signal whitened by the within-class covariance. If the slot code has high
    within-class variance along its own axis, the raw mean difference is systematically
    too short."

The closed form is LEACE's, arXiv 2306.03819, verbatim:

    "Intuitively, LEACE de-means and whitens x, projects onto the subspace responsible
    for correlations between X and Z, then unwhitens the result."

THE CLASSES are the two SLOTS. A sample is one image token's residual stream vector at
layer L, labelled by which slot's span it sits in. The within class scatter is
accumulated one fit cell at a time so that no run ever holds every fit item's
activations at once.

FIT ITEMS ONLY. The covariance is estimated on exactly the fit id list that produced
``delta``, and ``run_whiten.py`` refuses to start if that list intersects the test id
list. A covariance estimated on the test items would make the whitened direction a
quantity fitted on the data it is scored on, which is the same defect as fitting the
mean difference there.

SHRINKAGE IS FIXED IN ADVANCE, NOT TUNED. A 3584 by 3584 covariance from a strongly
autocorrelated token sample is ill conditioned, and the inverse is dominated by its
smallest eigenvalues, which are exactly the directions the sample estimates worst. The
ladder ``(0.01, 0.05, 0.20)`` is fixed in advance of any run, with 0.05 as primary.
All three are run and all three are reported. Picking the best of three after seeing
the flip rates would be selection on the maximum and is disallowed by design.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import _paths  # noqa: F401
from idxbind import hooks as hooks_mod

__all__ = [
    "WhitenError",
    "SHRINKAGE_LADDER",
    "PRIMARY_SHRINKAGE",
    "ScatterAccumulator",
    "shrink",
    "whitened_direction",
]


class WhitenError(RuntimeError):
    """The whitening is not estimable from what was supplied."""


#: Fixed before any run and never tuned to the results. 0.05 is primary; the other two
#: are the sensitivity ladder and are reported beside it whatever they say.
SHRINKAGE_LADDER: Tuple[float, ...] = (0.01, 0.05, 0.20)
PRIMARY_SHRINKAGE = 0.05


@dataclass
class ScatterAccumulator:
    """Streaming within class scatter over image span tokens, per layer.

    Two classes, slot 0 and slot 1. Sums and outer product sums are accumulated in
    float64 so that adding twenty four thousand vectors does not lose the low order
    bits of the mean, which is the quantity the scatter is centred on.
    """

    hidden: int
    layers: Tuple[int, ...]
    count: Dict[Tuple[int, int], int] = field(default_factory=dict)
    total: Dict[Tuple[int, int], Any] = field(default_factory=dict)
    gram: Dict[Tuple[int, int], Any] = field(default_factory=dict)
    n_cells: int = 0

    def add(self, layer: int, slot: int, block: Any) -> None:
        """``block`` is ``[n_tokens, hidden]`` for one span of one cell."""
        import torch

        if int(layer) not in self.layers:
            raise WhitenError(f"layer {layer} is not in this accumulator")
        if slot not in (0, 1):
            raise WhitenError(f"slot must be 0 or 1, got {slot}")
        x = block.detach().to(dtype=torch.float64, device="cpu")
        if x.ndim != 2 or x.shape[1] != self.hidden:
            raise WhitenError(
                f"block of shape {tuple(x.shape)} is not [n_tokens, {self.hidden}]"
            )
        key = (int(layer), int(slot))
        self.count[key] = self.count.get(key, 0) + int(x.shape[0])
        summed = x.sum(dim=0)
        grammed = x.T @ x
        self.total[key] = summed if key not in self.total else self.total[key] + summed
        self.gram[key] = grammed if key not in self.gram else self.gram[key] + grammed

    def within_class_covariance(self, layer: int, grand_mean_centred: bool = False) -> Any:
        """Pooled within class covariance at ``layer``, both slots centred separately.

        Centring each class on ITS OWN mean is what makes this WITHIN class. Centring
        both on the grand mean, which is what ``grand_mean_centred=True`` does, folds
        the between class mean difference, that is ``delta`` itself, back into the
        covariance, so the whitened direction is then shrunk along exactly the axis it
        is supposed to be scaled along. That mutation exists so
        ``cputests/test_controls_can_fail.py`` can prove the centring is load bearing,
        and any run using it is labelled NOT EVIDENCE in its artifact.
        """
        import torch

        totals = []
        grams = []
        counts = []
        for slot in (0, 1):
            key = (int(layer), slot)
            if key not in self.count or self.count[key] < 2:
                raise WhitenError(
                    f"layer {layer} slot {slot} has {self.count.get(key, 0)} token "
                    "samples, which is not enough for a covariance"
                )
            totals.append(self.total[key])
            grams.append(self.gram[key])
            counts.append(self.count[key])
        total_n = sum(counts)
        if grand_mean_centred:
            grand = (totals[0] + totals[1]) / total_n
            scatter = (grams[0] + grams[1]) - total_n * torch.outer(grand, grand)
            denominator = total_n - 1
        else:
            scatter = None
            for gram, total, n in zip(grams, totals, counts):
                mean = total / n
                piece = gram - n * torch.outer(mean, mean)
                scatter = piece if scatter is None else scatter + piece
            denominator = total_n - 2
        if denominator <= 0:
            raise WhitenError("no degrees of freedom left for the within class scatter")
        return scatter / denominator

    def class_means(self, layer: int) -> Tuple[Any, Any]:
        out = []
        for slot in (0, 1):
            key = (int(layer), slot)
            if key not in self.count:
                raise WhitenError(f"nothing accumulated at layer {layer} slot {slot}")
            out.append(self.total[key] / self.count[key])
        return out[0], out[1]

    def as_dict(self) -> Dict[str, Any]:
        return {
            "hidden": self.hidden,
            "layers": list(self.layers),
            "n_cells": self.n_cells,
            "n_token_samples": {f"L{k[0]}|s{k[1]}": v for k, v in sorted(self.count.items())},
        }


def shrink(covariance: Any, gamma: float) -> Any:
    """``(1 - gamma) * S + gamma * (trace(S)/d) * I``, the standard target."""
    import torch

    if not 0.0 <= float(gamma) < 1.0:
        raise WhitenError(f"shrinkage must be in [0, 1), got {gamma}")
    d = covariance.shape[0]
    scale = float(torch.diagonal(covariance).sum()) / d
    if scale <= 0.0:
        raise WhitenError(
            "the covariance has non-positive trace, so it is not a covariance"
        )
    eye = torch.eye(d, dtype=covariance.dtype, device=covariance.device)
    return (1.0 - float(gamma)) * covariance + float(gamma) * scale * eye


def whitened_direction(
    covariance: Any, delta: Any, gamma: float, match_norm: bool = True
) -> Dict[str, Any]:
    """``w = Sigma_gamma^{-1} delta``, rescaled to ``||delta||``.

    The rescale is what makes the comparison honest. The point of the test is whether
    ROTATING the direction is enough to flip at magnitude 1.0; leaving ``w`` at its own
    length would let it flip merely by being longer and the result would be the
    magnitude anomaly restated, not explained. The unnormalised length is reported
    separately as ``raw_norm_ratio`` because it is itself the Mahalanobis statement.
    """
    import torch

    d = delta.detach().to(dtype=torch.float64, device="cpu").reshape(-1)
    if covariance.shape[0] != d.shape[0]:
        raise WhitenError(
            f"covariance is {covariance.shape[0]} wide but delta is {d.shape[0]}"
        )
    sigma = shrink(covariance, gamma)
    try:
        solved = torch.linalg.solve(sigma, d)
    except Exception as error:                                  # pragma: no cover
        raise WhitenError(f"the shrunk covariance is not invertible: {error}")
    solved_norm = float(torch.linalg.vector_norm(solved))
    dnorm = float(torch.linalg.vector_norm(d))
    if solved_norm == 0.0:
        raise WhitenError("the whitened direction is zero")
    out = solved * (dnorm / solved_norm) if match_norm else solved
    cos = float(torch.dot(solved, d)) / (solved_norm * dnorm)
    eigenvalues = torch.linalg.eigvalsh(sigma)
    smallest = float(eigenvalues[0])
    largest = float(eigenvalues[-1])
    return {
        "direction": out.to(dtype=torch.float32),
        "gamma": float(gamma),
        "cos_whitened_raw": cos,
        "raw_norm_ratio": solved_norm / dnorm,
        "delta_norm": dnorm,
        "condition_number": (largest / smallest) if smallest > 0 else float("inf"),
        "eigenvalue_min": smallest,
        "eigenvalue_max": largest,
        "mahalanobis_delta": float(torch.dot(d, solved)) ** 0.5
        if float(torch.dot(d, solved)) > 0
        else float("nan"),
        "match_norm": bool(match_norm),
    }
