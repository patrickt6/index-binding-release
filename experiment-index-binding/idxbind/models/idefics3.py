"""Idefics3 adapter, the FIFTH model family and the second architecturally distant one.

Why this family. SmolVLM2 is the first registered model that differs from the Qwen2-VL
anchor on both halves, and Idefics3-8B-Llama3 is the second: a SigLIP so400m/14-364
tower, a PIXEL SHUFFLE connector with scale factor 2, and a LLAMA-3-8B decoder with
ordinary one dimensional RoPE. It passed the Part A entry pre screen at accuracy
1.0000. Against SmolVLM2 it holds the connector type constant and changes the decoder
and the scale, which is the useful contrast; against Qwen2-VL it shares nothing.

Idefics3 is SmolVLM's ancestor and the two processors are close relatives, so the
structural findings recorded in ``smolvlm2.py`` all reappear here. They were
nevertheless RE-MEASURED on the real Idefics3 processor rather than assumed, and the
constants differ: 364 pixel tiles, not 384; scale factor 2, not 3; 169 image tokens
per view, not 81; ``<|begin_of_text|>`` in the template header, not ``<|im_start|>``;
and image token id 128257, not 49190. Copying an adapter and changing its strings is
exactly how a wrong count ships, so every number below was derived from the live
processor and confirmed on real encodes. NO WEIGHTS WERE LOADED.

THE FIVE FAMILY SPECIFIC THINGS.

1. THE CHAT TEMPLATE. From the processor's own ``apply_chat_template`` on transformers
   4.57.6, at two images::

       <|begin_of_text|>User:<image><image>QUESTION<end_of_utterance>\\nAssistant:

   Same shape as SmolVLM2's with a different header token. No space and no newline
   after ``User:``, no separator between placeholders, the question butted straight up
   against the last placeholder, one newline before ``Assistant:``, nothing after the
   colon, no system turn. ``cputests-family/test_idefics3_template.py`` asserts byte
   equality at two AND three images.

   ONE QUIRK THAT IS NOT A DEFECT AND MUST NOT BE "FIXED". ``<|begin_of_text|>`` is the
   Llama-3 BOS token, and the tokeniser adds a BOS of its own when the templated text
   is encoded. MEASURED: the realised ``input_ids`` begin ``[128000, 128000, ...]``, a
   DOUBLE BOS. That is what the canonical pipeline itself produces, because the
   canonical pipeline is ``apply_chat_template`` followed by the processor with default
   ``add_special_tokens``, and this builder is byte equal to the first half of it.
   Dropping the literal from the template would make our ids differ from every other
   published Idefics3 run, which is a worse problem than the duplicate. It is recorded
   as an observed property and its effect on the model is UNVERIFIED here.

2. THE IMAGE PLACEHOLDER TOKEN. ``<image>``, id 128257. FOURTH family in this registry
   to share that literal and the fourth distinct id: 32000 on LLaVA 1.5, 151646 on
   LLaVA-OneVision, 49190 on SmolVLM2. A wrong id does not raise, it locates zero
   spans, so the id is derived from the live tokeniser and cross-checked against the
   processor's declared ``image_token_id``.

3. THE TOKENS PER IMAGE. Derived from the live processor's ``image_seq_len``, which is
   169: a 364 pixel SigLIP view at patch 14 gives a 26 by 26 grid and the scale-2 pixel
   shuffle divides that by 4. That arithmetic is an EXPLANATION, not the computation,
   because the scale factor lives on the model config and this method is handed only a
   processor. ``spans.image_spans`` asserts 169 against the realised ``input_ids`` on
   every encode.

4. THE PIXEL PINNING, AND THE TRAP THAT DOMINATES BOTH THIS PORT AND SMOLVLM2'S. The
   shipped ``Idefics3ImageProcessor`` has ``do_image_splitting=True``: it resizes each
   image so its longest edge is 1456, cuts it into a 4 by 4 grid of 364 pixel tiles,
   and expands every tile plus a global view into its OWN run of 169 image tokens.
   MEASURED: a two image prompt realises THIRTY FOUR runs, at 364, 448 and 1200 pixels
   alike, since the 1456 resize erases the input size. ``spans.image_spans`` refuses
   that, correctly: seventeen fragments per picture are not one index slot.
   ``pin_processor`` sets ``do_image_splitting = False``, which leaves the global view
   alone, gives one run of 169 per image, and makes the count independent of the input
   resolution (measured at 364, 448 and 1200). That is the analogue of Qwen2-VL's
   ``min_pixels == max_pixels`` pinning, and it carries the same scope limitation: the
   pre screen scored 1.0000 WITH splitting, so task competence at this setting has to
   be re-established before the numbers are used.

5. THE DECODER LAYER STACK. ``model.model.text_model.layers``, the same unusual path
   SmolVLM uses and the one appended to ``hooks._LAYER_PATHS`` for that port; verified
   against a tiny randomly initialised ``Idefics3ForConditionalGeneration`` on this
   transformers version. Hidden size is 4096, from ``config.text_config.hidden_size``.

NO MERGED SPAN HAZARD, as on SmolVLM2 and unlike LLaVA-OneVision. The two placeholders
are adjacent in the canonical template, but the processor fences each expansion, and
MEASURED on real ids with no filler the tokens between the two runs decode as
``<fake_token_around_image><fake_token_around_image><global-img>``. Two separable runs,
no separator required, no pre-registration decision owed.

NO M-RoPE. The text stack is Llama 3; neither the model nor its inner model exposes
``get_rope_index``, so the Part B stage 2 mrope condition records "NOT RUN".
"""

from __future__ import annotations

from typing import Any, Tuple

from .base import Family, FamilyError

__all__ = ["Idefics3Family"]


class Idefics3Family(Family):
    key = "idefics3"
    default_model_id = "HuggingFaceM4/Idefics3-8B-Llama3"
    #: Only the 8B Llama-3 repository is claimed. Idefics2 is a different processor and
    #: a different template, and an unverified id resolving here is exactly the silent
    #: failure the registry exists to prevent.
    model_id_prefixes = ("huggingfacem4/idefics3-8b",)
    image_token = "<image>"
    supports_mrope = False
    overrides_token_count = True

    #: Same unusual path as SmolVLM. Most specific first, then the inherited list.
    layer_paths = (("model", "text_model", "layers"),) + Family.layer_paths

    #: See the module docstring. Measured on real ids: the processor fences each image
    #: expansion, so adjacent placeholders still realise as separate runs.
    requires_separator_between_images = False

    seq_len_attr = "image_seq_len"

    # -- the template ------------------------------------------------------ #

    def build_prompt_text(
        self,
        question: str,
        n_images: int = 2,
        filler_mid: str = "",
        filler_pre: str = "",
    ) -> str:
        """The Idefics3 chat template, byte equal to the canonical one.

        Canonical form, from the processor's own ``apply_chat_template`` with
        ``add_generation_prompt=True``::

            <|begin_of_text|>User:<image><image>QUESTION<end_of_utterance>\\nAssistant:

        The header token is the Llama-3 BOS and the tokeniser adds another one on
        encode, so the realised ids carry a DOUBLE BOS. That is canonical behaviour,
        not a bug in this builder, and the module docstring says why it is left alone.

        Filler placement mirrors the Qwen builder exactly, including its surrounding
        newlines. The mid filler is OPTIONAL on this family; it is a position
        manipulation and not a rescue for merged spans.
        """
        from ..prompts import assert_filler_neutral

        if n_images < 1:
            raise FamilyError("a prompt with no image has no image spans to locate")
        if filler_pre:
            assert_filler_neutral(filler_pre)
        if filler_mid:
            assert_filler_neutral(filler_mid)
        parts = ["<|begin_of_text|>User:"]
        if filler_pre:
            parts.append(filler_pre + "\n")
        for i in range(n_images):
            if i > 0 and filler_mid:
                parts.append("\n" + filler_mid + "\n")
            parts.append(self.image_token)
        parts.append(question)
        parts.append("<end_of_utterance>\nAssistant:")
        return "".join(parts)

    # -- tokens ------------------------------------------------------------ #

    def image_token_id(self, processor: Any) -> int:
        """The tokeniser's id for ``<image>``, CROSS-CHECKED against the config's.

        Four families in this registry now share the literal ``<image>`` and no two
        share an id. A mismatch means one of the two files is not the pair this adapter
        was verified against, and the failure mode is silent: zero located spans.
        """
        resolved = super().image_token_id(processor)
        declared = getattr(processor, "image_token_id", None)
        if declared is not None and int(declared) != resolved:
            raise FamilyError(
                f"the tokeniser resolves {self.image_token!r} to {resolved} but this "
                f"processor declares image_token_id {int(declared)}. One of the two "
                "files is not the Idefics3 pair this adapter was verified against, "
                "and the wrong id locates zero image spans without raising."
            )
        return resolved

    def tokens_per_image(self, processor: Any) -> int:
        """``processor.image_seq_len``, valid only once the tiling is off.

        169 on the 8B repository. With splitting on the processor emits seventeen runs
        of this length per picture, so the per-picture total is seventeen times this
        number and the runs are not slots. That is CHECKED here rather than assumed,
        because the resulting failure otherwise surfaces as a message about run counts
        that reads like a prompt bug.
        """
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("this processor has no image_processor")
        if getattr(image_processor, "do_image_splitting", None) is not False:
            raise FamilyError(
                "image splitting is still on for this Idefics3 processor, so each "
                "picture is cut into a 4 by 4 tile grid plus a global view and "
                "realises SEVENTEEN separate runs of image tokens rather than one. "
                "Call pin_processor first. Seventeen fragments are not one index "
                "slot, and the count derived here would be wrong by that factor."
            )
        tokens = getattr(processor, self.seq_len_attr, None)
        if not tokens:
            raise FamilyError(
                f"this processor carries no {self.seq_len_attr}, so it is not the "
                "Idefics3Processor this adapter was written against and the image "
                "token count would have to be assumed"
            )
        tokens = int(tokens)
        if tokens <= 0:
            raise FamilyError(f"derived a non-positive token count {tokens}")
        return tokens

    def pin_processor(self, processor: Any, canvas: int) -> Any:
        """TURN IMAGE SPLITTING OFF, then validate. This is the load-bearing method.

        The default Idefics3 processor resizes every image so its longest edge is 1456
        and cuts it into a 4 by 4 grid of 364 pixel tiles, expanding each tile and one
        global view into its own run. MEASURED on the real processor: a two image
        prompt realises 34 runs of 169. ``image_spans`` refuses that, correctly.

        Setting ``do_image_splitting = False`` leaves the global view alone, one run of
        169 per image, and makes the count independent of the input resolution
        (measured at 364, 448 and 1200 pixels square).

        THE SCOPE LIMITATION THIS CREATES. The Part A entry pre screen that scored
        accuracy 1.0000 on this model ran the processor at its DEFAULT setting, i.e.
        WITH splitting, at the 1456 pixel split resolution. It does NOT license the
        claim that the model still does the task at the single 364 pixel view this
        method pins. That is a question about weights, it cannot be answered on a CPU,
        and it must be re-established by re-running the Part A entry check under this
        adapter before any battery is spent on it.

        ``canvas`` is accepted for interface compatibility and validated, but nothing
        is written from it: the realised count does not depend on it.
        """
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("processor has no image_processor to pin")
        if int(canvas) <= 0:
            raise FamilyError(f"canvas {canvas} is not a positive edge length")
        if not getattr(image_processor, "do_resize", False):
            raise FamilyError(
                "resizing is off on this Idefics3 image processor, so the global view "
                "is not brought to the 364 pixel tile size and the number of image "
                "tokens is not the number derived here"
            )
        max_size = getattr(image_processor, "max_image_size", None)
        if not isinstance(max_size, dict) or "longest_edge" not in max_size:
            raise FamilyError(
                "this image processor exposes no max_image_size longest_edge, so it "
                "is not the Idefics3 image processor this adapter was written against"
            )
        if not hasattr(image_processor, "do_image_splitting"):
            raise FamilyError(
                "this image processor has no do_image_splitting flag, so the tiling "
                "cannot be switched off and the image spans cannot be made into one "
                "run per picture"
            )
        image_processor.do_image_splitting = False
        self.tokens_per_image(processor)   # raises if the count is not derivable
        return processor

    # -- the model --------------------------------------------------------- #

    def load(self, model_id: str, dtype: Any) -> Tuple[Any, Any]:
        from transformers import AutoProcessor, Idefics3ForConditionalGeneration

        model = Idefics3ForConditionalGeneration.from_pretrained(
            model_id, dtype=dtype, device_map={"": 0}
        )
        model.eval()
        processor = AutoProcessor.from_pretrained(model_id)
        return model, processor

    def scope_note(self, model_id: str) -> str:
        return (
            f"{model_id}. FIFTH FAMILY, and the second that differs from Qwen2-VL on "
            "BOTH halves: SigLIP so400m/14-364 tower plus a scale-2 PIXEL SHUFFLE "
            "connector plus a Llama-3-8B decoder, ordinary 1-D RoPE and no M-RoPE, "
            "169 image tokens per picture. IMAGE SPLITTING IS TURNED OFF by this "
            "adapter so that each picture is one run of image tokens rather than "
            "seventeen; the entry pre screen was run WITH splitting, so task "
            "competence at this setting must be re-established before the numbers "
            "are used. Numbers from this family, from SmolVLM2, from LLaVA 1.5, from "
            "LLaVA-OneVision and from Qwen2-VL-7B-Instruct are a replication attempt "
            "across families and must be reported side by side, never pooled into "
            "one rate."
        )
