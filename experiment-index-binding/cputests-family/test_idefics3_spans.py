"""Span location and the token-count assertion on Idefics3.

Same two structural facts as SmolVLM2, RE-MEASURED on this processor rather than
inherited, because the constants all differ and a copied assumption is how a wrong
count ships without raising.

* THE TILING TRAP. The shipped ``Idefics3ImageProcessor`` has
  ``do_image_splitting=True``: it resizes each image so its longest edge is 1456, cuts
  it into a 4 by 4 grid of 364 pixel tiles, and expands every tile plus a global view
  into its own run of 169 image tokens. A two image prompt then realises 34 runs, and
  ``image_spans`` refuses it. ``pin_processor`` switches the tiling off.

* NO MERGED SPAN HAZARD. The two placeholders are adjacent in the canonical template,
  but the processor fences each expansion, and the tokens between the two runs decode
  as ``<fake_token_around_image><fake_token_around_image><global-img>``. The no-filler
  canonical prompt is runnable as it stands.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from idxbind import models as families
from idxbind.models import FamilyError
from idxbind.spans import SpanError, image_spans

IMAGE_ID = 128257
#: Measured on the real processor with tiling off. A TEST EXPECTATION
#: only; the adapter derives it and never hardcodes it.
TOKENS_PER_IMAGE = 169
RUNS_PER_IMAGE_WHEN_SPLIT = 17

SETDIR = Path(__file__).resolve().parents[1] / "out" / "sets" / "distinct-60"
NEUTRAL_FILLER = "the process remains under review"


@pytest.fixture()
def idefics_active():
    families.set_active("idefics3", tokens_per_image=4)
    yield families.active()
    families.reset_active()


def _synthetic(n_images: int, per_image: int, gap: int = 2, head: int = 5):
    ids = list(range(1, head + 1))
    starts = []
    for i in range(n_images):
        if i:
            ids.extend([7] * gap)
        starts.append(len(ids))
        ids.extend([IMAGE_ID] * per_image)
    ids.extend([9, 9, 9])
    return ids, starts


def test_spans_are_located_on_a_synthetic_tokenisation(idefics_active):
    ids, starts = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert [s.as_tuple() for s in spans] == [
        (starts[0], starts[0] + 4),
        (starts[1], starts[1] + 4),
    ]


def test_spans_are_located_at_three_images(idefics_active):
    ids, starts = _synthetic(3, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=3)
    assert [s.start for s in spans] == starts


def test_the_caller_pinned_count_is_replaced_by_the_derived_one(idefics_active):
    ids, _ = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 256, n_images=2)
    assert [len(s) for s in spans] == [4, 4]


def test_the_count_assertion_fires_when_violated(idefics_active):
    ids = list(range(1, 6)) + [IMAGE_ID] * 3 + [7, 7] + [IMAGE_ID] * 4 + [9]
    with pytest.raises(SpanError) as error:
        image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert "[3, 4]" in str(error.value)


def test_a_merged_run_is_refused(idefics_active):
    ids = [1, 2] + [IMAGE_ID] * 8 + [9]
    with pytest.raises(SpanError, match="expected 2"):
        image_spans(ids, IMAGE_ID, 4, n_images=2)


def test_another_familys_placeholder_id_finds_nothing(idefics_active):
    ids, _ = _synthetic(2, 4)
    for foreign in (32000, 151646, 49190):
        with pytest.raises(SpanError, match="found 0 image-pad runs"):
            image_spans(ids, foreign, 4, n_images=2)


# --------------------------------------------------------------------------- #
# the real processor
# --------------------------------------------------------------------------- #


def test_tokens_per_image_is_derived_from_the_real_processor(idefics3_processor):
    family = families.get_family("idefics3")
    family.pin_processor(idefics3_processor, 448)
    assert family.tokens_per_image(idefics3_processor) == TOKENS_PER_IMAGE


def test_the_count_is_not_the_smolvlm_count(idefics3_processor):
    """169 against 81. The copied-constant failure, made impossible to miss."""
    family = families.get_family("idefics3")
    family.pin_processor(idefics3_processor, 448)
    assert family.tokens_per_image(idefics3_processor) != 81


def test_tokens_per_image_refuses_a_processor_whose_tiling_is_still_on(
    idefics3_processor,
):
    family = families.get_family("idefics3")
    assert idefics3_processor.image_processor.do_image_splitting is True
    with pytest.raises(FamilyError, match="image splitting is still on"):
        family.tokens_per_image(idefics3_processor)


def test_pin_processor_turns_the_tiling_off_and_touches_nothing_else(
    idefics3_processor,
):
    family = families.get_family("idefics3")
    image_processor = idefics3_processor.image_processor
    before_size = dict(image_processor.size)
    before_max = dict(image_processor.max_image_size)
    family.pin_processor(idefics3_processor, 448)
    assert image_processor.do_image_splitting is False
    assert dict(image_processor.size) == before_size
    assert dict(image_processor.max_image_size) == before_max
    assert getattr(image_processor, "min_pixels", None) is None
    assert getattr(image_processor, "max_pixels", None) is None


def test_pin_processor_refuses_a_processor_with_no_geometry():
    family = families.get_family("idefics3")
    with pytest.raises(FamilyError, match="no image_processor"):
        family.pin_processor(object(), 448)


def test_pin_processor_refuses_a_nonpositive_canvas(idefics3_processor):
    family = families.get_family("idefics3")
    with pytest.raises(FamilyError, match="not a positive edge length"):
        family.pin_processor(idefics3_processor, 0)


def test_pin_processor_refuses_when_resizing_is_off(idefics3_processor):
    family = families.get_family("idefics3")
    image_processor = idefics3_processor.image_processor
    original = image_processor.do_resize
    try:
        image_processor.do_resize = False
        with pytest.raises(FamilyError, match="resizing is off"):
            family.pin_processor(idefics3_processor, 448)
    finally:
        image_processor.do_resize = original


def test_pin_processor_refuses_a_processor_with_no_max_image_size(idefics3_processor):
    family = families.get_family("idefics3")
    image_processor = idefics3_processor.image_processor
    original = image_processor.max_image_size
    try:
        image_processor.max_image_size = None
        with pytest.raises(FamilyError, match="no max_image_size longest_edge"):
            family.pin_processor(idefics3_processor, 448)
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


def test_the_canonical_no_filler_prompt_gives_two_separable_spans(idefics3_processor):
    """No separator required, checked on real ids, with the fence decoded."""
    images = _real_images(2)
    family = families.get_family("idefics3")
    family.pin_processor(idefics3_processor, 448)
    tokens = family.tokens_per_image(idefics3_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        text = family.build_prompt_text("Q?", n_images=2)
        assert "<image><image>" in text
        inputs = _encode(idefics3_processor, text, images)
        spans = image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
        assert [len(span) for span in spans] == [tokens, tokens]
        assert spans[0].stop < spans[1].start, "the two image spans are not separable"
        between = idefics3_processor.tokenizer.decode(
            inputs["input_ids"][0].tolist()[spans[0].stop:spans[1].start]
        )
        assert "<fake_token_around_image>" in between
        assert "<global-img>" in between
    finally:
        families.reset_active()


def test_a_mid_filler_also_works_and_widens_the_gap(idefics3_processor):
    images = _real_images(2)
    family = families.get_family("idefics3")
    family.pin_processor(idefics3_processor, 448)
    tokens = family.tokens_per_image(idefics3_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        plain = _encode(
            idefics3_processor, family.build_prompt_text("Q?", n_images=2), images
        )
        filled = _encode(
            idefics3_processor,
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
    idefics3_processor,
):
    """The trap itself, on real ids, so it is a measurement and not a warning."""
    from idxbind.spans import find_runs

    images = _real_images(2)
    family = families.get_family("idefics3")
    assert idefics3_processor.image_processor.do_image_splitting is True
    families.set_active(family, tokens_per_image=TOKENS_PER_IMAGE)
    try:
        inputs = _encode(
            idefics3_processor, family.build_prompt_text("Q?", n_images=2), images
        )
        runs = find_runs(inputs["input_ids"][0].tolist(), IMAGE_ID)
        assert len(runs) == 2 * RUNS_PER_IMAGE_WHEN_SPLIT
        assert {len(run) for run in runs} == {TOKENS_PER_IMAGE}
        with pytest.raises(SpanError) as error:
            image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
        assert "found 34 image-pad runs" in str(error.value)
    finally:
        families.reset_active()


def test_the_derived_count_does_not_move_with_the_canvas(idefics3_processor):
    from PIL import Image

    family = families.get_family("idefics3")
    family.pin_processor(idefics3_processor, 448)
    tokens = family.tokens_per_image(idefics3_processor)
    families.set_active(family, tokens_per_image=tokens)
    try:
        text = family.build_prompt_text("Q?", n_images=2)
        for edge in (364, 448, 1200):
            images = [
                Image.new("RGB", (edge, edge), colour) for colour in ("red", "blue")
            ]
            inputs = _encode(idefics3_processor, text, images)
            spans = image_spans(inputs["input_ids"], IMAGE_ID, 256, n_images=2)
            assert [len(span) for span in spans] == [tokens, tokens], edge
    finally:
        families.reset_active()
