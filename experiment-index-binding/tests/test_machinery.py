"""The patching path, end to end, against the stub. No card touched.

These tests prove the mechanics: that the direction estimator recovers the slot
signal the fixture put in, that the hooks land on the right tokens, that the flip
detector reads the answer through the legend rather than off the letter, and that
each control behaves as the design says it should on an input where the answer is
known in closed form.

They do NOT predict anything about Qwen2-VL. The fixture's semantics are
hand-designed and documented in ``stub_model.py``.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch

from idxbind import engine, hooks as hooks_mod, mrope
from idxbind.spans import Span

from .harness import make_env, cell_for, fit_pairs


def test_delta_recovers_the_slot_direction(tmp_path: Path):
    """The fixture puts +slot_vec on slot 0 and -slot_vec on slot 1, so the mean
    difference is 2 slot_vec before the residual blocks touch it."""
    env = make_env(tmp_path)
    pairs = fit_pairs(env, env.split["fit_ids"])
    delta = engine.estimate_delta(env.runner, pairs, layers=[0, 1, 2, 3])
    for layer, vector in delta.items():
        cosine = float(
            torch.dot(vector, env.stub.slot_vec)
            / (torch.linalg.vector_norm(vector)
               * torch.linalg.vector_norm(env.stub.slot_vec))
        )
        assert cosine > 0.99, (layer, cosine)
        assert 1.5 < float(torch.linalg.vector_norm(vector)) < 2.6


def test_delta_content_cancels_across_orders(tmp_path: Path):
    """Fitting on ONE order leaves content in; fitting on BOTH cancels it exactly.

    The reference is the same fixture with the content signal switched off, which is
    the direction a content-free world would give. Cancellation is asserted against
    that reference rather than against a projection onto the content axis, because
    the fixture's residual blocks mix dimensions and a projection would measure the
    mixing rather than the leak.
    """
    env = make_env(tmp_path, content_weight=2.0)
    reference = make_env(tmp_path, content_weight=0.0)
    by_id = {item.item_id: item for item in env.items}
    single = []
    for item_id in env.split["fit_ids"]:
        prepared, images, _spans, _spec = cell_for(env, by_id[item_id], order=(0, 1))
        single.append(prepared)
    both = fit_pairs(env, env.split["fit_ids"])
    delta_single = engine.estimate_delta(env.runner, single, layers=[0])[0]
    delta_both = engine.estimate_delta(env.runner, both, layers=[0])[0]
    delta_zero = engine.estimate_delta(
        reference.runner, fit_pairs(reference, reference.split["fit_ids"]), layers=[0]
    )[0]
    leak_single = float(torch.linalg.vector_norm(delta_single - delta_zero))
    leak_both = float(torch.linalg.vector_norm(delta_both - delta_zero))
    assert leak_single > 0.1, "the single-order fit must actually carry content"
    assert leak_both < 1e-4, f"content did not cancel across orders: {leak_both}"


def test_single_forward_scoring_matches_a_manual_log_softmax(tmp_path: Path):
    env = make_env(tmp_path)
    prepared, _images, _spans, _spec = cell_for(env, env.items[0])
    cell = env.runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    inputs, _ = env.runner.encode(prepared.prompt_text, prepared.images)
    logits = env.runner.forward(inputs)
    manual = torch.log_softmax(logits[0, -1, :].float(), dim=-1)
    tokenizer = env.runner.processor_tokenizer()
    for index, label in enumerate(prepared.labels):
        token = tokenizer.encode(label, add_special_tokens=False)[0]
        assert cell.logprobs[index] == pytest.approx(float(manual[token]), abs=1e-6)


def test_span_assertion_fires_on_an_unpinned_image(tmp_path: Path):
    env = make_env(tmp_path)
    prepared, _images, _spans, _spec = cell_for(env, env.items[0])
    env.runner.tokens_per_image = 999
    with pytest.raises(Exception):
        env.runner.encode(prepared.prompt_text, prepared.images)


def _setup(tmp_path: Path, **kwargs):
    env = make_env(tmp_path, **kwargs)
    delta = engine.estimate_delta(
        env.runner, fit_pairs(env, env.split["fit_ids"]), layers=[0, 1, 2, 3]
    )
    by_id = {item.item_id: item for item in env.items}
    item = by_id[env.split["test_ids"][0]]
    prepared, images, spans, spec = cell_for(env, item)
    return env, delta, item, prepared, images, spans, spec


def _slot(env, prepared, spans=None, context=None):
    if context is None:
        cell = env.runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    else:
        with context:
            cell = env.runner.score(
                prepared.prompt_text, prepared.images, prepared.labels
            )
    return engine.chosen_slot(cell, prepared.legend)


def test_index_swap_flips_at_alpha_one_and_not_at_a_half(tmp_path: Path):
    env, delta, _item, prepared, _images, spans, _spec = _setup(tmp_path)
    assert _slot(env, prepared) == 0
    half = _slot(env, prepared, context=hooks_mod.patch_swap(
        env.runner.model, 2, spans, delta[2], 0.5))
    one = _slot(env, prepared, context=hooks_mod.patch_swap(
        env.runner.model, 2, spans, delta[2], 1.0))
    two = _slot(env, prepared, context=hooks_mod.patch_swap(
        env.runner.model, 2, spans, delta[2], 2.0))
    assert half == 0, "alpha 0.5 lands on a tie in this fixture and must not flip"
    assert one == 1
    assert two == 1


def test_matched_random_direction_does_not_flip(tmp_path: Path):
    env, delta, _item, prepared, _images, spans, _spec = _setup(tmp_path)
    for seed in range(8):
        random = hooks_mod.matched_random_direction(delta[2], seed)
        assert float(torch.linalg.vector_norm(random)) == pytest.approx(
            float(torch.linalg.vector_norm(delta[2])), rel=1e-5
        )
        assert _slot(env, prepared, context=hooks_mod.patch_swap(
            env.runner.model, 2, spans, random, 2.0)) == 0


def test_same_slot_sham_does_not_flip(tmp_path: Path):
    env, delta, _item, prepared, _images, spans, _spec = _setup(tmp_path)
    for alpha in (1.0, 2.0, 4.0):
        context = hooks_mod.patch_directional(
            env.runner.model, 2, spans, delta[2], alpha, hooks_mod.sham_signs(2, 0, 1)
        )
        assert _slot(env, prepared, context=context) == 0


def test_content_patch_flips_when_content_decides(tmp_path: Path):
    """The upper bound must be able to move the answer.

    Run with a content-dominant fixture, because in the default fixture the slot
    term wins and the content patch correctly does nothing. That the same code path
    flips here is the proof that a null from it elsewhere is a fact about the model
    and not about the code.
    """
    env, _delta, item, prepared, images, spans, spec = _setup(
        tmp_path, content_weight=40.0
    )
    from idxbind.prompts import PromptSpec

    donor_spec = PromptSpec(
        item_id=spec.item_id, order=tuple(reversed(spec.order)),
        query_scene=spec.query_scene, legend_id=spec.legend_id,
        question_kind=spec.question_kind,
    )
    donor = engine.prepare(item, donor_spec, images)
    donor_inputs, donor_spans = env.runner.encode(donor.prompt_text, donor.images)
    with hooks_mod.capture_span_states(env.runner.model, [2], donor_spans) as store:
        env.runner.forward(donor_inputs)
    before = _slot(env, prepared)
    after = _slot(env, prepared, context=hooks_mod.patch_overwrite(
        env.runner.model, 2, spans, store[2]))
    assert after != before


def test_presence_probe_is_unchanged_by_the_index_swap(tmp_path: Path):
    env, delta, item, _prepared, _images, _spans, _spec = _setup(tmp_path)
    probe, _images2, probe_spans, _spec2 = cell_for(env, item, kind="presence")
    clean = env.runner.score(probe.prompt_text, probe.images, probe.labels)
    with hooks_mod.patch_swap(env.runner.model, 2, probe_spans, delta[2], 2.0):
        patched = env.runner.score(probe.prompt_text, probe.images, probe.labels)
    assert patched.chosen == clean.chosen


def test_legend_plumbing_separates_the_letter_from_the_slot(tmp_path: Path):
    """The fixture is a LETTER prior, and the legend machinery must expose that.

    The stub's readout is projected onto a probe whose positive lobe is the token
    "A", so it prefers the letter A under either legend. That is exactly the
    confound the second legend exists to detect: the same letter must be reported as
    a DIFFERENT slot once the legend is swapped. A harness that could not show that
    could not tell a token prior from a position prior, which is the ambiguity that
    once made 960 cells of a full sweep unresolvable.
    """
    env = make_env(tmp_path)
    item = env.items[0]
    identity, _i, _s, _sp = cell_for(env, item, legend="identity")
    swapped, _i2, _s2, _sp2 = cell_for(env, item, legend="swapped")
    a = env.runner.score(identity.prompt_text, identity.images, identity.labels)
    b = env.runner.score(swapped.prompt_text, swapped.images, swapped.labels)
    assert a.chosen == b.chosen == "A"
    assert engine.chosen_slot(a, identity.legend) == 0
    assert engine.chosen_slot(b, swapped.legend) == 1


def test_flip_summary_drops_cells_whose_clean_run_was_wrong():
    """The three rows are, in order: a flip, no flip, and a cell whose clean run was
    already wrong and so must be dropped rather than counted."""
    rows = [
        {"clean_slot": 0, "gt_slot": 0, "patched_slot": 1},
        {"clean_slot": 0, "gt_slot": 0, "patched_slot": 0},
        {"clean_slot": 1, "gt_slot": 0, "patched_slot": 0},
    ]
    summary = engine.flip_summary(rows)
    assert summary.n_offered == 3
    assert summary.n_scored == 2
    assert summary.n_dropped_clean_wrong == 1
    assert summary.flip_rate == 0.5


def test_preference_shift_gates_on_confidence():
    """The first row is confident and changed; the second is indifferent and must not
    be counted."""
    rows = [
        {"clean_pref": 1.0, "patched_pref": -1.0},
        {"clean_pref": 0.01, "patched_pref": -0.01},
    ]
    summary = engine.preference_shift_summary(rows, confidence_floor=0.2)
    assert summary["n_confident"] == 1
    assert summary["choice_change_rate"] == 1.0
    assert summary["mean_signed_shift"] == pytest.approx(-1.01)


def test_band_swap_exchanges_exactly_the_two_bands():
    ids = torch.arange(3 * 1 * 20).reshape(3, 1, 20)
    spans = [Span(4, 8), Span(12, 16)]
    swapped = mrope.swap_position_bands(ids, spans)
    assert torch.equal(swapped[:, :, 4:8], ids[:, :, 12:16])
    assert torch.equal(swapped[:, :, 12:16], ids[:, :, 4:8])
    untouched = [0, 1, 2, 3, 8, 9, 10, 11, 16, 17, 18, 19]
    assert torch.equal(swapped[:, :, untouched], ids[:, :, untouched])


def test_band_swap_refuses_unequal_spans():
    ids = torch.zeros((3, 1, 20), dtype=torch.long)
    with pytest.raises(mrope.MropeError):
        mrope.swap_position_bands(ids, [Span(0, 4), Span(8, 14)])
