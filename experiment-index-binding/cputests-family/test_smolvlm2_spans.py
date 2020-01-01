"""Span location and the token-count assertion on the pixel-shuffle family.

The span indices are the load-bearing quantity in this experiment. On a synthetic
tokenisation the locator is checked against hand-counted indices; on the real
processor the derived count is checked against the realised ``input_ids``; and in both
places the assertion is shown FIRING, because a check that has never been seen to fail
is not a check.

TWO FACTS ABOUT THIS FAMILY THAT THE TESTS BELOW ESTABLISH ON REAL IDS.

* THE TILING TRAP. The shipped SmolVLM2 processor has ``do_image_splitting=True``: it
  resizes each image so its longest edge is 1536, cuts it into a 4 by 4 grid of 384
  pixel tiles, and expands every tile plus a global view into its own run of image
  tokens. A two image prompt then realises 34 runs, not 2, and ``image_spans`` refuses
  it. ``pin_processor`` switches the tiling off, which is what makes one picture equal
  one run. This is checked here on real ids in BOTH directions.

* NO MERGED SPAN HAZARD, unlike LLaVA-OneVision. The canonical template does put the
  two ``<image>`` placeholders adjacent, but the processor fences each expansion with
  ``<fake_token_around_image>`` and ``<global-img>``, so the NO-FILLER canonical prompt
  still gives two separable runs. That is asserted on real ids below, because it is
  the difference between this family being runnable as pre-registered and needing a
  separator decision from a human.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from idxbind import models as families
from idxbind.models import FamilyError
from idxbind.spans import SpanError, image_spans

IMAGE_ID = 49190
#: Measured on the real processor with tiling off. Written here as a
#: TEST EXPECTATION only. The adapter derives it and never hardcodes it.
TOKENS_PER_IMAGE = 81
#: Runs per picture when the shipped tiling is left ON: sixteen tiles plus one global
#: view. Measured, not computed.
RUNS_PER_IMAGE_WHEN_SPLIT = 17

SETDIR = Path(__file__).resolve().parents[1] / "out" / "sets" / "distinct-60"
NEUTRAL_FILLER = "the process remains under review"


@pytest.fixture()
def smol_active():
    families.set_active("smolvlm2", tokens_per_image=4)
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


def test_spans_are_located_on_a_synthetic_tokenisation(smol_active):
    ids, starts = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert [s.as_tuple() for s in spans] == [
        (starts[0], starts[0] + 4),
        (starts[1], starts[1] + 4),
    ]


def test_spans_are_located_at_three_images(smol_active):
    ids, starts = _synthetic(3, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=3)
    assert [s.start for s in spans] == starts


def test_the_caller_pinned_count_is_replaced_by_the_derived_one(smol_active):
    """The Qwen canvas number 256 must not be what this family is asserted against."""
    ids, _ = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 256, n_images=2)
    assert [len(s) for s in spans] == [4, 4]


def test_the_count_assertion_fires_when_violated(smol_active):
    ids = list(range(1, 6)) + [IMAGE_ID] * 3 + [7, 7] + [IMAGE_ID] * 4 + [9]
    with pytest.raises(SpanError) as error:
        image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert "[3, 4]" in str(error.value)


def test_a_merged_run_is_refused(smol_active):
    ids = [1, 2] + [IMAGE_ID] * 8 + [9]
    with pytest.raises(SpanError, match="expected 2"):
        image_spans(ids, IMAGE_ID, 4, n_images=2)


def test_another_familys_placeholder_id_finds_nothing(smol_active):
    """Three families share the literal ``<image>``. This is the trap, made explicit."""
    ids, _ = _synthetic(2, 4)
    for foreign in (32000, 151646):   # LLaVA 1.5, LLaVA-OneVision
        with pytest.raises(SpanError, match="found 0 image-pad runs"):
            image_spans(ids, foreign, 4, n_images=2)


# --------------------------------------------------------------------------- #
# the real processor
# --------------------------------------------------------------------------- #


def test_tokens_per_image_is_derived_from_the_real_processor(smolvlm2_processor):
    family = families.get_family("smolvlm2")
    family.pin_processor(smolvlm2_processor, 448)
    assert family.tokens_per_image(smolvlm2_processor) == TOKENS_PER_IMAGE


def test_tokens_per_image_refuses_a_processor_whose_tiling_is_still_on(
    smolvlm2_processor,
):
    """The shipped default. Without pinning the per-picture total is 17 times this."""
    family = families.get_family("smolvlm2")
    assert smolvlm2_processor.image_processor.do_image_splitting is True
    with pytest.raises(FamilyError, match="image splitting is still on"):
        family.tokens_per_image(smolvlm2_processor)


def test_pin_processor_turns_the_tiling_off_and_touches_nothing_else(
    smolvlm2_processor,
):
    """A Qwen style pixel budget is never written; only the tiling flag moves."""
    family = families.get_family("smolvlm2")
    image_processor = smolvlm2_processor.image_processor
    before_size = dict(image_processor.size)
    before_max = dict(image_processor.max_image_size)
    family.pin_processor(smolvlm2_processor, 448)
    assert image_processor.do_image_splitting is False
    assert dict(image_processor.size) == before_size
    assert dict(image_processor.max_image_size) == before_max
    assert getattr(image_processor, "min_pixels", None) is None
    assert getattr(image_processor, "max_pixels", None) is None


def test_pin_processor_refuses_a_processor_with_no_geometry():
    family = families.get_family("smolvlm2")
    with pytest.raises(FamilyError, match="no image_processor"):
        family.pin_processor(object(), 448)


def test_pin_processor_refuses_a_nonpositive_canvas(smolvlm2_processor):
    family = families.get_family("smolvlm2")
    with pytest.raises(FamilyError, match="not a positive edge length"):
        family.pin_processor(smolvlm2_processor, 0)


def test_pin_processor_refuses_when_resizing_is_off(smolvlm2_processor):
    family = families.get_family("smolvlm2")
    image_processor = smolvlm2_processor.image_processor
    original = image_processor.do_resize
    try:
        image_processor.do_resize = False
        with pytest.raises(FamilyError, match="resizing is off"):
            family.pin_processor(smolvlm2_processor, 448)
    finally:
        image_processor.do_resize = original


def test_pin_processor_refuses_a_processor_with_no_max_image_size(smolvlm2_processor):
    family = families.get_family("smolvlm2")
    image_processor = smolvlm2_processor.image_processor
    original = image_processor.max_image_size
    try:
        image_processor.max_image_size = None
        with pytest.raises(FamilyError, match="no max_image_size longest_edge"):
            family.pin_processor(smolvlm2_processor, 448)
    finally:
        image_processor.max_image_size = original


def _real_images(n=2):
    from PIL import Image

    root = SETDIR / "images"
    files = sorted(root.glob("idx-0000-*_img*.png"))
    if len(files) < n:
        pytest.skip("the distinct-60 stimulus set is not present on this box")
    return [Image.open(path).convert("RGB") for path in files[:n]]


def _encode(processor, text, images):
    return processor(text=[text], images=list(images), return_tensors="pt")


def test_the_canonical_no_filler_prompt_gives_two_separable_spans(smolvlm2_processor):
    """THE HEADLINE DIFFERENCE FROM LLAVA-ONEVISION, checked on real ids.

    The two placeholders are adjacent in the canonical template, yet the realised ids
    carry two separate runs, because the processor fences each expansion with
    ``<fake_token_around_image>`` and ``<global-img>``. No separator is required on
    this family and no pre-registration decision is owed.
    """
    images = _real_images(2)
    family = families.get_family("smolvlm2")
    family.pin_processor(smolvlm2_processor, 448)
    tokens = family.tokens_per_image(smolvlm2_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        text = family.build_prompt_text("Q?", n_images=2)
        assert "<image><image>" in text
        inputs = _encode(smolvlm2_processor, text, images)
        # the caller's Qwen canvas number 256 is passed on purpose: the replacement by
        # the derived count is part of what is under test
        spans = image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
        assert [len(span) for span in spans] == [tokens, tokens]
        assert spans[0].stop < spans[1].start, "the two image spans are not separable"
    finally:
        families.reset_active()


def test_a_mid_filler_also_works_and_widens_the_gap(smolvlm2_processor):
    images = _real_images(2)
    family = families.get_family("smolvlm2")
    family.pin_processor(smolvlm2_processor, 448)
    tokens = family.tokens_per_image(smolvlm2_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        plain = _encode(
            smolvlm2_processor, family.build_prompt_text("Q?", n_images=2), images
        )
        filled = _encode(
            smolvlm2_processor,
            family.build_prompt_text("Q?", n_images=2, filler_mid=NEUTRAL_FILLER),
            images,
        )
        gap_plain = image_spans(plain["input_ids"], IMAGE_ID, 256)
        gap_filled = image_spans(filled["input_ids"], IMAGE_ID, 256)
        assert [len(s) for s in gap_filled] == [tokens, tokens]
        widened = (gap_filled[1].start - gap_filled[0].stop) - (
            gap_plain[1].start - gap_plain[0].stop
        )
        assert widened > 0, "the mid filler did not land between the two image spans"
    finally:
        families.reset_active()


def test_the_shipped_tiling_shatters_each_picture_into_seventeen_runs(
    smolvlm2_processor,
):
    """The trap itself, on real ids, so it is a measurement and not a warning.

    This is what a run would hit if ``pin_processor`` were skipped or if a future
    transformers changed the default back. ``image_spans`` refuses, which is correct,
    and the refusal message names 34 runs.
    """
    from idxbind.spans import find_runs

    images = _real_images(2)
    family = families.get_family("smolvlm2")
    assert smolvlm2_processor.image_processor.do_image_splitting is True
    families.set_active(family, tokens_per_image=TOKENS_PER_IMAGE)
    try:
        text = family.build_prompt_text("Q?", n_images=2)
        inputs = _encode(smolvlm2_processor, text, images)
        runs = find_runs(inputs["input_ids"][0].tolist(), IMAGE_ID)
        assert len(runs) == 2 * RUNS_PER_IMAGE_WHEN_SPLIT
        assert {len(run) for run in runs} == {TOKENS_PER_IMAGE}
        with pytest.raises(SpanError) as error:
            image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
        assert "found 34 image-pad runs" in str(error.value)
    finally:
        families.reset_active()


def test_the_derived_count_does_not_move_with_the_canvas(smolvlm2_processor):
    """Unlike the anyres family. Asserted rather than described, on real encodes."""
    from PIL import Image

    family = families.get_family("smolvlm2")
    family.pin_processor(smolvlm2_processor, 448)
    tokens = family.tokens_per_image(smolvlm2_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        text = family.build_prompt_text("Q?", n_images=2)
        for edge in (100, 384, 448, 1200):
            images = [
                Image.new("RGB", (edge, edge), colour) for colour in ("red", "blue")
            ]
            inputs = _encode(smolvlm2_processor, text, images)
            spans = image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
            assert [len(span) for span in spans] == [tokens, tokens], edge
    finally:
        families.reset_active()
