"""Cell construction, condition execution and flip accounting.

The one rule that decides whether a flip rate means anything: A CELL ONLY ENTERS THE
FLIP DENOMINATOR IF ITS CLEAN RUN WAS CORRECT. An item the model already gets wrong
cannot flip to the wrong answer, and counting it either way inflates or deflates the
rate depending on which way the wind blows. ``flip_summary`` refuses to score a
condition whose clean run was wrong, and records how many cells were dropped for
that reason so the denominator is auditable.

Two readouts, because two conditions need different ones.

* CORRECTNESS READOUT, used wherever there is a ground truth: flip = the clean run
  chose the ground-truth slot and the patched run chose the other one.
* PREFERENCE-SHIFT READOUT, used in the identical-content condition where there is no
  ground truth by construction: the signed change in the slot-label log probability
  difference, plus a choice-change rate restricted to cells whose clean margin
  cleared a pre-specified confidence floor. Reporting a choice-change rate over
  cells the model was indifferent about would report noise as an effect.

``PRESENCE_ACCURACY_FLOOR`` (0.75) is the minimum clean accuracy, on the mixed
present-and-absent set, below which a presence probe is judged to not be reading the
pictures, making its null under the index swap worthless. Chance is 0.5 and the floor
is pre-specified.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import hooks as hooks_mod
from .prompts import (
    Legend,
    PromptSpec,
    ambiguous_index_question,
    build_prompt_text,
    index_question,
    presence_question,
)
from .scoring import Cell, Runner
from .spans import Span
from .stimuli import COLOURS, SHAPES, Item

__all__ = [
    "PreparedCell",
    "absent_pair",
    "prepare",
    "presence_summary",
    "chosen_slot",
    "flip_summary",
    "preference_shift_summary",
    "estimate_delta",
    "load_images",
]


def load_images(setdir: Path, item: Item) -> List[Any]:
    from PIL import Image

    return [Image.open(Path(setdir) / rel).convert("RGB") for rel in item.paths]


def absent_pair(item: Item) -> Tuple[str, str]:
    """A colour and shape pair that appears in NONE of the item's pictures.

    Both terms are absent, not just the combination: the colour appears in no scene
    and the shape appears in no scene. A pair sharing a colour with a present object
    would let a model answer "yes" off the colour alone and the absent trial would
    stop being an absent trial.

    Deterministic, so the same item always yields the same absent query and the trial
    is reproducible from the artifact without storing the pair twice.
    """
    used_colours = {scene.colour for scene in item.scenes}
    used_shapes = {scene.shape for scene in item.scenes}
    colours = [c for c in sorted(COLOURS) if c not in used_colours]
    shapes = [s for s in SHAPES if s not in used_shapes]
    if not colours or not shapes:
        raise ValueError(
            f"item {item.item_id} uses every colour or every shape, so no absent "
            "presence query exists for it. An absent trial that is not absent is "
            "worse than no absent trial."
        )
    index = sum(ord(character) for character in item.item_id)
    return colours[index % len(colours)], shapes[index % len(shapes)]


@dataclass
class PreparedCell:
    """One prompt, ready to run, with everything needed to interpret its answer."""

    spec: PromptSpec
    prompt_text: str
    images: List[Any]
    labels: Tuple[str, ...]
    legend: Legend
    gt_label: Optional[str]
    query_desc: str

    def as_dict(self) -> Dict[str, Any]:
        return {
            "spec": self.spec.as_dict(),
            "labels": list(self.labels),
            "gt_label": self.gt_label,
            "query_desc": self.query_desc,
        }


def prepare(
    item: Item,
    spec: PromptSpec,
    images_in_item_order: Sequence[Any],
    filler_mid: str = "",
    filler_pre: str = "",
) -> PreparedCell:
    """Build the prompt text, the presented image list and the label set.

    For a presence question the ground-truth label is "A" if the queried object is
    present in one of the pictures, and "B" if it is absent from all of them.
    """
    legend = Legend(spec.legend_id, n_images=len(spec.order))
    query_scene = item.scenes[spec.query_scene]
    desc = query_scene.describe()
    if spec.question_kind == "index":
        question = index_question(query_scene.colour, query_scene.shape, legend)
        labels = legend.option_labels
        gt_label: Optional[str] = spec.gt_label()
    elif spec.question_kind == "ambiguous":
        question = ambiguous_index_question(query_scene.colour, query_scene.shape, legend)
        labels = legend.option_labels
        gt_label = None
    elif spec.question_kind == "presence":
        if spec.probe_absent:
            colour, shape = absent_pair(item)
            gt_label = "B"
        else:
            colour, shape = query_scene.colour, query_scene.shape
            gt_label = "A"
        question = presence_question(colour, shape, n_images=len(spec.order))
        labels = ("A", "B")
        desc = f"{colour} {shape} ({'absent' if spec.probe_absent else 'present'})"
    else:
        raise ValueError(f"unknown question kind {spec.question_kind!r}")

    prompt_text = build_prompt_text(
        question,
        n_images=len(spec.order),
        filler_mid=filler_mid,
        filler_pre=filler_pre,
    )
    images = [images_in_item_order[i] for i in spec.order]
    return PreparedCell(
        spec=spec,
        prompt_text=prompt_text,
        images=images,
        labels=labels,
        legend=legend,
        gt_label=gt_label,
        query_desc=desc,
    )


def chosen_slot(cell: Cell, legend: Legend) -> int:
    """The PRESENTED POSITION the model chose, not the letter it emitted."""
    return legend.presented_position_for_label(cell.chosen)


def estimate_delta(
    runner: Runner,
    prepared: Sequence[PreparedCell],
    layers: Sequence[int],
    slot_a: int = 0,
    slot_b: int = 1,
) -> Dict[int, Any]:
    """``delta[layer] = mean over cells of ( mean h[slot_a] - mean h[slot_b] )``.

    ``prepared`` is a sequence of PreparedCell drawn from the FIT items only. Every
    image must appear once in each slot across the sequence, which the caller
    guarantees by including both orders of every fit item; object content then
    cancels in the mean and what survives is slot identity. The caller records the
    fit id list into the artifact so this cannot be claimed after the fact.

    THE IMAGES COME FROM ``prepared_cell.images``, which is the PRESENTED order, and
    never from a separately carried item-order list. An earlier draft of this
    function took the images as a second element of a tuple, and the caller passed
    the item-order list: the presentation order was then applied to the prompt text
    and not to the pixels, so the AB and BA cells were identical and the content term
    could not cancel because it never varied. The unit test
    ``test_delta_content_cancels_across_orders`` is what caught it.
    """
    import torch

    totals: Dict[int, Any] = {}
    count = 0
    for prepared_cell in prepared:
        inputs, spans = runner.encode(prepared_cell.prompt_text, prepared_cell.images)
        with hooks_mod.capture_span_means(runner.model, layers, spans) as store:
            runner.forward(inputs)
        for layer in layers:
            means = store[layer]
            difference = (means[slot_a] - means[slot_b]).detach().float().cpu()
            totals[layer] = difference if layer not in totals else totals[layer] + difference
        count += 1
    if count == 0:
        raise ValueError("no fit cells were supplied, so there is no direction")
    return {layer: (totals[layer] / count) for layer in layers}


@dataclass
class FlipSummary:
    n_offered: int
    n_scored: int
    n_dropped_clean_wrong: int
    n_flipped: int

    @property
    def flip_rate(self) -> Optional[float]:
        if self.n_scored == 0:
            return None
        return self.n_flipped / self.n_scored

    def as_dict(self) -> Dict[str, Any]:
        return {
            "n_offered": self.n_offered,
            "n_scored": self.n_scored,
            "n_dropped_clean_wrong": self.n_dropped_clean_wrong,
            "n_flipped": self.n_flipped,
            "flip_rate": self.flip_rate,
            "denominator_rule": (
                "a cell enters the denominator only if its clean run chose the "
                "ground-truth slot; a cell the model already got wrong cannot flip "
                "away from a correct answer"
            ),
        }


def flip_summary(rows: Iterable[Dict[str, Any]]) -> FlipSummary:
    """Flip accounting over rows carrying clean_slot, patched_slot and gt_slot."""
    offered = scored = dropped = flipped = 0
    for row in rows:
        offered += 1
        if row["clean_slot"] != row["gt_slot"]:
            dropped += 1
            continue
        scored += 1
        if row["patched_slot"] != row["gt_slot"]:
            flipped += 1
    return FlipSummary(offered, scored, dropped, flipped)


PRESENCE_ACCURACY_FLOOR = 0.75


def presence_summary(rows: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """The specificity control, WITH the two legs that let it fail.

    Leg one, SENSITIVITY TO THE OBJECT. Clean accuracy over a set that is half present
    trials and half absent trials. A probe that is not clearly above chance here is
    answering from a yes bias, and a probe that answers from a yes bias returns a
    perfect null under any intervention whatsoever. Reported UNINFORMATIVE.

    Leg two, SENSITIVITY TO THE PIXELS. The rate at which a CONTENT overwrite of the
    image spans, donated by a foreign item, moves the probe answer. If the one
    intervention known to be large cannot move this readout either, the probe's null
    under the index swap says nothing about whether the swap corrupts content.

    Only if both legs clear does the swap-induced change rate mean anything, and only
    then is the specificity claim available. This function is what the run and the
    unit tests both call, so there is no second path.
    """
    rows = list(rows)
    clean_rows = [row for row in rows if row.get("probe_gt_label") is not None]
    present = [row for row in clean_rows if not row.get("probe_absent")]
    absent = [row for row in clean_rows if row.get("probe_absent")]

    def accuracy(subset: Sequence[Dict[str, Any]]) -> Optional[float]:
        scored = [r for r in subset if r.get("clean_probe_label") is not None]
        if not scored:
            return None
        return sum(
            1 for r in scored if r["clean_probe_label"] == r["probe_gt_label"]
        ) / len(scored)

    def change_rate(key: str) -> Optional[float]:
        scored = [row for row in rows if row.get(key) is not None]
        if not scored:
            return None
        return sum(1 for row in scored if row[key]) / len(scored)

    clean_accuracy = accuracy(clean_rows)
    content_rate = change_rate("probe_content_changed")
    swap_rate = change_rate("probe_changed")

    problems: List[str] = []
    if not present or not absent:
        problems.append(
            "the probe set has no absent trials, so its ground truth is a constant "
            "and a yes bias alone produces a perfect null"
        )
    if clean_accuracy is None or clean_accuracy < PRESENCE_ACCURACY_FLOOR:
        problems.append(
            f"clean present-versus-absent accuracy {clean_accuracy} is below the "
            f"pre-registered floor of {PRESENCE_ACCURACY_FLOOR}, so the probe is not "
            "reading whether the object is there"
        )
    if content_rate is None:
        problems.append(
            "the content patch was never run on the probe, so nothing establishes "
            "that this readout can move at all"
        )
    elif content_rate == 0.0:
        problems.append(
            "the content overwrite did not move the probe answer once, so the probe "
            "is insensitive to the image spans and its null under the swap is empty"
        )
    return {
        "n_rows": len(rows),
        "n_present_trials": len(present),
        "n_absent_trials": len(absent),
        "clean_accuracy_present_and_absent": clean_accuracy,
        "clean_accuracy_present_only": accuracy(present),
        "clean_accuracy_absent_only": accuracy(absent),
        "accuracy_floor": PRESENCE_ACCURACY_FLOOR,
        "content_patch_change_rate": content_rate,
        "swap_change_rate": swap_rate,
        "status": "INFORMATIVE" if not problems else "UNINFORMATIVE",
        "problems": problems,
        "reading": (
            "status INFORMATIVE plus a swap_change_rate at or near zero is the "
            "specificity control passing. status UNINFORMATIVE means the specificity "
            "claim is dropped, NOT that the swap left content intact."
        ),
    }


def preference_shift_summary(
    rows: Iterable[Dict[str, Any]], confidence_floor: float
) -> Dict[str, Any]:
    """Readout for the identical-content condition, where no ground truth exists.

    ``rows`` carry ``clean_pref`` and ``patched_pref``, each the log probability of
    the slot-0 label minus that of the slot-1 label. The swap is applied as
    ``slot0 -= a*delta ; slot1 += a*delta``, so if the direction carries "this is
    slot 0" the preference should move DOWN, toward slot 1. The signed mean shift is
    the primary number and the sign is part of the prediction.

    ``confidence_floor`` gates the choice-change rate only. Cells whose clean
    preference is within the floor of zero were not choices, and counting a coin flip
    as a change would manufacture an effect.
    """
    rows = list(rows)
    shifts = [row["patched_pref"] - row["clean_pref"] for row in rows]
    confident = [row for row in rows if abs(row["clean_pref"]) >= confidence_floor]
    changed = [
        row
        for row in confident
        if (row["clean_pref"] > 0) != (row["patched_pref"] > 0)
    ]
    n = len(shifts)
    mean_shift = sum(shifts) / n if n else None
    return {
        "n_cells": n,
        "mean_signed_shift": mean_shift,
        "shifts": shifts,
        "confidence_floor": confidence_floor,
        "n_confident": len(confident),
        "n_choice_changed": len(changed),
        "choice_change_rate": (len(changed) / len(confident)) if confident else None,
        "sign_convention": (
            "shift = patched minus clean of (logprob slot-0 label minus logprob "
            "slot-1 label). The swap subtracts the direction from slot 0, so an index "
            "that is causally read predicts a NEGATIVE shift."
        ),
    }
