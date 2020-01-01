"""Where the hooks go on Idefics3, checked on a TINY RANDOM Idefics3.

No weights are downloaded and no card is touched. The model is built from a shrunken
config (two decoder layers, hidden size 64, a one layer vision tower) so it has the REAL
module tree of ``Idefics3ForConditionalGeneration`` under this transformers version.

The decoder stack is at ``model.model.text_model.layers``, the same unusual path SmolVLM
uses and the one appended to ``hooks._LAYER_PATHS`` for that port. Verified here on this
model class rather than assumed from the relationship between the two.

The vision grid is deliberately NOT shrunk: ``image_size`` stays 364 and ``patch_size``
stays 14, so with the scale-2 pixel shuffle the connector emits the real 169 features
per view, and the placeholder accounting is exercised end to end.
"""

from __future__ import annotations

import pytest

from idxbind import hooks, models as families

VOCAB = 128300
IMAGE_TOKEN_ID = 128257
SCALE_FACTOR = 2
TOKENS_PER_VIEW = 169     # (364 // 14) ** 2 // 2 ** 2


def _config():
    from transformers import Idefics3Config

    return Idefics3Config(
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


@pytest.fixture(scope="module")
def tiny_idefics():
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    from transformers import Idefics3ForConditionalGeneration

    with torch.no_grad():
        model = Idefics3ForConditionalGeneration(_config())
    model.eval()
    return model


def test_the_adapter_finds_the_decoder_stack(tiny_idefics):
    family = families.get_family("idefics3")
    assert len(family.decoder_layers(tiny_idefics)) == 2


def test_the_stack_really_lives_at_the_unusual_path(tiny_idefics):
    family = families.get_family("idefics3")
    assert family.decoder_layers(tiny_idefics) is tiny_idefics.model.text_model.layers
    assert getattr(getattr(tiny_idefics, "model"), "language_model", None) is None


def test_the_adapter_and_the_generic_resolver_agree(tiny_idefics):
    """If these ever diverge, the hooks and the direction land in different places."""
    family = families.get_family("idefics3")
    assert family.decoder_layers(tiny_idefics) is hooks.decoder_layers(tiny_idefics)
    assert hooks.n_layers(tiny_idefics) == 2


def test_hidden_size_comes_from_the_text_config(tiny_idefics):
    family = families.get_family("idefics3")
    assert family.hidden_size(tiny_idefics) == 64


def test_a_forward_hook_on_the_stack_sees_the_residual_stream(tiny_idefics):
    torch = pytest.importorskip("torch")
    from idxbind.spans import Span

    ids = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8]])
    spans = [Span(1, 3), Span(4, 6)]
    with hooks.capture_span_means(tiny_idefics, [0, 1], spans) as store:
        with torch.no_grad():
            tiny_idefics(input_ids=ids)
    assert sorted(store) == [0, 1]
    for layer in (0, 1):
        assert len(store[layer]) == 2
        assert tuple(store[layer][0].shape) == (64,)


def test_the_family_declares_no_mrope(tiny_idefics):
    """The text stack is Llama 3. There is no get_rope_index here."""
    from idxbind import mrope

    family = families.get_family("idefics3")
    assert family.supports_mrope is False
    assert getattr(tiny_idefics, "get_rope_index", None) is None
    assert getattr(getattr(tiny_idefics, "model", None), "get_rope_index", None) is None
    with pytest.raises(mrope.MropeError, match="no get_rope_index"):
        mrope.rope_index(tiny_idefics, {"input_ids": None})


def test_the_placeholder_accounting_matches_end_to_end(tiny_idefics):
    """Two views, 169 placeholders each, and transformers raises if they disagree.

    The pixels are non-zero on purpose: this model family treats an ALL-ZERO view as
    padding and drops it before the tower runs, which surfaces as an ``IndexError``
    deep inside the merger rather than as anything a reader would connect to padding.
    Recorded first on SmolVLM2 and re-checked here.
    """
    torch = pytest.importorskip("torch")

    ids = torch.tensor([[1] + [IMAGE_TOKEN_ID] * (2 * TOKENS_PER_VIEW) + [2]])
    generator = torch.Generator().manual_seed(0)
    pixels = torch.rand(1, 2, 3, 364, 364, generator=generator, dtype=torch.float32)
    with torch.no_grad():
        out = tiny_idefics(input_ids=ids, pixel_values=pixels)
    assert out.logits.shape[1] == ids.shape[1]


def test_the_qwen_family_still_declares_mrope():
    assert families.get_family("qwen2vl").supports_mrope is True
