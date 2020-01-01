"""LLaVA 1.5 adapter, the second model family.

Why this family. The whole project sits on Qwen2-VL, and Qwen2.5-VL is the same
family, so a second Qwen is not a second family. LLaVA 1.5 is a genuinely different
stack: a frozen CLIP ViT-L/14-336 tower, a two layer MLP projector, and a Vicuna-7B
(Llama) decoder with ordinary one dimensional RoPE. Nothing about the index encoding
is shared with Qwen2-VL's ViT plus M-RoPE design, which is what makes an agreement
between the two informative and a disagreement equally informative.

The three facts this adapter depends on, each verified from the repository's own
files and not from assumption:

* ``config.json`` carries ``"image_token_index": 32000`` and ``added_tokens.json``
  maps ``<image>`` to 32000, so the placeholder is a real single token with a stable
  id, and two placeholders produce two separable runs.
* the model card states, verbatim, "The model supports multi-image and multi-prompt
  generation. Meaning that you can pass multiple images in your prompt." Multi-image
  prompting is a supported use, not a hack on top of a single-image processor.
* ``processor_config.json`` carries ``patch_size: 14``,
  ``num_additional_image_tokens: 1`` and
  ``vision_feature_select_strategy: "default"``, and ``preprocessor_config.json``
  carries a fixed ``crop_size`` of 336 by 336. The token count per image is therefore
  ``(336 // 14) ** 2 + 1 - 1 = 576``, a property of the model rather than of our
  canvas, and this adapter DERIVES it from those fields rather than writing 576 down.
  ``spans.image_spans`` then asserts the derived number against the realised
  ``input_ids`` on every single encode, exactly as it does for Qwen2-VL.

Two differences from the Qwen path that a reader must not miss.

* 576 tokens per image, not 256. The prompt is longer, the spans are longer, and a
  patched forward costs proportionally more. Nothing in the design cares, because
  every span index is derived from the realised ids.
* NO M-RoPE. There is no ``get_rope_index`` here, so the M-RoPE condition records
  "NOT RUN" on this family. That is the honest outcome; the driver already handles
  it and no mrope row is emitted.
"""

from __future__ import annotations

from typing import Any, Tuple

from .base import Family, FamilyError

__all__ = ["Llava15Family"]


class Llava15Family(Family):
    key = "llava15"
    default_model_id = "llava-hf/llava-1.5-7b-hf"
    model_id_prefixes = ("llava-hf/llava-1.5",)
    image_token = "<image>"
    supports_mrope = False
    overrides_token_count = True

    def build_prompt_text(
        self,
        question: str,
        n_images: int = 2,
        filler_mid: str = "",
        filler_pre: str = "",
    ) -> str:
        """The LLaVA 1.5 chat template, written out, byte equal to the canonical one.

        The canonical template, from the repository's ``chat_template.jinja``, renders
        a user turn as the upper-cased role, then EVERY image as ``<image>`` followed
        by a newline, then the text followed by a single space, then the generation
        prompt ``ASSISTANT:``. There is no system turn and no trailing newline.
        ``cputests-family/test_llava_template.py`` asserts byte equality against
        ``processor.apply_chat_template`` at two and three images.

        Filler placement mirrors the Qwen builder exactly: ``filler_pre`` sits before
        the FIRST image, so it shifts every span; ``filler_mid`` sits between
        consecutive images, so it shifts all but the first.
        """
        from ..prompts import assert_filler_neutral

        if n_images < 1:
            raise FamilyError("a prompt with no image has no image spans to locate")
        if filler_pre:
            assert_filler_neutral(filler_pre)
        if filler_mid:
            assert_filler_neutral(filler_mid)
        parts = ["USER: "]
        if filler_pre:
            parts.append(filler_pre + "\n")
        for i in range(n_images):
            if i > 0 and filler_mid:
                parts.append(filler_mid + "\n")
            parts.append(self.image_token + "\n")
        parts.append(question + " ")
        parts.append("ASSISTANT:")
        return "".join(parts)

    def tokens_per_image(self, processor: Any) -> int:
        """``(crop // patch) ** 2 + extra - drop``, read off the live processor."""
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("this processor has no image_processor")
        crop = getattr(image_processor, "crop_size", None)
        if not isinstance(crop, dict) or "height" not in crop or "width" not in crop:
            raise FamilyError(
                "the LLaVA image processor exposes no crop_size, so the image token "
                "count cannot be derived and must not be assumed"
            )
        if int(crop["height"]) != int(crop["width"]):
            raise FamilyError(
                f"crop {crop} is not square, so the patch grid is not square and the "
                "two image slots are not comparable"
            )
        patch = getattr(processor, "patch_size", None)
        if not patch:
            raise FamilyError(
                "this processor carries no patch_size, so it is the pre-4.44 legacy "
                "LLaVA processor that does not expand <image> into a span at all"
            )
        side = int(crop["height"])
        patch = int(patch)
        if side % patch != 0:
            raise FamilyError(f"crop {side} is not a multiple of patch {patch}")
        extra = int(getattr(processor, "num_additional_image_tokens", 0) or 0)
        strategy = getattr(processor, "vision_feature_select_strategy", None)
        if strategy not in ("default", "full"):
            raise FamilyError(
                f"unknown vision_feature_select_strategy {strategy!r}; the class "
                "token is either dropped or kept and guessing changes the count by one"
            )
        drop = 1 if strategy == "default" else 0
        return (side // patch) ** 2 + extra - drop

    def pin_processor(self, processor: Any, canvas: int) -> Any:
        """Validate the geometry. There is nothing to pin, and pinning would break it.

        LLaVA 1.5 centre-crops every input to a fixed 336 square, so the token count
        per image is already deterministic and independent of our canvas. Writing a
        Qwen style pixel BUDGET into ``size`` here would ask for a shortest edge of
        ``canvas * canvas`` pixels, which is why this method exists rather than the
        Qwen one being reused with a flag.
        """
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("processor has no image_processor to validate")
        if not getattr(image_processor, "do_center_crop", False):
            raise FamilyError(
                "centre cropping is off on this LLaVA image processor, so the number "
                "of image tokens depends on the input aspect ratio"
            )
        if not getattr(image_processor, "do_resize", False):
            raise FamilyError("resizing is off, so the crop is not guaranteed to fill")
        self.tokens_per_image(processor)
        return processor

    def load(self, model_id: str, dtype: Any) -> Tuple[Any, Any]:
        from transformers import AutoProcessor, LlavaForConditionalGeneration

        model = LlavaForConditionalGeneration.from_pretrained(
            model_id, dtype=dtype, device_map={"": 0}
        )
        model.eval()
        processor = AutoProcessor.from_pretrained(model_id)
        return model, processor

    def scope_note(self, model_id: str) -> str:
        return (
            f"{model_id}. SECOND FAMILY. CLIP ViT-L/14-336 plus MLP projector plus "
            "Vicuna-7B, 576 image tokens per image, ordinary 1-D RoPE and no M-RoPE. "
            "Numbers from this family and from Qwen2-VL-7B-Instruct are a replication "
            "attempt across families and must be reported side by side, never pooled "
            "into one rate."
        )
