"""Span location and the token-count assertion on the second family.

The span indices are the load-bearing quantity in this experiment: the direction is
estimated over them and the patch is applied to them. On a synthetic tokenisation the
locator is checked against hand-counted indices; on the real processor the derived
576 is checked against the realised ``input_ids``; and in both places the assertion is
shown FIRING, because a check that has never been seen to fail is not a check.
"""

from __future__ import annotations

import pytest

from idxbind import models as families
from idxbind.models import FamilyError
from idxbind.spans import SpanError, find_runs, image_spans

IMAGE_ID = 32000


@pytest.fixture()
def llava_active():
    families.set_active("llava15", tokens_per_image=4)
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


def test_spans_are_located_on_a_synthetic_tokenisation(llava_active):
    ids, starts = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert [s.as_tuple() for s in spans] == [(starts[0], starts[0] + 4), (starts[1], starts[1] + 4)]
    assert all(len(s) == 4 for s in spans)


def test_spans_are_located_at_three_images(llava_active):
    ids, starts = _synthetic(3, 4)
    spans = image_spans(ids, IMAGE_ID, 4, n_images=3)
    assert [s.start for s in spans] == starts


def test_the_caller_pinned_count_is_replaced_by_the_derived_one(llava_active):
    """The Qwen canvas number 256 must not be what LLaVA is asserted against.

    The caller passes 256, the active family derived 4, and 4 is what is enforced.
    """
    ids, _ = _synthetic(2, 4)
    spans = image_spans(ids, IMAGE_ID, 256, n_images=2)
    assert [len(s) for s in spans] == [4, 4]


def test_the_count_assertion_fires_when_violated(llava_active):
    """One short span and one right one still produces a plausible looking rate."""
    ids = list(range(1, 6)) + [IMAGE_ID] * 3 + [7, 7] + [IMAGE_ID] * 4 + [9]
    with pytest.raises(SpanError) as error:
        image_spans(ids, IMAGE_ID, 4, n_images=2)
    assert "[3, 4]" in str(error.value)


def test_a_merged_run_is_refused(llava_active):
    """Two adjacent images with no separator are ONE run, and that must not pass."""
    ids = [1, 2] + [IMAGE_ID] * 8 + [9]
    with pytest.raises(SpanError, match="expected 2"):
        image_spans(ids, IMAGE_ID, 4, n_images=2)


def test_the_wrong_placeholder_id_finds_nothing(llava_active):
    """The failure mode of running LLaVA on the Qwen adapter, made explicit.

    151655 is Qwen's ``<|image_pad|>`` id.
    """
    ids, _ = _synthetic(2, 4)
    with pytest.raises(SpanError, match="found 0 image-pad runs"):
        image_spans(ids, 151655, 4, n_images=2)


def test_find_runs_is_unchanged_by_the_port():
    assert [s.as_tuple() for s in find_runs([0, 5, 5, 0, 5], 5)] == [(1, 3), (4, 5)]


def test_tokens_per_image_is_derived_from_the_real_processor(llava_processor):
    family = families.get_family("llava15")
    family.pin_processor(llava_processor, 448)
    assert family.tokens_per_image(llava_processor) == 576


def test_two_real_images_produce_two_separable_576_token_spans(llava_processor):
    """CRITERION ONE, checked rather than assumed. No weights are loaded."""
    from pathlib import Path

    from PIL import Image

    root = Path(__file__).resolve().parents[1] / "out" / "sets" / "distinct-60" / "images"
    files = sorted(root.glob("idx-0000-*_img*.png"))
    if len(files) < 2:
        pytest.skip("the distinct-60 stimulus set is not present here")
    images = [Image.open(path).convert("RGB") for path in files[:2]]

    family = families.get_family("llava15")
    family.pin_processor(llava_processor, 448)
    tokens = family.tokens_per_image(llava_processor)
    families.set_active(family, tokens_per_image=tokens)
    text = family.build_prompt_text("Q?", n_images=2)
    inputs = llava_processor(text=[text], images=images, return_tensors="pt")

    spans = image_spans(inputs["input_ids"], 32000, 256, n_images=2)
    assert [len(span) for span in spans] == [576, 576]
    assert spans[0].stop < spans[1].start, "the two image spans are not separable"
    families.reset_active()


def test_pin_processor_refuses_a_processor_with_no_geometry():
    family = families.get_family("llava15")
    with pytest.raises(FamilyError, match="no image_processor"):
        family.pin_processor(object(), 448)


def test_pin_processor_refuses_when_centre_cropping_is_off(llava_processor):
    """Without the fixed crop the token count depends on the input aspect ratio."""
    family = families.get_family("llava15")
    image_processor = llava_processor.image_processor
    original = image_processor.do_center_crop
    try:
        image_processor.do_center_crop = False
        with pytest.raises(FamilyError, match="centre cropping is off"):
            family.pin_processor(llava_processor, 448)
    finally:
        image_processor.do_center_crop = original


def test_the_qwen_pinning_is_never_applied_to_llava(llava_processor):
    """Writing a Qwen pixel BUDGET into a shortest edge would ask for 200704 pixels."""
    family = families.get_family("llava15")
    before = dict(llava_processor.image_processor.size)
    family.pin_processor(llava_processor, 448)
    assert dict(llava_processor.image_processor.size) == before
    assert llava_processor.image_processor.size["shortest_edge"] == 336
