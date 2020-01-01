"""v_grad: the direction downstream components READ the slot information from.

This implements the read-alignment method from arXiv 2311.17030. The failure mode it
detects, verbatim from that paper:

    "instead of localizing a variable used by the model, subspace interventions such
    as subspace activation patching can create such a variable by activating a
    dormant pathway."

WHAT IS DIFFERENTIATED, AND WHY IT IS THE EXCHANGE OPERATOR AND NOT A BARE POSITION
-----------------------------------------------------------------------------------
The intervention under test is

    h[slot0] -= alpha * d ;  h[slot1] += alpha * d

so the quantity the read direction must be compared against is the derivative of the
read-out with respect to ``alpha``, not the derivative with respect to some single
token's residual stream. With ``g_t`` the gradient of the target at token ``t``,

    dT/dalpha = ( sum_{t in slot1} g_t  -  sum_{t in slot0} g_t ) . d

The spans are pinned to the same token count by ``idxbind.spans.image_spans``, which
asserts it on every encode, so sums and means differ by a constant that cancels under
normalisation. This module works in means.

SIGN CONVENTION, FIXED HERE AND NEVER RE-DERIVED AT THE CALL SITE
------------------------------------------------------------------
    v_grad_raw = mean over fit cells of ( mean_t g[slot0] - mean_t g[slot1] )
    v_grad     = v_grad_raw / ||v_grad_raw||

With that sign, ``dT/dalpha = - (v_grad_raw . d) * span_length``, so a direction that
the model genuinely reads as "this is slot 0" has

    cos(delta, v_grad) > 0   AND   dT/dalpha < 0

where ``T = logit(label of presented slot 0) - logit(label of presented slot 1)``.
Both quantities are recorded per cell so a sign error is visible in the artifact
rather than hidden in a summary.

MEMORY
------
A backward pass cannot run under ``torch.no_grad()``, so ``idxbind.scoring.Runner.forward``
cannot be used here: it wraps its call in ``no_grad``. ``forward_raw`` below is the
grad-enabled twin, and ``cputests/test_gradients.py`` asserts that its logits are
bit-identical to ``Runner.forward`` on the stub, so the divergence is proven to be
only the ``no_grad`` context.

Every model parameter is frozen with ``requires_grad_(False)`` before any backward.
Without that, autograd allocates a gradient for every model parameter, roughly doubling
the memory the weights already occupy. For a seven billion parameter model in bfloat16
that is about 15 GB of gradient on top of the weights themselves, which is enough to
exhaust the available device memory and raise an out-of-memory error before the first
backward completes. The only leaf that requires grad is the injected ``eps`` tensor,
which is ``[1, n_tokens, hidden]`` in float32, about 9 MB at 620 tokens.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from . import _paths  # noqa: F401
from idxbind import hooks as hooks_mod
from idxbind.spans import Span

__all__ = [
    "GradientError",
    "READOUTS",
    "PRIMARY_READOUT",
    "freeze_parameters",
    "inject_eps",
    "forward_raw",
    "logit_difference_target",
    "attention_mass_target",
    "cell_gradient",
    "estimate_vgrad",
    "read_subspace",
]


class GradientError(RuntimeError):
    """The gradient could not be taken where the design says it is taken."""


#: The two read-outs, both implemented and both reported. ``PRIMARY_READOUT`` names
#: the one treated as primary; this choice is fixed in advance of any run and is not
#: tuned to the results.
READOUTS: Tuple[str, ...] = ("logit_diff", "attn_mass")
PRIMARY_READOUT = "logit_diff"


def freeze_parameters(model: Any) -> int:
    """Turn off ``requires_grad`` on every parameter. Returns how many were changed."""
    changed = 0
    for parameter in model.parameters():
        if parameter.requires_grad:
            parameter.requires_grad_(False)
            changed += 1
    return changed


@contextmanager
def inject_eps(
    model: Any, layers: Sequence[int], n_tokens: int, hidden: int, device: Any
) -> Iterator[Dict[int, Any]]:
    """Add a zero tensor that requires grad to the OUTPUT of each named layer.

    The gradient with respect to that tensor at token ``t`` is exactly the gradient of
    the target with respect to the residual stream at token ``t`` at that layer, which
    is the quantity method 1 asks for. Injecting at every layer of interest at once
    means ONE backward pass yields the gradient at all of them, which is what keeps
    this arm inside its GPU budget.

    The eps tensors are float32 regardless of the model dtype and are cast on the way
    in, so the accumulated gradient keeps float32 resolution even though the forward
    runs in bfloat16. A bfloat16 gradient at these magnitudes would be quantised on
    the same coarse grid already known to affect the logits at this precision.
    """
    import torch

    stack = hooks_mod.decoder_layers(model)
    eps: Dict[int, Any] = {}
    handles = []

    def make(layer_index: int):
        def hook(_module, _args, output):
            tensor = output[0] if isinstance(output, tuple) else output
            if tensor.shape[1] != n_tokens:
                raise GradientError(
                    f"layer {layer_index} produced {tensor.shape[1]} positions but the "
                    f"eps tensor was built for {n_tokens}. The eps must be built from "
                    "the realised input_ids of the same encode."
                )
            patched = tensor + eps[layer_index].to(tensor.dtype)
            if isinstance(output, tuple):
                return (patched,) + tuple(output[1:])
            return patched

        return hook

    try:
        for layer_index in layers:
            eps[layer_index] = torch.zeros(
                (1, n_tokens, hidden), dtype=torch.float32, device=device,
                requires_grad=True,
            )
            handles.append(stack[layer_index].register_forward_hook(make(layer_index)))
        yield eps
    finally:
        for handle in handles:
            handle.remove()


def forward_raw(
    runner: Any, inputs: Dict[str, Any], output_attentions: bool = False
) -> Any:
    """``Runner.forward`` without the ``no_grad``. Returns the model output object.

    ``cputests/test_gradients.py::test_forward_raw_matches_runner_forward`` asserts the
    logits are identical to ``Runner.forward`` on the stub, so this is the same forward
    with the gradient tape left on and nothing else.
    """
    payload = runner.to_device(inputs)
    if output_attentions:
        payload = dict(payload)
        payload["output_attentions"] = True
    out = runner.model(**payload)
    return out


def _logits_of(out: Any) -> Any:
    return out.logits if hasattr(out, "logits") else out[0]


def logit_difference_target(
    out: Any, label_ids: Sequence[int], _spans: Sequence[Span]
) -> Any:
    """``T = logit(slot-0 label) - logit(slot-1 label)`` at the final position.

    This is the quantity the forced choice readout is computed from: the flip is
    exactly the sign change of this scalar. A log softmax subtracts a constant shared
    by both labels, so the difference is identical whether taken over logits or over
    log probabilities, and the cheaper one is used.
    """
    logits = _logits_of(out)
    return logits[0, -1, int(label_ids[0])] - logits[0, -1, int(label_ids[1])]


def attention_mass_target(
    out: Any, _label_ids: Sequence[int], spans: Sequence[Span],
    from_layer: Optional[int] = None,
) -> Any:
    """Attention mass from the final token to slot 0 minus slot 1, summed over heads.

    Summed over every head of every layer STRICTLY DOWNSTREAM of ``from_layer``, since
    only a layer above the injection site can read what was written there. Passing
    ``from_layer=None`` sums over the whole stack and is used only in the unit tests.

    Reported as NOT RUN, never as a null, if the model returns no attentions. A model
    running under an SDPA or flash attention kernel silently returns ``None`` here, and
    a target of ``None`` differentiated to a gradient of zeros would look exactly like
    a genuine finding that nothing reads the spans.
    """
    attentions = getattr(out, "attentions", None)
    if attentions is None:
        raise GradientError(
            "the model returned no attentions. Load it with an eager attention "
            "implementation, or this read-out is NOT RUN. It is never a null."
        )
    total = None
    for layer_index, attention in enumerate(attentions):
        if from_layer is not None and layer_index <= int(from_layer):
            continue
        if attention is None:
            raise GradientError(f"attention at layer {layer_index} is None")
        row = attention[0, :, -1, :]
        mass0 = row[:, spans[0].start:spans[0].stop].sum()
        mass1 = row[:, spans[1].start:spans[1].stop].sum()
        piece = mass0 - mass1
        total = piece if total is None else total + piece
    if total is None:
        raise GradientError(
            f"no attention layer is downstream of layer {from_layer}, so this read-out "
            "has nothing to read. NOT RUN."
        )
    return total


@dataclass
class CellGradient:
    """One cell's gradients, already reduced to per-span means.

    ``per_layer`` maps layer index to a float32 CPU vector equal to the slot-0 mean
    minus the slot-1 mean at that layer.
    """

    per_layer: Dict[int, Any]
    target_value: float
    n_tokens: int
    spans: Tuple[Tuple[int, int], ...]


def cell_gradient(
    runner: Any,
    prompt_text: str,
    images: Sequence[Any],
    label_ids: Sequence[int],
    layers: Sequence[int],
    readout: str,
    hidden: int,
) -> CellGradient:
    """Gradient of the read-out at the image span positions, one backward pass.

    Returns ``mean_t g[slot0] - mean_t g[slot1]`` per layer, in float32 on the CPU,
    which is the read direction for the EXCHANGE operator under the sign convention
    fixed in this module's docstring.
    """
    import torch

    if readout not in READOUTS:
        raise GradientError(f"unknown read-out {readout!r}; known: {READOUTS}")
    inputs, spans = runner.encode(prompt_text, images)
    if len(spans) != 2:
        raise GradientError(f"expected 2 image spans, got {len(spans)}")
    if len(spans[0]) != len(spans[1]):
        raise GradientError(
            f"spans of {len(spans[0])} and {len(spans[1])} tokens are not equal length, "
            "so a per-span mean is not a common scale factor and the gradient of the "
            "exchange operator is not the difference of the two means"
        )
    n_tokens = int(inputs["input_ids"].shape[-1])
    device = None
    try:
        device = next(runner.model.parameters()).device
    except (StopIteration, AttributeError):
        device = None

    with inject_eps(runner.model, layers, n_tokens, hidden, device) as eps:
        out = forward_raw(runner, inputs, output_attentions=(readout == "attn_mass"))
        if readout == "logit_diff":
            target = logit_difference_target(out, label_ids, spans)
        else:
            target = attention_mass_target(
                out, label_ids, spans, from_layer=max(int(l) for l in layers)
            )
        if not target.requires_grad:
            raise GradientError(
                "the target does not require grad, so the injected eps is not on the "
                "path to it. The hook is in the wrong place or the forward ran under "
                "no_grad."
            )
        grads = torch.autograd.grad(target, [eps[layer] for layer in layers])
        per_layer: Dict[int, Any] = {}
        for layer, grad in zip(layers, grads):
            if grad is None:
                raise GradientError(f"no gradient reached layer {layer}")
            slot0 = grad[0, spans[0].start:spans[0].stop, :].mean(dim=0)
            slot1 = grad[0, spans[1].start:spans[1].stop, :].mean(dim=0)
            per_layer[int(layer)] = (slot0 - slot1).detach().float().cpu()
        value = float(target.detach())
    return CellGradient(
        per_layer=per_layer,
        target_value=value,
        n_tokens=n_tokens,
        spans=tuple(span.as_tuple() for span in spans),
    )


def estimate_vgrad(
    runner: Any,
    prepared_cells: Sequence[Any],
    layers: Sequence[int],
    readout: str,
    hidden: int,
    label_ids_for: Callable[[Any], Sequence[int]],
    delta: Optional[Dict[int, Any]] = None,
    keep_per_cell_vectors: bool = False,
) -> Dict[str, Any]:
    """Average the per cell read directions over FIT cells and normalise to unit L2.

    ``prepared_cells`` MUST come from the fit items. The caller records the id list in
    the artifact and ``run_grad.py`` refuses a fit list that intersects the test list,
    because a read direction estimated on the test items would make the decomposition
    a quantity fitted on the data it is scored on.

    When ``delta`` is supplied the per cell directional derivative
    ``dT/dalpha = -(raw . delta) * span_length`` is recorded per cell as well, so the
    sign of the effect is auditable at the cell level and not only in the mean.

    ``keep_per_cell_vectors`` additionally returns the per cell gradient vectors
    themselves, stacked into one ``[n_cells, hidden]`` float32 matrix per layer under
    the key ``per_cell_vectors``. THE MEAN IS A RANK ONE SUMMARY OF THAT MATRIX and
    discarding the matrix is what made the rank k read subspace unbuildable from the
    first round's artifacts. It is off by default so that no existing caller changes
    behaviour, and it costs one float32 vector per cell per layer, about 2.6 MB for 48
    fit cells at four layers of a 3584 wide stream.
    """
    import torch

    if not prepared_cells:
        raise GradientError("no fit cells were supplied, so there is no read direction")
    totals: Dict[int, Any] = {}
    per_cell: List[Dict[str, Any]] = []
    kept: Dict[int, List[Any]] = {}
    for index, prepared in enumerate(prepared_cells):
        label_ids = label_ids_for(prepared)
        result = cell_gradient(
            runner, prepared.prompt_text, prepared.images, label_ids, layers,
            readout, hidden,
        )
        span_length = result.spans[0][1] - result.spans[0][0]
        record: Dict[str, Any] = {
            "cell_index": index,
            "item_id": prepared.spec.item_id,
            "order": list(prepared.spec.order),
            "target_value": result.target_value,
            "n_tokens": result.n_tokens,
            "grad_norm_by_layer": {},
            "dT_dalpha_by_layer": {},
        }
        for layer, vector in result.per_layer.items():
            totals[layer] = vector if layer not in totals else totals[layer] + vector
            if keep_per_cell_vectors:
                kept.setdefault(int(layer), []).append(vector.clone())
            record["grad_norm_by_layer"][str(layer)] = float(
                torch.linalg.vector_norm(vector)
            )
            if delta is not None and layer in delta:
                dot = float(torch.dot(vector, delta[layer].detach().float().cpu()))
                record["dT_dalpha_by_layer"][str(layer)] = -dot * float(span_length)
        per_cell.append(record)

    count = len(prepared_cells)
    vgrad: Dict[int, Any] = {}
    raw_norms: Dict[str, float] = {}
    for layer, total in totals.items():
        mean = total / count
        norm = float(torch.linalg.vector_norm(mean))
        if norm == 0.0:
            raise GradientError(
                f"the mean gradient at layer {layer} is exactly zero, so there is no "
                "read direction. A zero here is a broken tape, not a finding."
            )
        raw_norms[str(layer)] = norm
        vgrad[int(layer)] = mean / norm
    out_extra: Dict[str, Any] = {}
    if keep_per_cell_vectors:
        out_extra["per_cell_vectors"] = {
            int(layer): torch.stack(vectors, dim=0)
            for layer, vectors in kept.items()
        }
        out_extra["per_cell_item_ids"] = [
            record["item_id"] for record in per_cell
        ]
        out_extra["per_cell_orders"] = [record["order"] for record in per_cell]
    return {
        "vgrad": vgrad,
        "raw_mean_norm_by_layer": raw_norms,
        "n_cells": count,
        "readout": readout,
        "per_cell": per_cell,
        "sign_convention": (
            "v_grad = normalise( mean over fit cells of ( mean_t g[slot0] - mean_t "
            "g[slot1] ) ), where T = logit(slot-0 label) - logit(slot-1 label). A "
            "direction the model reads as slot identity has cos(delta, v_grad) > 0 and "
            "dT/dalpha < 0."
        ),
        **out_extra,
    }


def read_subspace(vgrad: Any, per_cell: Any, k: int) -> Dict[str, Any]:
    """The rank k read SUBSPACE at one layer, as a NESTED orthonormal basis.

    ``per_cell`` is the ``[n_cells, hidden]`` matrix of per cell read directions that
    ``estimate_vgrad(keep_per_cell_vectors=True)`` returns, in the SAME convention the
    rank 1 mean uses: uncentred, unweighted, one row per fit cell, each row already
    reduced to ``mean_t g[slot0] - mean_t g[slot1]``. Nothing is re-centred and no row
    is re-weighted here, because the rank 1 direction this generalises is the plain
    unweighted mean of exactly these rows and a different convention would make k equal
    to one disagree with the production path.

    THE BASIS IS NESTED AND ROW 0 IS ``v_grad`` ITSELF. The remaining ``k - 1`` rows are
    the top right singular directions of the residual matrix after ``v_grad`` has been
    projected out of every row. Two consequences, both wanted:

    * ``k = 1`` returns exactly ``[v_grad]``, so the rank 1 arm of the sweep is the
      production rank 1 arm and not a lookalike. That is the reproduction check and it
      holds by construction rather than by luck.
    * the subspaces are nested, ``S_1 subset S_2 subset S_4 ...``, so the aligned
      component's norm fraction is non decreasing in k. Any RISE in that fraction is
      therefore arithmetic and carries no evidence; only the flip rates do.

    The singular vector signs are arbitrary and irrelevant: a subspace and the
    projection onto it are invariant to the sign of any basis row. The SVD is taken in
    float64 and cast back, so the basis does not depend on float32 tie breaking.
    """
    import torch

    from . import geometry as geometry_mod

    k = int(k)
    if k < 1:
        raise GradientError(f"k must be at least 1, got {k}")
    M = per_cell.detach().double().cpu()
    if M.ndim != 2:
        raise GradientError(f"per cell matrix must be [n_cells, d], got {tuple(M.shape)}")
    n_cells, width = int(M.shape[0]), int(M.shape[1])
    v = vgrad.detach().double().cpu().reshape(-1)
    if v.shape[0] != width:
        raise GradientError(
            f"v_grad is {int(v.shape[0])} wide but the per cell matrix is {width} wide"
        )
    vnorm = float(torch.linalg.vector_norm(v))
    if vnorm == 0.0:
        raise GradientError("v_grad is exactly zero, so there is no rank 1 seed")
    unit = v / vnorm
    max_k = min(n_cells, width)
    if k > max_k:
        raise GradientError(
            f"k={k} exceeds the rank available: {n_cells} fit cells and a width of "
            f"{width} bound the subspace at {max_k}. A basis padded past the data's own "
            "rank would be arbitrary directions labelled as read directions."
        )
    residual = M - torch.outer(M @ unit, unit)
    _u, singular, vh = torch.linalg.svd(residual, full_matrices=False)
    extra = [vh[i] for i in range(k - 1)]
    if k > 1 and float(singular[k - 2]) <= 0.0:
        raise GradientError(
            f"singular value {k - 2} of the residual gradient matrix is zero, so the "
            f"rank {k} subspace is not determined by the data."
        )
    basis = geometry_mod.orthonormal_basis([unit] + list(extra)).float()
    # ROW 0 IS RESTORED TO THE STORED float32 v_grad BIT FOR BIT. The Gram Schmidt runs
    # in float64 for the sake of the later rows, and casting its first row back down
    # could differ from the stored direction in the last unit in the last place. At
    # k=1 that row IS the rank 1 arm, so it must be the same bits, not the same value
    # to within rounding.
    basis[0] = vgrad.detach().float().cpu().reshape(-1)
    total_energy = float((M * M).sum())
    residual_energy = float((residual * residual).sum())
    return {
        "basis": basis,
        "k": k,
        "n_cells": n_cells,
        "width": width,
        "singular_values_of_residual": [float(s) for s in singular[: max(k - 1, 1) + 4]],
        "all_singular_values_of_residual": [float(s) for s in singular],
        "fraction_of_gradient_energy_on_vgrad": (
            (total_energy - residual_energy) / total_energy if total_energy > 0 else None
        ),
        "convention": (
            "uncentred, unweighted, one row per fit cell, row 0 of the basis is v_grad "
            "itself so the subspaces are nested and k=1 is the production rank 1 path"
        ),
    }
