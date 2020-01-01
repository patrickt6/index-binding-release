"""Span location and the token-count assertion on the anyres family.

The span indices are the load-bearing quantity in this experiment. On a synthetic
tokenisation the locator is checked against hand-counted indices; on the real
processor the derived count is checked against the realised ``input_ids``; and in
both places the assertion is shown FIRING, because a check that has never been seen to
fail is not a check.

This family adds a failure the other two do not have. Its canonical template puts
NOTHING between consecutive ``<image>`` placeholders, so with no filler the two image
token runs are one run and ``image_spans`` refuses the encode. That refusal is tested
on real ids from the real processor, because it is the thing the caller will hit
first on the card if the driver is run unchanged.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from idxbind import models as families
from idxbind.models import FamilyError
from idxbind.models.llava_onevision import CANVAS_ATTR
from idxbind.spans import SpanError, image_spans

IMAGE_ID = 151646
#: Measured on the real processor at the project canvas of 448. Written
#: here as a TEST EXPECTATION only. The adapter derives it and never hardcodes it.
TOKENS_AT_448 = 3699
#: The same processor at 384 or below, where select_best_resolution picks the 384 by
#: 384 pinpoint instead of the 768 by 768 one. Present so that the resolution
#: dependence is asserted rather than described.
TOKENS_AT_384 = 1485

SETDIR = Path(__file__).resolve().parents[1] / "out" / "sets" / "distinct-60"
NEUTRAL_FILLER = "the process remains under review"


@pytest.fixture()
def ov_active():
    families.set_active("llava_onevision", tokens_per_image=4)
    yield families.active()
    families.reset_active()


def _synthetic(n_images: int, per_image: int, gap: int = 2, head: int = 5):
    """``head`` text tokens, then image runs separated by ``gap`` text tokens."""
    ids = list(range(1, head + 1))
    starts = []
    for i in range(n_images):
        if i:
            ids.extend([7] * gap)
        starts.append(len(ids))
        ids.extend([IMAGE_ID] * per_image)
    ids.extend([9, 9, 9])
    return ids, starts


def test_spans_are_located_on_a_synthetic_tokenisation(ov_active):
    ids, starts = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert [s.as_tuple() for s in spans] == [
        (starts[0], starts[0] + 4),
        (starts[1], starts[1] + 4),
    ]


def test_spans_are_located_at_three_images(ov_active):
    ids, starts = _synthetic(3, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=3)
    assert [s.start for s in spans] == starts


def test_the_caller_pinned_count_is_replaced_by_the_derived_one(ov_active):
    """The Qwen canvas number 256 must not be what this family is asserted against."""
    ids, _ = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 256, n_images=2)
    assert [len(s) for s in spans] == [4, 4]


def test_the_count_assertion_fires_when_violated(ov_active):
    ids = list(range(1, 6)) + [IMAGE_ID] * 3 + [7, 7] + [IMAGE_ID] * 4 + [9]
    with pytest.raises(SpanError) as error:
        image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert "[3, 4]" in str(error.value)


def test_a_merged_run_is_refused(ov_active):
    """On THIS family a merged run is what the canonical template actually produces."""
    ids = [1, 2] + [IMAGE_ID] * 8 + [9]
    with pytest.raises(SpanError, match="expected 2"):
        image_spans(ids, IMAGE_ID, 4, n_images=2)


def test_the_llava15_placeholder_id_finds_nothing(ov_active):
    """Same literal ``<image>``, different id. This is the trap, made explicit."""
    ids, _ = _synthetic(2, 4)
    with pytest.raises(SpanError, match="found 0 image-pad runs"):
        image_spans(ids, 32000, 4, n_images=2)   # LLaVA 1.5's id


# --------------------------------------------------------------------------- #
# the real processor
# --------------------------------------------------------------------------- #


def test_tokens_per_image_is_derived_from_the_real_processor(llava_ov_processor):
    family = families.get_family("llava_onevision")
    family.pin_processor(llava_ov_processor, 448)
    assert family.tokens_per_image(llava_ov_processor) == TOKENS_AT_448


def test_the_derived_count_moves_with_the_canvas(llava_ov_processor):
    """The anyres property itself. A hardcoded 3699 would pass the test above."""
    family = families.get_family("llava_onevision")
    try:
        family.pin_processor(llava_ov_processor, 384)
        assert family.tokens_per_image(llava_ov_processor) == TOKENS_AT_384
        family.pin_processor(llava_ov_processor, 448)
        assert family.tokens_per_image(llava_ov_processor) == TOKENS_AT_448
    finally:
        family.pin_processor(llava_ov_processor, 448)


def test_tokens_per_image_refuses_an_unpinned_processor(llava_ov_processor):
    """Without a canvas the count is not a property of the model and must not be guessed."""
    family = families.get_family("llava_onevision")
    saved = getattr(llava_ov_processor, CANVAS_ATTR, None)
    try:
        if hasattr(llava_ov_processor, CANVAS_ATTR):
            delattr(llava_ov_processor, CANVAS_ATTR)
        with pytest.raises(FamilyError, match="has not been pinned to a canvas"):
            family.tokens_per_image(llava_ov_processor)
    finally:
        if saved is not None:
            setattr(llava_ov_processor, CANVAS_ATTR, saved)


def _real_images(n=2):
    from PIL import Image

    root = SETDIR / "images"
    files = sorted(root.glob("idx-0000-*_img*.png"))
    if len(files) < n:
        pytest.skip("the distinct-60 stimulus set is not present on this box")
    return [Image.open(path).convert("RGB") for path in files[:n]]


def test_two_real_images_with_a_mid_filler_produce_two_separable_spans(
    llava_ov_processor,
):
    """CRITERION ONE, checked rather than assumed. No weights are loaded."""
    images = _real_images(2)
    family = families.get_family("llava_onevision")
    family.pin_processor(llava_ov_processor, 448)
    tokens = family.tokens_per_image(llava_ov_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        text = family.build_prompt_text("Q?", n_images=2, filler_mid=NEUTRAL_FILLER)
        inputs = llava_ov_processor(text=[text], images=images, return_tensors="pt")
        # the caller's Qwen canvas number 256 is passed on purpose: the replacement
        # by the derived count is the thing under test
        spans = image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
        assert [len(span) for span in spans] == [tokens, tokens]
        assert spans[0].stop < spans[1].start, "the two image spans are not separable"
    finally:
        families.reset_active()


def test_the_canonical_no_filler_prompt_merges_the_two_spans_and_is_refused(
    llava_ov_processor,
):
    """The blocking fact for a Part A run on this family, on real ids.

    This is not a defect in the adapter. The canonical template emits
    ``<image><image>`` with nothing between them, the processor expands both in place,
    and the result is one contiguous run. ``image_spans`` refusing it is the harness
    working: two merged slots cannot be told apart, and a direction estimated over
    them would be meaningless. A run on this family needs a separator.
    """
    images = _real_images(2)
    family = families.get_family("llava_onevision")
    family.pin_processor(llava_ov_processor, 448)
    tokens = family.tokens_per_image(llava_ov_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        text = family.build_prompt_text("Q?", n_images=2)
        assert "<image><image>" in text
        inputs = llava_ov_processor(text=[text], images=images, return_tensors="pt")
        with pytest.raises(SpanError) as error:
            image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
        message = str(error.value)
        assert "found 1 image-pad runs" in message
        assert str(2 * tokens) in message
    finally:
        families.reset_active()


def test_pin_processor_refuses_a_processor_with_no_geometry():
    family = families.get_family("llava_onevision")
    with pytest.raises(FamilyError, match="no image_processor"):
        family.pin_processor(object(), 448)


def test_pin_processor_refuses_a_nonpositive_canvas(llava_ov_processor):
    family = families.get_family("llava_onevision")
    with pytest.raises(FamilyError, match="not a positive edge length"):
        family.pin_processor(llava_ov_processor, 0)


def test_pin_processor_refuses_when_resizing_is_off(llava_ov_processor):
    """Without the resize the tile grid does not follow image_grid_pinpoints."""
    family = families.get_family("llava_onevision")
    image_processor = llava_ov_processor.image_processor
    original = image_processor.do_resize
    try:
        image_processor.do_resize = False
        with pytest.raises(FamilyError, match="resizing is off"):
            family.pin_processor(llava_ov_processor, 448)
    finally:
        image_processor.do_resize = original


def test_pin_processor_refuses_a_processor_with_no_grid_pinpoints(llava_ov_processor):
    family = families.get_family("llava_onevision")
    image_processor = llava_ov_processor.image_processor
    original = image_processor.image_grid_pinpoints
    try:
        image_processor.image_grid_pinpoints = []
        with pytest.raises(FamilyError, match="no image_grid_pinpoints"):
            family.pin_processor(llava_ov_processor, 448)
    finally:
        image_processor.image_grid_pinpoints = original


def test_the_qwen_pinning_is_never_applied_to_this_family(llava_ov_processor):
    """A pixel BUDGET written into a 384 tile edge would ask for 200704 pixels."""
    family = families.get_family("llava_onevision")
    image_processor = llava_ov_processor.image_processor
    before = dict(image_processor.size)
    before_min = getattr(image_processor, "min_pixels", None)
    before_max = getattr(image_processor, "max_pixels", None)
    family.pin_processor(llava_ov_processor, 448)
    assert dict(image_processor.size) == before
    assert getattr(image_processor, "min_pixels", None) == before_min
    assert getattr(image_processor, "max_pixels", None) == before_max
    assert getattr(llava_ov_processor, CANVAS_ATTR) == 448
