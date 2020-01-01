"""Prompt construction: the index question, the presence probe, the legend, filler.

Generic in the number of images, because the non-ordinal transport condition needs
three of them and a two-image-only prompt builder would have had to be forked.

Four things are deliberate.

1. THE ANSWER IS A SINGLE CHARACTER LABEL, "A" or "B" or "C", not the words "first"
   and "second". Word options of differing token length bias an unnormalised score
   toward the short one; on a real sample of cells the sum and the mean
   normalisations disagreed on the large majority. A one token label removes the
   length term from the comparison entirely.
2. THE LEGEND IS PERMUTED. Under the natural legend, "A. the first picture", letter
   identity is perfectly confounded with slot, and a fixed-legend run cannot separate
   a preference for the letter B from a preference for slot 1. So every item is run
   under BOTH legends and the two are reported separately as well as pooled. A peak
   that stays on the same letter is a token prior; a peak that stays on the same slot
   is a position prior.
3. THE FILLER IS CHECKED, NOT ASSUMED, to contain no colour, shape, counting or
   ordinal word. A filler containing "first" would answer the question it is supposed
   to be irrelevant to.
4. THE AMBIGUOUS QUERY EXISTS ON PURPOSE. In the identical-content condition both
   pictures contain the queried object, so there is no ground truth and accuracy is
   not defined. The readout there is the SHIFT in the model's own preference under
   the swap, which needs no ground truth and is the only readout available once
   content has been equalised.
"""

from __future__ import annotations

import re
import string
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .stimuli import COLOURS, SHAPES

__all__ = [
    "ALPHABET",
    "Legend",
    "FILLER_WORDS",
    "BANNED_FILLER_WORDS",
    "PromptSpec",
    "index_question",
    "ambiguous_index_question",
    "presence_question",
    "build_prompt_text",
    "build_prompt_text_qwen2vl",
    "assert_filler_neutral",
    "filler_text",
    "ORDINALS",
]

ALPHABET: str = string.ascii_uppercase
ORDINALS: Tuple[str, ...] = ("first", "second", "third", "fourth")


@dataclass(frozen=True)
class Legend:
    """Which label names which PRESENTED position.

    ``legend_id`` is "identity" (A names the first picture) or "swapped" (the label
    order is reversed, so the last letter names the first picture). The swapped
    legend is the confound breaker: it separates a preference for a letter from a
    preference for a slot.
    """

    legend_id: str
    n_images: int = 2

    def labels_by_position(self) -> Tuple[str, ...]:
        base = tuple(ALPHABET[: self.n_images])
        if self.legend_id == "identity":
            return base
        if self.legend_id == "swapped":
            return tuple(reversed(base))
        raise ValueError(f"unknown legend {self.legend_id!r}")

    @property
    def option_labels(self) -> Tuple[str, ...]:
        """The labels IN PRESENTATION ORDER of the option block, i.e. A, B, C."""
        return tuple(ALPHABET[: self.n_images])

    def label_for_presented_position(self, position: int) -> str:
        if not 0 <= position < self.n_images:
            raise ValueError(f"position {position} outside 0..{self.n_images - 1}")
        return self.labels_by_position()[position]

    def presented_position_for_label(self, label: str) -> int:
        mapping = self.labels_by_position()
        if label not in mapping:
            raise ValueError(f"label {label!r} is not in legend {self.legend_id!r}")
        return mapping.index(label)

    def block(self) -> str:
        """The option block, always listed A, B, C in that order.

        Only the picture each letter names changes with the legend. Listing the
        letters in a different order as well would confound the two manipulations.
        """
        labels = self.labels_by_position()
        pairs = sorted(
            ((labels[position], position) for position in range(self.n_images)),
            key=lambda pair: pair[0],
        )
        rendered = ", ".join(
            f"{label}. the {ORDINALS[position]} picture" for label, position in pairs
        )
        return "Options: " + rendered


_ANSWER_INSTRUCTION = (
    "Each option below is listed with a letter beside it. Answer with that letter "
    "alone.\n"
)


def _preamble(n_images: int) -> str:
    word = {2: "two", 3: "three"}.get(n_images)
    if word is None:
        raise ValueError(f"no preamble written for {n_images} pictures")
    return (
        f"Here are {word} pictures. Each picture contains exactly one shape. "
    )


def index_question(colour: str, shape: str, legend: Legend) -> str:
    """The index question. Exactly one picture contains the queried object."""
    return (
        _preamble(legend.n_images)
        + f"Which picture contains the {colour} {shape}? "
        + _ANSWER_INSTRUCTION
        + legend.block()
    )


def ambiguous_index_question(colour: str, shape: str, legend: Legend) -> str:
    """The identical-content query. EVERY picture contains the queried object.

    There is no correct answer, and that is the point. With content equalised across
    slots, the only thing that can distinguish the options is slot occupancy itself,
    so a shift in the model's preference under the index swap cannot be a content
    effect. Accuracy is undefined here and is never computed; the readout is the
    signed change in the slot-label log probability difference.
    """
    return (
        _preamble(legend.n_images)
        + f"Every picture contains a {colour} {shape}. "
        + "Pick the picture you would report it from. "
        + _ANSWER_INSTRUCTION
        + legend.block()
    )


def presence_question(colour: str, shape: str, n_images: int = 2) -> str:
    """The index-free specificity probe.

    Nothing about WHICH picture is asked. If the index swap is corrupting object
    content rather than moving an index, the answer to this changes too.
    """
    return (
        _preamble(n_images)
        + f"Is there a {colour} {shape} in any of them? "
        + _ANSWER_INSTRUCTION
        + "Options: A. yes, B. no"
    )


PRESENCE_LABELS: Tuple[str, str] = ("A", "B")


FILLER_WORDS: Tuple[str, ...] = (
    "the", "process", "remains", "under", "review", "while", "the", "committee",
    "considers", "whether", "the", "wording", "should", "be", "revised", "again",
    "before", "publication", "of", "the", "revised", "guidance", "document",
    "which", "has", "been", "circulated", "among", "the", "relevant", "staff",
    "for", "comment", "and", "will", "be", "discussed", "at", "a", "later",
    "meeting", "once", "the", "outstanding", "queries", "have", "been", "resolved",
)

BANNED_FILLER_WORDS: Tuple[str, ...] = (
    *sorted(COLOURS),
    *SHAPES,
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "zero", "count", "counts", "counting", "number", "numbers", "pair", "pairs",
    "both", "either", "neither", "each", "every", "all", "none", "single", "double",
    "first", "second", "third", "fourth", "last", "final", "next", "previous",
    "prior", "former", "latter", "left", "right", "top", "bottom", "above", "below",
    "order", "orders", "ordered", "ordering", "position", "positions", "slot",
    "slots", "index", "indices", "image", "images", "picture", "pictures", "panel",
    "panels", "shape", "shapes", "colour", "colours", "color", "colors",
)

_WORD_RE = re.compile(r"[A-Za-z]+")
_BANNED_SET = frozenset(BANNED_FILLER_WORDS)


def assert_filler_neutral(text: str) -> None:
    """Refuse filler that could carry the answer.

    This is a CONTROL and it is capable of failing. The exact input that makes it
    fail: any filler string containing a colour word, a shape word, a counting word
    or an ordinal, for example "the first picture is under review", which contains
    both "first" and "picture". ``tests/test_controls_can_fail.py`` constructs that
    string and asserts this function raises on it.
    """
    found = sorted(
        {
            word.lower()
            for word in _WORD_RE.findall(text)
            if word.lower() in _BANNED_SET
        }
    )
    if found:
        raise ValueError(
            f"filler text is not neutral: it contains {found}. Filler exists to move "
            "token positions and nothing else; a filler that names a colour, a shape, "
            "a count or an ordinal is part of the stimulus."
        )


def filler_text(
    n_tokens: int,
    token_count_fn: Callable[[str], int],
    max_words: int = 4000,
) -> str:
    """A neutral filler string that tokenises to EXACTLY ``n_tokens`` tokens.

    ``token_count_fn`` is the running tokeniser's own count, passed in rather than
    imported, so this is testable with a stub and so the count is always the
    processor that will see the prompt. Zero returns the empty string.

    Raises when the exact count cannot be hit, rather than returning an approximate
    filler, because "k = 32" in a results table must mean 32.
    """
    if n_tokens < 0:
        raise ValueError("n_tokens must not be negative")
    if n_tokens == 0:
        return ""
    words: List[str] = []
    index = 0
    while len(words) < max_words:
        candidate_words = words + [FILLER_WORDS[index % len(FILLER_WORDS)]]
        candidate = " ".join(candidate_words)
        count = token_count_fn(candidate)
        if count == n_tokens:
            assert_filler_neutral(candidate)
            return candidate
        if count > n_tokens:
            for word in ("a", "the", "it", "of", "to"):
                trial = " ".join(words + [word])
                if token_count_fn(trial) == n_tokens:
                    assert_filler_neutral(trial)
                    return trial
            raise ValueError(
                f"cannot build filler of exactly {n_tokens} tokens with this "
                f"tokeniser; overshot at {count}"
            )
        words = candidate_words
        index += 1
    raise ValueError(f"filler of {n_tokens} tokens exceeded the word budget")


@dataclass(frozen=True)
class PromptSpec:
    """Everything that decides the token sequence for one cell.

    ``order`` is the presentation order of the item's rendered files: ``(0, 1)`` is
    AB and ``(1, 0)`` is BA. ``query_scene`` names WHICH object is asked about, by
    its scene index in the item and not by its presented position, so the ground
    truth presented position is derived rather than stored twice and the two cannot
    disagree.
    """

    item_id: str
    order: Tuple[int, ...]
    query_scene: int
    legend_id: str
    question_kind: str = "index"
    """One of "index", "ambiguous", or "presence"."""
    filler_tokens: int = 0
    filler_placement: str = "mid"
    """One of "mid" or "pre"."""
    probe_absent: bool = False
    """Presence trials only. True asks about an object that is in NEITHER picture.

    Without absent trials the presence probe's ground truth is the constant "A" and a
    model with an ordinary yes bias scores a perfect null under every condition, which
    is a control that cannot fail. Half the presence trials are absent trials, and the
    clean present-versus-absent accuracy is the gate that decides whether the probe's
    null under the index swap means anything at all.
    """

    @property
    def n_images(self) -> int:
        return len(self.order)

    @property
    def gt_presented_position(self) -> int:
        if self.question_kind == "ambiguous":
            raise ValueError(
                "the identical-content query has no ground truth by construction; "
                "asking for one is the bug this raise exists to catch"
            )
        return self.order.index(self.query_scene)

    def gt_label(self) -> str:
        return Legend(self.legend_id, self.n_images).label_for_presented_position(
            self.gt_presented_position
        )

    def as_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "order": list(self.order),
            "query_scene": self.query_scene,
            "legend_id": self.legend_id,
            "question_kind": self.question_kind,
            "filler_tokens": self.filler_tokens,
            "filler_placement": self.filler_placement,
            "probe_absent": self.probe_absent,
        }


CHAT_HEADER = (
    "<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\n"
)
CHAT_FOOTER = "<|im_end|>\n<|im_start|>assistant\n"
VISION_START = "<|vision_start|>"
VISION_END = "<|vision_end|>"
IMAGE_PAD = "<|image_pad|>"


def build_prompt_text(
    question: str,
    n_images: int = 2,
    filler_mid: str = "",
    filler_pre: str = "",
) -> str:
    """The chat-templated prompt for the ACTIVE model family.

    The family adapter owns the template, because a template is the most
    family-specific thing in the package and the Qwen template is not close to the
    LLaVA one. The active family defaults to Qwen2-VL, which is what every call site
    here got before the registry existed, so this function's output is unchanged for
    every existing run; a dedicated test suite holds that against fixtures recorded
    from the pre-registry code.
    """
    from .models import active

    return active().build_prompt_text(
        question, n_images=n_images, filler_mid=filler_mid, filler_pre=filler_pre
    )


def build_prompt_text_qwen2vl(
    question: str,
    n_images: int = 2,
    filler_mid: str = "",
    filler_pre: str = "",
) -> str:
    """The Qwen2-VL chat-templated prompt, with ``n_images`` image placeholders.

    The template is written out rather than obtained from
    ``processor.apply_chat_template`` so that the position of the filler relative to
    the vision blocks is under this module's control and visible in one place. The
    placeholder ``<|image_pad|>`` is expanded to the real token count by the
    processor when the images are passed; ``spans.image_spans`` asserts the realised
    count on every single encode.

    ``filler_pre`` sits BEFORE the first image, which shifts EVERY image span.
    ``filler_mid`` sits between consecutive images, which shifts all but the first.

    BYTE EQUALITY WITH THE CANONICAL TEMPLATE IS A HARD REQUIREMENT in the no-filler
    case. An earlier draft inserted a single newline between the final
    ``<|vision_end|>`` and the question. ``processor.apply_chat_template`` does not,
    and neither does the reference pipeline, whose prompts put the question's
    first character immediately after the last ``<|vision_end|>``. One extra token in
    every prompt breaks comparability with every banked number, which is exactly what
    Part C compares against. ``tests/test_chat_template.py`` asserts byte equality
    against the model's own cached ``chat_template.json`` at two and three images.
    """
    if filler_pre:
        assert_filler_neutral(filler_pre)
    if filler_mid:
        assert_filler_neutral(filler_mid)
    parts = [CHAT_HEADER]
    if filler_pre:
        parts.append(filler_pre + "\n")
    for i in range(n_images):
        if i > 0 and filler_mid:
            parts.append("\n" + filler_mid + "\n")
        parts.append(VISION_START + IMAGE_PAD + VISION_END)
    parts.append(question)
    parts.append(CHAT_FOOTER)
    return "".join(parts)
