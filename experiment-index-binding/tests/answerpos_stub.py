"""A fixture whose ANSWER POSITION carries the signal, unlike ``stub_model``.

``tests/stub_model.py`` reads its answer out of the IMAGE SPANS. That is the right
fixture for the image-token experiments and the wrong one here: an injection at the
final prompt token cannot move it at all, so every causal control built on it would be
incapable of failing. This module is a second fixture, used only by the contrastive
tests, whose readout is the last position.

What it computes, deliberately, so that the controls have something real to bite on:

* the processor reads each picture's DOMINANT NON-BACKGROUND COLOUR out of the pixels
  and reports it as an id, and reports -1 for a picture with no dominant colour, which
  is what a uniform grey or a noise picture is;
* the processor also reads the QUERIED COLOUR out of the prompt text;
* the forward pass finds the slot whose picture matches the queried colour and writes
  ``+slot_vec`` into the last position if it is the first slot, ``-slot_vec`` if it is
  the second, and NOTHING if no picture matches;
* the logits come from the last position only.

The consequences are properties of the fixture and are not predictions about
Qwen2-VL. They are written down because the tests assert them:

* the Arm A direction is a clean multiple of ``slot_vec`` and is the same across items;
* with noise or grey pictures no slot matches, the signal is absent, and the fitted
  control direction is the ZERO vector, so the no-image gate CLEARS on this fixture;
* the off-target Arm B2 contrast names colours in neither picture, so it too fits the
  zero vector;
* injecting along the fitted direction at the last position moves the A against B
  logit difference and flips the answer, while a norm-matched random direction does
  not, and a large random injection scrambles the non-label logits and collapses the
  on-label mass, which is what the capability floor is there to catch.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from idxbind.stimuli import BACKGROUND, COLOURS

from .stub_model import IMAGE_PAD, StubImageProcessor, StubTokenizer, _build_stack

COLOUR_NAMES: Tuple[str, ...] = tuple(sorted(COLOURS))


def dominant_colour_id(image: Any) -> int:
    """The index into ``COLOUR_NAMES`` of the picture's object colour, or -1."""
    try:
        pixels = list(image.convert("RGB").getdata())
    except Exception:
        return -1
    counts: Dict[Tuple[int, int, int], int] = {}
    for pixel in pixels:
        if pixel == BACKGROUND:
            continue
        counts[pixel] = counts.get(pixel, 0) + 1
    if not counts:
        return -1
    best, best_count = max(counts.items(), key=lambda kv: kv[1])
    # A rendered scene puts thousands of pixels of one exact colour on the canvas. A
    # noise picture's most common pixel occurs a handful of times, so the exact-match
    # requirement plus a floor separates the two without a threshold on saturation.
    if best_count < 64:
        return -1
    for index, name in enumerate(COLOUR_NAMES):
        if COLOURS[name] == best:
            return index
    return -1


def queried_colour_id(text: str) -> int:
    for index, name in enumerate(COLOUR_NAMES):
        if name in text:
            return index
    return -1


class AnswerPosProcessor:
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
            raise ValueError("this fixture processor takes exactly one text")
        tokens = self.tokenizer.tokenize(text[0])
        ids: List[int] = []
        for token in tokens:
            if token == IMAGE_PAD:
                ids.extend(
                    [self.tokenizer.convert_tokens_to_ids(IMAGE_PAD)] * self.tokens_per_image
                )
            else:
                ids.append(self.tokenizer.convert_tokens_to_ids(token))
        colour_ids = [dominant_colour_id(image) for image in (images or [])]
        return {
            "input_ids": torch.tensor([ids], dtype=torch.long),
            "attention_mask": torch.ones((1, len(ids)), dtype=torch.long),
            "image_colour_id": torch.tensor([colour_ids or [-1]], dtype=torch.long),
            "query_colour_id": torch.tensor([[queried_colour_id(text[0])]], dtype=torch.long),
        }


@dataclass
class AnswerPosStub:
    model: Any
    processor: AnswerPosProcessor
    image_pad_id: int
    hidden: int
    slot_vec: Any
    probe: Any


def build_answerpos_stub(
    tokens_per_image: int = 16,
    hidden: int = 64,
    n_layers: int = 4,
    seed: int = 0,
    signal: float = 4.0,
    text_only_answer: bool = False,
    label_gain: float = 3.0,
    noise_gain: float = 3.0,
) -> AnswerPosStub:
    import torch
    from torch import nn

    torch.manual_seed(seed)
    tokenizer = StubTokenizer()
    processor = AnswerPosProcessor(tokenizer, tokens_per_image)
    image_pad_id = tokenizer.convert_tokens_to_ids(IMAGE_PAD)

    slot_vec = torch.zeros(hidden)
    slot_vec[0] = 1.0
    probe = slot_vec.clone()

    class Text(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.embed_tokens = nn.Embedding(tokenizer.vocab_size, hidden)
            with torch.no_grad():
                self.embed_tokens.weight.mul_(0.001)
            self.layers = _build_stack(n_layers, hidden)

    class Inner(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.language_model = Text()

    class Model(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.model = Inner()
            vocab = tokenizer.vocab_size
            self.lm_head = nn.Linear(hidden, vocab, bias=True)
            with torch.no_grad():
                # Every non-label row gets a RANDOM readout of roughly the same row
                # norm as the label rows, so a large random injection really does
                # produce "other tokens", which is the PI's requested observable and
                # the thing the capability floor catches. At ``noise_gain`` well below
                # the label gain the label rows dominate at every scale, the on-label
                # mass never leaves 1.0, and the capability floor becomes a control
                # that cannot fail. That was the first draft of this fixture and
                # ``test_C7_clears_at_the_working_scale_and_fires_under_a_destructive_one``
                # is what caught it.
                self.lm_head.weight.mul_(noise_gain)
                self.lm_head.bias.mul_(0.0)
                self.lm_head.bias.add_(-6.0)
                for label, sign in (("A", +1.0), ("B", -1.0)):
                    row = tokenizer.convert_tokens_to_ids(label)
                    self.lm_head.weight[row] = sign * label_gain * probe
                    self.lm_head.bias[row] = 0.0

        def forward(
            self,
            input_ids=None,
            attention_mask=None,
            image_colour_id=None,
            query_colour_id=None,
            position_ids=None,
            **_: Any,
        ):
            hidden_states = self.model.language_model.embed_tokens(input_ids).clone()
            answer_slot = None
            if image_colour_id is not None and query_colour_id is not None:
                query = int(query_colour_id[0, 0])
                colours = [int(v) for v in image_colour_id[0].tolist()]
                if text_only_answer:
                    # THE LEAKAGE WORLD, built on purpose. The answer is a function of
                    # the QUERY WORD alone and never consults a picture, which is the
                    # exact failure the no-image gate exists to detect. A gate that
                    # cannot fire in this world is not a gate.
                    if query >= 0:
                        answer_slot = query % 2
                elif query >= 0:
                    matches = [i for i, c in enumerate(colours) if c == query]
                    if len(matches) == 1:
                        answer_slot = matches[0]
            if answer_slot is not None and answer_slot < 2:
                sign = 1.0 if answer_slot == 0 else -1.0
                hidden_states[0, -1, :] = hidden_states[0, -1, :] + sign * signal * slot_vec
            for layer in self.model.language_model.layers:
                hidden_states = layer(hidden_states)
            logits = self.lm_head(hidden_states)

            class Out:
                pass

            out = Out()
            out.logits = logits
            return out

    model = Model()
    model.eval()
    return AnswerPosStub(
        model=model,
        processor=processor,
        image_pad_id=image_pad_id,
        hidden=hidden,
        slot_vec=slot_vec,
        probe=probe,
    )
