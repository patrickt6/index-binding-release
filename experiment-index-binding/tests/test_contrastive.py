"""Machinery tests for the answer-position contrastive arms.

These assert that the parts do what the pre-registration says they do. The proof that
each CONTROL can fail lives in ``test_contrastive_controls_can_fail.py``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from idxbind import contrastive as ct, engine, stimuli
from idxbind.hooks import patch_directional
from idxbind.prompts import Legend, PromptSpec
from idxbind.scoring import Runner
from idxbind.spans import Span

from .answerpos_stub import build_answerpos_stub

CANVAS = 224                 # a multiple of 28, so 64 image tokens per picture
TOKENS_PER_IMAGE = 64


def make_env(tmp_path: Path, n: int = 6, seed: int = 11):
    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=n, seed=seed, mode="distinct", canvas=CANVAS, fit_fraction=0.5)
    items = stimuli.load_items(setdir)
    stub = build_answerpos_stub(tokens_per_image=TOKENS_PER_IMAGE, seed=seed)
    runner = Runner(
        model=stub.model,
        processor=stub.processor,
        canvas=CANVAS,
        tokens_per_image=TOKENS_PER_IMAGE,
        image_pad_id=stub.image_pad_id,
        n_images=2,
    )
    images = {item.item_id: engine.load_images(setdir, item) for item in items}
    return runner, items, images, stub, setdir


# --------------------------------------------------------------------------- #
# the answer position really is the position the answer is read from
# --------------------------------------------------------------------------- #


def test_answer_span_is_the_last_token():
    assert ct.answer_span(10).as_tuple() == (9, 10)
    with pytest.raises(ValueError):
        ct.answer_span(0)


def test_assert_answer_index_rejects_off_by_one():
    ct.assert_answer_index(10, 9)
    with pytest.raises(ValueError):
        ct.assert_answer_index(10, 8)


def test_answer_position_is_the_only_position_that_reaches_the_logits(tmp_path):
    """Patch the LAST decoder layer at L-1 and at L-2 and compare.

    At the final layer nothing downstream can carry information forward from an
    earlier position, so a patch at L-2 cannot change the answer logits and a patch at
    L-1 must. That pins ``answer_span`` to the position ``Runner.score`` reads instead
    of taking it on trust.
    """
    import torch

    runner, items, images, stub, _ = make_env(tmp_path, n=4)
    pair = ct.arm_a_pairs(items[:1], images)[0]
    inputs, _spans = runner.encode(pair.pos.prompt_text, pair.pos.images)
    n_tokens = int(inputs["input_ids"].shape[-1])
    last_layer = len(stub.model.model.language_model.layers) - 1
    direction = stub.slot_vec * 50.0

    base = runner.forward(inputs)[0, -1, :].clone()
    with patch_directional(runner.model, last_layer, [Span(n_tokens - 2, n_tokens - 1)], direction, 1.0, (1.0,)):
        earlier = runner.forward(inputs)[0, -1, :].clone()
    with patch_directional(runner.model, last_layer, [ct.answer_span(n_tokens)], direction, 1.0, (1.0,)):
        here = runner.forward(inputs)[0, -1, :].clone()

    assert torch.allclose(base, earlier), "a patch one position early changed the answer logits"
    assert not torch.allclose(base, here), "a patch at the answer position did nothing"


# --------------------------------------------------------------------------- #
# Arm A
# --------------------------------------------------------------------------- #


def test_arm_a_members_share_prompt_bytes_and_differ_in_answer(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pairs = ct.arm_a_pairs(items, images)
    assert len(pairs) == len(items)
    for pair in pairs:
        assert pair.pos.prompt_text == pair.neg.prompt_text
        assert pair.pos.gt_label != pair.neg.gt_label
        assert [id(i) for i in pair.pos.images] != [id(i) for i in pair.neg.images]


def test_arm_a_prompt_identity_is_checked_and_can_raise(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    item = items[0]
    pos = engine.prepare(item, PromptSpec(item.item_id, (0, 1), 0, "identity", "index"), images[item.item_id])
    other = engine.prepare(item, PromptSpec(item.item_id, (1, 0), 1, "identity", "index"), images[item.item_id])
    assert pos.prompt_text != other.prompt_text
    with pytest.raises(ValueError):
        ct.assert_pair_prompt_identical(pos, other, "mutant")


# --------------------------------------------------------------------------- #
# Arm B
# --------------------------------------------------------------------------- #


def test_arm_b1_members_differ_by_one_colour_word(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    for pair in ct.arm_b_pairs(items, images, sub="B1"):
        left = pair.pos.prompt_text.split()
        right = pair.neg.prompt_text.split()
        assert len(left) == len(right)
        differing = [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
        assert len(differing) == 1
        assert {left[differing[0]], right[differing[0]]} == {
            pair.meta["colour_pos"], pair.meta["colour_neg"]
        }


def test_arm_b2_colours_are_in_neither_picture(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    for item, pair in zip(items, ct.arm_b_pairs(items, images, sub="B2")):
        present = {scene.colour for scene in item.scenes}
        assert pair.meta["colour_pos"] not in present
        assert pair.meta["colour_neg"] not in present
        assert pair.meta["off_target"] is True


def test_colour_question_rejects_an_unrendered_colour():
    with pytest.raises(ValueError):
        ct.colour_index_question("mauve", Legend("identity", 2))


# --------------------------------------------------------------------------- #
# fitting
# --------------------------------------------------------------------------- #


def test_fit_direction_is_the_mean_of_the_member_differences(tmp_path):
    import torch

    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pairs = ct.arm_a_pairs(items, images)
    fitted, count = ct.fit_direction(runner, pairs, [1, 3])
    assert count == len(pairs)
    by_hand = None
    for pair in pairs:
        pos = ct.last_state(runner, pair.pos.prompt_text, pair.pos.images, [3])[3]
        neg = ct.last_state(runner, pair.neg.prompt_text, pair.neg.images, [3])[3]
        by_hand = (pos - neg) if by_hand is None else by_hand + (pos - neg)
    assert torch.allclose(fitted[3], by_hand / len(pairs), atol=1e-5)


def test_arm_a_direction_is_non_degenerate_on_the_fixture(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    fitted, _ = ct.fit_direction(runner, ct.arm_a_pairs(items, images), [3])
    assert ct.l2(fitted[3]) > 1e-3


def test_fit_direction_refuses_an_empty_pair_list(tmp_path):
    runner, _items, _images, _stub, _ = make_env(tmp_path, n=4)
    with pytest.raises(ValueError):
        ct.fit_direction(runner, [], [0])


def test_decompose_legends_is_an_exact_algebraic_split():
    import torch

    identity = {4: torch.tensor([1.0, 2.0, 3.0])}
    swapped = {4: torch.tensor([1.0, -2.0, 5.0])}
    slot, letter = ct.decompose_legends(identity, swapped)
    assert torch.allclose(slot[4] + letter[4], identity[4])
    assert torch.allclose(slot[4] - letter[4], swapped[4])


def test_cosine_refuses_a_zero_vector():
    import torch

    with pytest.raises(ValueError):
        ct.cosine(torch.zeros(4), torch.ones(4))


# --------------------------------------------------------------------------- #
# control transforms
# --------------------------------------------------------------------------- #


def test_grey_like_preserves_the_token_count(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pair = ct.arm_a_pairs(items[:1], images)[0]
    grey = ct.grey_like(pair.pos.images)
    real_inputs, _ = runner.encode(pair.pos.prompt_text, pair.pos.images)
    grey_inputs, _ = runner.encode(pair.pos.prompt_text, grey)
    assert real_inputs["input_ids"].shape == grey_inputs["input_ids"].shape


def test_noise_like_keeps_the_two_pictures_distinct(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pair = ct.arm_a_pairs(items[:1], images)[0]
    noised = ct.noise_like(7)(pair.pos.images)
    assert noised[0].tobytes() != noised[1].tobytes()
    assert noised[0].size == pair.pos.images[0].size


def test_with_images_refuses_a_transform_that_collapses_arm_a(tmp_path):
    """Greying Arm A makes the two members the same input, so the guard must fire."""
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pair = ct.arm_a_pairs(items[:1], images)[0]
    with pytest.raises(ValueError, match="cannot fail"):
        ct.with_images(pair, ct.grey_like)


def test_with_images_allows_the_noise_transform_on_arm_a(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pair = ct.arm_a_pairs(items[:1], images)[0]
    control = ct.with_images(pair, ct.noise_like(3))
    assert control.pos.images[0].tobytes() != control.neg.images[0].tobytes()


def test_shuffle_pairs_is_seeded_and_swaps_some(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=6)
    pairs = ct.arm_a_pairs(items, images)
    first = ct.shuffle_pairs(pairs, 5)
    again = ct.shuffle_pairs(pairs, 5)
    assert [p.meta["swapped"] for p in first] == [p.meta["swapped"] for p in again]
    assert any(p.meta["swapped"] for p in first)


# --------------------------------------------------------------------------- #
# scoring and flip accounting
# --------------------------------------------------------------------------- #


def test_score_with_injection_records_the_answer_index_and_top_tokens(tmp_path):
    runner, items, images, _stub, _ = make_env(tmp_path, n=4)
    pair = ct.arm_a_pairs(items[:1], images)[0]
    row = ct.score_with_injection(runner, pair.pos)
    assert row["answer_index"] == row["n_tokens"] - 1
    assert len(row["top_tokens"]) == ct.TOPK
    assert 0.0 <= row["on_label_mass"] <= 1.0
    assert row["chosen"] in row["labels"]


def test_flip_rate_refuses_an_unmatched_row():
    base = [{"item_id": "a", "order": [0, 1], "legend_id": "identity", "chosen_slot": 0}]
    edited = [{"item_id": "b", "order": [0, 1], "legend_id": "identity", "chosen_slot": 1}]
    with pytest.raises(ValueError):
        ct.flip_rate(base, edited)


def test_flip_rate_counts_slot_changes():
    base = [
        {"item_id": "a", "order": [0, 1], "legend_id": "identity", "chosen_slot": 0},
        {"item_id": "a", "order": [1, 0], "legend_id": "identity", "chosen_slot": 1},
    ]
    edited = [
        {"item_id": "a", "order": [0, 1], "legend_id": "identity", "chosen_slot": 1},
        {"item_id": "a", "order": [1, 0], "legend_id": "identity", "chosen_slot": 1},
    ]
    assert ct.flip_rate(base, edited) == {"n": 2, "flips": 1, "flip_rate": 0.5}


@pytest.mark.parametrize("component", [-3.0, 0.0, 3.0])
def test_cosine_control_matches_norm_and_signed_axis_component(component):
    import torch

    reference = torch.zeros(128)
    reference[0] = 2.0
    direction = torch.zeros(128)
    direction[:2] = torch.tensor([component, 4.0])
    control = ct.cosine_matched_direction(direction, reference, 17)

    assert torch.allclose(control.norm(), direction.norm(), atol=1e-6)
    assert torch.allclose(control @ reference, direction @ reference, atol=1e-6)
    assert ct.cosine(control, reference) == pytest.approx(ct.cosine(direction, reference))
    assert torch.equal(control, ct.cosine_matched_direction(direction, reference, 17))
    assert not torch.allclose(control[1:], direction[1:])
    assert not torch.equal(control, ct.cosine_matched_direction(direction, reference, 18))


@pytest.mark.parametrize("sign", [-1.0, 1.0])
def test_cosine_control_preserves_a_fully_aligned_direction(sign):
    import torch

    reference = torch.tensor([1.0, 0.0, 0.0])
    direction = sign * reference * 5.0
    assert torch.allclose(ct.cosine_matched_direction(direction, reference, 17), direction)


def test_cosine_control_refuses_an_undefined_axis():
    import torch

    with pytest.raises(ValueError, match="nonzero"):
        ct.cosine_matched_direction(torch.ones(4), torch.zeros(4), 17)


def test_runner_exposes_and_records_the_reconstructed_control(tmp_path, monkeypatch):
    import run_contrastive
    from idxbind.artifacts import load_artifact

    runner, _items, _images, _stub, setdir = make_env(tmp_path, n=6)
    monkeypatch.setattr(run_contrastive, "build_runner", lambda args: {
        "runner": runner, "stamp": {"model_id": "STUB-test"}, "is_stub": True
    })
    outdir = tmp_path / "control-run"
    result = run_contrastive.main([
        "--set", str(setdir), "--outdir", str(outdir), "--canvas", str(CANVAS),
        "--layers", "3", "--inject", "A_identity,A_identity_noimg", "--alphas=-1,1",
        "--cosine-ref", "A_identity", "--limit-fit", "2", "--limit-test", "2", "--stub",
    ])
    assert result == 0
    payload = load_artifact(outdir / "contrastive.json")["payload"]
    conditions = payload["causal"]["conditions"]
    assert len(conditions) == 10
    assert conditions["A_identity|C6_cosmatched|L3|a1.0"]["summary"]["n"] == 4
    construction = payload["causal"]["control_construction"]
    assert construction["reconstructed"] is True
    assert construction["reference"] == "A_identity"
    geometry = payload["causal"]["control_geometry"]["A_identity"]["3"]
    assert geometry["control_norm"] == pytest.approx(geometry["fitted_norm"], rel=1e-6)
    assert geometry["control_cosine"] == pytest.approx(geometry["fitted_cosine"], abs=1e-6)
    undefined = payload["causal"]["control_geometry"]["A_identity_noimg"]["3"]
    assert undefined["status"] == "undefined"
    assert undefined["fitted_norm"] == 0
    assert "zero" in undefined["reason"]
    assert "A_identity_noimg|real|L3|a1.0" in conditions
    assert "A_identity_noimg|C4_random|L3|a1.0" in conditions
    assert "A_identity_noimg|C6_cosmatched|L3|a1.0" not in conditions
