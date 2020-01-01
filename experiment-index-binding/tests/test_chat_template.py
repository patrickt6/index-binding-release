"""THE PROMPT MUST BE BYTE IDENTICAL TO THE CANONICAL CHAT TEMPLATE.

``idxbind.prompts.build_prompt_text`` writes the chat template out by hand so that
the position of the filler relative to the vision blocks is under this module's
control. That freedom is only safe while the no-filler case reproduces
``processor.apply_chat_template`` exactly. It did not: the build inserted a single
newline between the final ``<|vision_end|>`` and the question, which the canonical
template does not, and which the reference pipeline does not either. One
extra token in every prompt is a different prompt, and Part C's whole licence to
compare against banked numbers rests on the two harnesses asking the same question.

Two tests, deliberately overlapping.

* ``test_matches_the_cached_chat_template`` renders the model's own cached
  ``chat_template.json`` with jinja2, which is the same engine
  ``apply_chat_template`` uses, and asserts byte equality at two and three images. It
  needs the model cache and skips loudly without it.
* ``test_matches_the_literal_banked_form`` asserts the exact expected string and can
  never skip, so the property is still guarded on a machine with no model cached. The
  literal was verified against BOTH the cached template and a banked reference run,
  whose prompts put the question's first character immediately after the last
  ``<|vision_end|>``.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from idxbind import prompts

TEMPLATE_GLOB = (
    "models--Qwen--Qwen2-VL-7B-Instruct/snapshots/*/chat_template.json"
)


def _cached_template() -> str:
    root = Path.home() / ".cache" / "huggingface" / "hub"
    for candidate in sorted(root.glob(TEMPLATE_GLOB)):
        return json.loads(candidate.read_text(encoding="utf-8"))["chat_template"]
    pytest.skip(
        "the Qwen2-VL-7B-Instruct chat_template.json is not in the local "
        "HuggingFace cache, so byte equality against the canonical template cannot "
        "be checked here. It IS checked wherever the model is cached."
    )


def _render(template: str, n_images: int, question: str) -> str:
    import jinja2

    message = {
        "role": "user",
        "content": [{"type": "image"}] * n_images + [{"type": "text", "text": question}],
    }
    return jinja2.Environment().from_string(template).render(
        messages=[message], add_generation_prompt=True
    )


@pytest.mark.parametrize("n_images", [2, 3])
def test_matches_the_cached_chat_template(n_images: int):
    template = _cached_template()
    question = "Which picture contains the red circle?"
    reference = _render(template, n_images, question)
    ours = prompts.build_prompt_text(question, n_images=n_images)
    assert ours == reference, (
        "the hand-written template no longer reproduces the canonical one byte for "
        f"byte at {n_images} images.\n reference: {reference!r}\n ours     : {ours!r}"
    )


def test_matches_the_literal_banked_form():
    expected = (
        "<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n"
        "<|im_start|>user\n"
        "<|vision_start|><|image_pad|><|vision_end|>"
        "<|vision_start|><|image_pad|><|vision_end|>"
        "Q?"
        "<|im_end|>\n<|im_start|>assistant\n"
    )
    assert prompts.build_prompt_text("Q?", n_images=2) == expected


def test_no_newline_survives_between_the_last_vision_end_and_the_question():
    """The specific regression, named so it cannot come back by accident."""
    for n_images in (2, 3):
        text = prompts.build_prompt_text("QUESTION", n_images=n_images)
        tail = text.split(prompts.VISION_END)[-1]
        assert tail.startswith("QUESTION"), (
            "a character was inserted between the last <|vision_end|> and the "
            f"question at {n_images} images: {tail[:20]!r}"
        )


def test_filler_placement_still_works_after_the_template_fix():
    """The template fix must not have cost the filler its placement semantics.

    ``filler_mid`` sits BETWEEN the two vision blocks, so it shifts the second span
    only. ``filler_pre`` sits BEFORE the first vision block, so it shifts every span.
    Neither of them puts anything back between the last vision end and the question.
    """
    mid = prompts.build_prompt_text("Q?", n_images=2, filler_mid="the process remains")
    pre = prompts.build_prompt_text("Q?", n_images=2, filler_pre="the process remains")

    head_mid, _, tail_mid = mid.partition("the process remains")
    assert head_mid.count(prompts.VISION_START) == 1
    assert tail_mid.count(prompts.VISION_START) == 1

    head_pre, _, tail_pre = pre.partition("the process remains")
    assert head_pre.count(prompts.VISION_START) == 0
    assert tail_pre.count(prompts.VISION_START) == 2

    for text in (mid, pre):
        assert text.split(prompts.VISION_END)[-1].startswith("Q?")
