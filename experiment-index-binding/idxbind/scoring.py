"""Forced-choice readout over single-character labels, one forward pass per cell.

Why one pass and not one pass per option. The obvious alternative scores each option
as a separate teacher-forced continuation, which is necessary when options are words
of differing token length. Here every option is a single character label that the
tokeniser encodes as exactly one token, so all K option log probabilities are read
off the SAME final prompt position of the SAME forward pass. That is arithmetically
identical to the per-option loop (``test_scoring.py`` asserts the identity against
the loop on the stub) and it is what makes the patched sweeps affordable: a patched
forward is not repeated K times.

Single-tokenness is asserted, not assumed. A label that turned out to be two tokens
would put the length bias back into the readout, which is the defect the labelled
presentation exists to remove.

The raw fp32 logit for every label is recorded on every cell, so a bfloat16 grid
audit (0.0625 spacing at logit magnitude, which previously proved fatal to the
interpretability of an earlier run) can be re-run on these artifacts without a
second GPU pass.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

from .spans import Span, image_spans, pin_processor

__all__ = ["ScoringError", "Cell", "Runner", "label_token_ids", "NEAR_TIE_MARGIN"]


class ScoringError(RuntimeError):
    """The cell could not be scored, and no answer may be invented for it."""


NEAR_TIE_MARGIN = 0.125
"""Two bfloat16 grid steps at logit magnitude.

A prior measurement found 0.199 to 0.285 of decisions inside this band on these
stimuli, and the pre-specified 0.10 tie gate is anchored to that figure.
An exact-equality tie is a different and far rarer quantity, so both are computed
and the gate is judged against the near tie. The claim transfers from logits to log
probabilities because the log softmax subtracts a shared constant that cancels in a
difference.
"""


@dataclass(frozen=True)
class Cell:
    """One scored cell."""

    labels: Tuple[str, ...]
    logits: Tuple[float, ...]
    logprobs: Tuple[float, ...]
    chosen_index: int
    margin: float
    is_tie: bool
    near_tie: bool
    n_tokens: int
    spans: Tuple[Tuple[int, int], ...]
    prompt_sha256: str

    @property
    def chosen(self) -> str:
        return self.labels[self.chosen_index]

    def as_dict(self) -> Dict[str, Any]:
        return {
            "labels": list(self.labels),
            "logits": list(self.logits),
            "logprobs": list(self.logprobs),
            "chosen": self.chosen,
            "chosen_index": self.chosen_index,
            "margin": self.margin,
            "is_tie": self.is_tie,
            "near_tie": self.near_tie,
            "n_tokens": self.n_tokens,
            "spans": [list(s) for s in self.spans],
            "prompt_sha256": self.prompt_sha256,
            "readout": "forced_choice_single_token",
        }


def label_token_ids(tokenizer: Any, labels: Sequence[str]) -> List[int]:
    """The single token id of each label. Raises if any label is not one token."""
    ids: List[int] = []
    for label in labels:
        encoded = tokenizer.encode(label, add_special_tokens=False)
        if len(encoded) != 1:
            raise ScoringError(
                f"label {label!r} encodes to {len(encoded)} tokens under this "
                "tokeniser. A label is only length neutral while it is one token. "
                "Pick labels this tokeniser encodes as one token each."
            )
        ids.append(int(encoded[0]))
    if len(set(ids)) != len(ids):
        raise ScoringError(f"labels {list(labels)} do not have distinct token ids")
    return ids


@dataclass
class Runner:
    """Model plus processor plus the pinned image geometry.

    Nothing here loads a model. The caller supplies both, so the whole class is
    exercised on a stub with no card present.
    """

    model: Any
    processor: Any
    canvas: int
    tokens_per_image: int
    image_pad_id: int
    n_images: int = 2
    records: List[Dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Pin the processor's image geometry, tolerating a stub with nothing to pin.

        A stub processor used in a test may have nothing to pin. The realised token
        count is asserted on every encode regardless, which is the check that
        matters.
        """
        try:
            pin_processor(self.processor, self.canvas)
        except Exception:
            pass

    def encode(self, prompt_text: str, images: Sequence[Any]) -> Tuple[Dict[str, Any], List[Span]]:
        kwargs: Dict[str, Any] = {"text": [prompt_text], "return_tensors": "pt"}
        if images:
            kwargs["images"] = list(images)
        inputs = self.processor(**kwargs)
        inputs = dict(inputs)
        spans = image_spans(
            inputs["input_ids"],
            self.image_pad_id,
            self.tokens_per_image,
            n_images=self.n_images,
        )
        return inputs, spans

    def to_device(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        device = None
        try:
            device = next(self.model.parameters()).device
        except (StopIteration, AttributeError):
            device = None
        if device is None:
            return inputs
        return {
            key: (value.to(device) if hasattr(value, "to") else value)
            for key, value in inputs.items()
        }

    def forward(
        self, inputs: Dict[str, Any], position_ids: Optional[Any] = None
    ) -> Any:
        import torch

        payload = self.to_device(inputs)
        if position_ids is not None:
            payload = dict(payload)
            payload["position_ids"] = position_ids
        with torch.no_grad():
            out = self.model(**payload)
        return out.logits if hasattr(out, "logits") else out[0]

    def score(
        self,
        prompt_text: str,
        images: Sequence[Any],
        labels: Sequence[str],
        position_ids: Optional[Any] = None,
    ) -> Cell:
        """Score one cell: the final prompt position predicts the answer label.

        Position L-1 (the last position of the prompt) predicts the next token,
        which is the answer label, so every option's log probability is read off
        that one position of one forward pass.
        """
        import hashlib

        import torch

        ids = label_token_ids(self.processor_tokenizer(), labels)
        inputs, spans = self.encode(prompt_text, images)
        n_tokens = int(inputs["input_ids"].shape[-1])
        logits = self.forward(inputs, position_ids=position_ids)
        last = logits[0, -1, :].float()
        logprobs_all = torch.log_softmax(last, dim=-1)
        raw = tuple(float(last[i]) for i in ids)
        lps = tuple(float(logprobs_all[i]) for i in ids)
        best = max(range(len(lps)), key=lambda i: (lps[i], -i))
        rest = [v for i, v in enumerate(lps) if i != best]
        if not rest:
            raise ScoringError("a single option is not a forced choice")
        margin = lps[best] - max(rest)
        return Cell(
            labels=tuple(labels),
            logits=raw,
            logprobs=lps,
            chosen_index=best,
            margin=margin,
            is_tie=(margin == 0.0),
            near_tie=(abs(margin) <= NEAR_TIE_MARGIN),
            n_tokens=n_tokens,
            spans=tuple(s.as_tuple() for s in spans),
            prompt_sha256=hashlib.sha256(prompt_text.encode("utf-8")).hexdigest(),
        )

    def processor_tokenizer(self) -> Any:
        tokenizer = getattr(self.processor, "tokenizer", None)
        return tokenizer if tokenizer is not None else self.processor

    def token_count(self, text: str) -> int:
        """Token count of a bare text string, used to size the filler exactly."""
        tokenizer = self.processor_tokenizer()
        return len(tokenizer.encode(text, add_special_tokens=False))
