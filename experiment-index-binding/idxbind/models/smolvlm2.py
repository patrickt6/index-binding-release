"""SmolVLM2 adapter, the FOURTH model family, and the most distant one available.

Why this family, stated precisely, because it is the whole reason the file exists. The
paper's loudest weakness is that every mechanistic number came off one model in one
family. LLaVA 1.5 changed the vision tower but kept a Llama decoder; LLaVA-OneVision
changed the tower again but its decoder is QWEN2, the same text family as the anchor.
SmolVLM2-2.2B-Instruct differs from Qwen2-VL on BOTH halves at once: a SigLIP
so400m/14-384 tower, a PIXEL SHUFFLE (space to depth) connector with scale factor 3
rather than an MLP projector or a patch merger, and a SmolLM2 (Llama architecture)
decoder with ordinary one dimensional RoPE, at roughly a quarter of the parameters.
It also passed the Part A entry pre screen at accuracy 1.0000 with perfectly balanced
letters and zero stuck pairs, so it can do the task.

Every fact below was read off the model repository's own small config, tokeniser and
processor files, off the installed transformers source, and then CONFIRMED by pushing
real PIL images through the REAL processor on the CPU. NO WEIGHTS WERE LOADED to
establish any of them, and everything that genuinely needs weights is labelled
labelled UNVERIFIED in the adapter's own notes rather than asserted
here.

THE FIVE FAMILY SPECIFIC THINGS.

1. THE CHAT TEMPLATE. The canonical form, from the processor's own
   ``apply_chat_template`` on transformers 4.57.6, at two images and with the newline
   written out as an escape::

       <|im_start|>User:<image><image>QUESTION<end_of_utterance>\\nAssistant:

   No space and no newline after ``User:``, NO separator between placeholders, the
   question butted straight up against the last placeholder, ``<end_of_utterance>``
   then ONE newline then ``Assistant:`` with no trailing newline, and no system turn.
   ``cputests-family/test_smolvlm2_template.py`` asserts byte equality at two AND
   three images.

2. THE IMAGE PLACEHOLDER TOKEN. ``<image>``, the same literal as both LLaVA families
   and a THIRD distinct id: 49190 under the SmolLM2 tokeniser, against 32000 for
   LLaVA 1.5 and 151646 for LLaVA-OneVision. Running one family's id against
   another's ids does not raise, it silently locates zero spans, so the adapter
   derives the id from the live tokeniser and cross-checks it against the processor's
   own declared ``image_token_id``.

3. THE TOKENS PER IMAGE, AND THE TRAP THAT DOMINATES THIS PORT. Read ``pin_processor``
   below before running anything. SmolVLM2's image processor ships with
   ``do_image_splitting=True``: every image is first resized so its LONGEST EDGE is
   1536, then cut into a 4 by 4 grid of 384 pixel tiles, and each tile plus a global
   view is expanded into its OWN run of 81 image tokens fenced by
   ``<fake_token_around_image>`` and row and column markers. MEASURED on the real
   processor: a two image prompt then realises THIRTY FOUR separate runs of 81, not
   two, at every canvas tried (384, 448, 512, and non-square inputs).
   ``spans.image_spans`` asks for exactly ``n_images`` runs, so it refuses that
   encode, correctly: seventeen fragments per picture are not one index slot.

   With ``do_image_splitting=False`` the processor emits the global view only, one
   contiguous run of 81 per image, and the count is INDEPENDENT of the input
   resolution: measured identical at 100, 384, 448 and 1200 pixels square and at
   448 by 224 and 2000 by 300. 81 is ``(384 // 14) ** 2 // 3 ** 2``, the SigLIP 27 by
   27 patch grid after the scale-3 pixel shuffle. It is nevertheless DERIVED from the
   live processor's ``image_seq_len`` here and never written down, and
   ``spans.image_spans`` asserts it against the realised ``input_ids`` on every single
   encode.

4. THE PIXEL PINNING. There is no Qwen style pixel budget and writing one would be
   meaningless: ``size`` is ``{"longest_edge": 1536}``, a resize target, and
   ``max_image_size`` is ``{"longest_edge": 384}``, the tile edge. What
   ``pin_processor`` does instead is TURN IMAGE SPLITTING OFF and validate the
   geometry, which is what makes the token count per image deterministic and the two
   index slots separable at all. It is the exact analogue of pinning
   ``min_pixels == max_pixels`` on Qwen2-VL, and it is documented as a scope
   limitation because the pre screen that scored 1.0000 ran at the DEFAULT split
   resolution, not at this one.

5. THE DECODER LAYER STACK. ``model.model.text_model.layers``, which is NOT one of the
   generic paths the other three families resolve through; verified against a tiny
   randomly initialised ``SmolVLMForConditionalGeneration`` built from a shrunken
   config on this transformers version. ``layer_paths`` below puts it first, and the
   same path was appended to the END of ``hooks._LAYER_PATHS`` so the shared resolver
   finds it too. Appending is inert for Qwen2-VL and both LLaVAs, which all match an
   earlier entry, and ``test_qwen_path_unchanged.py`` holds that. Hidden size is 2048,
   from ``config.text_config.hidden_size``.

NO MERGED SPAN HAZARD, unlike LLaVA-OneVision, and this is the one piece of good news
in the port. The canonical template does put the two ``<image>`` placeholders
ADJACENT, exactly as LLaVA-OneVision's does. But SmolVLM2's processor does not expand
them into bare adjacent runs: it fences every expansion with
``<fake_token_around_image>`` and a ``<global-img>`` marker, so two adjacent
placeholders still realise as TWO separate runs of 81 with four non-image tokens
between them. MEASURED on the real processor with two real images and NO filler:
``[81, 81]``, two runs, separable. A run on this family therefore does NOT require a
separator and does NOT need a pre-registration decision about inventing one. The
no-filler canonical prompt is runnable as it stands.

NO M-RoPE. The text stack is Llama-architecture SmolLM2; neither the model nor its
inner model exposes ``get_rope_index``. The Part B stage 2 mrope condition records
"NOT RUN" on this family, which is the honest outcome and not a failure.
"""

from __future__ import annotations

from typing import Any, Tuple

from .base import Family, FamilyError

__all__ = ["SmolVLM2Family"]


class SmolVLM2Family(Family):
    key = "smolvlm2"
    default_model_id = "HuggingFaceTB/SmolVLM2-2.2B-Instruct"
    #: Only SmolVLM2 2.2B is claimed. SmolVLM v1 (``HuggingFaceTB/SmolVLM-Instruct``)
    #: and the other SmolVLM2 sizes were NOT verified here, and an unclaimed id
    #: raising is the whole point of the registry.
    model_id_prefixes = ("huggingfacetb/smolvlm2-2.2b",)
    image_token = "<image>"
    supports_mrope = False
    overrides_token_count = True

    #: ``model.model.text_model.layers`` is where SmolVLM keeps the decoder stack, and
    #: none of the inherited generic paths resolve it. Most specific first, then the
    #: inherited list, so this adapter still resolves if a future transformers renames
    #: the attribute to one of the shapes the other families use.
    layer_paths = (("model", "text_model", "layers"),) + Family.layer_paths

    #: Recorded for symmetry with LLaVA-OneVision, where it is True. On SmolVLM2 the
    #: processor fences each image expansion with ``<fake_token_around_image>`` and
    #: ``<global-img>``, so adjacent placeholders still realise as separate runs.
    #: MEASURED: two real images, no filler, runs of [81, 81].
    requires_separator_between_images = False

    #: The processor attribute that carries the realised count per image. Named here
    #: so the failure message can say what was looked for.
    seq_len_attr = "image_seq_len"

    # -- the template ------------------------------------------------------ #

    def build_prompt_text(
        self,
        question: str,
        n_images: int = 2,
        filler_mid: str = "",
        filler_pre: str = "",
    ) -> str:
        """The SmolVLM2 chat template, byte equal to the canonical one.

        The canonical form, from the processor's own ``apply_chat_template`` with
        ``add_generation_prompt=True``::

            <|im_start|>User:<image><image>QUESTION<end_of_utterance>\\nAssistant:

        Four things a reader will want to check and that the tests pin: there is NO
        space after ``User:``; there is NO separator between placeholders; the
        question starts immediately after the last placeholder with no newline; and
        there is exactly one newline, between ``<end_of_utterance>`` and
        ``Assistant:``, with nothing after the colon.

        Filler placement mirrors the Qwen builder exactly, including its surrounding
        newlines: ``filler_pre`` sits before the FIRST image so it shifts every span,
        and ``filler_mid`` sits between consecutive images so it shifts all but the
        first. Unlike LLaVA-OneVision, the mid filler is OPTIONAL here; it is a
        position manipulation and not a rescue for merged spans.
        """
        from ..prompts import assert_filler_neutral

        if n_images < 1:
            raise FamilyError("a prompt with no image has no image spans to locate")
        if filler_pre:
            assert_filler_neutral(filler_pre)
        if filler_mid:
            assert_filler_neutral(filler_mid)
        parts = ["<|im_start|>User:"]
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

        Three families in this registry now share the literal ``<image>`` and none of
        them shares an id. A mismatch between what the tokeniser resolves and what the
        processor declares means one of the two files is not the one this adapter was
        written against, and the failure mode is silent: zero located spans.
        """
        resolved = super().image_token_id(processor)
        declared = getattr(processor, "image_token_id", None)
        if declared is not None and int(declared) != resolved:
            raise FamilyError(
                f"the tokeniser resolves {self.image_token!r} to {resolved} but this "
                f"processor declares image_token_id {int(declared)}. One of the two "
                "files is not the SmolVLM2 pair this adapter was verified against, "
                "and the wrong id locates zero image spans without raising."
            )
        return resolved

    def tokens_per_image(self, processor: Any) -> int:
        """The realised count per image, read off the live processor.

        This is ``processor.image_seq_len``, the same value the processor itself uses
        to expand each ``<image>`` placeholder, so the number returned here is the
        number that will appear in ``input_ids``. It is 81 on the 2.2B repository: a
        384 pixel SigLIP view at patch 14 gives a 27 by 27 grid and the scale-3 pixel
        shuffle divides that by 9. That arithmetic is written down as an EXPLANATION
        and is deliberately not the computation, because the connector's scale factor
        lives on the model config and not on the processor, and this method is only
        ever handed a processor.

        The count is valid ONLY once ``pin_processor`` has switched image splitting
        off; with splitting on the processor emits seventeen runs of this length per
        image, so the per-picture total is seventeen times this number and the runs
        are not slots. That is CHECKED here rather than assumed, because a count that
        is wrong by a factor of seventeen does not raise on its own, it makes
        ``image_spans`` refuse with a message about run counts that reads like a
        prompt bug.
        """
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("this processor has no image_processor")
        if getattr(image_processor, "do_image_splitting", None) is not False:
            raise FamilyError(
                "image splitting is still on for this SmolVLM2 processor, so each "
                "picture is cut into a 4 by 4 tile grid plus a global view and "
                "realises SEVENTEEN separate runs of image tokens rather than one. "
                "Call pin_processor first. Seventeen fragments are not one index "
                "slot, and the count derived here would be wrong by that factor."
            )
        tokens = getattr(processor, self.seq_len_attr, None)
        if not tokens:
            raise FamilyError(
                f"this processor carries no {self.seq_len_attr}, so it is not the "
                "SmolVLMProcessor this adapter was written against and the image "
                "token count would have to be assumed"
            )
        tokens = int(tokens)
        if tokens <= 0:
            raise FamilyError(f"derived a non-positive token count {tokens}")
        return tokens

    def pin_processor(self, processor: Any, canvas: int) -> Any:
        """TURN IMAGE SPLITTING OFF, then validate. This is the load-bearing method.

        What it does and why, in one place, because it is the only thing in this port
        that changes what the model is shown.

        The default SmolVLM2 processor resizes every image so its longest edge is
        1536 and then cuts it into a 4 by 4 grid of 384 pixel tiles, expanding each
        tile and one global view into its own run of image tokens. MEASURED on the
        real processor: a two image prompt realises 34 runs of 81. ``image_spans``
        refuses that, correctly, because seventeen fragments per picture are not one
        index slot and no direction estimated over them would mean anything.

        Setting ``do_image_splitting = False`` leaves the global view alone, one run
        of 81 per image, and makes the count independent of the input resolution
        (measured identical from 100 to 1200 pixels square and on non-square inputs).
        That is the same job Qwen2-VL's ``min_pixels == max_pixels`` pinning does, and
        it is why this method exists rather than the Qwen one being reused.

        THE SCOPE LIMITATION THIS CREATES, stated here so it reaches whoever reads the
        adapter and not only the report. The Part A entry pre screen that scored
        accuracy 1.0000 on this model ran the processor at its DEFAULT setting, i.e.
        WITH splitting, so it scored the model at the 1536 pixel split resolution. It
        does NOT license the claim that the model still does the task at the single
        384 pixel view this method pins. Whether it does is a question about weights
        and cannot be answered on a CPU. It must be re-established by re-running the
        Part A entry check under this adapter before any battery is spent on it.

        ``canvas`` is accepted for interface compatibility and validated, but nothing
        is written from it: the realised count on this family does not depend on it.
        """
        image_processor = getattr(processor, "image_processor", None)
        if image_processor is None:
            raise FamilyError("processor has no image_processor to pin")
        if int(canvas) <= 0:
            raise FamilyError(f"canvas {canvas} is not a positive edge length")
        if not getattr(image_processor, "do_resize", False):
            raise FamilyError(
                "resizing is off on this SmolVLM2 image processor, so the global "
                "view is not brought to the 384 pixel tile size and the number of "
                "image tokens is not the number derived here"
            )
        max_size = getattr(image_processor, "max_image_size", None)
        if not isinstance(max_size, dict) or "longest_edge" not in max_size:
            raise FamilyError(
                "this image processor exposes no max_image_size longest_edge, so it "
                "is not the SmolVLM image processor this adapter was written against"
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
        from transformers import AutoProcessor, SmolVLMForConditionalGeneration

        model = SmolVLMForConditionalGeneration.from_pretrained(
            model_id, dtype=dtype, device_map={"": 0}
        )
        model.eval()
        processor = AutoProcessor.from_pretrained(model_id)
        return model, processor

    def scope_note(self, model_id: str) -> str:
        return (
            f"{model_id}. FOURTH FAMILY, and the only candidate that differs from "
            "Qwen2-VL on BOTH halves: SigLIP so400m/14-384 tower plus a scale-3 "
            "PIXEL SHUFFLE connector plus a SmolLM2 (Llama) decoder, ordinary 1-D "
            "RoPE and no M-RoPE, at about a quarter the parameters. IMAGE SPLITTING "
            "IS TURNED OFF by this adapter so that each picture is one run of image "
            "tokens rather than seventeen; the entry pre screen was run WITH "
            "splitting, so task competence at this setting must be re-established "
            "before the numbers are used. Numbers from this family, from LLaVA 1.5, "
            "from LLaVA-OneVision and from Qwen2-VL-7B-Instruct are a replication "
            "attempt across families and must be reported side by side, never pooled "
            "into one rate."
        )
