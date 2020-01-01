"""The whole Part A cell path on LLaVA, on the CPU, with no downloaded weights.

REAL processor, REAL stimulus images, REAL prompt builder, REAL span locator, REAL
scoring code, and a TINY RANDOMLY INITIALISED LLaVA in place of the 7B one. Nothing
here is evidence about the model: the logits come from random weights and the chosen
label is meaningless. What it proves is the only thing a CPU can prove, which is that
the operator's command will not die on contact with the card for a reason that could
have been found today:

* the processor accepts our hand-written prompt with two ``<image>`` placeholders and
  two images and returns exactly two spans of 576;
* the option labels are single tokens under the Llama tokeniser, so the forced-choice
  readout is length neutral;
* the span-mean capture and the directional patch both land on a LLaVA decoder layer;
* the patch actually changes the scored logits, so a null from the real run will be a
  null about the model and not about a hook that never fired.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from idxbind import engine, hooks, models as families, stimuli
from idxbind.prompts import Legend, PromptSpec
from idxbind.scoring import Runner

SETDIR = Path(__file__).resolve().parents[1] / "out" / "sets" / "distinct-60"


@pytest.fixture()
def rehearsal(llava_processor):
    torch = pytest.importorskip("torch")
    from transformers import LlavaConfig, LlavaForConditionalGeneration

    if not SETDIR.exists():
        pytest.skip("the distinct-60 stimulus set is not present here")

    config = LlavaConfig(
        text_config={
            "model_type": "llama",
            "hidden_size": 64,
            "intermediate_size": 128,
            "num_hidden_layers": 4,
            "num_attention_heads": 4,
            "num_key_value_heads": 4,
            "vocab_size": 32064,
        },
        vision_config={
            "model_type": "clip_vision_model",
            "hidden_size": 32,
            "intermediate_size": 64,
            "num_hidden_layers": 1,
            "num_attention_heads": 4,
            "image_size": 336,
            "patch_size": 14,
        },
        image_token_index=32000,
        vision_feature_select_strategy="default",
        vision_feature_layer=-2,
    )
    with torch.no_grad():
        model = LlavaForConditionalGeneration(config)
    model.eval()

    family = families.get_family("llava15")
    family.pin_processor(llava_processor, stimuli.CANVAS)
    tokens = family.tokens_per_image(llava_processor)
    families.set_active(family, tokens_per_image=tokens)

    runner = Runner(
        model=model,
        processor=llava_processor,
        canvas=stimuli.CANVAS,
        tokens_per_image=stimuli.tokens_per_image(stimuli.CANVAS),
        image_pad_id=family.image_token_id(llava_processor),
    )
    items = stimuli.load_items(SETDIR)
    item = items[0]
    images = engine.load_images(SETDIR, item)
    yield runner, item, images, family
    families.reset_active()


def test_a_part_a_cell_scores_end_to_end(rehearsal):
    runner, item, images, _family = rehearsal
    spec = PromptSpec(
        item_id=item.item_id,
        order=(0, 1),
        query_scene=0,
        legend_id="identity",
        question_kind="index",
    )
    prepared = engine.prepare(item, spec, images)
    assert prepared.prompt_text.startswith("USER: <image>\n<image>\n")
    assert prepared.prompt_text.endswith("ASSISTANT:")

    cell = runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    assert [span[1] - span[0] for span in cell.spans] == [576, 576]
    assert cell.chosen in ("A", "B")
    assert engine.chosen_slot(cell, prepared.legend) in (0, 1)
    assert len(cell.logits) == 2 and len(cell.logprobs) == 2


def test_the_index_swap_patch_moves_the_readout(rehearsal):
    """A hook that never fires returns a perfect null on every condition."""
    torch = pytest.importorskip("torch")
    runner, item, images, family = rehearsal
    spec = PromptSpec(
        item_id=item.item_id, order=(0, 1), query_scene=0, legend_id="identity"
    )
    prepared = engine.prepare(item, spec, images)
    clean = runner.score(prepared.prompt_text, prepared.images, prepared.labels)

    _inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
    layer = 2
    direction = torch.ones(family.hidden_size(runner.model)) * 3.0
    with hooks.patch_swap(runner.model, layer, spans, direction, alpha=1.0):
        patched = runner.score(prepared.prompt_text, prepared.images, prepared.labels)

    assert patched.logprobs != clean.logprobs, (
        "the swap patch did not change the scored log probabilities on a LLaVA "
        "decoder layer, so any null it produces on the card would be a null about "
        "the hook and not about the model"
    )


def test_the_direction_estimate_runs_on_this_family(rehearsal):
    torch = pytest.importorskip("torch")
    runner, item, images, family = rehearsal
    prepared = [
        engine.prepare(
            item,
            PromptSpec(item_id=item.item_id, order=order, query_scene=0,
                       legend_id="identity"),
            images,
        )
        for order in ((0, 1), (1, 0))
    ]
    delta = engine.estimate_delta(runner, prepared, layers=[1, 3])
    assert sorted(delta) == [1, 3]
    for layer in (1, 3):
        assert tuple(delta[layer].shape) == (family.hidden_size(runner.model),)
        assert torch.isfinite(delta[layer]).all()
