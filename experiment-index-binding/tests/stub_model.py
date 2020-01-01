"""A tiny randomly-initialised stand-in for Qwen2-VL, with HAND-DESIGNED semantics.

This is a FIXTURE, not a model. Its job is to prove that the shapes, the hook
placement, the span indexing and the flip-detection logic are right without touching
the card. Nothing it outputs is evidence about anything.

What it deliberately gets right, so that the machinery can be exercised end to end:

* it exposes ``model.model.language_model.layers``, the same path the real
  Qwen2VLForConditionalGeneration exposes, so ``hooks.decoder_layers`` resolves the
  same way it will on the card;
* every layer is a residual block, so a patch applied at layer L propagates to the
  readout exactly as it would in a real stack;
* its image tokens carry an explicit SLOT signal, ``+slot_vec`` on the first image
  span and ``-slot_vec`` on the last, and an explicit CONTENT signal derived from the
  pixels, so a difference-of-means direction estimated over its activations really is
  a slot direction and the index swap really does exchange the two slots;
* its readout is ``mean h[span 0] minus mean h[span last]`` projected onto a probe
  vector, which is antisymmetric in the slots. A real transformer does not compute
  that at the last position; the fixture does, because the point is to give the
  patching code something whose correct answer is known in closed form.

Consequences that are properties of the fixture and NOT predictions about the real
model, written down here so nobody reads them as results:

* with ``content_weight`` small the answer is decided by the slot term alone, so the
  content-patch upper bound does NOT flip. A second configuration with
  ``content_weight`` large is used to show the content path can flip.
* alpha 0.5 lands exactly on a tie by construction and alpha 1.0 and 2.0 flip.
* the presence readout is the SUM of the two span means rather than their difference,
  so it is index free by arithmetic and content sensitive by arithmetic (rather than
  a hard-coded constant that would answer the probe without consulting the hidden
  states at all, which would make the specificity control's passing leg fixture
  algebra that no patch could ever move). With the sum, the antisymmetric index swap
  cancels exactly, which is the property the control assumes, while a content
  overwrite from a foreign donor changes the sum and does move the answer, so both
  legs run through the same production scoring and patching path. It carries no
  representation of WHICH object was asked about, so the fixture is at chance on
  present versus absent trials and ``engine.presence_summary`` correctly reports the
  specificity control UNINFORMATIVE on every stub run. That is the gate firing, not a
  bug: present-versus-absent discrimination is only measurable on the real model.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

IMAGE_PAD = "<|image_pad|>"
_TOKEN_RE = re.compile(r"<\|[a-z_0-9]+\|>|[A-Za-z]+|[0-9]+|[^\sA-Za-z0-9]")


class StubTokenizer:
    """Deterministic whitespace-and-specials tokeniser with a growing vocabulary.

    Special tokens are reserved first so their ids stay stable across runs.
    """

    def __init__(self) -> None:
        self.vocab: Dict[str, int] = {}
        for token in (
            "<|im_start|>", "<|im_end|>", "<|vision_start|>", "<|vision_end|>",
            IMAGE_PAD,
        ):
            self._id(token)

    def _id(self, token: str) -> int:
        if token not in self.vocab:
            self.vocab[token] = len(self.vocab)
        return self.vocab[token]

    def tokenize(self, text: str) -> List[str]:
        return _TOKEN_RE.findall(text)

    def encode(self, text: str, add_special_tokens: bool = False) -> List[int]:
        return [self._id(token) for token in self.tokenize(text)]

    def convert_tokens_to_ids(self, token: str) -> int:
        return self._id(token)

    def decode(self, ids) -> str:
        """Inverse of the vocabulary map, needed by the contrastive arms.

        The answer-position readout records the top-k tokens VERBATIM, because the
        observable "the model starts producing other colours or random tokens" is only
        checkable if the tokens are on the artifact. Without a decode the fixture
        reports every token as ``<id N>`` and the check cannot fail.
        """
        inverse = {value: key for key, value in self.vocab.items()}
        if isinstance(ids, int):
            ids = [ids]
        return "".join(inverse.get(int(i), f"<id {int(i)}>") for i in ids)

    @property
    def vocab_size(self) -> int:
        return max(4096, len(self.vocab) + 64)


@dataclass
class StubImageProcessor:
    min_pixels: int = 0
    max_pixels: int = 0
    size: Dict[str, int] = field(default_factory=dict)


class StubProcessor:
    """Expands each image placeholder to the pinned token count and codes content."""

    def __init__(self, tokenizer: StubTokenizer, tokens_per_image: int) -> None:
        self.tokenizer = tokenizer
        self.tokens_per_image = tokens_per_image
        self.image_processor = StubImageProcessor()

    def __call__(
        self,
        text: Optional[Sequence[str]] = None,
        images: Optional[Sequence[Any]] = None,
        return_tensors: str = "pt",
        **_: Any,
    ) -> Dict[str, Any]:
        import torch

        if not text or len(text) != 1:
            raise ValueError("the stub processor takes exactly one text")
        tokens = self.tokenizer.tokenize(text[0])
        ids: List[int] = []
        for token in tokens:
            if token == IMAGE_PAD:
                ids.extend([self.tokenizer.convert_tokens_to_ids(IMAGE_PAD)]
                           * self.tokens_per_image)
            else:
                ids.append(self.tokenizer.convert_tokens_to_ids(token))
        codes = [self._content_code(image) for image in (images or [])]
        return {
            "input_ids": torch.tensor([ids], dtype=torch.long),
            "attention_mask": torch.ones((1, len(ids)), dtype=torch.long),
            "image_content": torch.tensor([codes], dtype=torch.float32),
        }

    @staticmethod
    def _content_code(image: Any) -> float:
        """A scalar standing in for "what is in this picture".

        A hash of the pixels rather than their mean, so two different pictures get
        WELL SEPARATED codes. A mean-brightness code put every scene within a
        hundredth of every other, which made the content-patch path untestable: the
        content term could never outweigh the slot term no matter how it was
        weighted, and the upper-bound control would have looked like it could not
        fail when in fact the fixture could not drive it.
        """
        import hashlib

        try:
            blob = image.convert("RGB").resize((16, 16)).tobytes()
        except Exception:
            return 0.0
        digest = hashlib.sha256(blob).hexdigest()[:8]
        return (int(digest, 16) % 2000) / 1000.0 - 1.0


def _build_stack(n_layers: int, hidden: int, sublayers: bool = False):
    """The fixture's decoder stack.

    ``sublayers=False`` is the ORIGINAL block and is what every pre-existing test
    builds. It is not edited, so no existing number moves.

    ``sublayers=True`` builds a block with the same two-sublayer shape the real
    Qwen2VLDecoderLayer has, opted into only by the sublayer tests:

        attn_out, _ = self.self_attn(h)      # returns a TUPLE, as the real one does
        h = h + attn_out
        h = h + self.mlp(h)                  # returns a BARE TENSOR, as the real one does

    so that ``hooks.sublayer_module`` resolves ``self_attn`` and ``mlp`` by the same
    attribute names, a hook at either site sees a ``[1, T, d]`` tensor, and the
    layer-output-equals-residual-plus-mlp-output identity that the MLP wiring check
    depends on holds in the fixture exactly as it holds on the card.
    """
    import torch
    from torch import nn

    class AttnStub(nn.Module):
        """Named ``self_attn`` on the block and returning a 2-tuple, on purpose."""

        def __init__(self) -> None:
            super().__init__()
            self.o_proj = nn.Linear(hidden, hidden)
            with torch.no_grad():
                self.o_proj.weight.mul_(0.005)
                self.o_proj.bias.mul_(0.0)

        def forward(self, hidden_states, *args, **kwargs):
            return self.o_proj(hidden_states), None

    class SubBlock(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.self_attn = AttnStub()
            self.mlp = nn.Linear(hidden, hidden)
            with torch.no_grad():
                self.mlp.weight.mul_(0.005)
                self.mlp.bias.mul_(0.0)

        def forward(self, hidden_states, *args, **kwargs):
            attn_out, _weights = self.self_attn(hidden_states)
            hidden_states = hidden_states + attn_out
            return hidden_states + self.mlp(hidden_states)

    if sublayers:
        return nn.ModuleList([SubBlock() for _ in range(n_layers)])

    class Block(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.linear = nn.Linear(hidden, hidden)
            with torch.no_grad():
                self.linear.weight.mul_(0.01)
                self.linear.bias.mul_(0.0)

        def forward(self, hidden_states, *args, **kwargs):
            return hidden_states + self.linear(hidden_states)

    return nn.ModuleList([Block() for _ in range(n_layers)])


@dataclass
class Stub:
    model: Any
    processor: StubProcessor
    image_pad_id: int
    hidden: int
    slot_vec: Any
    content_vec: Any
    probe: Any


def build_stub(
    tokens_per_image: int = 16,
    hidden: int = 256,
    n_layers: int = 4,
    seed: int = 0,
    content_weight: float = 0.2,
    presence_marker: str = "Is",
    sublayers: bool = False,
) -> Stub:
    """Assemble the fixture. ``content_weight`` decides whether content can win."""
    import torch
    from torch import nn

    torch.manual_seed(seed)
    tokenizer = StubTokenizer()
    processor = StubProcessor(tokenizer, tokens_per_image)
    image_pad_id = tokenizer.convert_tokens_to_ids(IMAGE_PAD)
    presence_id = tokenizer.convert_tokens_to_ids(presence_marker)

    slot_vec = torch.zeros(hidden)
    slot_vec[0] = 1.0
    content_vec = torch.zeros(hidden)
    content_vec[1] = 1.0
    probe = slot_vec + content_vec

    class Text(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.embed_tokens = nn.Embedding(tokenizer.vocab_size, hidden)
            with torch.no_grad():
                self.embed_tokens.weight.mul_(0.01)
            self.layers = _build_stack(n_layers, hidden, sublayers=sublayers)

    class Inner(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.language_model = Text()

    class StubModel(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.model = Inner()
            self.lm_head = nn.Linear(hidden, tokenizer.vocab_size, bias=False)
            with torch.no_grad():
                self.lm_head.weight.mul_(0.0)
                self.lm_head.weight[tokenizer.convert_tokens_to_ids("A")] = probe
                self.lm_head.weight[tokenizer.convert_tokens_to_ids("B")] = -probe
                self.lm_head.weight[tokenizer.convert_tokens_to_ids("C")] = 0.5 * probe

        def forward(
            self,
            input_ids=None,
            attention_mask=None,
            image_content=None,
            position_ids=None,
            **_: Any,
        ):
            from idxbind.spans import find_runs

            ids = input_ids[0].tolist()
            runs = find_runs(ids, image_pad_id)
            hidden_states = self.model.language_model.embed_tokens(input_ids)
            hidden_states = hidden_states.clone()
            n_runs = len(runs)
            for index, run in enumerate(runs):
                if n_runs == 1:
                    sign = 0.0
                else:
                    sign = 1.0 - 2.0 * index / (n_runs - 1)
                code = 0.0
                if image_content is not None and index < image_content.shape[1]:
                    code = float(image_content[0, index])
                hidden_states[0, run.start : run.stop, :] += (
                    sign * slot_vec + content_weight * code * content_vec
                )
            for layer in self.model.language_model.layers:
                hidden_states = layer(hidden_states)
            if len(runs) >= 2:
                first = hidden_states[0, runs[0].start : runs[0].stop, :].mean(dim=0)
                last = hidden_states[0, runs[-1].start : runs[-1].stop, :].mean(dim=0)
                if presence_id in ids:
                    readout = first + last
                else:
                    readout = first - last
            else:
                readout = hidden_states[0, -1, :]
            logits = self.lm_head(readout)
            batch = logits.new_zeros((1, input_ids.shape[1], logits.shape[-1]))
            batch[0, -1, :] = logits

            class Out:
                pass

            out = Out()
            out.logits = batch
            return out

    model = StubModel()
    model.eval()
    return Stub(
        model=model,
        processor=processor,
        image_pad_id=image_pad_id,
        hidden=hidden,
        slot_vec=slot_vec,
        content_vec=content_vec,
        probe=probe,
    )
