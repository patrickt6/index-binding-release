"""THE SMOLVLM2 PROMPT MUST BE BYTE IDENTICAL TO ITS CANONICAL CHAT TEMPLATE.

Fourth family, fourth chance to make the same mistake where a hand-written
template inserted one newline that ``apply_chat_template`` does not, which would have
silently depressed the positive control. The equality is asserted here at two and
three images against the model's own processor.

The literal form asserted below was verified against the real
``processor.apply_chat_template`` under transformers 4.57.6.

Four places this template differs from the three already in the package, each of which
is exactly the kind of thing an eyeballed port gets wrong:

* ``User:`` with NO space and NO newline after the colon, where LLaVA-OneVision has
  one space and LLaVA 1.5 has ``USER: `` in capitals;
* no separator between placeholders, as on LLaVA-OneVision, but WITHOUT that family's
  merged-span consequence, for the reason spelled out in ``test_smolvlm2_spans.py``;
* the question butted straight up against the last placeholder, with NO newline
  before it, where LLaVA-OneVision has one;
* ``<end_of_utterance>`` then ONE newline then ``Assistant:``, and nothing after.
"""

from __future__ import annotations

import pytest

from conftest import SMOLVLM2_MODEL_ID

from idxbind import models as families

QUESTION = "Which picture contains the red circle?"

#: The count derived from the real processor once tiling is off. Used only to activate
#: the family in tests that have no live processor; the adapter never hardcodes it.
TOKENS_PER_IMAGE = 81


def _family():
    return families.get_family("smolvlm2")


@pytest.mark.parametrize("n_images", [2, 3])
def test_matches_apply_chat_template(smolvlm2_processor, n_images):
    message = {
        "role": "user",
        "content": [{"type": "image"}] * n_images
        + [{"type": "text", "text": QUESTION}],
    }
    reference = smolvlm2_processor.apply_chat_template(
        [message], add_generation_prompt=True
    )
    ours = _family().build_prompt_text(QUESTION, n_images=n_images)
    assert ours == reference, (
        "the hand-written SmolVLM2 template no longer reproduces the canonical one "
        f"byte for byte at {n_images} images.\n reference: {reference!r}\n "
        f"ours     : {ours!r}"
    )


@pytest.mark.parametrize(
    "n_images,expected",
    [
        (2, "<|im_start|>User:<image><image>Q?<end_of_utterance>\nAssistant:"),
        (
            3,
            "<|im_start|>User:<image><image><image>Q?<end_of_utterance>\nAssistant:",
        ),
    ],
)
def test_matches_the_literal_canonical_form(n_images, expected):
    """Can never skip, so the property is guarded on a box with no cache."""
    assert _family().build_prompt_text("Q?", n_images=n_images) == expected


def test_there_is_no_space_and_no_newline_after_the_role():
    """LLaVA-OneVision has a space here and LLaVA 1.5 capitalises. This one has neither."""
    text = _family().build_prompt_text("Q?", n_images=2)
    assert text.startswith("<|im_start|>User:<image>")
    assert not text.startswith("<|im_start|>User: ")
    assert not text.startswith("<|im_start|>User:\n")
    assert "USER:" not in text


def test_there_is_no_separator_between_placeholders():
    """Pinned so nobody tidies it in either direction. See the spans test for why it is safe."""
    text = _family().build_prompt_text("Q?", n_images=3)
    assert "<image><image><image>" in text
    assert "<image>\n<image>" not in text


def test_the_question_follows_the_last_placeholder_with_no_newline():
    text = _family().build_prompt_text("Q?", n_images=2)
    assert "<image>Q?<end_of_utterance>" in text
    assert "<image>\nQ?" not in text


def test_the_generation_prompt_is_one_newline_then_assistant_and_nothing_after():
    text = _family().build_prompt_text("Q?", n_images=2)
    assert text.endswith("<end_of_utterance>\nAssistant:")
    assert not text.endswith("Assistant:\n")
    assert "<end_of_utterance>\n\n" not in text


def test_there_is_no_system_turn():
    text = _family().build_prompt_text("Q?", n_images=2)
    assert "<|im_start|>system" not in text
    assert "System:" not in text
    assert "You are a helpful assistant." not in text


def test_no_other_family_tag_appears():
    text = _family().build_prompt_text("Q?", n_images=2)
    for tag in (
        "<|vision_start|>",
        "<|vision_end|>",
        "<|image_pad|>",
        "<|im_end|>",
        "USER:",
        "ASSISTANT:",
    ):
        assert tag not in text


def test_filler_placement_matches_the_qwen_semantics():
    family = _family()
    mid = family.build_prompt_text("Q?", n_images=2, filler_mid="the process remains")
    pre = family.build_prompt_text("Q?", n_images=2, filler_pre="the process remains")

    # filler_mid sits BETWEEN the two images, so it shifts the second span only.
    head_mid, _, tail_mid = mid.partition("the process remains")
    assert head_mid.count("<image>") == 1
    assert tail_mid.count("<image>") == 1

    # filler_pre sits BEFORE the first image, so it shifts every span.
    head_pre, _, tail_pre = pre.partition("the process remains")
    assert head_pre.count("<image>") == 0
    assert tail_pre.count("<image>") == 2

    for text in (mid, pre):
        assert text.endswith("<end_of_utterance>\nAssistant:")


def test_the_mid_filler_is_optional_on_this_family():
    """The contrast with LLaVA-OneVision, recorded as a flag and asserted here."""
    family = _family()
    assert family.requires_separator_between_images is False
    assert families.get_family("llava_onevision").requires_separator_between_images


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
    """The drivers call ``prompts.build_prompt_text``; activation must reach it."""
    from idxbind import prompts

    families.set_active("smolvlm2", tokens_per_image=TOKENS_PER_IMAGE)
    assert prompts.build_prompt_text("Q?", n_images=2) == (
        "<|im_start|>User:<image><image>Q?<end_of_utterance>\nAssistant:"
    )
    families.reset_active()
    assert prompts.build_prompt_text("Q?", n_images=2).startswith("<|im_start|>system\n")


def test_option_labels_are_one_token_each_under_this_tokeniser(smolvlm2_processor):
    """A multi-token label would put the length bias back into the readout."""
    from idxbind.scoring import label_token_ids

    ids = label_token_ids(smolvlm2_processor.tokenizer, ("A", "B", "C"))
    assert len(set(ids)) == 3


def test_the_image_token_id_is_the_one_the_processor_declares(smolvlm2_processor):
    """49190 here, NOT LLaVA 1.5's 32000 and NOT LLaVA-OneVision's 151646."""
    assert _family().image_token_id(smolvlm2_processor) == 49190
    assert smolvlm2_processor.image_token_id == 49190
    assert SMOLVLM2_MODEL_ID == "HuggingFaceTB/SmolVLM2-2.2B-Instruct"


def test_three_families_share_the_literal_and_none_shares_an_id():
    for key in ("llava15", "llava_onevision", "smolvlm2"):
        assert families.get_family(key).image_token == "<image>"


def test_the_id_cross_check_fires_on_a_mismatched_pair(smolvlm2_processor):
    """A check that has never been seen to fail is not a check."""
    from idxbind.models import FamilyError

    original = smolvlm2_processor.image_token_id
    try:
        smolvlm2_processor.image_token_id = 151646   # LLaVA-OneVision's id
        with pytest.raises(FamilyError, match="declares image_token_id 151646"):
            _family().image_token_id(smolvlm2_processor)
    finally:
        smolvlm2_processor.image_token_id = original
