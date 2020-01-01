"""THE LLAVA PROMPT MUST BE BYTE IDENTICAL TO ITS OWN CANONICAL CHAT TEMPLATE.

The same hazard as the Qwen one, and the reason this test exists at all: the
hand-written Qwen template was found to insert one newline that
``apply_chat_template`` does not, which would have silently depressed the positive
control. A second family is a second chance to make that mistake, so the equality is
asserted here at two and three images, against the model's own processor.

Three tests, deliberately overlapping.

* ``test_matches_apply_chat_template`` is the real thing: the processor's own
  template engine, including its jinja extensions. It needs the model cached and
  skips loudly without it.
* ``test_matches_the_literal_canonical_form`` asserts the exact expected string and
  can never skip, so the property is still guarded on a machine with no cache. The
  literal was verified against ``apply_chat_template`` and against the
  repository's ``chat_template.jinja``, which renders a user turn as the upper-cased
  role, then every image as ``<image>`` and a newline, then the text and ONE trailing
  space, then ``ASSISTANT:``.
* the space before ``ASSISTANT:`` and the newline after each ``<image>`` are pinned
  by their own named regression tests, because those are the two characters an
  editor would remove as tidying.
"""

from __future__ import annotations

import pytest

from conftest import LLAVA_MODEL_ID

from idxbind import models as families

QUESTION = "Which picture contains the red circle?"


def _family():
    return families.get_family("llava15")


@pytest.mark.parametrize("n_images", [2, 3])
def test_matches_apply_chat_template(llava_processor, n_images):
    message = {
        "role": "user",
        "content": [{"type": "image"}] * n_images
        + [{"type": "text", "text": QUESTION}],
    }
    reference = llava_processor.apply_chat_template(
        [message], add_generation_prompt=True
    )
    ours = _family().build_prompt_text(QUESTION, n_images=n_images)
    assert ours == reference, (
        "the hand-written LLaVA template no longer reproduces the canonical one byte "
        f"for byte at {n_images} images.\n reference: {reference!r}\n ours     : "
        f"{ours!r}"
    )


@pytest.mark.parametrize(
    "n_images,expected",
    [
        (2, "USER: <image>\n<image>\nQ? ASSISTANT:"),
        (3, "USER: <image>\n<image>\n<image>\nQ? ASSISTANT:"),
    ],
)
def test_matches_the_literal_canonical_form(n_images, expected):
    assert _family().build_prompt_text("Q?", n_images=n_images) == expected


def test_the_single_space_before_the_generation_prompt_survives():
    """The canonical template emits ``text + ' '`` then ``ASSISTANT:``."""
    text = _family().build_prompt_text("Q?", n_images=2)
    assert text.endswith("Q? ASSISTANT:")
    assert not text.endswith("Q?  ASSISTANT:")
    assert not text.endswith("Q?ASSISTANT:")


def test_every_image_placeholder_is_followed_by_exactly_one_newline():
    text = _family().build_prompt_text("Q?", n_images=3)
    assert text.count("<image>\n") == 3
    assert "<image>\n\n" not in text


def test_there_is_no_qwen_tag_anywhere_in_a_llava_prompt():
    text = _family().build_prompt_text("Q?", n_images=2)
    for tag in ("<|im_start|>", "<|im_end|>", "<|vision_start|>", "<|image_pad|>"):
        assert tag not in text


def test_filler_placement_matches_the_qwen_semantics():
    """``filler_mid`` sits between the two images, so it shifts the second span only;
    ``filler_pre`` sits before the first image, so it shifts every span; and neither
    one disturbs the tail.
    """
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
        assert text.endswith("Q? ASSISTANT:")


def test_filler_is_still_checked_for_neutrality_on_this_family():
    """The filler gate is shared, and it must not have been lost in the port."""
    with pytest.raises(ValueError, match="not neutral"):
        _family().build_prompt_text(
            "Q?", n_images=2, filler_mid="the first picture is under review"
        )
    with pytest.raises(ValueError, match="not neutral"):
        _family().build_prompt_text(
            "Q?", n_images=2, filler_pre="the first picture is under review"
        )


def test_the_active_family_routes_build_prompt_text():
    """The drivers call ``prompts.build_prompt_text``; activation must reach it."""
    from idxbind import prompts

    families.set_active("llava15", tokens_per_image=576)
    assert prompts.build_prompt_text("Q?", n_images=2) == "USER: <image>\n<image>\nQ? ASSISTANT:"
    families.reset_active()
    assert prompts.build_prompt_text("Q?", n_images=2).startswith("<|im_start|>")


def test_option_labels_are_one_token_each_under_this_tokeniser(llava_processor):
    """A multi-token label would put the length bias back into the readout."""
    from idxbind.scoring import label_token_ids

    ids = label_token_ids(llava_processor.tokenizer, ("A", "B", "C"))
    assert len(set(ids)) == 3


def test_the_image_token_id_is_the_one_the_config_declares(llava_processor):
    assert _family().image_token_id(llava_processor) == 32000
    assert LLAVA_MODEL_ID == "llava-hf/llava-1.5-7b-hf"
