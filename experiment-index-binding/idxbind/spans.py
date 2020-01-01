"""Locate the two image token spans, and assert the token count per image.

Everything downstream, the direction estimate, the patch, the content upper bound,
depends on these two index ranges being right. They are therefore derived from the
REALISED ``input_ids`` by counting image pad tokens, never from an assumed layout,
and the count is asserted against the pinned expectation on every single call.

The exact input that makes the assertion fail: an image whose pixel size was not
pinned, so the processor emits a different number of pad tokens. Pass a 224 pixel
image into a run pinned at 448 and ``image_spans`` raises.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Optional, Sequence, Tuple

__all__ = ["Span", "SpanError", "find_runs", "image_spans", "pin_processor"]


class SpanError(RuntimeError):
    """The image spans in this prompt are not what the design says they are."""


@dataclass(frozen=True)
class Span:
    """Half-open token range ``[start, stop)``."""

    start: int
    stop: int

    def __len__(self) -> int:
        return self.stop - self.start

    def as_tuple(self) -> Tuple[int, int]:
        return (self.start, self.stop)


def find_runs(ids: Sequence[int], target: int) -> List[Span]:
    """Every maximal contiguous run of ``target`` in ``ids``."""
    runs: List[Span] = []
    start: Optional[int] = None
    for i, value in enumerate(ids):
        if int(value) == target:
            if start is None:
                start = i
        elif start is not None:
            runs.append(Span(start, i))
            start = None
    if start is not None:
        runs.append(Span(start, len(ids)))
    return runs


def image_spans(
    input_ids: Any,
    image_pad_id: int,
    expected_tokens_per_image: int,
    n_images: int = 2,
) -> List[Span]:
    """The image token spans, in presentation order, with the count asserted.

    Args:
        input_ids: a 1-D or (1, L) tensor or sequence of token ids.
        image_pad_id: the id of ``<|image_pad|>`` under the running tokeniser.
        expected_tokens_per_image: the pinned count. For a 448 pixel square under
            Qwen2-VL that is 256.
        n_images: how many spans there must be.

    Raises:
        SpanError: on the wrong number of spans, or on any span whose length is not
            the pinned count. Both are silent-corruption failures otherwise: a run
            with 250 tokens in one image and 256 in the other would still produce a
            plausible looking flip rate.

    For a model family whose token count per image is a property of the model rather
    than of the fixed canvas, the pinned expectation is replaced with the count
    derived from that family's live processor at load time via
    ``resolve_expected_tokens``; the assertion below still executes against the
    realised ids either way.
    """
    from .models import resolve_expected_tokens

    expected_tokens_per_image = resolve_expected_tokens(expected_tokens_per_image)
    ids = input_ids
    if hasattr(ids, "tolist"):
        ids = ids.tolist()
    if ids and isinstance(ids[0], (list, tuple)):
        if len(ids) != 1:
            raise SpanError(f"expected a batch of 1, got {len(ids)}")
        ids = ids[0]
    runs = find_runs([int(v) for v in ids], int(image_pad_id))
    if len(runs) != n_images:
        raise SpanError(
            f"found {len(runs)} image-pad runs, expected {n_images}. Lengths were "
            f"{[len(r) for r in runs]}. Either the prompt did not contain two image "
            "placeholders, or two images were merged into one span."
        )
    bad = [len(r) for r in runs if len(r) != expected_tokens_per_image]
    if bad:
        raise SpanError(
            f"image token counts {[len(r) for r in runs]} do not all equal the pinned "
            f"{expected_tokens_per_image}. The image size is not pinned, so the two "
            "slots are not comparable and no direction estimated over them means "
            "anything."
        )
    return runs


def pin_processor(processor: Any, canvas: int) -> Any:
    """Force ``min_pixels == max_pixels`` so the token count per image is fixed.

    Qwen2-VL's image processor resizes to a dynamic number of patches unless the
    pixel budget is pinned. Setting both bounds to ``canvas * canvas`` makes the
    realised grid deterministic. This is belt and braces: ``image_spans`` asserts the
    realised count anyway, and the assertion is the thing that must be trusted.

    The pinning itself is family specific and is delegated to the active adapter.
    The Qwen2-VL adapter holds the body described above. LLaVA 1.5 must NOT be
    pinned this way, because its ``size`` is a shortest edge in pixels and a
    Qwen-style pixel budget written into it asks for an edge of ``canvas * canvas``
    pixels; its adapter validates the fixed 336 crop instead.
    """
    from .models import FamilyError, active

    try:
        return active().pin_processor(processor, canvas)
    except FamilyError as error:
        raise SpanError(str(error)) from error
