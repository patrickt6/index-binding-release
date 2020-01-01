"""The family adapter interface.

Everything in this experiment that is specific to ONE vision language model lives
behind this interface, and nothing else in the package is allowed to name a model.
The five things that are actually family specific, and the reason each one is:

1. THE CHAT TEMPLATE. Written by hand so the filler's position relative to the vision
   blocks is under our control, which ``processor.apply_chat_template`` does not
   allow. That freedom is only safe while the no-filler case reproduces the canonical
   template BYTE FOR BYTE. A single extra newline in a hand-written template was once
   found to diverge from the processor's own and would have silently depressed the
   positive control, so byte equality is asserted per family at two and three images.
2. THE IMAGE PLACEHOLDER TOKEN. ``<|image_pad|>`` on Qwen2-VL, ``<image>`` on LLaVA.
   The span locator counts runs of this id, so getting it wrong does not raise, it
   silently locates nothing.
3. THE TOKENS PER IMAGE. Qwen2-VL derives it from a pinned pixel budget; LLaVA fixes
   it at the CLIP grid regardless of the input pixels. It is DERIVED FROM THE
   PROCESSOR, never hardcoded, and then asserted against the realised ``input_ids``
   on every single encode by ``spans.image_spans``.
4. THE PIXEL PINNING. Qwen2-VL needs ``min_pixels == max_pixels``. LLaVA must NOT be
   pinned that way: its ``size`` is a shortest-edge in pixels, and writing a pixel
   BUDGET into it would ask for a 200704 pixel edge.
5. THE DECODER LAYER STACK and the hidden size, which is where the hooks go.

The patching itself has ONE code path for every family. A control that runs through a
different code path from the condition it controls is a control that can pass because
of the path, and one confirmation look built on a
control that could not fail.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

__all__ = ["FamilyError", "Family"]


class FamilyError(RuntimeError):
    """This model family is not supported, or is not behaving as its adapter says."""


class Family:
    """One vision language model family.

    Subclasses are stateless. Everything that depends on a live processor is passed
    one; nothing here caches a model. ``model_id_prefixes`` are matched
    case-insensitively as a prefix of the requested model id. ``supports_mrope`` is
    True only where the model exposes ``get_rope_index``, i.e. Qwen2-VL; the M-RoPE
    condition records "NOT RUN" for every other family, which is the honest outcome
    and not a failure. ``overrides_token_count`` is True where the realised token
    count per image is a property of the model rather than of the requested canvas,
    so the caller's pinned expectation must be replaced by the adapter's derived one
    rather than believed.
    """

    key: str = ""
    default_model_id: str = ""
    model_id_prefixes: Tuple[str, ...] = ()
    image_token: str = ""
    supports_mrope: bool = False
    layer_paths: Tuple[Tuple[str, ...], ...] = (
        ("model", "language_model", "layers"),
        ("model", "layers"),
        ("language_model", "model", "layers"),
        ("layers",),
    )
    overrides_token_count: bool = False

    def build_prompt_text(
        self,
        question: str,
        n_images: int = 2,
        filler_mid: str = "",
        filler_pre: str = "",
    ) -> str:
        raise NotImplementedError

    def image_token_id(self, processor: Any) -> int:
        tokenizer = getattr(processor, "tokenizer", processor)
        ids = tokenizer.convert_tokens_to_ids(self.image_token)
        if ids is None or (isinstance(ids, int) and ids < 0):
            raise FamilyError(
                f"this tokeniser has no {self.image_token!r} token, so the image "
                f"spans of a {self.key} prompt cannot be located"
            )
        return int(ids)

    def tokens_per_image(self, processor: Any) -> int:
        """The realised image token count, DERIVED from the processor."""
        raise NotImplementedError

    def pin_processor(self, processor: Any, canvas: int) -> Any:
        """Force the image geometry so the token count per image is deterministic."""
        raise NotImplementedError

    def load(self, model_id: str, dtype: Any) -> Tuple[Any, Any]:
        """Return ``(model, processor)`` on cuda:0. The only place weights are read."""
        raise NotImplementedError

    def decoder_layers(self, model: Any) -> Sequence[Any]:
        found: List[Any] = []
        for path in self.layer_paths:
            node = model
            ok = True
            for name in path:
                node = getattr(node, name, None)
                if node is None:
                    ok = False
                    break
            if ok and hasattr(node, "__len__") and len(node) > 0:
                found.append(node)
        if not found:
            raise FamilyError(
                f"could not find the decoder layer stack of a {self.key} model. Tried "
                f"{['.'.join(p) for p in self.layer_paths]}. Print the module tree and "
                "add the real path to this adapter rather than guessing at run time."
            )
        return found[0]

    def hidden_size(self, model: Any) -> int:
        config = getattr(model, "config", None)
        for holder in (getattr(config, "text_config", None), config):
            size = getattr(holder, "hidden_size", None)
            if isinstance(size, int) and size > 0:
                return int(size)
        raise FamilyError(
            f"a {self.key} model exposes no hidden size, so a direction cannot be "
            "shape checked against it"
        )

    def scope_note(self, model_id: str) -> str:
        return f"{model_id} under the {self.key} adapter."

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Family {self.key}>"
