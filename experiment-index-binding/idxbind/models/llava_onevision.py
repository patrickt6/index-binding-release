"""LLaVA-OneVision adapter, the third model family.

Why this family. LLaVA 1.5 answers "does the result survive a CLIP tower and a Llama
decoder", and Qwen2-VL answers it on a native-resolution ViT with M-RoPE. Neither
answers it on ANYRES TILING, where one image is cut into a variable number of 384
pixel tiles and the realised token count is a function of the input resolution rather
than of anything the harness asks for. LLaVA-OneVision is a SigLIP-so400m/14-384
tower, an MLP projector and a QWEN2-7B language decoder with ordinary one dimensional
RoPE, so it shares its text stack family with the anchor and shares nothing else.

Every fact below was read off the model repository's own small config files and off
the installed transformers source, and the load-bearing ones were then CONFIRMED by
pushing two real 448 pixel stimulus images through the real processor on the CPU. No
weights were loaded to establish any of them.

THE FIVE FAMILY SPECIFIC THINGS.

1. THE CHAT TEMPLATE. ``chat_template.json`` in the repository renders a user turn as
   ``<|im_start|>`` then the role then ONE SPACE, then every image as a bare
   ``<image>`` with NO separator, then a newline and the text, then ``<|im_end|>``
   with no trailing newline; the generation prompt is ``<|im_start|>assistant`` and a
   newline. There is no system turn. Note that this is NOT the template in
   ``tokenizer_config.json``, which is the plain Qwen2 chat template and which
   injects a default system turn; ``apply_chat_template`` on the PROCESSOR uses the
   former. ``cputests-family/test_llava_onevision_template.py`` asserts byte equality
   at two and three images.

   READ THIS BEFORE RUNNING ANYTHING. Because the canonical template puts NOTHING
   between consecutive placeholders, a two-image prompt with no filler produces ONE
   contiguous run of image tokens, not two, and ``spans.image_spans`` refuses it by
   design. That is the correct behaviour and not a bug in this adapter: two merged
   slots cannot be told apart, so no direction estimated over them would mean
   anything. Confirmed on the real processor: a flat two-image encode with no filler
   gave a single run of 7398, and the same encode with a neutral ``filler_mid`` gave
   two runs of 3699. A run on this family therefore REQUIRES a non-empty
   ``filler_mid`` (or an equivalent separator), and
   ``requires_separator_between_images`` below records that. Byte equality with the
   canonical form is preserved because the equality requirement is on the NO-FILLER
   case only.

2. THE IMAGE PLACEHOLDER TOKEN. ``<image>``, the same literal as LLaVA 1.5, but a
   DIFFERENT id: ``config.json`` carries ``"image_token_index": 151646`` and
   ``added_tokens.json`` maps ``<image>`` to 151646 under the Qwen2 tokeniser, where
   LLaVA 1.5 uses 32000 under the Llama tokeniser. Running one family's id against
   the other's ids does not raise, it locates zero spans.

3. THE TOKENS PER IMAGE. This is the reason this adapter exists in the shape it does.
   ``processor_config.json`` carries ``num_image_tokens: 729`` (a 384 pixel SigLIP
   image at patch 14 gives a 27 by 27 grid) and ``vision_feature_select_strategy:
   "full"``, and ``preprocessor_config.json`` carries the 36 entry
   ``image_grid_pinpoints`` grid and ``anyres_max_9``. The realised count is then
   ``base 729 + unpadded tile features + newline features``, which depends on the
   INPUT RESOLUTION through ``select_best_resolution``. It is therefore derived here
   by asking the live processor itself, via its own ``_get_num_multimodal_tokens``,
   for the count at the pinned canvas, and never computed by reimplementing that
   arithmetic. Measured on the real processor at the project canvas of 448: 3699
   tokens per image. At 384 or below it is 1485. A hardcoded number would have been
   wrong the first time the canvas moved.

   ONE MORE TRAP, and it is invisible. ``LlavaOnevisionProcessor`` has TWO token count
   regimes. If the caller passes images as a FLAT list, the image processor reports
   ``batch_num_images = [1, 1]``, every image takes the anyres path, and the count is
   the resolution dependent 3699. If the caller passes a NESTED list (one list per
   text sample) it reports ``batch_num_images = [2]``, the multi-image path is taken,
   tiling is skipped entirely and the count is a flat 730 per image. Both were
   measured. ``scoring.Runner.encode`` passes ``list(images)``, which is FLAT, so the
   anyres regime is the one this harness runs in and the one this adapter derives.
   If ``Runner.encode`` is ever changed to nest, this derivation silently becomes
   wrong by a factor of five, which is why ``spans.image_spans`` asserts the realised
   count on every single encode regardless.

4. THE PIXEL PINNING. There is nothing to pin and pinning would break it. The image
   processor's ``size`` is ``{"height": 384, "width": 384}``, the per-tile geometry,
   and a Qwen2-VL style pixel BUDGET written into it would ask for a 200704 pixel
   tile. What ``pin_processor`` does instead is validate the geometry and RECORD THE
   CANVAS on the processor object, because the token count of an anyres model is a
   function of the input size and ``Family.tokens_per_image`` is handed only the
   processor. The adapter itself stays stateless.

5. THE DECODER LAYER STACK. ``model.model.language_model.layers``, the first entry of
   the generic path list, same as LLaVA 1.5 and Qwen2-VL, verified against a tiny
   randomly initialised ``LlavaOnevisionForConditionalGeneration`` built from a
   shrunken config. Hidden size comes from ``config.text_config.hidden_size``.

NO M-ROPE. The text stack is Qwen2, not Qwen2-VL, and neither the model nor its inner
model exposes ``get_rope_index``. The Part B stage 2 mrope condition records "NOT RUN"
on this family, which is the honest outcome and not a failure.
"""

from __future__ import annotations

from typing import Any, Tuple

from .base import Family, FamilyError

__all__ = ["LlavaOnevisionFamily", "CANVAS_ATTR"]

#: Where ``pin_processor`` records the canvas it was pinned at, so that
#: ``tokens_per_image`` can ask the processor for the count AT THAT SIZE. It is
#: written on the processor and not on the adapter because adapters are stateless and
#: a per-adapter cache would survive a canvas change and answer with a stale number.
CANVAS_ATTR = "_idxbind_llava_onevision_canvas"


class LlavaOnevisionFamily(Family):
    key = "llava_onevision"
    default_model_id = "llava-hf/llava-onevision-qwen2-7b-ov-hf"
    model_id_prefixes = ("llava-hf/llava-onevision",)
    image_token = "<image>"
    supports_mrope = False
    overrides_token_count = True

    #: Not part of the base interface. Recorded here because the canonical template
    #: emits consecutive placeholders with nothing between them, so with no filler the
    #: two image spans MERGE into one run and ``spans.image_spans`` refuses the encode.
    #: A run on this family needs a non-empty ``filler_mid``.
    requires_separator_between_images = True

    # -- the template ------------------------------------------------------ #

    def build_prompt_text(
        self,
        question: str,
        n_images: int = 2,
        filler_mid: str = "",
        filler_pre: str = "",
    ) -> str:
        """The LLaVA-OneVision chat template, byte equal to the canonical one.

        The canonical form, from the repository's ``chat_template.json``, at two
        images and with the newlines written out as escapes::

            <|im_start|>user <image><image>\\nQUESTION<|im_end|><|im_start|>assistant\\n

        One space after the role, no separator between placeholders, one newline
        before the text, no newline after ``<|im_end|>``, and no system turn.

        Filler placement mirrors the Qwen builder exactly, including its surrounding
        newlines: ``filler_pre`` sits before the FIRST image so it shifts every span,
        and ``filler_mid`` sits between consecutive images so it shifts all but the
        first. On this family the mid filler is doing a second job as well, because it
        is what keeps the two image token runs separable at all.
        """
        from ..prompts import assert_filler_neutral

        if n_images < 1:
            raise FamilyError("a prompt with no image has no image spans to locate")
        if filler_pre:
            assert_filler_neutral(filler_pre)
        if filler_mid:
            assert_filler_neutral(filler_mid)
        parts = ["<|im_start|>user "]
        if filler_pre:
            parts.append(filler_pre + "\n")
        for i in range(n_images):
            if i > 0 and filler_mid:
                parts.append("\n" + filler_mid + "\n")
            parts.append(self.image_token)
        parts.append("\n" + question)
        parts.append("<|im_end|><|im_start|>assistant\n")
        return "".join(parts)

    # -- tokens ------------------------------------------------------------ #

    def tokens_per_image(self, processor: Any) -> int:
        """The realised count AT THE PINNED CANVAS, asked of the processor itself.

        This does not reimplement the anyres arithmetic. It calls the processor's own
        ``_get_num_multimodal_tokens``, which is the same code that
        ``LlavaOnevisionProcessor.__call__`` uses to expand the placeholder, so the
        number returned here is the number that will appear in ``input_ids``.
        ``spans.image_spans`` then asserts it against the realised ids on every
        encode, which is the check that is actually trusted.
        """
        canvas = getattr(processor, CANVAS_ATTR, None)
        if not canvas:
            raise FamilyError(
                "the token count of an anyres model is a function of the input size, "
                "and this processor has not been pinned to a canvas. Call "
                "pin_processor first; guessing a count here is exactly the hardcode "
                "this adapter exists to avoid"
            )
        counter = getattr(processor, "_get_num_multimodal_tokens", None)
        if counter is None:
            raise FamilyError(
                "this processor exposes no _get_num_multimodal_tokens, so it is not "
                "the LlavaOnevisionProcessor this adapter was written against and "
                "the image token count cannot be derived from it"
            )
        side = int(canvas)
        data = counter(image_sizes=[[side, side]])
        counts = getattr(data, "num_image_tokens", None)
        if not counts:
            raise FamilyError(
                "the processor returned no per-image token count for a "
                f"{side} by {side} image"
            )
        tokens = int(counts[0])
        if tokens <= 0:
            raise FamilyError(f"derived a non-positive token count {tokens}")
        return tokens

    def pin_processor(self, processor: Any, canvas: int) -> Any:
        """Validate the geometry and RECORD the canvas. Nothing is written to size.

        Writing a Qwen2-VL style pixel budget into ``size`` here would ask for a tile
        of ``canvas * canvas`` pixels on a side, which is why this method exists
        rather than the Qwen one being reused behind a flag. What must be recorded
        instead is the canvas, because unlike LLaVA 1.5 this family's token count is
        not fixed by a centre crop; it is a function of the input resolution.
        """
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("processor has no image_processor to validate")
        if int(canvas) <= 0:
            raise FamilyError(f"canvas {canvas} is not a positive edge length")
        if not getattr(image_processor, "do_resize", False):
            raise FamilyError(
                "resizing is off on this LLaVA-OneVision image processor, so the "
                "tile grid does not follow image_grid_pinpoints and the number of "
                "image tokens is not the number derived here"
            )
        size = getattr(image_processor, "size", None)
        if not isinstance(size, dict):
            raise FamilyError("the image processor exposes no size dictionary")
        if "shortest_edge" not in size:
            if "height" not in size or "width" not in size:
                raise FamilyError(f"unreadable image processor size {size}")
            if int(size["height"]) != int(size["width"]):
                raise FamilyError(
                    f"tile size {size} is not square, so the per-tile patch grid is "
                    "not square and the two image slots are not comparable"
                )
        if not getattr(image_processor, "image_grid_pinpoints", None):
            raise FamilyError(
                "this image processor carries no image_grid_pinpoints, so it is not "
                "the anyres processor this adapter was written against"
            )
        if not getattr(processor, "num_image_tokens", None):
            raise FamilyError(
                "this processor carries no num_image_tokens, so the base grid size "
                "cannot be read and the count would have to be assumed"
            )
        strategy = getattr(processor, "vision_feature_select_strategy", None)
        if strategy not in ("default", "full"):
            raise FamilyError(
                f"unknown vision_feature_select_strategy {strategy!r}; the class "
                "token is either dropped or kept and guessing changes the count by one"
            )
        setattr(processor, CANVAS_ATTR, int(canvas))
        self.tokens_per_image(processor)   # raises if the count is not derivable
        return processor

    # -- the model --------------------------------------------------------- #

    def load(self, model_id: str, dtype: Any) -> Tuple[Any, Any]:
        from transformers import AutoProcessor, LlavaOnevisionForConditionalGeneration

        model = LlavaOnevisionForConditionalGeneration.from_pretrained(
            model_id, dtype=dtype, device_map={"": 0}
        )
        model.eval()
        processor = AutoProcessor.from_pretrained(model_id)
        return model, processor

    def scope_note(self, model_id: str) -> str:
        return (
            f"{model_id}. THIRD FAMILY. SigLIP-so400m/14-384 tower with ANYRES TILING "
            "plus MLP projector plus a Qwen2-7B decoder, ordinary 1-D RoPE and no "
            "M-RoPE. The image token count is a function of the input resolution and "
            "is derived from the processor at the pinned canvas, not fixed. Numbers "
            "from this family, from LLaVA 1.5 and from Qwen2-VL-7B-Instruct are a "
            "replication attempt across families and must be reported side by side, "
            "never pooled into one rate."
        )
