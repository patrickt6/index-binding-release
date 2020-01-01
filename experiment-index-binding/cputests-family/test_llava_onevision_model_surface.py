"""Where the hooks go on the anyres family, checked on a TINY RANDOM LLaVA-OneVision.

No weights are downloaded and no card is touched. The model is built from a shrunken
config (two decoder layers, hidden size 64, a one layer vision tower), so it has the
REAL module tree of ``LlavaOnevisionForConditionalGeneration`` under this exact
transformers version while costing a few megabytes.

The vision tower is deliberately NOT shrunk in its grid: ``image_size`` stays 384 and
``patch_size`` stays 14, so the tower emits the real 729 features per tile. That is
what makes the placeholder count the model computes agree with the count the processor
writes, and disagreement there is a hard error inside transformers rather than a
silent one, so it is worth paying a one layer forward to exercise it.

``hooks.decoder_layers`` is not modified by this port: its generic path list already
resolves ``model.model.language_model.layers``. This file asserts that the generic
resolver and the adapter's own resolver return THE SAME object.
"""

from __future__ import annotations

import pytest

from idxbind import hooks, models as families

VOCAB = 151936          # Qwen2's vocabulary, so id 151646 is addressable
IMAGE_TOKEN_INDEX = 151646


def _config():
    from transformers import LlavaOnevisionConfig

    return LlavaOnevisionConfig(
        text_config={
            "model_type": "qwen2",
            "hidden_size": 64,
            "intermediate_size": 128,
            "num_hidden_layers": 2,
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
        vision_feature_select_strategy="full",
        vision_feature_layer=-1,
        vision_aspect_ratio="anyres_max_9",
        image_grid_pinpoints=[[384, 384], [384, 768], [768, 384], [768, 768]],
    )


@pytest.fixture(scope="module")
def tiny_ov():
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    from transformers import LlavaOnevisionForConditionalGeneration

    with torch.no_grad():
        model = LlavaOnevisionForConditionalGeneration(_config())
    model.eval()
    return model


def test_the_adapter_finds_the_decoder_stack(tiny_ov):
    family = families.get_family("llava_onevision")
    stack = family.decoder_layers(tiny_ov)
    assert len(stack) == 2


def test_the_adapter_and_the_generic_resolver_agree(tiny_ov):
    """If these ever diverge, the hooks and the direction land in different places."""
    family = families.get_family("llava_onevision")
    assert family.decoder_layers(tiny_ov) is hooks.decoder_layers(tiny_ov)
    assert hooks.n_layers(tiny_ov) == 2


def test_hidden_size_comes_from_the_text_config(tiny_ov):
    family = families.get_family("llava_onevision")
    assert family.hidden_size(tiny_ov) == 64


def test_a_forward_hook_on_the_stack_sees_the_residual_stream(tiny_ov):
    """The patch code path is shared, so it is enough to see the tensor arrive."""
    torch = pytest.importorskip("torch")
    from idxbind.spans import Span

    ids = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8]])
    spans = [Span(1, 3), Span(4, 6)]
    with hooks.capture_span_means(tiny_ov, [0, 1], spans) as store:
        with torch.no_grad():
            tiny_ov(input_ids=ids)
    assert sorted(store) == [0, 1]
    for layer in (0, 1):
        assert len(store[layer]) == 2
        assert tuple(store[layer][0].shape) == (64,)


def test_the_family_declares_no_mrope(tiny_ov):
    """The text stack is Qwen2, not Qwen2-VL. There is no get_rope_index here."""
    from idxbind import mrope

    family = families.get_family("llava_onevision")
    assert family.supports_mrope is False
    assert getattr(tiny_ov, "get_rope_index", None) is None
    assert getattr(getattr(tiny_ov, "model", None), "get_rope_index", None) is None
    with pytest.raises(mrope.MropeError, match="no get_rope_index"):
        mrope.rope_index(tiny_ov, {"input_ids": None})


def test_float32_pixels_do_not_need_a_cast_on_this_stack(tiny_ov):
    """Checked rather than assumed, because the three families differ here.

    ``Qwen2VLModel`` casts the pixels to the vision tower dtype itself.
    ``LlavaOnevisionModel.get_image_features`` in transformers 4.57.6 does NOT, it
    hands them straight to the SigLIP tower. The reason that is still safe is one
    level further down: ``SiglipVisionEmbeddings.forward`` does
    ``pixel_values.to(dtype=target_dtype)`` where the target is the patch embedding's
    own dtype. This test pins that, so if a future transformers drops the cast the
    failure lands here with an explanation rather than on the card at hour two of a
    battery.

    It also exercises the placeholder accounting end to end: the number of
    ``<image>`` ids in the prompt must equal the number of features the model builds,
    and transformers raises if it does not.
    """
    torch = pytest.importorskip("torch")

    # one 384 by 384 image. Anyres selects the 384 by 384 pinpoint, which is ONE tile
    # on top of the base view, so pixel_values carries two patches and the realised
    # count is 1485: 729 base features plus the unpadded tile features plus the
    # per-row newline features. That 1485 is the same number the real processor
    # reports at a 384 canvas, and it is asserted against the processor in
    # test_llava_onevision_spans.py.
    tokens = 1485
    model = tiny_ov.to(torch.bfloat16)
    try:
        ids = torch.tensor([[1] + [IMAGE_TOKEN_INDEX] * tokens + [2]])
        pixels = torch.zeros(1, 2, 3, 384, 384, dtype=torch.float32)
        image_sizes = torch.tensor([[384, 384]])
        with torch.no_grad():
            out = model(
                input_ids=ids,
                pixel_values=pixels,
                image_sizes=image_sizes,
                batch_num_images=torch.tensor([1]),
            )
        assert out.logits.shape[1] == ids.shape[1]
    finally:
        tiny_ov.to(torch.float32)


def test_the_qwen_family_still_declares_mrope():
    assert families.get_family("qwen2vl").supports_mrope is True
