"""Answer-position contrastive directions. Arm A (index) and Arm B (colour).

Governed by `the contrastive prompt pre-registration`, which was
written before this file existed. Read it before reading any number this produces.

The one idea. Instead of estimating the direction from the IMAGE TOKEN spans, estimate
it from the FINAL PROMPT TOKEN, the position whose logits already decide the answer
letter. Two arms:

* **Arm A, primary, the team's construct.** A pair is one item shown in both
  presentation orders with the queried object held fixed. The two members carry a
  BYTE-IDENTICAL prompt string and the same two pictures; only the pixel order
  differs. Prompt-word elicitation leakage is impossible by construction, which is
  the whole reason this arm and not the colour arm is primary. What is left to worry
  about is the answer LETTER, and the legend-reversal decomposition below separates
  it: `d_slot` is the legend-average (letter cancels) and `d_letter` is the
  legend-difference (slot cancels).

* **Arm B, secondary, the PI's worked example.** Same pictures, colour X question
  against colour Y question. B1 uses the two colours actually present, which is his
  literal example and is confounded with the answer. B2 uses two colours present in
  neither picture, which removes the answer confound and isolates the colour word;
  B2 is also the off-target control.

Nothing in this module decides a verdict. It produces vectors, cells and numbers; the
reading rule lives in the pre-registration and is applied by a human.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from . import hooks as hooks_mod
from .engine import PreparedCell, prepare
from .prompts import (
    _ANSWER_INSTRUCTION,
    _preamble,
    Legend,
    PromptSpec,
    build_prompt_text,
)
from .scoring import Runner, label_token_ids
from .spans import Span
from .stimuli import COLOURS, SHAPES, Item

__all__ = [
    "ARMS",
    "ContrastPair",
    "answer_span",
    "assert_answer_index",
    "colour_index_question",
    "absent_colours",
    "shape_index_question",
    "absent_shapes",
    "arm_c_pairs",
    "arm_a_pairs",
    "arm_b_pairs",
    "grey_like",
    "noise_like",
    "with_images",
    "assert_pair_prompt_identical",
    "flip_rate",
    "shuffle_pairs",
    "last_state",
    "fit_direction",
    "cosine_matched_direction",
    "cosine",
    "l2",
    "score_with_injection",
    "textonly_last_state",
    "decompose_legends",
]

ARMS: Tuple[str, ...] = ("A", "B1", "B2", "C1", "C2")

#: How many vocabulary entries are recorded at the answer position per cell. The PI's
#: requested observable for the subtraction arm is "does it start producing other
#: colours or random tokens", which is only answerable if the actual top tokens are on
#: the artifact rather than a summary statistic of them.
TOPK: int = 5


# --------------------------------------------------------------------------- #
# the answer position
# --------------------------------------------------------------------------- #


def answer_span(n_tokens: int) -> Span:
    """The final prompt token, as a one-token span ``[L-1, L)``.

    This is the position ``scoring.Runner.score`` reads (``logits[0, -1, :]``). The
    equality is asserted in ``tests/test_contrastive.py`` rather than assumed, because
    "the answer token" quietly meaning something else is exactly the failure the PI's
    critique is about and it would be invisible in the output.
    """
    if n_tokens < 1:
        raise ValueError("a prompt with no tokens has no answer position")
    return Span(n_tokens - 1, n_tokens)


def assert_answer_index(n_tokens: int, index: int) -> None:
    if index != n_tokens - 1:
        raise ValueError(
            f"answer index {index} is not the last prompt token {n_tokens - 1}. "
            "Reading one position off is the whole failure this experiment exists to "
            "avoid, so it raises instead of warning."
        )


# --------------------------------------------------------------------------- #
# Arm B questions
# --------------------------------------------------------------------------- #


def colour_index_question(colour: str, legend: Legend) -> str:
    """"Which picture contains the {colour} shape?"

    Colour only, shape unnamed, so the contrast between two members of a B pair is a
    single word. Valid on ``mode=distinct`` items because their two scenes always have
    different colours, so naming the colour alone identifies the picture.
    """
    if colour not in COLOURS:
        raise ValueError(f"{colour!r} is not one of the rendered colours")
    return (
        _preamble(legend.n_images)
        + f"Which picture contains the {colour} shape? "
        + _ANSWER_INSTRUCTION
        + legend.block()
    )


def shape_index_question(shape: str, legend: Legend) -> str:
    """"Which picture contains the {shape}?"

    Object counterpart of ``colour_index_question``. Shape only, colour unnamed, so the
    contrast between two members of an Arm C pair is a single word, exactly as in Arm B.
    Valid on ``mode=distinct`` items because their two scenes always have different
    shapes, so naming the shape alone identifies the picture.

    Governed by the object arm pre-registration section 1.
    """
    if shape not in SHAPES:
        raise ValueError(f"{shape!r} is not one of the rendered shapes")
    return (
        _preamble(legend.n_images)
        + f"Which picture contains the {shape}? "
        + _ANSWER_INSTRUCTION
        + legend.block()
    )


def absent_shapes(item: Item) -> Tuple[str, str]:
    """Two shapes appearing in NONE of the item's pictures, deterministically.

    Feeds Arm C2, the answer-free object contrast and the off-target object control.
    Mirrors ``absent_colours`` including its deterministic per-item selection, so the
    two off-target controls differ only in which attribute they name.
    """
    used = {scene.shape for scene in item.scenes}
    free = [s for s in sorted(SHAPES) if s not in used]
    if len(free) < 2:
        raise ValueError(
            f"item {item.item_id} leaves fewer than two shapes unused, so it has no "
            "off-target shape pair"
        )
    index = sum(ord(character) for character in item.item_id)
    first = free[index % len(free)]
    second = free[(index + 1) % len(free)]
    return first, second


def absent_colours(item: Item) -> Tuple[str, str]:
    """Two colours appearing in NONE of the item's pictures, deterministically.

    Feeds Arm B2, which is both the answer-free colour contrast and the off-target
    colour control. Deterministic per item so the artifact reproduces without storing
    the pair twice.
    """
    used = {scene.colour for scene in item.scenes}
    free = [c for c in sorted(COLOURS) if c not in used]
    if len(free) < 2:
        raise ValueError(
            f"item {item.item_id} leaves fewer than two colours unused, so it has no "
            "off-target colour pair"
        )
    index = sum(ord(character) for character in item.item_id)
    first = free[index % len(free)]
    second = free[(index + 1) % len(free)]
    return first, second


# --------------------------------------------------------------------------- #
# pairs
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class ContrastPair:
    """Two prepared cells whose difference at the answer position is the direction."""

    pair_id: str
    arm: str
    pos: PreparedCell
    neg: PreparedCell
    meta: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "pair_id": self.pair_id,
            "arm": self.arm,
            "pos": self.pos.as_dict(),
            "neg": self.neg.as_dict(),
            "pos_prompt_sha256": _sha(self.pos.prompt_text),
            "neg_prompt_sha256": _sha(self.neg.prompt_text),
            "prompt_bytes_identical": self.pos.prompt_text == self.neg.prompt_text,
            "meta": dict(self.meta),
        }


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def arm_a_pairs(
    items: Sequence[Item],
    images_by_item: Dict[str, Sequence[Any]],
    legend_id: str = "identity",
    query_scene: int = 0,
) -> List[ContrastPair]:
    """Arm A: same item, same question, target in slot 0 against target in slot 1.

    POS presents the item in order ``(0, 1)`` so the queried scene lands in the first
    picture. NEG presents ``(1, 0)`` so it lands in the second. Because the queried
    scene is held fixed, ``prepare`` builds the SAME question string for both, and the
    equality is asserted here rather than assumed.
    """
    pairs: List[ContrastPair] = []
    for item in items:
        if item.n_images != 2:
            raise ValueError("Arm A is a two-picture design")
        images = images_by_item[item.item_id]
        pos = prepare(
            item,
            PromptSpec(item.item_id, (0, 1), query_scene, legend_id, "index"),
            images,
        )
        neg = prepare(
            item,
            PromptSpec(item.item_id, (1, 0), query_scene, legend_id, "index"),
            images,
        )
        assert_pair_prompt_identical(pos, neg, item.item_id)
        pairs.append(
            ContrastPair(
                pair_id=f"{item.item_id}:A:{legend_id}",
                arm="A",
                pos=pos,
                neg=neg,
                meta={
                    "legend_id": legend_id,
                    "query_scene": query_scene,
                    "pos_gt_label": pos.gt_label,
                    "neg_gt_label": neg.gt_label,
                    "query_desc": pos.query_desc,
                },
            )
        )
    return pairs


def arm_b_pairs(
    items: Sequence[Item],
    images_by_item: Dict[str, Sequence[Any]],
    sub: str = "B1",
    legend_id: str = "identity",
    order: Tuple[int, ...] = (0, 1),
) -> List[ContrastPair]:
    """Arm B: same pictures, same order, two questions differing in one colour word.

    ``B1`` names the two colours that are actually present (the PI's literal example,
    confounded with the answer). ``B2`` names two colours present in neither picture,
    so no answer is correct and the contrast is the colour word alone.
    """
    if sub not in ("B1", "B2"):
        raise ValueError(f"unknown Arm B sub-arm {sub!r}")
    legend = Legend(legend_id, n_images=2)
    pairs: List[ContrastPair] = []
    for item in items:
        if item.n_images != 2:
            raise ValueError("Arm B is a two-picture design")
        images_presented = [images_by_item[item.item_id][i] for i in order]
        if sub == "B1":
            colour_pos = item.scenes[order[0]].colour
            colour_neg = item.scenes[order[1]].colour
        else:
            colour_pos, colour_neg = absent_colours(item)
        if colour_pos == colour_neg:
            raise ValueError(f"item {item.item_id} gives a degenerate colour contrast")
        cells = []
        for colour in (colour_pos, colour_neg):
            text = build_prompt_text(colour_index_question(colour, legend), n_images=2)
            cells.append(
                PreparedCell(
                    spec=PromptSpec(item.item_id, order, 0, legend_id, "index"),
                    prompt_text=text,
                    images=list(images_presented),
                    labels=legend.option_labels,
                    legend=legend,
                    gt_label=None,
                    query_desc=f"{colour} shape",
                )
            )
        if cells[0].prompt_text == cells[1].prompt_text:
            raise ValueError("the two Arm B members are the same prompt")
        pairs.append(
            ContrastPair(
                pair_id=f"{item.item_id}:{sub}:{legend_id}",
                arm=sub,
                pos=cells[0],
                neg=cells[1],
                meta={
                    "legend_id": legend_id,
                    "colour_pos": colour_pos,
                    "colour_neg": colour_neg,
                    "order": list(order),
                    "off_target": sub == "B2",
                },
            )
        )
    return pairs


def arm_c_pairs(
    items: Sequence[Item],
    images_by_item: Dict[str, Sequence[Any]],
    sub: str = "C1",
    legend_id: str = "identity",
    order: Tuple[int, ...] = (0, 1),
) -> List[ContrastPair]:
    """Arm C: same pictures, same order, two questions differing in one SHAPE word.

    The object counterpart of ``arm_b_pairs``. ``C1`` names the two shapes actually
    present, so the contrast is confounded with the answer exactly as B1 is. ``C2``
    names two shapes present in neither picture, so no answer is correct and the
    contrast is the shape word alone, which makes it the off-target object control.

    Governed by the object arm pre-registration, written before this function existed.
    """
    if sub not in ("C1", "C2"):
        raise ValueError(f"unknown Arm C sub-arm {sub!r}")
    legend = Legend(legend_id, n_images=2)
    pairs: List[ContrastPair] = []
    for item in items:
        if item.n_images != 2:
            raise ValueError("Arm C is a two-picture design")
        images_presented = [images_by_item[item.item_id][i] for i in order]
        if sub == "C1":
            shape_pos = item.scenes[order[0]].shape
            shape_neg = item.scenes[order[1]].shape
        else:
            shape_pos, shape_neg = absent_shapes(item)
        if shape_pos == shape_neg:
            raise ValueError(f"item {item.item_id} gives a degenerate shape contrast")
        cells = []
        for shape in (shape_pos, shape_neg):
            text = build_prompt_text(shape_index_question(shape, legend), n_images=2)
            cells.append(
                PreparedCell(
                    spec=PromptSpec(item.item_id, order, 0, legend_id, "index"),
                    prompt_text=text,
                    images=list(images_presented),
                    labels=legend.option_labels,
                    legend=legend,
                    gt_label=None,
                    query_desc=f"{shape}",
                )
            )
        if cells[0].prompt_text == cells[1].prompt_text:
            raise ValueError("the two Arm C members are the same prompt")
        pairs.append(
            ContrastPair(
                pair_id=f"{item.item_id}:{sub}:{legend_id}",
                arm=sub,
                pos=cells[0],
                neg=cells[1],
                meta={
                    "legend_id": legend_id,
                    "shape_pos": shape_pos,
                    "shape_neg": shape_neg,
                    "order": list(order),
                    "off_target": sub == "C2",
                },
            )
        )
    return pairs


# --------------------------------------------------------------------------- #
# control transforms on the pair set
# --------------------------------------------------------------------------- #


def grey_like(images: Sequence[Any], level: int = 160) -> List[Any]:
    """Uniform mid-grey stand-ins of exactly the same size (control C2, ARM B ONLY).

    Same size means the same patch grid, the same image token count, the same spans
    and the same answer index, so the no-image direction is fitted at the identical
    position and is comparable vector to vector. ``level`` is the stimulus background
    grey, so the pictures become their own background with the object removed.

    NOT VALID ON ARM A. Arm A's two members differ ONLY in the pixel order, so
    replacing both pictures with the same grey square makes the two members literally
    the same input and the fitted "control direction" is exactly the zero vector, for
    arithmetic reasons and not for any fact about the model. That is a control that
    cannot fail. ``with_images`` refuses it; Arm A uses :func:`noise_like` instead,
    which keeps the order manipulation alive while removing the queried object.
    """
    from PIL import Image

    out = []
    for image in images:
        out.append(Image.new("RGB", image.size, (level, level, level)))
    return out


def noise_like(seed: int = 20260819) -> Callable[[Sequence[Any]], List[Any]]:
    """Control C2 for Arm A: content-free noise pictures, same size, same identity map.

    The order manipulation survives (the two pictures are still different pictures
    presented in two orders) but neither contains the queried object, so nothing in
    the images can support an answer. If the answer-position direction is still
    recoverable here, and still causally does the same work, then it is not about the
    model reasoning over the pictures.

    THE NOISE IS KEYED TO THE SOURCE PICTURE, not to its position in the list. An
    earlier draft seeded the noise by list index, which mapped both members of an Arm A
    pair onto the SAME noise pair and made the two members byte identical, so the
    control direction was the zero vector for a reason that had nothing to do with the
    model. ``with_images`` caught it and ``test_with_images_allows_the_noise_transform``
    holds it caught.
    """
    def noise(images: Sequence[Any]) -> List[Any]:
        import hashlib
        import random

        from PIL import Image

        out = []
        for image in images:
            key = hashlib.sha256(_image_bytes(image)).hexdigest()[:12]
            rng = random.Random(int(seed) ^ int(key, 16))
            picture = Image.new("RGB", image.size)
            picture.putdata(
                [
                    (rng.randrange(256), rng.randrange(256), rng.randrange(256))
                    for _ in range(image.size[0] * image.size[1])
                ]
            )
            out.append(picture)
        return out

    noise.__name__ = f"noise_like(seed={seed})"
    return noise


def _image_bytes(image: Any) -> bytes:
    try:
        return image.convert("RGB").tobytes()
    except Exception:
        return repr(image).encode("utf-8")


def with_images(pair: ContrastPair, transform: Callable[[Sequence[Any]], List[Any]]) -> ContrastPair:
    """A copy of ``pair`` with both members' images passed through ``transform``.

    Refuses a transform that collapses the two members into the same input. A control
    fit whose two members are identical returns the zero vector by arithmetic, and a
    control that can only ever return zero is a control that cannot fail. This project
    has already killed one confirmation look for exactly that defect.
    """
    import copy

    def rebuild(cell: PreparedCell) -> PreparedCell:
        clone = copy.copy(cell)
        clone.images = transform(cell.images)
        return clone

    pos, neg = rebuild(pair.pos), rebuild(pair.neg)
    same_text = pos.prompt_text == neg.prompt_text
    same_pixels = [_image_bytes(i) for i in pos.images] == [_image_bytes(i) for i in neg.images]
    if same_text and same_pixels:
        raise ValueError(
            f"the image transform {getattr(transform, '__name__', 'custom')} makes the "
            f"two members of pair {pair.pair_id} byte identical, so the control "
            "direction is the zero vector by construction and the control cannot fail"
        )
    return ContrastPair(
        pair_id=pair.pair_id + ":imgtransform",
        arm=pair.arm,
        pos=pos,
        neg=neg,
        meta={**pair.meta, "image_transform": getattr(transform, "__name__", "custom")},
    )


def assert_pair_prompt_identical(pos: PreparedCell, neg: PreparedCell, pair_id: str = "") -> None:
    """Arm A's leakage argument, as an assertion rather than a paragraph.

    Arm A claims prompt-word elicitation leakage is impossible because the two members
    carry the same prompt bytes. That claim is checked on every pair that is built.
    """
    if pos.prompt_text != neg.prompt_text:
        raise ValueError(
            f"Arm A pair {pair_id} does not have byte-identical prompts. The arm's "
            "leakage argument rests entirely on that equality, so this raises rather "
            "than proceeding."
        )


def shuffle_pairs(pairs: Sequence[ContrastPair], seed: int) -> List[ContrastPair]:
    """Control C5, the label-shuffle null: swap POS and NEG in exactly half the pairs.

    EXACTLY half, chosen at random and seeded, rather than an independent coin per
    pair. An independent coin can come up all heads: on six pairs that happens once in
    sixty four runs and the "shuffled" fit is then bit for bit the real fit, which is a
    null control that silently did nothing. Forcing floor(n/2) swaps makes the null
    always a real null. The seed is recorded by the caller.

    If the contrast is real the shuffled fit collapses toward zero, because half the
    pair differences now enter with the wrong sign; if the fit procedure is
    manufacturing a direction out of noise, the shuffled fit keeps a comparable norm.
    """
    import random

    if len(pairs) < 2:
        raise ValueError(
            "a label-shuffle null over fewer than two pairs cannot shuffle anything"
        )
    rng = random.Random(int(seed))
    order = list(range(len(pairs)))
    rng.shuffle(order)
    swap = set(order[: len(pairs) // 2])
    out: List[ContrastPair] = []
    for index, pair in enumerate(pairs):
        swapped = index in swap
        pos, neg = (pair.neg, pair.pos) if swapped else (pair.pos, pair.neg)
        out.append(
            ContrastPair(
                pair_id=pair.pair_id + ":shuffled",
                arm=pair.arm,
                pos=pos,
                neg=neg,
                meta={**pair.meta, "shuffled": True, "swapped": swapped},
            )
        )
    return out


# --------------------------------------------------------------------------- #
# reading the answer position
# --------------------------------------------------------------------------- #


def last_state(
    runner: Runner,
    prompt_text: str,
    images: Sequence[Any],
    layers: Sequence[int],
) -> Dict[int, Any]:
    """Residual stream at the ANSWER POSITION, per layer, for one prompt.

    Implemented with ``hooks.capture_span_means`` over a one-token span so that the
    image-token path and the answer-token path go through the same capture code. A
    mean over one token is that token.
    """
    inputs, _spans = runner.encode(prompt_text, images)
    n_tokens = int(inputs["input_ids"].shape[-1])
    span = answer_span(n_tokens)
    with hooks_mod.capture_span_means(runner.model, layers, [span]) as store:
        runner.forward(inputs)
    return {layer: store[layer][0].detach().float().cpu() for layer in layers}


def textonly_last_state(
    runner: Runner,
    question: str,
    layers: Sequence[int],
) -> Dict[int, Any]:
    """Control C3: the same question with NO vision blocks at all.

    Bypasses ``Runner.encode`` because that asserts the image span count, which is
    correct everywhere else and wrong here. Sequence length differs from the imaged
    prompt, which is why C3 is the corroborating gate and the length-matched grey
    control C2 is the primary one.
    """
    from .prompts import CHAT_FOOTER, CHAT_HEADER

    text = CHAT_HEADER + question + CHAT_FOOTER
    inputs = dict(runner.processor(text=[text], return_tensors="pt"))
    n_tokens = int(inputs["input_ids"].shape[-1])
    span = answer_span(n_tokens)
    with hooks_mod.capture_span_means(runner.model, layers, [span]) as store:
        runner.forward(inputs)
    return {layer: store[layer][0].detach().float().cpu() for layer in layers}


def fit_direction(
    runner: Runner,
    pairs: Sequence[ContrastPair],
    layers: Sequence[int],
) -> Tuple[Dict[int, Any], int]:
    """``d[layer] = mean over pairs of ( h_last(POS) - h_last(NEG) )``.

    Returns the direction dict and the number of pairs that went into it, because a
    mean over an unknown count is not a reportable quantity.
    """
    totals: Dict[int, Any] = {}
    count = 0
    for pair in pairs:
        pos = last_state(runner, pair.pos.prompt_text, pair.pos.images, layers)
        neg = last_state(runner, pair.neg.prompt_text, pair.neg.images, layers)
        for layer in layers:
            difference = pos[layer] - neg[layer]
            totals[layer] = (
                difference if layer not in totals else totals[layer] + difference
            )
        count += 1
    if count == 0:
        raise ValueError("no contrast pairs were supplied, so there is no direction")
    return {layer: totals[layer] / count for layer in layers}, count


def l2(vector: Any) -> float:
    import torch

    return float(torch.linalg.vector_norm(vector.detach().float().cpu()))


def cosine_matched_direction(direction, reference, seed):
    """Preserve norm and signed axis projection; randomize the orthogonal component."""
    import torch

    fitted = direction.detach().to(device="cpu", dtype=torch.float64)
    axis = reference.detach().to(device="cpu", dtype=torch.float64)
    if fitted.shape != axis.shape or fitted.ndim != 1:
        raise ValueError("direction and reference must be vectors of the same shape")
    if axis.norm() == 0 or fitted.norm() == 0:
        raise ValueError("direction and reference must be nonzero")
    axis = axis / axis.norm()
    parallel = torch.dot(fitted, axis) * axis
    residual_norm = (fitted - parallel).norm()
    if residual_norm == 0:
        return parallel.to(direction)
    generator = torch.Generator(device="cpu").manual_seed(int(seed))
    orthogonal = torch.randn(fitted.shape, generator=generator, dtype=torch.float64)
    orthogonal -= torch.dot(orthogonal, axis) * axis
    control = parallel + residual_norm * orthogonal / orthogonal.norm()
    return control.to(direction)


def cosine(a: Any, b: Any) -> float:
    import torch

    x = a.detach().float().cpu().reshape(-1)
    y = b.detach().float().cpu().reshape(-1)
    if x.shape != y.shape:
        raise ValueError(f"cosine between shapes {tuple(x.shape)} and {tuple(y.shape)}")
    na = float(torch.linalg.vector_norm(x))
    nb = float(torch.linalg.vector_norm(y))
    if na == 0.0 or nb == 0.0:
        raise ValueError("cosine with a zero vector is undefined")
    return float(torch.dot(x, y) / (na * nb))


def decompose_legends(
    d_identity: Dict[int, Any], d_swapped: Dict[int, Any]
) -> Tuple[Dict[int, Any], Dict[int, Any]]:
    """Control C1's decomposition.

    ``d_slot = (d_identity + d_swapped) / 2`` cancels the answer-letter term, because
    the letter naming slot 0 is A under one legend and B under the other while the
    slot is the same slot. ``d_letter = (d_identity - d_swapped) / 2`` cancels the slot
    term for the same reason. If the answer-position contrast is really the letter,
    ``d_slot`` is near zero and ``d_letter`` carries the norm, and the causal stage
    will show it.
    """
    layers = sorted(set(d_identity) & set(d_swapped))
    if not layers:
        raise ValueError("the two legend fits share no layers")
    slot = {layer: (d_identity[layer] + d_swapped[layer]) / 2.0 for layer in layers}
    letter = {layer: (d_identity[layer] - d_swapped[layer]) / 2.0 for layer in layers}
    return slot, letter


# --------------------------------------------------------------------------- #
# the causal stage
# --------------------------------------------------------------------------- #


def score_with_injection(
    runner: Runner,
    cell: PreparedCell,
    layer: Optional[int] = None,
    direction: Optional[Any] = None,
    alpha: float = 0.0,
    topk: int = TOPK,
) -> Dict[str, Any]:
    """One cell, optionally with ``alpha * direction`` added at the ANSWER POSITION.

    ``direction is None`` is the unedited base condition and goes through the same
    encode, the same forward and the same readout, so base and edited rows are
    comparable line for line.

    Records the top-k vocabulary tokens verbatim, which is the direct observable the
    PI asked for on the subtraction arm, and the on-label mass, which is control C7.
    """
    import torch

    inputs, _spans = runner.encode(cell.prompt_text, cell.images)
    n_tokens = int(inputs["input_ids"].shape[-1])
    span = answer_span(n_tokens)

    if direction is None or float(alpha) == 0.0:
        logits = runner.forward(inputs)
    else:
        if layer is None:
            raise ValueError("an injection needs a layer")
        with hooks_mod.patch_directional(
            runner.model, layer, [span], direction, float(alpha), (1.0,)
        ):
            logits = runner.forward(inputs)

    last = logits[0, -1, :].float()
    logprobs = torch.log_softmax(last, dim=-1)
    probs = torch.softmax(last, dim=-1)
    tokenizer = runner.processor_tokenizer()
    ids = label_token_ids(tokenizer, cell.labels)
    lps = [float(logprobs[i]) for i in ids]
    on_label_mass = float(sum(float(probs[i]) for i in ids))
    best = max(range(len(lps)), key=lambda i: (lps[i], -i))
    rest = [v for i, v in enumerate(lps) if i != best]
    top_values, top_ids = torch.topk(probs, k=min(int(topk), probs.shape[-1]))
    top_tokens = []
    for value, token_id in zip(top_values.tolist(), top_ids.tolist()):
        try:
            text = tokenizer.decode([token_id])
        except Exception:
            text = f"<id {token_id}>"
        top_tokens.append({"token": text, "id": int(token_id), "p": float(value)})

    return {
        "item_id": cell.spec.item_id,
        "order": list(cell.spec.order),
        "legend_id": cell.spec.legend_id,
        "labels": list(cell.labels),
        "gt_label": cell.gt_label,
        "query_desc": cell.query_desc,
        "layer": layer,
        "alpha": float(alpha),
        "n_tokens": n_tokens,
        "answer_index": span.start,
        "logprobs": lps,
        "chosen": cell.labels[best],
        "chosen_slot": cell.legend.presented_position_for_label(cell.labels[best]),
        "margin": (lps[best] - max(rest)) if rest else None,
        "on_label_mass": on_label_mass,
        "top_tokens": top_tokens,
        "prompt_sha256": _sha(cell.prompt_text),
    }


def flip_rate(base_rows: Sequence[Dict[str, Any]], edited_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Fraction of cells whose CHOSEN SLOT changed between base and edited.

    Slot rather than letter, because under the swapped legend the letter changing and
    the slot changing are different events and the letter one is not the construct.
    Matched by (item_id, order, legend_id); an unmatched row raises instead of being
    silently dropped, since a quietly shrinking denominator is how a flip rate gets
    inflated.
    """
    def key(row: Dict[str, Any]) -> Tuple[Any, ...]:
        return (row["item_id"], tuple(row["order"]), row["legend_id"])

    base_by_key = {key(row): row for row in base_rows}
    flips = 0
    total = 0
    for row in edited_rows:
        k = key(row)
        if k not in base_by_key:
            raise ValueError(f"edited row {k} has no matching base row")
        total += 1
        if row["chosen_slot"] != base_by_key[k]["chosen_slot"]:
            flips += 1
    if total == 0:
        raise ValueError("no rows to compute a flip rate over")
    return {"n": total, "flips": flips, "flip_rate": flips / total}
