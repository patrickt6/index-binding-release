"""Where the hooks go on SmolVLM2, checked on a TINY RANDOM SmolVLM.

No weights are downloaded and no card is touched. The model is built from a shrunken
config (two decoder layers, hidden size 64, a one layer vision tower), so it has the
REAL module tree of ``SmolVLMForConditionalGeneration`` under this exact transformers
version while costing a few megabytes.

THE FINDING THIS FILE EXISTS FOR. SmolVLM keeps its decoder stack at
``model.model.text_model.layers``, which is NOT one of the paths the other three
families resolve through and which the shared resolver in ``hooks`` did not know
before this port. That path was APPENDED to ``hooks._LAYER_PATHS``, at the end, so it
cannot change where any other family's hooks land, and it is put FIRST in the
adapter's own ``layer_paths``. Both resolvers are asserted here to return the SAME
object; if they ever diverge the direction is estimated in one place and patched in
another, which produces a clean null and no error.

The vision tower's grid is deliberately NOT shrunk: ``image_size`` stays 384 and
``patch_size`` stays 14, so with the scale-3 pixel shuffle the connector emits the
real 81 features per view. That is what makes the placeholder count the model computes
agree with the count the processor writes, and disagreement there is a hard error
inside transformers rather than a silent one.
"""

from __future__ import annotations

import pytest

from idxbind import hooks, models as families

VOCAB = 49280            # SmolLM2's vocabulary, so id 49190 is addressable
IMAGE_TOKEN_ID = 49190
SCALE_FACTOR = 3
TOKENS_PER_VIEW = 81     # (384 // 14) ** 2 // 3 ** 2


def _config():
    from transformers import SmolVLMConfig

    return SmolVLMConfig(
        text_config={
            "model_type": "llama",
            "hidden_size": 64,
            "intermediate_size": 128,
            "num_hidden_layers": 2,
            "num_attention_heads": 4,
            "num_key_value_heads": 2,
            "vocab_size": VOCAB,
        },
        vision_config={
            "model_type": "smolvlm_vision",
            "hidden_size": 32,
            "intermediate_size": 64,
            "num_hidden_layers": 1,
            "num_attention_heads": 4,
            "image_size": 384,
            "patch_size": 14,
        },
        image_token_id=IMAGE_TOKEN_ID,
        scale_factor=SCALE_FACTOR,
    )


@pytest.fixture(scope="module")
def tiny_smol():
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    from transformers import SmolVLMForConditionalGeneration

    with torch.no_grad():
        model = SmolVLMForConditionalGeneration(_config())
    model.eval()
    return model


def test_the_adapter_finds_the_decoder_stack(tiny_smol):
    family = families.get_family("smolvlm2")
    stack = family.decoder_layers(tiny_smol)
    assert len(stack) == 2


def test_the_stack_really_lives_at_the_unusual_path(tiny_smol):
    """Pinned, because this is the one structural surprise of the port."""
    family = families.get_family("smolvlm2")
    assert family.decoder_layers(tiny_smol) is tiny_smol.model.text_model.layers
    # and none of the paths the other families use resolves it
    assert getattr(getattr(tiny_smol, "model"), "language_model", None) is None


def test_the_adapter_and_the_generic_resolver_agree(tiny_smol):
    """If these ever diverge, the hooks and the direction land in different places."""
    family = families.get_family("smolvlm2")
    assert family.decoder_layers(tiny_smol) is hooks.decoder_layers(tiny_smol)
    assert hooks.n_layers(tiny_smol) == 2


def test_hidden_size_comes_from_the_text_config(tiny_smol):
    family = families.get_family("smolvlm2")
    assert family.hidden_size(tiny_smol) == 64


def test_a_forward_hook_on_the_stack_sees_the_residual_stream(tiny_smol):
    """The patch code path is shared, so it is enough to see the tensor arrive."""
    torch = pytest.importorskip("torch")
    from idxbind.spans import Span

    ids = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8]])
    spans = [Span(1, 3), Span(4, 6)]
    with hooks.capture_span_means(tiny_smol, [0, 1], spans) as store:
        with torch.no_grad():
            tiny_smol(input_ids=ids)
    assert sorted(store) == [0, 1]
    for layer in (0, 1):
        assert len(store[layer]) == 2
        assert tuple(store[layer][0].shape) == (64,)


def test_the_family_declares_no_mrope(tiny_smol):
    """The text stack is Llama-architecture SmolLM2. There is no get_rope_index here."""
    from idxbind import mrope

    family = families.get_family("smolvlm2")
    assert family.supports_mrope is False
    assert getattr(tiny_smol, "get_rope_index", None) is None
    assert getattr(getattr(tiny_smol, "model", None), "get_rope_index", None) is None
    with pytest.raises(mrope.MropeError, match="no get_rope_index"):
        mrope.rope_index(tiny_smol, {"input_ids": None})


def test_the_placeholder_accounting_matches_end_to_end(tiny_smol):
    """Two views, 81 placeholders each, and transformers raises if they disagree.

    This also pins the dtype question, which the four families differ on: the pixels
    are handed in as float32 against a bfloat16 tower. If a future transformers drops
    the cast that currently absorbs that, the failure lands here with an explanation
    rather than on the card at hour two of a battery.

    THE PIXELS MUST NOT BE ALL ZERO, and that is a real SmolVLM fact rather than a
    test convenience. ``SmolVLMModel.get_image_features`` treats an ALL-ZERO view as
    padding and drops it before the tower runs, so a zero tensor of two views yields
    one set of hidden states, the placeholder accounting then disagrees, and the
    failure surfaces as an ``IndexError`` deep inside ``inputs_merger`` rather than as
    anything a reader would connect to padding. Real stimulus images are never all
    zero, so this only bites synthetic inputs, but it bit this file first.
    """
    torch = pytest.importorskip("torch")

    model = tiny_smol.to(torch.bfloat16)
    try:
        ids = torch.tensor([[1] + [IMAGE_TOKEN_ID] * (2 * TOKENS_PER_VIEW) + [2]])
        generator = torch.Generator().manual_seed(0)
        pixels = torch.rand(1, 2, 3, 384, 384, generator=generator, dtype=torch.float32)
        with torch.no_grad():
            out = model(input_ids=ids, pixel_values=pixels)
        assert out.logits.shape[1] == ids.shape[1]
    finally:
        tiny_smol.to(torch.float32)


def test_an_all_zero_view_is_dropped_as_padding(tiny_smol):
    """The finding above, pinned as its own fact so it is not lost in a docstring."""
    torch = pytest.importorskip("torch")

    ids = torch.tensor([[1] + [IMAGE_TOKEN_ID] * (2 * TOKENS_PER_VIEW) + [2]])
    pixels = torch.zeros(1, 2, 3, 384, 384, dtype=torch.float32)
    with pytest.raises(IndexError):
        with torch.no_grad():
            tiny_smol(input_ids=ids, pixel_values=pixels)


def test_the_qwen_family_still_declares_mrope():
    assert families.get_family("qwen2vl").supports_mrope is True
