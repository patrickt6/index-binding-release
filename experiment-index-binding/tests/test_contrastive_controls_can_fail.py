"""Mutation tests: every control in the pre-registration CAN fail.

This workspace has a documented census of controls that turned out incapable of
failing, and a killed confirmation look to go with it. So each control here is tested
at BOTH poles:

* a CLEAN world, where the control is supposed to clear, and
* a MUTANT world, one specific defect injected, where the control is supposed to fire.

A control that only ever fires, or only ever clears, is not a control, and a test that
only checks one pole cannot tell the difference.

The thresholds are the ones fixed in
``the contrastive prompt pre-registration`` section 5. They are
written out here as constants rather than imported from the code, so that changing the
code cannot quietly change the rule.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from idxbind import contrastive as ct, engine, hooks as hooks_mod, stimuli
from idxbind.scoring import Runner

from .answerpos_stub import build_answerpos_stub
from .test_contrastive import CANVAS, TOKENS_PER_IMAGE, make_env

# Pre-registered thresholds, section 5.
C1_SLOT_FLOOR = +0.30        # cos(d_identity, d_swapped) must be at least this
C1_LETTER_CEILING = -0.30    # at or below this, the direction is the answer letter
C2_LEAK_COSINE = 0.90        # at or above this, the no-image direction is the same one
C7_ON_LABEL_FLOOR = 0.50     # below this, a flip is destruction, not steering

LAYER = 3                    # the fixture's last decoder layer


def fit(runner, pairs, layer=LAYER):
    vectors, _count = ct.fit_direction(runner, pairs, [layer])
    return vectors[layer]


# --------------------------------------------------------------------------- #
# C1, the legend / answer-letter control
# --------------------------------------------------------------------------- #


def test_C1_clears_in_a_slot_world_and_fires_in_a_letter_world(tmp_path):
    """MUTATION: rebuild the swapped-legend fit as if the direction were the letter.

    A pure answer-letter direction is, by definition, the vector that reverses when
    the letters reverse. Building the swapped-legend pairs with POS and NEG exchanged
    constructs exactly that world, and C1 must fire on it. The unmutated fixture,
    whose signal is the slot and carries no letter dependence at all, must clear.
    """
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    d_identity = fit(runner, ct.arm_a_pairs(items, images, legend_id="identity"))
    d_swapped = fit(runner, ct.arm_a_pairs(items, images, legend_id="swapped"))
    clean = ct.cosine(d_identity, d_swapped)
    assert clean >= C1_SLOT_FLOOR, f"the clean fixture should clear C1, got {clean}"

    letter_world = [
        ct.ContrastPair(pair.pair_id + ":letterworld", pair.arm, pair.neg, pair.pos, pair.meta)
        for pair in ct.arm_a_pairs(items, images, legend_id="swapped")
    ]
    mutant = ct.cosine(d_identity, fit(runner, letter_world))
    assert mutant <= C1_LETTER_CEILING, f"C1 failed to fire on a letter world, got {mutant}"


def test_C1_decomposition_puts_the_norm_where_the_signal_is(tmp_path):
    """In a slot world d_slot carries the norm; in a letter world d_letter does."""
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    identity = {LAYER: fit(runner, ct.arm_a_pairs(items, images, legend_id="identity"))}
    swapped = {LAYER: fit(runner, ct.arm_a_pairs(items, images, legend_id="swapped"))}
    slot, letter = ct.decompose_legends(identity, swapped)
    assert ct.l2(slot[LAYER]) > 10.0 * ct.l2(letter[LAYER])

    letter_world = {LAYER: -identity[LAYER]}
    slot2, letter2 = ct.decompose_legends(identity, letter_world)
    assert ct.l2(letter2[LAYER]) > 10.0 * ct.l2(slot2[LAYER])


# --------------------------------------------------------------------------- #
# C2, the no-image gate
# --------------------------------------------------------------------------- #


def test_C2_clears_when_the_signal_needs_the_pictures(tmp_path):
    """Clean pole. On the fixture the answer signal requires a matching picture, so
    the noise-picture fit is the zero vector and the gate clears on the norm ratio.
    Cosine is undefined against a zero vector, which is itself the strongest possible
    clear, so the norm ratio and not the cosine is the statistic that carries it.
    """
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    pairs = ct.arm_a_pairs(items, images)
    real = fit(runner, pairs)
    control = fit(runner, [ct.with_images(pair, ct.noise_like(3)) for pair in pairs])
    assert ct.l2(real) > 1e-3
    assert ct.l2(control) / ct.l2(real) < 0.10
    with pytest.raises(ValueError):
        ct.cosine(real, control)


def test_C2_fires_when_the_control_is_not_actually_an_ablation(tmp_path):
    """MUTATION: the "no-image" transform is the identity, so the pictures are still
    there. The gate must fire at cosine 1.0. This is the defect the gate exists for:
    a control arm that looks like an ablation in the artifact and is not one.
    """
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    pairs = ct.arm_a_pairs(items, images)
    real = fit(runner, pairs)

    def identity_transform(pictures):
        return list(pictures)

    identity_transform.__name__ = "MUTANT_identity_transform"
    control = fit(runner, [ct.with_images(pair, identity_transform) for pair in pairs])
    assert ct.cosine(real, control) >= C2_LEAK_COSINE


def test_C2_fires_on_a_model_that_answers_from_the_prompt_alone(tmp_path):
    """MUTATION: swap in a fixture whose answer is a function of the QUERY WORD only.

    This is the retracted-July-2026 world reproduced in miniature: a signal that looks
    like reasoning and is in fact the instruction. The Arm B colour direction fitted on
    real pictures and the same direction fitted with the pictures replaced by grey must
    then agree, because neither fit ever consulted a picture. C2 must fire.

    Run on Arm B, not Arm A, because Arm A's two members carry identical prompt bytes
    and therefore cannot leak from the prompt even in a leaking model. That asymmetry
    is the reason Arm A is the primary arm and it is asserted at the end.
    """
    runner, items, images, _stub, setdir = make_env(tmp_path, n=6)
    leaky = build_answerpos_stub(
        tokens_per_image=TOKENS_PER_IMAGE, seed=11, text_only_answer=True
    )
    leaky_runner = Runner(
        model=leaky.model,
        processor=leaky.processor,
        canvas=CANVAS,
        tokens_per_image=TOKENS_PER_IMAGE,
        image_pad_id=leaky.image_pad_id,
        n_images=2,
    )
    b1 = ct.arm_b_pairs(items, images, sub="B1")
    real = fit(leaky_runner, b1)
    blind = fit(leaky_runner, [ct.with_images(pair, ct.grey_like) for pair in b1])
    assert ct.l2(real) > 1e-3, "the leaky fixture produced no direction at all"
    assert ct.cosine(real, blind) >= C2_LEAK_COSINE, (
        "the no-image gate did not fire on a model that answers from the prompt alone"
    )

    # Arm A in the same leaking model: the prompts are identical, so there is nothing
    # to leak and the fitted direction is empty.
    arm_a = fit(leaky_runner, ct.arm_a_pairs(items, images))
    assert ct.l2(arm_a) < 1e-3


# --------------------------------------------------------------------------- #
# C5, the label-shuffle null
# --------------------------------------------------------------------------- #


def test_C5_clears_on_a_real_shuffle_and_fires_on_a_no_op_shuffle(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=8)
    pairs = ct.arm_a_pairs(items, images)
    real = fit(runner, pairs)
    shuffled = fit(runner, ct.shuffle_pairs(pairs, 20260819))
    assert ct.l2(shuffled) / ct.l2(real) < 0.60, "a real shuffle should shrink the norm"

    def no_op_shuffle(items_in, seed):
        return list(items_in)

    mutant = fit(runner, no_op_shuffle(pairs, 20260819))
    assert ct.l2(mutant) / ct.l2(real) > 0.99
    assert ct.cosine(real, mutant) > 0.99


def test_C5_shuffle_refuses_a_degenerate_pair_list(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    with pytest.raises(ValueError):
        ct.shuffle_pairs(ct.arm_a_pairs(items[:1], images), 1)


# --------------------------------------------------------------------------- #
# C4, the matched random direction, and the causal readout
# --------------------------------------------------------------------------- #


def causal_flip(runner, items, images, direction, alpha, layer=LAYER):
    """Base and edited rows over both members of every item's Arm A pair.

    Also returns WHICH cells flipped, because a signed injection along a single
    direction can only ever push one way: it flips the cells whose answer sits on the
    side it pushes away from and leaves the others alone. Two conditions with the same
    flip COUNT and disjoint flip SETS are opposite results, and a count-only readout
    calls them identical. The subtraction arm depends on that distinction.
    """
    cells = []
    for item in items:
        pair = ct.arm_a_pairs([item], images)[0]
        cells.extend([pair.pos, pair.neg])
    base = [ct.score_with_injection(runner, cell) for cell in cells]
    edited = [ct.score_with_injection(runner, cell, layer, direction, alpha) for cell in cells]
    summary = ct.flip_rate(base, edited)
    summary["mean_on_label_mass"] = sum(row["on_label_mass"] for row in edited) / len(edited)
    summary["base_on_label_mass"] = sum(row["on_label_mass"] for row in base) / len(base)
    summary["flipped"] = {
        (b["item_id"], tuple(b["order"]))
        for b, e in zip(base, edited)
        if b["chosen_slot"] != e["chosen_slot"]
    }
    return summary


def test_C4_random_does_not_flip_while_the_real_direction_does(tmp_path):
    """A signed injection can flip at most the half of the cells it pushes against, so
    0.5 is the ceiling for one sign here and the bar is set against that, not against
    1.0. Sweeping both signs is what covers all the cells, and the run script does.
    """
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    real = fit(runner, ct.arm_a_pairs(items, images))
    random_vector = hooks_mod.matched_random_direction(real, 7)
    assert abs(ct.l2(random_vector) - ct.l2(real)) < 1e-3, "the control must be norm matched"

    real_summary = causal_flip(runner, items, images, real, -1.0)
    random_summary = causal_flip(runner, items, images, random_vector, -1.0)
    assert real_summary["flip_rate"] > random_summary["flip_rate"]
    assert real_summary["flip_rate"] >= 0.45
    assert random_summary["flip_rate"] <= 0.10


def test_C4_fires_when_the_random_draw_is_secretly_the_real_direction(tmp_path):
    """MUTATION, the documented one from ``test_controls_can_fail``: hand the control
    the fitted direction instead of a random draw. It must then match the real arm,
    which is the observable that says the control is not controlling anything.
    """
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    real = fit(runner, ct.arm_a_pairs(items, images))
    real_summary = causal_flip(runner, items, images, real, -1.0)
    mutant_summary = causal_flip(runner, items, images, real, -1.0)
    assert mutant_summary["flip_rate"] == real_summary["flip_rate"]
    assert mutant_summary["flipped"] == real_summary["flipped"]


def test_subtracting_the_direction_moves_the_answer_the_other_way(tmp_path):
    """The PI's subtraction arm, as an assertion. Adding and subtracting must not
    produce the same row, or the injection is not signed and the arm is vacuous.
    """
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    real = fit(runner, ct.arm_a_pairs(items, images))
    plus = causal_flip(runner, items, images, real, 2.0)
    minus = causal_flip(runner, items, images, real, -2.0)
    assert plus["flipped"], "adding the direction flipped nothing at all"
    assert minus["flipped"], "subtracting the direction flipped nothing at all"
    assert plus["flipped"].isdisjoint(minus["flipped"]), (
        "adding and subtracting flipped the SAME cells, which means the injection is "
        "not signed and the subtraction arm is vacuous"
    )


# --------------------------------------------------------------------------- #
# C7, the capability floor at the answer position
# --------------------------------------------------------------------------- #


def test_C7_clears_at_the_working_scale_and_fires_under_a_destructive_one(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    real = fit(runner, ct.arm_a_pairs(items, images))
    working = causal_flip(runner, items, images, real, -1.0)
    assert working["base_on_label_mass"] > 0.90
    assert working["mean_on_label_mass"] >= C7_ON_LABEL_FLOOR

    wrecker = hooks_mod.matched_random_direction(real, 99) * 200.0
    wrecked = causal_flip(runner, items, images, wrecker, 1.0)
    assert wrecked["mean_on_label_mass"] < C7_ON_LABEL_FLOOR, (
        "the capability floor never fires, so it is not a floor: "
        f"{wrecked['mean_on_label_mass']}"
    )


def test_top_tokens_show_the_off_label_takeover(tmp_path):
    """The PI's "starts producing other colours or random tokens" observable exists."""
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    real = fit(runner, ct.arm_a_pairs(items, images))
    pair = ct.arm_a_pairs(items[:1], images)[0]
    base = ct.score_with_injection(runner, pair.pos)
    wrecked = ct.score_with_injection(
        runner, pair.pos, LAYER, hooks_mod.matched_random_direction(real, 5) * 200.0, 1.0
    )
    assert base["top_tokens"][0]["token"] in ("A", "B")
    assert wrecked["top_tokens"][0]["token"] not in ("A", "B")


# --------------------------------------------------------------------------- #
# the guard that a control fit is not zero for arithmetic reasons
# --------------------------------------------------------------------------- #


def test_the_collapse_guard_fires_on_the_transform_that_would_zero_arm_a(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pair = ct.arm_a_pairs(items[:1], images)[0]
    with pytest.raises(ValueError, match="cannot fail"):
        ct.with_images(pair, ct.grey_like)


def test_cosine_control_can_flip_answers_when_its_axis_carries_the_signal(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    real = fit(runner, ct.arm_a_pairs(items, images))
    control = ct.cosine_matched_direction(real, real, 17)
    result = causal_flip(runner, items, images, control, -1.0)
    assert result["flip_rate"] > 0.25
