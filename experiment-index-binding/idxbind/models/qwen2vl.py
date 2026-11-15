"""Qwen2-VL adapter. THE BEHAVIOUR HERE IS FROZEN.

Every number produced so far came through this path, so this adapter
is a transcription of the code that produced them and not a rewrite of it. The chat
template is not re-implemented here; it delegates to
``prompts.build_prompt_text_qwen2vl``, which holds the original body unchanged, and
``cputests-family/test_qwen_path_unchanged.py`` compares 50 rendered prompts and a
24-cell stub Part A run against fixtures recorded from the pre-port code.
"""

from __future__ import annotations

from typing import Any, Tuple

from .base import Family, FamilyError

__all__ = ["Qwen2VLFamily"]


class Qwen2VLFamily(Family):
    key = "qwen2vl"
    default_model_id = "Qwen/Qwen2-VL-7B-Instruct"
    model_id_prefixes = ("qwen/qwen2-vl", "qwen/qwen2.5-vl")
    image_token = "<|image_pad|>"
    supports_mrope = True
    overrides_token_count = False

    def build_prompt_text(
        self,
        question: str,
        n_images: int = 2,
        filler_mid: str = "",
        filler_pre: str = "",
    ) -> str:
        from .. import prompts

        return prompts.build_prompt_text_qwen2vl(
            question, n_images=n_images, filler_mid=filler_mid, filler_pre=filler_pre
        )

    def tokens_per_image(self, processor: Any) -> int:
        """``(canvas // 28) ** 2`` under a pinned pixel budget, read back from it.

        The pixel budget is what ``pin_processor`` wrote, so this reads the realised
        setting rather than the requested canvas. ``spans.image_spans`` asserts the
        count that actually appears in ``input_ids`` regardless.
        """
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("this processor has no image_processor")
        budget = getattr(image_processor, "max_pixels", None)
        if not budget or budget != getattr(image_processor, "min_pixels", None):
            raise FamilyError(
                "the Qwen2-VL pixel budget is not pinned, so the number of image "
                "tokens is dynamic and the two slots are not comparable. Call "
                "pin_processor first."
            )
        side = int(round(float(budget) ** 0.5))
        if side % 28 != 0:
            raise FamilyError(
                f"pinned side {side} is not a multiple of 28, so the merged patch "
                "grid is not square"
            )
        return (side // 28) ** 2

    def pin_processor(self, processor: Any, canvas: int) -> Any:
        """The original body of ``spans.pin_processor``, moved, not changed."""
        target = int(canvas) * int(canvas)
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("processor has no image_processor to pin")
        image_processor.min_pixels = target
        image_processor.max_pixels = target
        size = getattr(image_processor, "size", None)
        if isinstance(size, dict):
            size["shortest_edge"] = target
            size["longest_edge"] = target
        return processor

    def load(self, model_id: str, dtype: Any) -> Tuple[Any, Any]:
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration

        model_class = Qwen2VLForConditionalGeneration
        if model_id.lower().startswith("qwen/qwen2.5-vl"):
            from transformers import Qwen2_5_VLForConditionalGeneration

            model_class = Qwen2_5_VLForConditionalGeneration
        model = model_class.from_pretrained(
            model_id, dtype=dtype, device_map={"": 0}
        )
        model.eval()
        processor = AutoProcessor.from_pretrained(model_id)
        return model, processor

    def scope_note(self, model_id: str) -> str:
        if model_id.lower().startswith("qwen/qwen2.5-vl"):
            return f"Qwen2.5-VL checkpoint {model_id}. Report separately from Qwen2-VL runs."
        return (
            "Qwen2-VL-7B-Instruct. The source method description this "
            "reimplements ran Qwen2.5-VL-3B-Instruct on MPS. Different model and "
            "different size; numbers from the two must never be merged into one "
            "table."
        )
