"""Residual-stream capture and patching on the decoder layers.

Convention, stated once and used everywhere: "layer L" means THE OUTPUT of decoder
layer index L. The direction is estimated at that location and the patch is applied
at that same location, so a flip at layer L means the index read downstream of layer
L was changed. Mixing the input of one layer with the output of another is the
easiest way to produce a direction that does nothing, and it is invisible in the
numbers.

Layer resolution is defensive. Across transformers versions the decoder stack of
``Qwen2VLForConditionalGeneration`` has lived at ``model.model.layers`` and at
``model.model.language_model.layers``. Both are tried, plus a couple of neighbours,
and a failure to find exactly one stack raises rather than guessing.

Nothing here imports torch at module level, so the module imports on a machine with
no card.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

from .spans import Span

__all__ = [
    "HookError",
    "decoder_layers",
    "n_layers",
    "capture_span_means",
    "capture_span_states",
    "patch_directional",
    "patch_project_out",
    "patch_project_out_subspace",
    "patch_swap",
    "patch_overwrite",
    "swap_signs",
    "sham_signs",
    "matched_random_direction",
    "matched_random_subspace",
    # Sublayer granularity, added in the later round. APPENDED, and every one of these is a
    # NEW function: nothing above this line was edited, so the whole-layer path that
    # produced every published number in this experiment is byte identical.
    # tests/test_sublayer.py pins the source hash of patch_directional,
    # capture_span_means, patch_swap and matched_random_direction to prove it.
    "SUBLAYER_SITES",
    "SITE_ATTRIBUTE",
    "sublayer_module",
    "capture_span_means_at",
    "patch_directional_at",
]


class HookError(RuntimeError):
    """The hook could not be placed where the design says it goes."""


_LAYER_PATHS: Tuple[Tuple[str, ...], ...] = (
    ("model", "language_model", "layers"),
    ("model", "layers"),
    ("language_model", "model", "layers"),
    ("layers",),
    ("transformer", "h"),
    # Added for the SmolVLM2 port. SmolVLM keeps its decoder stack at
    # model.model.text_model.layers, which none of the entries above resolve.
    # APPENDED AT THE END ON PURPOSE: the first match wins, and Qwen2-VL, LLaVA 1.5
    # and LLaVA-OneVision all match an earlier entry, so this line cannot change
    # where their hooks land. test_qwen_path_unchanged.py holds that.
    ("model", "text_model", "layers"),
)


def decoder_layers(model: Any) -> Sequence[Any]:
    """The list of decoder layer modules, in order.

    Candidate paths are tried in order from most specific to least, and the first
    match wins, because across library versions more than one path can resolve to
    the same underlying stack (for example a top-level `.layers` property alias that
    points at the same module list as the fully qualified path through the language
    model submodule). Taking the first match rather than merging or preferring the
    last keeps this resolution deterministic across versions.
    """
    found: List[Tuple[Tuple[str, ...], Any]] = []
    for path in _LAYER_PATHS:
        node = model
        ok = True
        for name in path:
            node = getattr(node, name, None)
            if node is None:
                ok = False
                break
        if ok and hasattr(node, "__len__") and len(node) > 0:
            found.append((path, node))
    if not found:
        raise HookError(
            "could not find the decoder layer stack on this model. Tried "
            f"{['.'.join(p) for p in _LAYER_PATHS]}. Print the module tree and add "
            "the real path here rather than guessing at run time."
        )
    return found[0][1]


def n_layers(model: Any) -> int:
    return len(decoder_layers(model))


def _output_tensor(output: Any) -> Any:
    return output[0] if isinstance(output, tuple) else output


def _rewrap(output: Any, tensor: Any) -> Any:
    if isinstance(output, tuple):
        return (tensor,) + tuple(output[1:])
    return tensor


@contextmanager
def capture_span_means(
    model: Any, layers: Sequence[int], spans: Sequence[Span]
) -> Iterator[Dict[int, List[Any]]]:
    """Capture, per layer, the MEAN hidden state over each span.

    Only the means are kept, not the full states, because the direction estimate is a
    mean over spans and holding every layer's full activation for every item is the
    quickest way to exhaust the available device memory for no reason.

    Yields a dict ``layer -> [mean over span 0, mean over span 1]`` which is filled
    by the forward pass that happens inside the ``with`` block.
    """
    import torch

    store: Dict[int, List[Any]] = {}
    stack = decoder_layers(model)
    handles = []

    def make(layer_index: int):
        def hook(_module, _args, output):
            tensor = _output_tensor(output)
            store[layer_index] = [
                tensor[0, span.start : span.stop, :].detach().float().mean(dim=0)
                for span in spans
            ]
            return output

        return hook

    try:
        for layer_index in layers:
            handles.append(stack[layer_index].register_forward_hook(make(layer_index)))
        yield store
    finally:
        for handle in handles:
            handle.remove()


@contextmanager
def capture_span_states(
    model: Any, layers: Sequence[int], spans: Sequence[Span]
) -> Iterator[Dict[int, List[Any]]]:
    """Capture, per layer, the FULL hidden states over each span.

    Used only for the content-patch upper bound, which needs the donor run's actual
    image-token activations rather than their mean.
    """
    store: Dict[int, List[Any]] = {}
    stack = decoder_layers(model)
    handles = []

    def make(layer_index: int):
        def hook(_module, _args, output):
            tensor = _output_tensor(output)
            store[layer_index] = [
                tensor[0, span.start : span.stop, :].detach().clone()
                for span in spans
            ]
            return output

        return hook

    try:
        for layer_index in layers:
            handles.append(stack[layer_index].register_forward_hook(make(layer_index)))
        yield store
    finally:
        for handle in handles:
            handle.remove()


@contextmanager
def patch_directional(
    model: Any,
    layer: int,
    spans: Sequence[Span],
    direction: Any,
    alpha: float,
    signs: Sequence[float],
) -> Iterator[None]:
    """Add ``sign * alpha * direction`` to each span's tokens at ``layer``.

    ONE code path serves the index swap, the norm-matched random control, the
    same-slot sham and the three-image non-adjacent swap. They differ only in the
    vector and the sign pattern passed. That is deliberate: a control that runs
    through a different code path is a control that can pass because of the path,
    and one confirmation look built on a control
    that could not fail.
    """
    stack = decoder_layers(model)
    if len(signs) != len(spans):
        raise HookError(f"{len(spans)} spans but {len(signs)} signs")
    if all(float(sign) == 0.0 for sign in signs):
        raise HookError(
            "every sign is zero, so this patch is a no-op. A no-op dressed as an "
            "intervention is exactly the defect class that must not ship."
        )

    def hook(_module, _args, output):
        tensor = _output_tensor(output)
        tensor = tensor.clone()
        vector = direction.to(device=tensor.device, dtype=tensor.dtype) * float(alpha)
        for span, sign in zip(spans, signs):
            if float(sign) == 0.0:
                continue
            tensor[0, span.start : span.stop, :] += vector * float(sign)
        return _rewrap(output, tensor)

    handle = stack[layer].register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


def swap_signs(n_spans: int, slot_a: int, slot_b: int) -> Tuple[float, ...]:
    """The exchange sign pattern: minus on ``slot_a``, plus on ``slot_b``, zero else.

    Under a difference-of-means model where the two slots sit at ``mu +/- d/2``,
    alpha = 1 with ``direction = d`` maps each slot's index onto the other's while
    leaving content untouched. That is the exact swap; alpha is swept because a
    rank-1 estimate of a direction is generally under-scaled.
    """
    if slot_a == slot_b:
        raise HookError("a slot cannot be swapped with itself")
    signs = [0.0] * n_spans
    signs[slot_a] = -1.0
    signs[slot_b] = +1.0
    return tuple(signs)


def sham_signs(n_spans: int, slot_a: int, slot_b: int) -> Tuple[float, ...]:
    """The SAME-SLOT SHAM: minus on both target slots, zero elsewhere.

    Perturbs the same two spans by the same per-token norm as the real swap, without
    exchanging anything between them. Expected to produce no flip. It exists because
    2505.22200 already cleared the matched-random-direction bar for within-image
    binding, so a matched random direction alone no longer distinguishes a slot
    EXCHANGE from a slot PERTURBATION.

    The control is capable of failing. The exact input that makes it fail: pass the
    swap sign pattern ``(-1, +1)`` here instead of ``(-1, -1)``, at a layer and alpha
    where the index swap flips. The sham must then flip too, and
    ``tests/test_controls_can_fail.py`` asserts exactly that.
    """
    if slot_a == slot_b:
        raise HookError("a sham needs two distinct slots to perturb")
    signs = [0.0] * n_spans
    signs[slot_a] = -1.0
    signs[slot_b] = -1.0
    return tuple(signs)


@contextmanager
def patch_project_out(
    model: Any,
    layer: int,
    spans: Sequence[Span],
    direction: Any,
    scale: float = 1.0,
) -> Iterator[None]:
    """REMOVE the component along ``direction`` from every token of each span.

    This is the NECESSITY intervention and it is deliberately a separate function from
    ``patch_directional`` rather than a mode inside it, so that the additive path that
    produced every existing result in this experiment is not touched. The additive path
    tests the sufficiency of a direction; this one tests whether the model uses it.

    For every position ``t`` in every span::

        h[t] <- h[t] - scale * (h[t] . u) * u,     u = direction / ||direction||

    Note that projection removal is INVARIANT to the norm of ``direction``, because the
    direction is normalised here. A norm matched random control is therefore not a
    control at all in this mode; the control that means something is a random
    DIRECTION. The caller is responsible for saying so.

    The projection is computed in float32 and cast back, because a bf16 dot product over
    3584 dimensions loses enough precision that the residual component along ``u`` after
    removal is not reliably near zero, and this experiment family has already been bitten
    once by bf16 logit quantisation.
    """
    import torch

    stack = decoder_layers(model)
    if not spans:
        raise HookError("no spans to project out of")
    if float(scale) == 0.0:
        raise HookError(
            "scale is zero, so this removal is a no-op. A no-op dressed as an "
            "intervention is exactly the defect class that must not ship."
        )

    unit = direction.detach().float()
    norm = float(torch.linalg.vector_norm(unit))
    if norm == 0.0:
        raise HookError("cannot project out a zero direction")
    unit = unit / norm

    def hook(_module, _args, output):
        tensor = _output_tensor(output)
        tensor = tensor.clone()
        u = unit.to(device=tensor.device, dtype=torch.float32)
        for span in spans:
            block = tensor[0, span.start : span.stop, :].float()
            coefficient = block @ u
            block = block - float(scale) * coefficient.unsqueeze(-1) * u
            tensor[0, span.start : span.stop, :] = block.to(tensor.dtype)
        return _rewrap(output, tensor)

    handle = stack[layer].register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


@contextmanager
def patch_project_out_subspace(
    model: Any,
    layer: int,
    spans: Sequence[Span],
    basis: Any,
    scale: float = 1.0,
    record: Optional[Dict[str, Any]] = None,
) -> Iterator[None]:
    """REMOVE the component in the span of ``basis`` from every token of each span.

    The rank k generalisation of :func:`patch_project_out`. ``basis`` is a ``[k, d]``
    matrix whose rows MUST be orthonormal; it is checked here rather than trusted,
    because a non orthonormal basis silently makes the removal something other than a
    projection and the resulting numbers would still look plausible.

    For every position ``t`` in every span::

        h[t] <- h[t] - scale * B^T (B h[t])

    which at ``k = 1`` is exactly the rank one removal, and at ``scale = 1.0`` is the
    orthogonal projection onto the complement of the span of ``basis``.

    ``patch_project_out`` IS NOT CALLED AND IS NOT MODIFIED. Removing k directions one
    after another with k separate hooks would also be correct arithmetic, but it would
    put the rank one path inside the rank k path, and the rank one result is published.
    The two live side by side instead.

    ``record``, when given, is filled with the removal-landed diagnostics: the component
    along each basis row before and after, the residual stream norm before and after, and
    the fraction of the span's total activation energy the removal deleted. A removal
    that did not land is not evidence of anything, so the instrument is part of the tool.
    """
    import torch

    stack = decoder_layers(model)
    if not spans:
        raise HookError("no spans to project out of")
    if float(scale) == 0.0:
        raise HookError(
            "scale is zero, so this removal is a no-op. A no-op dressed as an "
            "intervention is exactly the defect class that must not ship."
        )

    B = basis.detach().float()
    if B.ndim != 2:
        raise HookError(f"basis must be [k, d], got {tuple(B.shape)}")
    k = int(B.shape[0])
    if k < 1:
        raise HookError("an empty basis removes nothing")
    gram = B @ B.transpose(0, 1)
    if not torch.allclose(gram, torch.eye(k, dtype=gram.dtype), atol=1e-4):
        worst = float((gram - torch.eye(k, dtype=gram.dtype)).abs().max())
        raise HookError(
            f"the basis is not orthonormal: the worst entry of B B^T minus the identity "
            f"is {worst:.6g}. Projecting with it would not be a projection."
        )

    def hook(_module, _args, output):
        tensor = _output_tensor(output)
        tensor = tensor.clone()
        Bd = B.to(device=tensor.device, dtype=torch.float32)
        for index, span in enumerate(spans):
            block = tensor[0, span.start : span.stop, :].float()
            coefficients = block @ Bd.transpose(0, 1)          # [n_tokens, k]
            patched = block - float(scale) * (coefficients @ Bd)
            if record is not None:
                after = patched @ Bd.transpose(0, 1)
                record.setdefault("spans", []).append(
                    {
                        "span": [int(span.start), int(span.stop)],
                        "n_tokens": int(block.shape[0]),
                        "k": k,
                        "coefficient_absmax_before": float(coefficients.abs().max()),
                        "coefficient_mean_abs_before": float(coefficients.abs().mean()),
                        "coefficient_absmax_after": float(after.abs().max()),
                        "norm_mean_before": float(block.norm(dim=-1).mean()),
                        "norm_mean_after": float(patched.norm(dim=-1).mean()),
                        "removed_energy_fraction": float(
                            ((block - patched) ** 2).sum() / (block ** 2).sum()
                        ),
                    }
                )
            tensor[0, span.start : span.stop, :] = patched.to(tensor.dtype)
        return _rewrap(output, tensor)

    handle = stack[layer].register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


@contextmanager
def patch_swap(
    model: Any,
    layer: int,
    spans: Sequence[Span],
    direction: Any,
    alpha: float,
    slot_a: int = 0,
    slot_b: int = 1,
) -> Iterator[None]:
    """``h[slot_a] -= alpha*direction ; h[slot_b] += alpha*direction`` at ``layer``."""
    with patch_directional(
        model, layer, spans, direction, alpha, swap_signs(len(spans), slot_a, slot_b)
    ):
        yield


@contextmanager
def patch_overwrite(
    model: Any,
    layer: int,
    spans: Sequence[Span],
    donor_states: Sequence[Any],
) -> Iterator[None]:
    """Overwrite both image spans with the donor run's states at the same positions.

    This is the CONTENT upper bound. The donor is the order-swapped run, so the
    overwrite installs the other order's image activations at the same token
    positions. If this does not flip the answer, the image spans are not causally
    load bearing at this layer and no null from the index swap at this layer means
    anything.
    """
    stack = decoder_layers(model)
    if len(spans) != len(donor_states):
        raise HookError(
            f"{len(spans)} spans but {len(donor_states)} donor blocks"
        )
    for span, block in zip(spans, donor_states):
        if block.shape[0] != len(span):
            raise HookError(
                f"donor block of {block.shape[0]} tokens does not fit a span of "
                f"{len(span)}. The two runs do not have the same image geometry, so "
                "the overwrite would be scored at the wrong positions."
            )

    def hook(_module, _args, output):
        tensor = _output_tensor(output)
        tensor = tensor.clone()
        for span, block in zip(spans, donor_states):
            tensor[0, span.start : span.stop, :] = block.to(
                device=tensor.device, dtype=tensor.dtype
            )
        return _rewrap(output, tensor)

    handle = stack[layer].register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()


def matched_random_direction(direction: Any, seed: int) -> Any:
    """A random vector with EXACTLY the norm of ``direction``.

    The control this feeds is capable of failing. The exact input that makes it fail:
    pass the fitted index direction itself in place of the random draw, and the
    control must then flip at the same rate as the index condition.
    ``tests/test_controls_can_fail.py`` does exactly that.

    The draw is seeded per cell and the seed is recorded, so the control is
    reproducible and so a lucky draw cannot be quietly re-rolled.
    """
    import torch

    generator = torch.Generator(device="cpu").manual_seed(int(seed))
    sample = torch.randn(
        direction.shape, generator=generator, dtype=torch.float32, device="cpu"
    )
    norm = float(torch.linalg.vector_norm(sample))
    if norm == 0.0:
        raise HookError("random draw had zero norm")
    target = float(torch.linalg.vector_norm(direction.detach().float().cpu()))
    return (sample / norm * target).to(direction.dtype)


def matched_random_subspace(basis: Any, seed: int) -> Any:
    """A random ORTHONORMAL basis of the same shape as ``basis``.

    The control for a rank k removal. Removing k arbitrary directions from a residual
    stream removes real energy all by itself, so without this arm a degradation at
    k = 16 would prove nothing at all. It is drawn from a per cell seeded generator
    exactly the way :func:`matched_random_direction` is, and the seed is recorded.

    Norm matching is not available and is not meaningful here: a projection is invariant
    to the scale of its basis rows, which must be unit anyway. This is a matched
    DIMENSION control. The caller is responsible for saying so.
    """
    import torch

    shape = tuple(basis.shape)
    if len(shape) != 2:
        raise HookError(f"basis must be [k, d], got {shape}")
    k, width = int(shape[0]), int(shape[1])
    if k > width:
        raise HookError(f"cannot draw {k} orthonormal directions in {width} dimensions")
    generator = torch.Generator(device="cpu").manual_seed(int(seed))
    sample = torch.randn((width, k), generator=generator, dtype=torch.float64, device="cpu")
    q, r = torch.linalg.qr(sample, mode="reduced")
    # Fix the sign convention so the draw is a deterministic function of the seed and
    # not of the LAPACK build's arbitrary choice of sign for each column.
    q = q * torch.sign(torch.diagonal(r)).unsqueeze(0)
    if int(torch.linalg.matrix_rank(q).item()) < k:
        raise HookError("the random draw was rank deficient")
    return q.transpose(0, 1).contiguous().to(dtype=torch.float32)


# --------------------------------------------------------------------------- #
# SUBLAYER GRANULARITY.
#
# Everything above this line is untouched. These are new functions on a new path,
# because the layer-level path produced every published number in this experiment and
# a refactor that routes it through new code is a silent way to change it.
#
# WHAT THE INSTALLED TRANSFORMERS ACTUALLY DOES, read and not assumed
# (transformers 4.57.6, Qwen2VLDecoderLayer.forward):
#
#     residual = hidden_states
#     hidden_states = self.input_layernorm(hidden_states)
#     hidden_states, self_attn_weights = self.self_attn(...)   # <- 2-TUPLE
#     hidden_states = residual + hidden_states                 # (i)
#     residual = hidden_states
#     hidden_states = self.post_attention_layernorm(hidden_states)
#     hidden_states = self.mlp(hidden_states)                  # <- BARE TENSOR
#     hidden_states = residual + hidden_states                 # (ii)
#     outputs = (hidden_states,)
#
# Consequences, each load bearing:
#
# * self_attn returns a tuple whose FIRST element is consumed at (i), and mlp returns a
#   bare tensor consumed at (ii). _output_tensor / _rewrap already handle both, so the
#   existing patch arithmetic transfers with no change of shape: [1, T, d] at every site.
#
# * THE IDENTITY THAT DECIDES THIS DESIGN. By (ii) the layer output IS residual + mlp
#   output, so adding a fixed vector v to the MLP OUTPUT is EXACTLY adding v to the LAYER
#   OUTPUT. An "MLP-only" arm driven by the layer-fitted vector is therefore not a
#   decomposition; it is the whole-layer arm renamed, and it CANNOT return a different
#   number. That is the control-that-cannot-fail this route invites. It is handled by
#   using it only as a WIRING CHECK (tests/test_sublayer.py asserts bit equality, the one
#   outcome that can validate it) and by driving the reported MLP arm with a vector
#   estimated AT THE MLP OUTPUT instead.
#
# * The attention site is genuinely distinct: a perturbation there passes through
#   post_attention_layernorm and the MLP nonlinearity before it reaches the layer output.
#
# NORM MISMATCH. An attention output and an MLP output do not have the residual stream's
# norm scale, so a direction fitted on the residual stream can be badly scaled at either
# site, and a badly scaled arm is an arm that cannot fail (too large and everything flips,
# too small and the null is an artefact of the scale). capture_span_means_at therefore
# reports, alongside the means, the MEAN PER-TOKEN NORM at that exact site, so the caller
# can fit the direction in the space it will be injected into and can report the relative
# injection scale rather than assuming the alpha grid is comparable across sites.
# --------------------------------------------------------------------------- #

#: The three hook sites inside one decoder layer.
SUBLAYER_SITES: Tuple[str, ...] = ("layer", "attn", "mlp")

#: Site name -> the attribute on the decoder layer module. "layer" is the block itself.
SITE_ATTRIBUTE: Dict[str, Optional[str]] = {
    "layer": None,
    "attn": "self_attn",
    "mlp": "mlp",
}


def sublayer_module(model: Any, layer: int, site: str) -> Any:
    """The module to hook for ``site`` inside decoder layer ``layer``.

    Raises rather than falling back to the whole layer if the sublayer is missing. A
    silent fallback would make an "attention-only" arm secretly report the whole-layer
    number, which is the exact defect this route is most likely to produce.
    """
    if site not in SITE_ATTRIBUTE:
        raise HookError(
            f"unknown sublayer site {site!r}; expected one of {SUBLAYER_SITES}"
        )
    stack = decoder_layers(model)
    if layer < 0 or layer >= len(stack):
        raise HookError(f"layer {layer} does not exist; the stack has {len(stack)}")
    block = stack[layer]
    attribute = SITE_ATTRIBUTE[site]
    if attribute is None:
        return block
    module = getattr(block, attribute, None)
    if module is None:
        raise HookError(
            f"decoder layer {layer} has no attribute {attribute!r}, so the {site!r} "
            "site does not exist on this architecture. Print the module tree and add "
            "the real name rather than silently hooking the whole layer, which would "
            "report the whole-layer number under a sublayer's name."
        )
    return module


@contextmanager
def capture_span_means_at(
    model: Any, layers: Sequence[int], spans: Sequence[Span], site: str = "layer"
) -> Iterator[Dict[int, Dict[str, Any]]]:
    """Capture, per layer, the span means AND the mean per-token norm AT ``site``.

    Yields ``layer -> {"means": [mean over span 0, mean over span 1],
    "token_norm_mean": float, "site": site}``.

    The per-token norm is not decoration. It is the denominator of the relative
    injection scale, and without it an arm at one site cannot be compared to an arm at
    another at anything but a nominal alpha.
    """
    import torch

    store: Dict[int, Dict[str, Any]] = {}
    handles = []

    def make(layer_index: int):
        def hook(_module, _args, output):
            tensor = _output_tensor(output)
            blocks = [
                tensor[0, span.start : span.stop, :].detach().float()
                for span in spans
            ]
            store[layer_index] = {
                "site": site,
                "means": [block.mean(dim=0) for block in blocks],
                "token_norm_mean": float(
                    torch.cat([block.norm(dim=-1) for block in blocks]).mean()
                ),
            }
            return output

        return hook

    try:
        for layer_index in layers:
            handles.append(
                sublayer_module(model, layer_index, site).register_forward_hook(
                    make(layer_index)
                )
            )
        yield store
    finally:
        for handle in handles:
            handle.remove()


@contextmanager
def patch_directional_at(
    model: Any,
    layer: int,
    spans: Sequence[Span],
    direction: Any,
    alpha: float,
    signs: Sequence[float],
    site: str = "layer",
    record: Optional[Dict[str, Any]] = None,
) -> Iterator[None]:
    """``patch_directional`` at a chosen SUBLAYER output rather than the layer output.

    Deliberately a separate function rather than a ``site`` argument added to
    ``patch_directional``: that function is on the path of every published number here,
    and the safest edit to it is no edit at all. At ``site="layer"`` this reproduces it
    exactly, which ``tests/test_sublayer.py`` asserts bit for bit.

    ``record``, when supplied, is filled with the HOOK-LANDED diagnostic: the mean
    per-token norm of the patched spans before and after, and the max absolute change.
    A hook that fails to land returns a clean flip rate of 0.0000 that reads as an
    honest null, so the instrument that distinguishes the two ships with the tool.
    """
    import torch

    module = sublayer_module(model, layer, site)
    if len(signs) != len(spans):
        raise HookError(f"{len(spans)} spans but {len(signs)} signs")
    if all(float(sign) == 0.0 for sign in signs):
        raise HookError(
            "every sign is zero, so this patch is a no-op. A no-op dressed as an "
            "intervention is exactly the defect class that must not ship."
        )

    def hook(_module, _args, output):
        tensor = _output_tensor(output)
        before = tensor
        tensor = tensor.clone()
        vector = direction.to(device=tensor.device, dtype=tensor.dtype) * float(alpha)
        for span, sign in zip(spans, signs):
            if float(sign) == 0.0:
                continue
            tensor[0, span.start : span.stop, :] += vector * float(sign)
        if record is not None:
            deltas = []
            injected = []
            norms_before = []
            norms_after = []
            for span, sign in zip(spans, signs):
                a = before[0, span.start : span.stop, :].float()
                b = tensor[0, span.start : span.stop, :].float()
                deltas.append(float((b - a).abs().max()))
                norms_before.append(float(a.norm(dim=-1).mean()))
                norms_after.append(float(b.norm(dim=-1).mean()))
                if float(sign) != 0.0:
                    injected.append(float((b - a).norm(dim=-1).mean()))
            record.update({
                "site": site,
                "layer": int(layer),
                "landed": max(deltas) > 0.0,
                "max_abs_change": max(deltas),
                # MEASURED, not asserted: the mean per-token norm of what was actually
                # added. It must equal alpha * ||direction||, and the norm-handling test
                # checks it against that rather than trusting the arithmetic above.
                "injected_norm_mean": (
                    sum(injected) / len(injected) if injected else 0.0
                ),
                "token_norm_mean_before": sum(norms_before) / len(norms_before),
                "token_norm_mean_after": sum(norms_after) / len(norms_after),
            })
        return _rewrap(output, tensor)

    handle = module.register_forward_hook(hook)
    try:
        yield
    finally:
        handle.remove()
