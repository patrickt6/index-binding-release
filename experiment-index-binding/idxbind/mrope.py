"""M-RoPE position band handling, and the band swap.

Why this module exists. Qwen2-VL assigns position ids with ``get_rope_index``, which
gives every image its own contiguous band across three components, temporal, height
and width, and returns a tensor of shape ``(3, batch, seq)``. That means "which image
is this" and "where in the input is this" are the SAME signal by default, and the
filler-based position dissociation in Part B does not fully separate them: filler
moves the text and the band start, but each image keeps a band of its own and keeps
its ordinal place among the bands.

The cheap repair: change the band directly. Keep the pixels and the presentation
order fixed and EXCHANGE the position bands of
the two image spans. If the index direction follows the picture, the direction is
about the image; if it follows the band, the direction is a repackaged position
signal. Either answer is informative.

``swap_position_bands`` is a pure tensor function, so it is unit tested on CPU with
no model present. Whether the real Qwen2-VL forward honours an externally supplied
``position_ids`` of shape ``(3, B, L)`` is checked at run time by
``verify_position_ids_roundtrip``, which is the part that cannot be proven without
the card.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from .spans import Span

__all__ = [
    "MropeError",
    "rope_index",
    "swap_position_bands",
    "verify_position_ids_roundtrip",
]


class MropeError(RuntimeError):
    """The position ids are not the shape or the structure this experiment assumes."""


def rope_index(model: Any, inputs: Dict[str, Any]) -> Any:
    """The model's own ``position_ids`` for these inputs, shape ``(3, B, L)``.

    Obtained from the model rather than recomputed, so the baseline this experiment
    perturbs is exactly the baseline the model would have used.
    """
    inner = getattr(model, "model", model)
    getter = getattr(inner, "get_rope_index", None)
    if getter is None:
        getter = getattr(model, "get_rope_index", None)
    if getter is None:
        raise MropeError(
            "this model exposes no get_rope_index, so its position bands cannot be "
            "read, let alone swapped"
        )
    position_ids, _deltas = getter(
        input_ids=inputs["input_ids"],
        image_grid_thw=inputs.get("image_grid_thw"),
        video_grid_thw=inputs.get("video_grid_thw"),
        attention_mask=inputs.get("attention_mask"),
    )
    if position_ids.dim() != 3 or position_ids.shape[0] != 3:
        raise MropeError(
            f"expected position ids of shape (3, B, L), got {tuple(position_ids.shape)}"
        )
    return position_ids


def swap_position_bands(
    position_ids: Any, spans: Sequence[Span], slot_a: int = 0, slot_b: int = 1
) -> Any:
    """Exchange the position bands of two image spans. Pure, returns a new tensor.

    Requires the two spans to be the same length, which the pinned image geometry
    guarantees and ``spans.image_spans`` asserts. Raises otherwise rather than
    truncating, because a partial band exchange is a different intervention with the
    same name.
    """
    if position_ids.dim() != 3 or position_ids.shape[0] != 3:
        raise MropeError(
            f"expected position ids of shape (3, B, L), got {tuple(position_ids.shape)}"
        )
    a, b = spans[slot_a], spans[slot_b]
    if len(a) != len(b):
        raise MropeError(
            f"spans of {len(a)} and {len(b)} tokens cannot exchange bands; the image "
            "geometry is not pinned"
        )
    out = position_ids.clone()
    block_a = position_ids[:, :, a.start : a.stop].clone()
    block_b = position_ids[:, :, b.start : b.stop].clone()
    out[:, :, a.start : a.stop] = block_b
    out[:, :, b.start : b.stop] = block_a
    return out


IDENTITY_TOLERANCE = 1e-3
CORRUPTION_FLOOR = 1e-2


def verify_position_ids_roundtrip(
    runner: Any,
    prompt_text: str,
    images: Sequence[Any],
    identity_tolerance: float = IDENTITY_TOLERANCE,
    corruption_floor: float = CORRUPTION_FLOOR,
) -> Dict[str, Any]:
    """TWO SIDED gate on whether ``position_ids`` is a connected knob.

    The one-sided version of this check asked only that supplying the model's own
    unmodified position ids reproduce the unmodified forward. That condition is
    satisfied by two very different models: one that consumes the argument, and one
    that DISCARDS the argument and recomputes its own ids. The second is precisely the
    case the gate exists to catch, and it passes the one-sided version with a delta of
    exactly 0.0. A gate that reports "honoured" for a disconnected knob turns the band
    swap into a no-op whose null would then be read as "the direction is about the
    image", which is the wrong reading of a knob that was never connected.

    So the gate now has two legs and both must clear.

    * IDENTITY leg: the model's own ids must reproduce the unmodified forward to
      within ``identity_tolerance``. Fails against a model that mangles supplied ids.
    * CORRUPTION leg: deliberately corrupted ids, all zeros, must change the final
      logits by MORE than ``corruption_floor``. Fails against a model that ignores the
      argument entirely.

    Costs one extra forward, once per run. It cannot be exercised without a model, so
    it is executed at the top of the Part B driver on the card and both deltas are
    written to the artifact. ``tests/test_controls_can_fail.py`` drives it against a
    stub that honours the argument and a stub that swallows it, and asserts the gate
    separates them.
    """
    import torch

    inputs, spans = runner.encode(prompt_text, images)
    payload = runner.to_device(inputs)
    base = runner.forward(inputs)[0, -1, :].float()
    ids = rope_index(runner.model, payload)
    identity_delta = float(
        torch.max(torch.abs(base - runner.forward(inputs, position_ids=ids)[0, -1, :].float()))
    )
    corrupted_delta = float(
        torch.max(
            torch.abs(
                base
                - runner.forward(inputs, position_ids=torch.zeros_like(ids))[0, -1, :].float()
            )
        )
    )
    identity_ok = identity_delta < identity_tolerance
    corruption_ok = corrupted_delta > corruption_floor
    reasons = []
    if not identity_ok:
        reasons.append(
            f"supplying the model's own position ids changed the logits by "
            f"{identity_delta}, above the tolerance {identity_tolerance}, so the "
            "argument is reshaped or re-derived and the band swap is not the "
            "intervention it claims to be"
        )
    if not corruption_ok:
        reasons.append(
            f"zeroing every position id changed the logits by only {corrupted_delta}, "
            f"at or below the floor {corruption_floor}, so the forward IGNORES the "
            "supplied position_ids. The band swap would be a no-op and its null must "
            "never be read as evidence about image identity"
        )
    return {
        "identity_max_abs_logit_delta": identity_delta,
        "corrupted_max_abs_logit_delta": corrupted_delta,
        "identity_tolerance": identity_tolerance,
        "corruption_floor": corruption_floor,
        "identity_leg_ok": identity_ok,
        "corruption_leg_ok": corruption_ok,
        "honoured": bool(identity_ok and corruption_ok),
        "reasons": reasons,
        "n_spans": len(spans),
        "note": (
            "honoured requires BOTH legs. A model that discards position_ids scores a "
            "perfect 0.0 on the identity leg and fails the corruption leg, which is "
            "the whole point of the second forward. If honoured is false the band-swap "
            "condition is reported as NOT RUN, never as a null."
        ),
    }
