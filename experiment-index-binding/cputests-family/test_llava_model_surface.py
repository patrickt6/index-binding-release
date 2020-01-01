"""Where the hooks go on the second family, checked on a TINY RANDOM LLaVA.

No weights are downloaded and no card is touched here. The model is built from a
shrunken copy of the real ``config.json`` (two decoder layers, hidden size 64), so it
has the REAL module tree of ``LlavaForConditionalGeneration`` under this exact
transformers version while costing a few megabytes. That is the only thing the layer
stack accessor needs to be right about.

``hooks.decoder_layers`` is deliberately not modified by this port: its generic path
list already resolves ``model.model.language_model.layers``, which is where LLaVA
keeps its stack. This file asserts that the generic resolver and the adapter's own
resolver return THE SAME object, so the two cannot drift apart silently.
"""

from __future__ import annotations

import pytest

from idxbind import hooks, models as families


@pytest.fixture(scope="module")
def tiny_llava():
    torch = pytest.importorskip("torch")
    transformers = pytest.importorskip("transformers")
    from transformers import LlavaConfig, LlavaForConditionalGeneration

    config = LlavaConfig(
        text_config={
            "model_type": "llama",
            "hidden_size": 64,
            "intermediate_size": 128,
            "num_hidden_layers": 2,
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
    return model


def test_the_adapter_finds_the_decoder_stack(tiny_llava):
    family = families.get_family("llava15")
    stack = family.decoder_layers(tiny_llava)
    assert len(stack) == 2


def test_the_adapter_and_the_generic_resolver_agree(tiny_llava):
    """If these ever diverge, the hooks and the direction land in different places."""
    family = families.get_family("llava15")
    assert family.decoder_layers(tiny_llava) is hooks.decoder_layers(tiny_llava)
    assert hooks.n_layers(tiny_llava) == 2


def test_hidden_size_comes_from_the_text_config(tiny_llava):
    family = families.get_family("llava15")
    assert family.hidden_size(tiny_llava) == 64


def test_a_forward_hook_on_the_stack_sees_the_residual_stream(tiny_llava):
    """The patch code path is shared, so it is enough to see the tensor arrive."""
    torch = pytest.importorskip("torch")
    from idxbind.spans import Span

    ids = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8]])
    spans = [Span(1, 3), Span(4, 6)]
    with hooks.capture_span_means(tiny_llava, [0, 1], spans) as store:
        with torch.no_grad():
            tiny_llava(input_ids=ids)
    assert sorted(store) == [0, 1]
    for layer in (0, 1):
        assert len(store[layer]) == 2
        assert tuple(store[layer][0].shape) == (64,)


def test_the_family_declares_no_mrope(tiny_llava):
    """Part B stage 2's mrope condition records NOT RUN here, and that is honest."""
    from idxbind import mrope

    family = families.get_family("llava15")
    assert family.supports_mrope is False
    assert getattr(tiny_llava, "get_rope_index", None) is None
    assert getattr(getattr(tiny_llava, "model", None), "get_rope_index", None) is None
    with pytest.raises(mrope.MropeError, match="no get_rope_index"):
        mrope.rope_index(tiny_llava, {"input_ids": None})


def test_float32_pixels_do_not_need_a_cast_on_this_stack(tiny_llava):
    """Checked rather than assumed, because Qwen2-VL and LLaVA differ here.

    ``Qwen2VLModel`` casts the pixels to the vision tower dtype itself.
    ``LlavaModel.get_image_features`` in transformers 4.57.6 does NOT, it hands them
    straight to the CLIP tower, and the harness moves inputs across devices but never
    across dtypes. The reason that is still safe is one level further down:
    ``CLIPVisionEmbeddings.forward`` does ``pixel_values.to(dtype=target_dtype)``
    where the target is the patch embedding's own dtype. This test pins that, so if a
    future transformers drops the cast the failure lands here with an explanation
    rather than on the card at hour two of a battery.
    """
    torch = pytest.importorskip("torch")

    model = tiny_llava.to(torch.bfloat16)
    try:
        ids = torch.tensor([[1] + [32000] * 576 + [2]])
        pixels = torch.zeros(1, 3, 336, 336, dtype=torch.float32)
        with torch.no_grad():
            out = model(input_ids=ids, pixel_values=pixels)
        assert out.logits.shape[1] == ids.shape[1]
    finally:
        tiny_llava.to(torch.float32)


def test_the_qwen_family_still_declares_mrope():
    assert families.get_family("qwen2vl").supports_mrope is True
