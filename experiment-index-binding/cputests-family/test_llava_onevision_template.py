"""THE LLAVA-ONEVISION PROMPT MUST BE BYTE IDENTICAL TO ITS CANONICAL CHAT TEMPLATE.

Third family, third chance to make the same mistake where a hand-written
template inserted one newline that ``apply_chat_template`` does not. The equality is
asserted here at two and three images against the model's own processor.

A trap specific to this repository, worth writing down because it costs nothing to
fall into: there are TWO chat templates in it. ``tokenizer_config.json`` carries the
stock Qwen2 one, which injects a default system turn and puts a newline after the
role. ``chat_template.json`` carries the multimodal one, which does neither. The
PROCESSOR uses the second. Asserting against ``processor.apply_chat_template`` rather
than against the tokeniser's is what makes this test the right test.

The literal form asserted below was verified against the real
``processor.apply_chat_template`` and against the repository's
``chat_template.json``.
"""

from __future__ import annotations

import pytest

from conftest import LLAVA_OV_MODEL_ID

from idxbind import models as families

QUESTION = "Which picture contains the red circle?"

#: The count derived from the real processor at the project canvas of 448. Used only
#: to activate the family in tests that do not have a live processor; the adapter
#: never hardcodes it.
TOKENS_AT_448 = 3699


def _family():
    return families.get_family("llava_onevision")


@pytest.mark.parametrize("n_images", [2, 3])
def test_matches_apply_chat_template(llava_ov_processor, n_images):
    message = {
        "role": "user",
        "content": [{"type": "image"}] * n_images
        + [{"type": "text", "text": QUESTION}],
    }
    reference = llava_ov_processor.apply_chat_template(
        [message], add_generation_prompt=True
    )
    ours = _family().build_prompt_text(QUESTION, n_images=n_images)
    assert ours == reference, (
        "the hand-written LLaVA-OneVision template no longer reproduces the canonical "
        f"one byte for byte at {n_images} images.\n reference: {reference!r}\n "
        f"ours     : {ours!r}"
    )


@pytest.mark.parametrize(
    "n_images,expected",
    [
        (2, "<|im_start|>user <image><image>\nQ?<|im_end|><|im_start|>assistant\n"),
        (
            3,
            "<|im_start|>user <image><image><image>\nQ?<|im_end|>"
            "<|im_start|>assistant\n",
        ),
    ],
)
def test_matches_the_literal_canonical_form(n_images, expected):
    """Can never skip, so the property is guarded on a box with no cache."""
    assert _family().build_prompt_text("Q?", n_images=n_images) == expected


def test_the_single_space_after_the_role_survives():
    """The canonical template emits ``'<|im_start|>' + role + ' '``, not a newline."""
    text = _family().build_prompt_text("Q?", n_images=2)
    assert text.startswith("<|im_start|>user <image>")
    assert not text.startswith("<|im_start|>user\n")
    assert not text.startswith("<|im_start|>user<image>")


def test_there_is_no_separator_between_placeholders():
    """This is the merged-span hazard, pinned so nobody 'tidies' it in either direction."""
    text = _family().build_prompt_text("Q?", n_images=3)
    assert "<image><image><image>" in text
    assert "<image>\n<image>" not in text


def test_there_is_exactly_one_newline_before_the_question_and_none_after_im_end():
    text = _family().build_prompt_text("Q?", n_images=2)
    assert "<image>\nQ?<|im_end|><|im_start|>assistant\n" in text
    assert "<image>\n\nQ?" not in text
    assert "<|im_end|>\n" not in text


def test_there_is_no_system_turn():
    """The tokeniser's own template injects one. The multimodal template does not."""
    text = _family().build_prompt_text("Q?", n_images=2)
    assert "<|im_start|>system" not in text
    assert "You are a helpful assistant." not in text


def test_no_qwen2_vl_vision_tag_and_no_llava15_tag_appear():
    text = _family().build_prompt_text("Q?", n_images=2)
    for tag in ("<|vision_start|>", "<|vision_end|>", "<|image_pad|>", "USER:",
                "ASSISTANT:"):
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
        assert text.endswith("<|im_end|><|im_start|>assistant\n")


def test_a_mid_filler_is_what_makes_the_two_placeholders_separable():
    """The reason ``requires_separator_between_images`` is recorded on the adapter."""
    family = _family()
    assert family.requires_separator_between_images is True
    assert "<image><image>" in family.build_prompt_text("Q?", n_images=2)
    assert "<image><image>" not in family.build_prompt_text(
        "Q?", n_images=2, filler_mid="the process remains"
    )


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

    families.set_active("llava_onevision", tokens_per_image=TOKENS_AT_448)
    assert prompts.build_prompt_text("Q?", n_images=2) == (
        "<|im_start|>user <image><image>\nQ?<|im_end|><|im_start|>assistant\n"
    )
    families.reset_active()
    assert prompts.build_prompt_text("Q?", n_images=2).startswith(
        "<|im_start|>system\n"
    )


def test_option_labels_are_one_token_each_under_this_tokeniser(llava_ov_processor):
    """A multi-token label would put the length bias back into the readout."""
    from idxbind.scoring import label_token_ids

    ids = label_token_ids(llava_ov_processor.tokenizer, ("A", "B", "C"))
    assert len(set(ids)) == 3


def test_the_image_token_id_is_the_one_the_config_declares(llava_ov_processor):
    """151646 here, NOT the 32000 of LLaVA 1.5, despite the identical literal."""
    assert _family().image_token_id(llava_ov_processor) == 151646
    assert families.get_family("llava15").image_token == _family().image_token
    assert LLAVA_OV_MODEL_ID == "llava-hf/llava-onevision-qwen2-7b-ov-hf"
