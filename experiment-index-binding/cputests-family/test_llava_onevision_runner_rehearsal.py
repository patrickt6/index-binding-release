"""The whole Part A cell path on LLaVA-OneVision, on the CPU, with no real weights.

REAL processor, REAL stimulus images, REAL prompt builder, REAL span locator, REAL
scoring code, and a TINY RANDOMLY INITIALISED LLaVA-OneVision in place of the 7B one.
Nothing here is evidence about the model: the logits come from random weights and the
chosen label is meaningless. What it proves is the only thing a CPU can prove, which
is that the caller's command will not die on contact with the card for a reason
that could have been found today:

* the processor accepts our hand-written prompt with two ``<image>`` placeholders and
  two images and returns exactly two spans of the DERIVED count;
* the option labels are single tokens under the Qwen2 tokeniser, so the forced-choice
  readout is length neutral;
* the span-mean capture and the directional patch both land on a decoder layer of
  this stack;
* the patch actually changes the scored logits, so a null from the real run will be a
  null about the model and not about a hook that never fired.

TWO REHEARSAL SPECIFIC CHOICES, neither of which is a claim about the real run.

* THE CANVAS IS 384, NOT THE PROJECT'S 448. At 448 this family realises 3699 tokens
  per image and a two-image prompt is over 7400 tokens, which is a slow quadratic
  forward to pay in a CPU test. At 384 it realises 1485. The stimulus images are
  resized to 384 for this file only. What is under test is the machinery, and the
  machinery is identical at both sizes; the resolution DEPENDENCE itself is tested on
  the real processor in ``test_llava_onevision_spans.py``.
* A NEUTRAL ``filler_mid`` IS PASSED. It has to be. The canonical template puts
  nothing between consecutive placeholders, so with no filler the two runs merge and
  ``image_spans`` refuses the encode, which that same file tests on real ids. Any run
  of the drivers on this family must pass a mid filler as well.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from idxbind import engine, hooks, models as families, stimuli
from idxbind.prompts import PromptSpec
from idxbind.scoring import Runner

SETDIR = Path(__file__).resolve().parents[1] / "out" / "sets" / "distinct-60"
REHEARSAL_CANVAS = 384
NEUTRAL_FILLER = "the process remains under review"
VOCAB = 151936
IMAGE_TOKEN_INDEX = 151646


@pytest.fixture()
def rehearsal(llava_ov_processor):
    torch = pytest.importorskip("torch")
    from transformers import (
        LlavaOnevisionConfig,
        LlavaOnevisionForConditionalGeneration,
    )

    if not SETDIR.exists():
        pytest.skip("the distinct-60 stimulus set is not present on this box")

    config = LlavaOnevisionConfig(
        text_config={
            "model_type": "qwen2",
            "hidden_size": 64,
            "intermediate_size": 128,
            "num_hidden_layers": 4,
            "num_attention_heads": 4,
            "num_key_value_heads": 2,
            "vocab_size": VOCAB,
        },
        vision_config={
            "model_type": "siglip_vision_model",
            "hidden_size": 32,
            "intermediate_size": 64,
            "num_hidden_layers": 1,
            "num_attention_heads": 4,
            "image_size": 384,
            "patch_size": 14,
        },
        image_token_index=IMAGE_TOKEN_INDEX,
        vision_feature_select_strategy=llava_ov_processor.vision_feature_select_strategy,
        vision_feature_layer=-1,
        vision_aspect_ratio=llava_ov_processor.vision_aspect_ratio,
        image_grid_pinpoints=llava_ov_processor.image_processor.image_grid_pinpoints,
    )
    with torch.no_grad():
        model = LlavaOnevisionForConditionalGeneration(config)
    model.eval()

    family = families.get_family("llava_onevision")
    family.pin_processor(llava_ov_processor, REHEARSAL_CANVAS)
    tokens = family.tokens_per_image(llava_ov_processor)
    families.set_active(family, tokens_per_image=tokens)

    runner = Runner(
        model=model,
        processor=llava_ov_processor,
        canvas=REHEARSAL_CANVAS,
        # the driver passes the Qwen number derived from the PROJECT canvas here, and
        # it is the wrong number for this family by construction; the adapter replaces
        # it with the derived count, and that replacement is the thing under test.
        # ``stimuli.tokens_per_image`` refuses a canvas that is not a multiple of 28,
        # which is itself a Qwen2-VL fact and another reason this family cannot use it.
        tokens_per_image=stimuli.tokens_per_image(stimuli.CANVAS),
        image_pad_id=family.image_token_id(llava_ov_processor),
    )
    items = stimuli.load_items(SETDIR)
    item = items[0]
    images = [
        image.resize((REHEARSAL_CANVAS, REHEARSAL_CANVAS))
        for image in engine.load_images(SETDIR, item)
    ]
    yield runner, item, images, family, tokens
    families.reset_active()


def test_a_part_a_cell_scores_end_to_end(rehearsal):
    runner, item, images, _family, tokens = rehearsal
    spec = PromptSpec(
        item_id=item.item_id,
        order=(0, 1),
        query_scene=0,
        legend_id="identity",
        question_kind="index",
    )
    prepared = engine.prepare(item, spec, images, filler_mid=NEUTRAL_FILLER)
    assert prepared.prompt_text.startswith("<|im_start|>user <image>\n")
    assert prepared.prompt_text.endswith("<|im_end|><|im_start|>assistant\n")

    cell = runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    assert [span[1] - span[0] for span in cell.spans] == [tokens, tokens]
    assert cell.spans[0][1] < cell.spans[1][0]
    assert cell.chosen in ("A", "B")
    assert engine.chosen_slot(cell, prepared.legend) in (0, 1)
    assert len(cell.logits) == 2 and len(cell.logprobs) == 2


def test_the_derived_count_is_what_was_enforced(rehearsal):
    """The Qwen canvas number handed to the Runner is not the number asserted."""
    runner, _item, _images, _family, tokens = rehearsal
    assert runner.tokens_per_image == stimuli.tokens_per_image(stimuli.CANVAS)
    assert tokens != runner.tokens_per_image
    assert families.resolve_expected_tokens(runner.tokens_per_image) == tokens


def test_the_index_swap_patch_moves_the_readout(rehearsal):
    """A hook that never fires returns a perfect null on every condition."""
    torch = pytest.importorskip("torch")
    runner, item, images, family, _tokens = rehearsal
    spec = PromptSpec(
        item_id=item.item_id, order=(0, 1), query_scene=0, legend_id="identity"
    )
    prepared = engine.prepare(item, spec, images, filler_mid=NEUTRAL_FILLER)
    clean = runner.score(prepared.prompt_text, prepared.images, prepared.labels)

    _inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
    layer = 2
    direction = torch.ones(family.hidden_size(runner.model)) * 3.0
    with hooks.patch_swap(runner.model, layer, spans, direction, alpha=1.0):
        patched = runner.score(prepared.prompt_text, prepared.images, prepared.labels)

    assert patched.logprobs != clean.logprobs, (
        "the swap patch did not change the scored log probabilities on a "
        "LLaVA-OneVision decoder layer, so any null it produces on the card would be "
        "a null about the hook and not about the model"
    )


def test_the_direction_estimate_runs_on_this_family(rehearsal):
    torch = pytest.importorskip("torch")
    runner, item, images, family, _tokens = rehearsal
    prepared = [
        engine.prepare(
            item,
            PromptSpec(
                item_id=item.item_id,
                order=order,
                query_scene=0,
                legend_id="identity",
            ),
            images,
            filler_mid=NEUTRAL_FILLER,
        )
        for order in ((0, 1), (1, 0))
    ]
    delta = engine.estimate_delta(runner, prepared, layers=[1, 3])
    assert sorted(delta) == [1, 3]
    for layer in (1, 3):
        assert tuple(delta[layer].shape) == (family.hidden_size(runner.model),)
        assert torch.isfinite(delta[layer]).all()
