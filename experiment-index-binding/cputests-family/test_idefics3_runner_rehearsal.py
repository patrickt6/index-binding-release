"""The whole Part A cell path on Idefics3, on the CPU, with no real weights.

REAL processor, REAL stimulus images, REAL prompt builder, REAL span locator, REAL
scoring code, and a TINY RANDOMLY INITIALISED Idefics3 in place of the 8B one. Nothing
here is evidence about the model: the logits come from random weights and the chosen
label is meaningless. What it proves is that the caller's command will not die on
contact with the card for a reason that could have been found the night before.

NO FILLER IS PASSED, deliberately: on this family the canonical no-filler prompt is what
a Part A run would use and it is the case with the least margin between the two runs.
The filler path is exercised in ``test_idefics3_spans.py``.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from idxbind import engine, hooks, models as families, stimuli
from idxbind.prompts import PromptSpec
from idxbind.scoring import Runner

SETDIR = Path(__file__).resolve().parents[1] / "out" / "sets" / "distinct-60"
VOCAB = 128300
IMAGE_TOKEN_ID = 128257
SCALE_FACTOR = 2


@pytest.fixture()
def rehearsal(idefics3_processor):
    torch = pytest.importorskip("torch")
    from transformers import Idefics3Config, Idefics3ForConditionalGeneration

    if not SETDIR.exists():
        pytest.skip("the distinct-60 stimulus set is not present on this box")

    config = Idefics3Config(
        text_config={
            "model_type": "llama",
            "hidden_size": 64,
            "intermediate_size": 128,
            "num_hidden_layers": 4,
            "num_attention_heads": 4,
            "num_key_value_heads": 2,
            "vocab_size": VOCAB,
        },
        vision_config={
            "model_type": "idefics3",
            "hidden_size": 32,
            "intermediate_size": 64,
            "num_hidden_layers": 1,
            "num_attention_heads": 4,
            "image_size": 364,
            "patch_size": 14,
        },
        image_token_id=IMAGE_TOKEN_ID,
        scale_factor=SCALE_FACTOR,
    )
    with torch.no_grad():
        model = Idefics3ForConditionalGeneration(config)
    model.eval()

    family = families.get_family("idefics3")
    family.pin_processor(idefics3_processor, stimuli.CANVAS)
    tokens = family.tokens_per_image(idefics3_processor)
    families.set_active(family, tokens_per_image=tokens)

    runner = Runner(
        model=model,
        processor=idefics3_processor,
        canvas=stimuli.CANVAS,
        # the driver passes the Qwen canvas derived number here and it is wrong for
        # this family by construction; the replacement is the thing under test
        tokens_per_image=stimuli.tokens_per_image(stimuli.CANVAS),
        image_pad_id=family.image_token_id(idefics3_processor),
    )
    items = stimuli.load_items(SETDIR)
    item = items[0]
    images = engine.load_images(SETDIR, item)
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
    prepared = engine.prepare(item, spec, images)
    assert prepared.prompt_text.startswith("<|begin_of_text|>User:<image><image>")
    assert prepared.prompt_text.endswith("<end_of_utterance>\nAssistant:")

    cell = runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    assert [span[1] - span[0] for span in cell.spans] == [tokens, tokens]
    assert cell.spans[0][1] < cell.spans[1][0]
    assert cell.chosen in ("A", "B")
    assert engine.chosen_slot(cell, prepared.legend) in (0, 1)
    assert len(cell.logits) == 2 and len(cell.logprobs) == 2


def test_the_runner_pinned_the_processor_by_itself(rehearsal):
    """``Runner.__post_init__`` routes ``spans.pin_processor`` to the adapter."""
    runner, _item, _images, _family, _tokens = rehearsal
    assert runner.processor.image_processor.do_image_splitting is False


def test_the_derived_count_is_what_was_enforced(rehearsal):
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
    prepared = engine.prepare(item, spec, images)
    clean = runner.score(prepared.prompt_text, prepared.images, prepared.labels)

    _inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
    direction = torch.ones(family.hidden_size(runner.model)) * 3.0
    with hooks.patch_swap(runner.model, 2, spans, direction, alpha=1.0):
        patched = runner.score(prepared.prompt_text, prepared.images, prepared.labels)

    assert patched.logprobs != clean.logprobs, (
        "the swap patch did not change the scored log probabilities on an Idefics3 "
        "decoder layer, so any null it produces on the card would be a null about the "
        "hook and not about the model"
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
        )
        for order in ((0, 1), (1, 0))
    ]
    delta = engine.estimate_delta(runner, prepared, layers=[1, 3])
    assert sorted(delta) == [1, 3]
    for layer in (1, 3):
        assert tuple(delta[layer].shape) == (family.hidden_size(runner.model),)
        assert torch.isfinite(delta[layer]).all()
