"""Cosines, the read aligned decomposition, and the rotation versus inflation split.

Pure arithmetic over vectors. No model, no card, no hooks, so every line here is
exercised on the CPU by ``cputests/test_geometry.py`` including the inputs that make
each guard fire.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import _paths  # noqa: F401
from idxbind import hooks as hooks_mod

__all__ = [
    "GeometryError",
    "cosine",
    "decompose",
    "null_cosines",
    "displacement_geometry",
    "orthonormal_basis",
    "decompose_subspace",
]


class GeometryError(RuntimeError):
    """A decomposition that cannot be interpreted was requested."""


#: A component whose norm is below this fraction of the parent vector's norm cannot be
#: rescaled to the parent's norm without amplifying numerical noise by more than three
#: orders of magnitude. Fixed here, before any run.
MIN_COMPONENT_FRACTION = 1e-3


def cosine(a: Any, b: Any) -> float:
    import torch

    a = a.detach().float().cpu().reshape(-1)
    b = b.detach().float().cpu().reshape(-1)
    if a.shape != b.shape:
        raise GeometryError(f"shape mismatch {tuple(a.shape)} against {tuple(b.shape)}")
    na = float(torch.linalg.vector_norm(a))
    nb = float(torch.linalg.vector_norm(b))
    if na == 0.0 or nb == 0.0:
        raise GeometryError("a zero vector has no direction and therefore no cosine")
    return float(torch.dot(a, b)) / (na * nb)


def decompose(delta: Any, vgrad: Any) -> Dict[str, Any]:
    """Split ``delta`` into its component along ``vgrad`` and the orthogonal rest.

    BOTH COMPONENTS ARE RESCALED TO ``||delta||`` so the two re-runs are magnitude
    matched, which is the whole point: an orthogonal component that flips only because
    it is longer would say nothing. After the rescale the parallel arm is, up to sign,
    an injection of ``||delta|| * vgrad``, and that is stated rather than hidden.

    Raises when either component is numerically absent. Those two cases are the inputs
    that make this function fail and ``cputests/test_controls_can_fail.py`` constructs
    both:

    * ``vgrad`` parallel to ``delta``: the orthogonal component is zero, so there is no
      orthogonal arm and a "collapse on the orthogonal component" reading would be an
      artifact of dividing by nothing;
    * ``vgrad`` orthogonal to ``delta``: the parallel component is zero, so the
      parallel arm is pure rescaled noise and a flip on it would mean nothing.
    """
    import torch

    d = delta.detach().float().cpu().reshape(-1)
    v = vgrad.detach().float().cpu().reshape(-1)
    if d.shape != v.shape:
        raise GeometryError(f"shape mismatch {tuple(d.shape)} against {tuple(v.shape)}")
    dnorm = float(torch.linalg.vector_norm(d))
    vnorm = float(torch.linalg.vector_norm(v))
    if dnorm == 0.0 or vnorm == 0.0:
        raise GeometryError("cannot decompose against a zero vector")
    unit = v / vnorm
    projection = float(torch.dot(d, unit))
    parallel = unit * projection
    orthogonal = d - parallel
    par_norm = float(torch.linalg.vector_norm(parallel))
    orth_norm = float(torch.linalg.vector_norm(orthogonal))
    for name, norm in (("parallel", par_norm), ("orthogonal", orth_norm)):
        if norm < MIN_COMPONENT_FRACTION * dnorm:
            raise GeometryError(
                f"the {name} component has norm {norm:.6g} against a delta norm of "
                f"{dnorm:.6g}, below the fixed floor of {MIN_COMPONENT_FRACTION}. "
                "Rescaling it to the full norm would amplify numerical noise by more "
                "than a thousand, and the resulting arm would not be interpretable."
            )
    return {
        "parallel_scaled": parallel * (dnorm / par_norm),
        "orthogonal_scaled": orthogonal * (dnorm / orth_norm),
        "projection": projection,
        "cos_delta_vgrad": projection / dnorm,
        "delta_norm": dnorm,
        "parallel_norm_before_rescale": par_norm,
        "orthogonal_norm_before_rescale": orth_norm,
        "parallel_fraction_of_norm": par_norm / dnorm,
        "note": (
            "both components are rescaled to the delta norm, so the parallel arm is an "
            "injection of plus or minus ||delta|| times the unit read direction and the "
            "two arms carry exactly the same perturbation magnitude"
        ),
    }


def null_cosines(
    delta: Any,
    vgrad: Any,
    seeds: Sequence[int],
) -> Dict[str, Any]:
    """Cosines between ``vgrad`` and the harness's OWN matched random directions.

    The draws come from ``idxbind.hooks.matched_random_direction``, the same function
    and the same seeds the Part B run used for its matched random control, so the null
    is generated the same way rather than assumed. ``run_grad.py`` reads the seeds out
    of the Part B artifact's ``random_seed`` field, so the null is literally the set of
    vectors that produced the 0.000 flip rate.

    The honest reading of this null is written into the artifact and is stated here as
    well: in 3584 dimensions a random cosine has a standard deviation near
    ``1/sqrt(3584) = 0.0167``, so almost any structured direction clears it. Clearing
    this bar is necessary and close to worthless on its own. The decomposition is the
    decisive test.
    """
    import torch

    if not seeds:
        raise GeometryError(
            "no seeds were supplied, so the null would be empty and every observed "
            "cosine would clear it by default"
        )
    values: List[float] = []
    for seed in seeds:
        draw = hooks_mod.matched_random_direction(delta, int(seed))
        values.append(cosine(draw, vgrad))
    ordered = sorted(values)
    absolute = sorted(abs(value) for value in values)

    def percentile(sorted_values: Sequence[float], q: float) -> float:
        if len(sorted_values) == 1:
            return sorted_values[0]
        position = q * (len(sorted_values) - 1)
        low = int(position)
        high = min(low + 1, len(sorted_values) - 1)
        weight = position - low
        return sorted_values[low] * (1 - weight) + sorted_values[high] * weight

    return {
        "n_draws": len(values),
        "seeds": [int(s) for s in seeds],
        "mean": sum(values) / len(values),
        "min": ordered[0],
        "max": ordered[-1],
        "abs_p95": percentile(absolute, 0.95),
        "abs_p975": percentile(absolute, 0.975),
        "abs_max": absolute[-1],
        "values": values,
        "reading": (
            "in d dimensions a random cosine has standard deviation about 1/sqrt(d), so "
            "this null is extremely tight and clearing it is a weak bar. It is reported "
            "because the methods documentation asks for it and because a FAILURE to clear "
            "it would be decisive against the direction."
        ),
    }


def displacement_geometry(
    delta: Any,
    natural: Sequence[Any],
    alphas: Sequence[float] = (1.0, 2.0),
) -> Dict[str, Any]:
    """Rotation and inflation of the injected displacement against the natural one.

    ``natural`` is the per test cell between slot displacement measured on the CLEAN
    run at the same layer, ``mean h[slot0] - mean h[slot1]``. The exchange replaces
    slot 0's activations with ``m0 - alpha*delta``, and a true swap would land on
    ``m1``, that is it would move by exactly ``natural`` for that cell. So the shortfall
    of the rank-1 edit splits cleanly into two terms:

    * ROTATION, ``cos(delta, natural)``, which does not depend on alpha at all;
    * INFLATION, ``alpha * ||delta|| / ||natural||``, which is the only thing alpha
      touches.

    Reporting the two separately is what turns "we needed alpha 2" into a measured
    statement about which of the two was short. Per cell values are returned so the
    summary can be re-derived.
    """
    import torch

    d = delta.detach().float().cpu().reshape(-1)
    dnorm = float(torch.linalg.vector_norm(d))
    if dnorm == 0.0:
        raise GeometryError("a zero delta has no geometry")
    cosines: List[float] = []
    natural_norms: List[float] = []
    for vector in natural:
        n = vector.detach().float().cpu().reshape(-1)
        nnorm = float(torch.linalg.vector_norm(n))
        if nnorm == 0.0:
            raise GeometryError(
                "a test cell has a zero between-slot displacement, which means the two "
                "image spans have identical mean activations. That is not a geometry "
                "measurement, it is a broken capture."
            )
        cosines.append(float(torch.dot(d, n)) / (dnorm * nnorm))
        natural_norms.append(nnorm)
    n_cells = len(cosines)
    mean_natural = sum(natural_norms) / n_cells
    return {
        "n_cells": n_cells,
        "delta_norm": dnorm,
        "mean_cos_delta_natural": sum(cosines) / n_cells,
        "min_cos_delta_natural": min(cosines),
        "max_cos_delta_natural": max(cosines),
        "mean_natural_norm": mean_natural,
        "min_natural_norm": min(natural_norms),
        "max_natural_norm": max(natural_norms),
        "norm_ratio_by_alpha": {
            str(float(alpha)): float(alpha) * dnorm / mean_natural for alpha in alphas
        },
        "mean_per_cell_norm_ratio_by_alpha": {
            str(float(alpha)): sum(float(alpha) * dnorm / nnorm for nnorm in natural_norms)
            / n_cells
            for alpha in alphas
        },
        "per_cell_cos": cosines,
        "per_cell_natural_norm": natural_norms,
        "reading": (
            "norm_ratio near 1 at an alpha means that alpha reproduces the natural "
            "between-slot displacement in length; mean_cos near 1 means it reproduces "
            "it in direction. A norm ratio near 1 at alpha 2 and near 0.5 at alpha 1 "
            "explains the magnitude anomaly as INFLATION. A low cosine at both means "
            "the rank-1 mean difference is the wrong direction and no alpha repairs it."
        ),
    }


def orthonormal_basis(vectors: Sequence[Any], rtol: float = 1e-6) -> Any:
    """Orthonormalise a list of vectors by modified Gram Schmidt, in float32 on the CPU.

    Returned as a ``[k, d]`` matrix whose rows are orthonormal, in the order given. The
    ORDER MATTERS and is the whole point of the nesting used by the rank k read
    subspace: row 0 is kept exactly as supplied (up to its own normalisation), so a
    rank k basis whose first row is ``v_grad`` contains the rank 1 subspace exactly.

    A vector whose residual after removing the earlier rows is shorter than ``rtol``
    times its own norm is a numerical duplicate of the span already built. It is
    REFUSED rather than dropped, because silently returning fewer than k rows would
    make a k in the sweep mean something other than what it is labelled.

    The working dtype is float64 if ANY input is float64, otherwise float32. Gram
    Schmidt loses about half the available digits on a near degenerate input, and in
    float32 that put a genuinely independent direction under the floor and turned a
    valid k into a refusal. The caller casts the result back down.
    """
    import torch

    working = torch.float32
    for vector in vectors:
        if vector.dtype == torch.float64:
            working = torch.float64
            break
    rows: List[Any] = []
    for index, vector in enumerate(vectors):
        v = vector.detach().cpu().reshape(-1).to(working).clone()
        original = float(torch.linalg.vector_norm(v))
        if original == 0.0:
            raise GeometryError(f"basis vector {index} is exactly zero")
        for row in rows:
            v = v - row * float(torch.dot(v, row))
        residual = float(torch.linalg.vector_norm(v))
        if residual < rtol * original:
            raise GeometryError(
                f"basis vector {index} has residual norm {residual:.6g} against its own "
                f"norm {original:.6g}, below the floor of {rtol}. It is numerically "
                "inside the span of the earlier vectors, so this is not a k dimensional "
                "subspace. Refusing to return a basis with fewer rows than requested."
            )
        rows.append(v / residual)
    if not rows:
        raise GeometryError("an empty basis spans nothing and cannot decompose anything")
    return torch.stack(rows, dim=0)


def decompose_subspace(delta: Any, basis: Any) -> Dict[str, Any]:
    """Rank k generalisation of :func:`decompose`. ``basis`` is ``[k, d]``, orthonormal.

    ``delta`` is split into its projection onto the span of ``basis`` and the
    orthogonal remainder, and BOTH ARE RESCALED TO ``||delta||`` exactly as the rank 1
    path does, so the two arms are an intervention at matched magnitude and not a
    similarity score.

    AT ``k == 1`` THIS DELEGATES TO :func:`decompose` and returns its tensors
    unmodified. That is deliberate and it is the correctness guarantee: the rank 1
    numbers cannot drift, because at k equal to one there is no second implementation
    to drift from. ``cputests/test_subspace.py`` asserts bitwise equality of the two
    returned vectors.

    The same two failure modes as the rank 1 path apply and fire the same guard: a
    subspace that already contains ``delta`` leaves no remainder, and a subspace
    orthogonal to ``delta`` leaves no aligned component. Both are refused rather than
    rescaled from nothing.
    """
    import torch

    B = basis.detach().float().cpu()
    if B.ndim != 2:
        raise GeometryError(f"the basis must be [k, d], got shape {tuple(B.shape)}")
    k = int(B.shape[0])
    d = delta.detach().float().cpu().reshape(-1)
    if B.shape[1] != d.shape[0]:
        raise GeometryError(
            f"basis width {int(B.shape[1])} against a delta of {int(d.shape[0])}"
        )
    if k == 1:
        result = decompose(d, B[0])
        result["k"] = 1
        result["coefficients"] = [result["projection"]]
        result["basis_orthonormality_error"] = 0.0
        result["cos_delta_subspace"] = result["cos_delta_vgrad"]
        result["note_k"] = (
            "k equal to one delegates to geometry.decompose, the rank 1 production "
            "path, so these numbers are the rank 1 numbers by construction"
        )
        return result

    gram = B @ B.transpose(0, 1)
    orthonormality_error = float(
        torch.linalg.matrix_norm(gram - torch.eye(k, dtype=gram.dtype))
    )
    if orthonormality_error > 1e-4:
        raise GeometryError(
            f"the basis is not orthonormal: ||B B^T - I|| is {orthonormality_error:.6g}. "
            "Pass it through geometry.orthonormal_basis first; a non orthonormal basis "
            "makes B^T B delta the wrong projection and the aligned arm would be a "
            "different vector than the one reported."
        )
    dnorm = float(torch.linalg.vector_norm(d))
    if dnorm == 0.0:
        raise GeometryError("cannot decompose a zero vector")
    coefficients = B @ d                       # [k]
    parallel = B.transpose(0, 1) @ coefficients
    orthogonal = d - parallel
    par_norm = float(torch.linalg.vector_norm(parallel))
    orth_norm = float(torch.linalg.vector_norm(orthogonal))
    for name, norm in (("parallel", par_norm), ("orthogonal", orth_norm)):
        if norm < MIN_COMPONENT_FRACTION * dnorm:
            raise GeometryError(
                f"the {name} component has norm {norm:.6g} against a delta norm of "
                f"{dnorm:.6g}, below the fixed floor of {MIN_COMPONENT_FRACTION}. "
                "Rescaling it to the full norm would amplify numerical noise by more "
                "than a thousand, and the resulting arm would not be interpretable."
            )
    return {
        "parallel_scaled": parallel * (dnorm / par_norm),
        "orthogonal_scaled": orthogonal * (dnorm / orth_norm),
        "k": k,
        "coefficients": [float(c) for c in coefficients],
        "projection": par_norm,
        "cos_delta_subspace": par_norm / dnorm,
        "cos_delta_vgrad": float(coefficients[0]) / dnorm,
        "delta_norm": dnorm,
        "parallel_norm_before_rescale": par_norm,
        "orthogonal_norm_before_rescale": orth_norm,
        "parallel_fraction_of_norm": par_norm / dnorm,
        "basis_orthonormality_error": orthonormality_error,
        "note": (
            "both components are rescaled to the delta norm, so the two arms carry "
            "exactly the same perturbation magnitude and a difference between them is a "
            "difference of DIRECTION and not of length"
        ),
        "note_k": (
            "cos_delta_subspace is the fraction of the delta norm that lies inside the "
            "k dimensional read subspace. It is non decreasing in k by construction "
            "because the bases are nested, so a rise with k is arithmetic and only the "
            "FLIP RATES carry evidence."
        ),
    }
