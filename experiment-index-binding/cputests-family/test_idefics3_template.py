"""THE IDEFICS3 PROMPT MUST BE BYTE IDENTICAL TO ITS CANONICAL CHAT TEMPLATE.

Fifth family. Idefics3 is SmolVLM's ancestor and the templates are the same shape, which
is exactly the situation in which a port gets written by copying and a wrong constant
ships without raising. Every property below is asserted against THIS model's own
processor, and the differences from SmolVLM2 are pinned individually:
``<|begin_of_text|>`` rather than ``<|im_start|>``, image token id 128257 rather than
49190, and 169 tokens per picture rather than 81.

The literal form asserted below was verified against the real
``processor.apply_chat_template`` under transformers 4.57.6.
"""

from __future__ import annotations

import pytest

from conftest import IDEFICS3_MODEL_ID

from idxbind import models as families

QUESTION = "Which picture contains the red circle?"

#: Derived from the real processor once tiling is off. Used only to activate the family
#: in tests that have no live processor; the adapter never hardcodes it.
TOKENS_PER_IMAGE = 169


def _family():
    return families.get_family("idefics3")


@pytest.mark.parametrize("n_images", [2, 3])
def test_matches_apply_chat_template(idefics3_processor, n_images):
    message = {
        "role": "user",
        "content": [{"type": "image"}] * n_images
        + [{"type": "text", "text": QUESTION}],
    }
    reference = idefics3_processor.apply_chat_template(
        [message], add_generation_prompt=True
    )
    ours = _family().build_prompt_text(QUESTION, n_images=n_images)
    assert ours == reference, (
        "the hand-written Idefics3 template no longer reproduces the canonical one "
        f"byte for byte at {n_images} images.\n reference: {reference!r}\n "
        f"ours     : {ours!r}"
    )


@pytest.mark.parametrize(
    "n_images,expected",
    [
        (2, "<|begin_of_text|>User:<image><image>Q?<end_of_utterance>\nAssistant:"),
        (
            3,
            "<|begin_of_text|>User:<image><image><image>Q?<end_of_utterance>"
            "\nAssistant:",
        ),
    ],
)
def test_matches_the_literal_canonical_form(n_images, expected):
    """Can never skip, so the property is guarded on a box with no cache."""
    assert _family().build_prompt_text("Q?", n_images=n_images) == expected


def test_the_header_is_the_llama3_bos_and_not_the_smolvlm_one():
    """The one-token difference that a copied adapter would carry over silently."""
    text = _family().build_prompt_text("Q?", n_images=2)
    assert text.startswith("<|begin_of_text|>User:<image>")
    assert "<|im_start|>" not in text
    smol = families.get_family("smolvlm2").build_prompt_text("Q?", n_images=2)
    assert smol.startswith("<|im_start|>User:")
    assert text != smol


def test_the_rest_of_the_shape_matches_the_smolvlm_shape():
    """Same tail, asserted rather than assumed, since the two are relatives."""
    text = _family().build_prompt_text("Q?", n_images=2)
    assert "<image><image>Q?<end_of_utterance>\nAssistant:" in text
    assert not text.startswith("<|begin_of_text|>User: ")
    assert not text.startswith("<|begin_of_text|>User:\n")
    assert "<image>\nQ?" not in text
    assert not text.endswith("Assistant:\n")


def test_there_is_no_system_turn():
    text = _family().build_prompt_text("Q?", n_images=2)
    assert "<|im_start|>system" not in text
    assert "System:" not in text
    assert "You are a helpful assistant." not in text


def test_no_other_family_tag_appears():
    text = _family().build_prompt_text("Q?", n_images=2)
    for tag in ("<|vision_start|>", "<|vision_end|>", "<|image_pad|>", "<|im_end|>",
                "USER:", "ASSISTANT:"):
        assert tag not in text


def test_filler_placement_matches_the_qwen_semantics():
    family = _family()
    mid = family.build_prompt_text("Q?", n_images=2, filler_mid="the process remains")
    pre = family.build_prompt_text("Q?", n_images=2, filler_pre="the process remains")

    head_mid, _, tail_mid = mid.partition("the process remains")
    assert head_mid.count("<image>") == 1
    assert tail_mid.count("<image>") == 1

    head_pre, _, tail_pre = pre.partition("the process remains")
    assert head_pre.count("<image>") == 0
    assert tail_pre.count("<image>") == 2

    for text in (mid, pre):
        assert text.endswith("<end_of_utterance>\nAssistant:")


def test_the_mid_filler_is_optional_on_this_family():
    assert _family().requires_separator_between_images is False


def test_filler_is_still_checked_for_neutrality_on_this_family():
    with pytest.raises(ValueError, match="not neutral"):
        _family().build_prompt_text(
            "Q?", n_images=2, filler_mid="the first picture is under review"
        )
    with pytest.raises(ValueError, match="not neutral"):
        _family().build_prompt_text(
            "Q?", n_images=2, filler_pre="the first picture is under review"
        )


def test_a_prompt_with_no_image_is_refused():
    from idxbind.models import FamilyError

    with pytest.raises(FamilyError, match="no image spans to locate"):
        _family().build_prompt_text("Q?", n_images=0)


def test_the_active_family_routes_build_prompt_text():
    from idxbind import prompts

    families.set_active("idefics3", tokens_per_image=TOKENS_PER_IMAGE)
    assert prompts.build_prompt_text("Q?", n_images=2) == (
        "<|begin_of_text|>User:<image><image>Q?<end_of_utterance>\nAssistant:"
    )
    families.reset_active()
    assert prompts.build_prompt_text("Q?", n_images=2).startswith("<|im_start|>system\n")


def test_option_labels_are_one_token_each_under_this_tokeniser(idefics3_processor):
    """A multi-token label would put the length bias back into the readout."""
    from idxbind.scoring import label_token_ids

    ids = label_token_ids(idefics3_processor.tokenizer, ("A", "B", "C"))
    assert len(set(ids)) == 3


def test_the_image_token_id_is_the_one_the_processor_declares(idefics3_processor):
    """128257 here. Four families now share the literal and no two share an id."""
    assert _family().image_token_id(idefics3_processor) == 128257
    assert idefics3_processor.image_token_id == 128257
    assert IDEFICS3_MODEL_ID == "HuggingFaceM4/Idefics3-8B-Llama3"


def test_no_two_of_the_four_image_literal_families_share_an_id():
    """Asserted as a table, since this is now four ways to locate zero spans."""
    known = {"llava15": 32000, "llava_onevision": 151646, "smolvlm2": 49190,
             "idefics3": 128257}
    for key in known:
        assert families.get_family(key).image_token == "<image>"
    assert len(set(known.values())) == 4


def test_the_id_cross_check_fires_on_a_mismatched_pair(idefics3_processor):
    """A check that has never been seen to fail is not a check."""
    from idxbind.models import FamilyError

    original = idefics3_processor.image_token_id
    try:
        idefics3_processor.image_token_id = 49190   # SmolVLM2's id
        with pytest.raises(FamilyError, match="declares image_token_id 49190"):
            _family().image_token_id(idefics3_processor)
    finally:
        idefics3_processor.image_token_id = original


def test_the_double_bos_is_recorded_as_canonical_behaviour(idefics3_processor):
    """OBSERVED, not fixed. The tokeniser adds a BOS on top of the template's literal.

    The canonical pipeline is ``apply_chat_template`` then the processor with default
    ``add_special_tokens``, so the canonical pipeline produces the duplicate too.
    Dropping the literal would make our ids differ from every other published Idefics3
    run, which is worse than the duplicate. Pinned here so the property is visible and
    so a future transformers that changes it is caught.
    """
    from PIL import Image

    family = _family()
    family.pin_processor(idefics3_processor, 448)
    text = family.build_prompt_text("Q?", n_images=2)
    images = [Image.new("RGB", (448, 448), colour) for colour in ("red", "blue")]
    ids = idefics3_processor(
        text=[text], images=images, return_tensors="pt"
    )["input_ids"][0].tolist()
    bos = idefics3_processor.tokenizer.convert_tokens_to_ids("<|begin_of_text|>")
    assert ids[0] == bos and ids[1] == bos
    assert ids.count(bos) == 2
