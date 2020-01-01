"""EVERY CONTROL, SHOWN FAILING ON THE INPUT THAT SHOULD MAKE IT FAIL.

This file exists because a control that cannot fail is the single most common defect
here. A control can be silently incapable of failing, and a null that is capped by
construction can look like a clean result. Reading a control and believing it is not
evidence; mutating the input until it fails is.

The pattern in every test below is the same:

1. show the control PASSING on the input the design expects,
2. construct the specific input that the control's own docstring names as the one
   that should break it,
3. assert that the control then FAILS.

If a test in this file starts passing without step 3 actually failing the control,
the control has been quietly neutered and the whole battery is worthless.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch

from idxbind import engine, hooks as hooks_mod, mrope, prompts, spans, stimuli
from idxbind.spans import Span

from .harness import make_env, cell_for, fit_pairs


def _setup(tmp_path: Path, **kwargs):
    env = make_env(tmp_path, **kwargs)
    delta = engine.estimate_delta(
        env.runner, fit_pairs(env, env.split["fit_ids"]), layers=[0, 1, 2, 3]
    )
    by_id = {item.item_id: item for item in env.items}
    item = by_id[env.split["test_ids"][0]]
    prepared, images, span_list, spec = cell_for(env, item)
    return env, delta, item, prepared, images, span_list, spec


def _slot(env, prepared, context=None):
    if context is None:
        cell = env.runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    else:
        with context:
            cell = env.runner.score(
                prepared.prompt_text, prepared.images, prepared.labels
            )
    return engine.chosen_slot(cell, prepared.legend)


def test_random_control_fails_when_fed_the_real_direction(tmp_path: Path):
    """CONTROL 1, the matched-random direction. Expected to not flip.

    The failing input is the fitted index direction itself, passed as the random
    draw.
    """
    env, delta, _item, prepared, _images, span_list, _spec = _setup(tmp_path)

    random = hooks_mod.matched_random_direction(delta[2], seed=0)
    passed = _slot(env, prepared, hooks_mod.patch_swap(
        env.runner.model, 2, span_list, random, 2.0)) == 0
    assert passed, "the control must first PASS on a genuine random draw"

    mutated = _slot(env, prepared, hooks_mod.patch_swap(
        env.runner.model, 2, span_list, delta[2], 2.0))
    assert mutated == 1, (
        "the matched-random control did not flip even when handed the real index "
        "direction, which means it is incapable of registering a positive and no "
        "null from it means anything"
    )


def test_sham_control_fails_when_given_the_swap_sign_pattern(tmp_path: Path):
    """CONTROL 2, the same-slot sham. Expected to not flip.

    The failing input is the swap sign pattern (-1, +1) in place of the sham's own
    (-1, -1).
    """
    env, delta, _item, prepared, _images, span_list, _spec = _setup(tmp_path)

    sham = hooks_mod.sham_signs(2, 0, 1)
    assert list(sham) == [-1.0, -1.0]
    passed = _slot(env, prepared, hooks_mod.patch_directional(
        env.runner.model, 2, span_list, delta[2], 2.0, sham)) == 0
    assert passed, "the sham must first PASS with its own sign pattern"

    mutated = _slot(env, prepared, hooks_mod.patch_directional(
        env.runner.model, 2, span_list, delta[2], 2.0,
        hooks_mod.swap_signs(2, 0, 1)))
    assert mutated == 1, (
        "the sham code path could not produce a flip even under the real exchange "
        "sign pattern, so its null is a property of the path and not of the model"
    )


def test_content_upper_bound_fails_on_a_self_donor(tmp_path: Path):
    """CONTROL 3, the content-patch upper bound. Expected to FLIP.

    The failing input is a self-donor, i.e. the run's own span states, which is a
    no-op.
    """
    env, _delta, item, prepared, images, span_list, spec = _setup(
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
    real = _slot(env, prepared, hooks_mod.patch_overwrite(
        env.runner.model, 2, span_list, store[2]))
    assert real != before, "the upper bound must first PASS by flipping"

    own_inputs, own_spans = env.runner.encode(prepared.prompt_text, prepared.images)
    with hooks_mod.capture_span_states(env.runner.model, [2], own_spans) as mine:
        env.runner.forward(own_inputs)
    self_donor = _slot(env, prepared, hooks_mod.patch_overwrite(
        env.runner.model, 2, span_list, mine[2]))
    assert self_donor == before, (
        "overwriting a run's image spans with its own states changed the answer, "
        "which means the overwrite is not writing what it thinks it is"
    )


def test_specificity_probe_fails_when_the_question_is_index_dependent(tmp_path: Path):
    """CONTROL 4, the index-free specificity probe. Expected to be unchanged.

    The failing input is the INDEX question in place of the presence question.
    """
    env, delta, item, _prepared, _images, _spans, _spec = _setup(tmp_path)

    probe, _i, probe_spans, _s = cell_for(env, item, kind="presence")
    clean = env.runner.score(probe.prompt_text, probe.images, probe.labels)
    with hooks_mod.patch_swap(env.runner.model, 2, probe_spans, delta[2], 2.0):
        patched = env.runner.score(probe.prompt_text, probe.images, probe.labels)
    assert patched.chosen == clean.chosen, "the probe must first PASS as unchanged"

    index_cell, _i2, index_spans, _s2 = cell_for(env, item, kind="index")
    clean_index = env.runner.score(
        index_cell.prompt_text, index_cell.images, index_cell.labels
    )
    with hooks_mod.patch_swap(env.runner.model, 2, index_spans, delta[2], 2.0):
        patched_index = env.runner.score(
            index_cell.prompt_text, index_cell.images, index_cell.labels
        )
    assert patched_index.chosen != clean_index.chosen, (
        "the unchanged-answer comparison did not register a change even on a "
        "question that the swap is known to move, so it cannot detect corruption"
    )


def test_specificity_probe_can_be_moved_by_the_content_patch(tmp_path: Path):
    """The SENSITIVITY leg, on the presence branch itself.

    The mutation above swaps the question, so a sceptic can say it only proves that
    the comparison machinery registers a change on SOME prompt. This one never leaves
    the presence prompt: same question, same probe, same ``runner.score`` call, same
    hook family. It overwrites the probe's image spans with a FOREIGN item's states
    and requires the answer to move.

    If it does not, the probe is insensitive to the pictures and its null under the
    index swap is worth nothing, which is exactly what
    ``engine.presence_summary`` reports as UNINFORMATIVE at run time.
    """
    env = make_env(tmp_path, content_weight=40.0)
    probe, _images, probe_spans, _spec = cell_for(env, env.items[0], kind="presence")
    donor_cell, _di, _ds, _dspec = cell_for(env, env.items[1], kind="presence")

    clean = env.runner.score(probe.prompt_text, probe.images, probe.labels)
    donor_inputs, donor_spans = env.runner.encode(
        probe.prompt_text, donor_cell.images
    )
    with hooks_mod.capture_span_states(env.runner.model, [2], donor_spans) as store:
        env.runner.forward(donor_inputs)
    with hooks_mod.patch_overwrite(env.runner.model, 2, probe_spans, store[2]):
        patched = env.runner.score(probe.prompt_text, probe.images, probe.labels)
    assert patched.chosen != clean.chosen, (
        "overwriting the probe's image spans with a foreign item's activations did "
        "not move the presence answer, so the probe reads nothing from the pictures "
        "and its null under the index swap is empty"
    )


def test_presence_summary_is_uninformative_without_an_absent_trial():
    """The gate itself, both directions, on the production function.

    Three mutations are checked in turn: no absent trials at all, so present-only
    trials answered "A" throughout score a perfect clean accuracy even though a plain
    yes bias produces exactly that; absent trials present but the model says yes to
    everything, so it is at chance on the mixed set; and a discriminating probe whose
    content patch never moves it, so nothing shows the readout can move at all.
    """
    def rows(absent_flags, clean_labels, content_changed):
        return [
            {
                "probe_absent": absent,
                "probe_gt_label": "B" if absent else "A",
                "clean_probe_label": label,
                "probe_changed": False,
                "probe_content_changed": changed,
            }
            for absent, label, changed in zip(absent_flags, clean_labels, content_changed)
        ]

    informative = engine.presence_summary(
        rows([False] * 4 + [True] * 4, ["A"] * 4 + ["B"] * 4, [True, False] * 4)
    )
    assert informative["status"] == "INFORMATIVE"
    assert informative["clean_accuracy_present_and_absent"] == 1.0

    present_only = engine.presence_summary(
        rows([False] * 8, ["A"] * 8, [True] * 8)
    )
    assert present_only["status"] == "UNINFORMATIVE"
    assert present_only["clean_accuracy_present_and_absent"] == 1.0, (
        "the yes-bias fixture must score a PERFECT clean accuracy, which is the "
        "point: accuracy alone cannot catch it and the absent trials are what do"
    )
    assert any("absent" in problem for problem in present_only["problems"])

    yes_bias = engine.presence_summary(
        rows([False] * 4 + [True] * 4, ["A"] * 8, [True] * 8)
    )
    assert yes_bias["status"] == "UNINFORMATIVE"
    assert yes_bias["clean_accuracy_present_and_absent"] == 0.5

    insensitive = engine.presence_summary(
        rows([False] * 4 + [True] * 4, ["A"] * 4 + ["B"] * 4, [False] * 8)
    )
    assert insensitive["status"] == "UNINFORMATIVE"
    assert any("insensitive" in problem for problem in insensitive["problems"])


def test_absent_presence_trial_really_asks_about_an_absent_object(tmp_path: Path):
    """The absent trial must be absent in BOTH the colour and the shape term."""
    env = make_env(tmp_path)
    item = env.items[0]
    colour, shape = engine.absent_pair(item)
    assert colour not in {scene.colour for scene in item.scenes}
    assert shape not in {scene.shape for scene in item.scenes}

    absent, _i, _s, _spec = cell_for(env, item, kind="presence", probe_absent=True)
    present, _i2, _s2, _spec2 = cell_for(env, item, kind="presence")
    assert absent.gt_label == "B" and present.gt_label == "A"
    assert absent.prompt_text != present.prompt_text
    assert f"{colour} {shape}" in absent.prompt_text


def test_filler_neutrality_fails_on_filler_that_names_the_answer():
    """CONTROL 5, filler neutrality. Expected to accept neutral filler.

    The failing input is filler containing an ordinal and the word picture.
    """
    prompts.assert_filler_neutral("the process remains under review while the")
    with pytest.raises(ValueError) as error:
        prompts.assert_filler_neutral("the first picture is under review")
    assert "first" in str(error.value) and "picture" in str(error.value)
    with pytest.raises(ValueError):
        prompts.assert_filler_neutral("a red circle appeared during the process")
    with pytest.raises(ValueError):
        prompts.build_prompt_text("Q?", filler_mid="the second one")


def test_token_count_assertion_fails_on_an_unpinned_image(tmp_path: Path):
    """CONTROL 6, the pinned image token count. Expected: the realised count matches.

    The failing input is a span whose length is not the pinned count.
    """
    ids = [1] + [9] * 16 + [2] + [9] * 16 + [3]
    assert len(spans.image_spans(ids, 9, 16)) == 2

    unpinned = [1] + [9] * 16 + [2] + [9] * 12 + [3]
    with pytest.raises(spans.SpanError) as error:
        spans.image_spans(unpinned, 9, 16)
    assert "pinned" in str(error.value)


def test_flip_denominator_rule_is_not_a_no_op():
    """CONTROL 7, the flip denominator rule. Expected: clean-wrong cells are dropped.

    The failing input is a set of rows where naive counting and the rule disagree.
    """
    rows = [
        {"clean_slot": 0, "gt_slot": 0, "patched_slot": 1},
        {"clean_slot": 1, "gt_slot": 0, "patched_slot": 1},
        {"clean_slot": 1, "gt_slot": 0, "patched_slot": 0},
    ]
    summary = engine.flip_summary(rows)
    naive = sum(1 for row in rows if row["patched_slot"] != row["gt_slot"]) / len(rows)
    assert summary.flip_rate == 1.0
    assert naive == pytest.approx(2 / 3)
    assert summary.flip_rate != naive, (
        "the denominator rule made no difference on rows designed to expose it, so "
        "it is not being applied"
    )


def test_patch_refuses_a_no_op(tmp_path: Path):
    """CONTROL 8, the no-op patch guard. An all-zero sign pattern must be refused."""
    env, delta, _item, _prepared, _images, span_list, _spec = _setup(tmp_path)
    with pytest.raises(hooks_mod.HookError):
        with hooks_mod.patch_directional(
            env.runner.model, 2, span_list, delta[2], 1.0, (0.0, 0.0)
        ):
            pass


def test_set_precondition_fails_on_a_slot_confined_attribute():
    """CONTROL 9, the stimulus-set precondition. A degenerate set must be refused.

    The failing input is a set in which a colour appears only ever in slot 0.
    """
    good = stimuli.build_items(20, seed=4, mode="distinct")
    assert stimuli.check_set(good, "distinct")["ok"]

    scene_a = stimuli.Scene("red", "circle", 100, 100, 60)
    scene_b = stimuli.Scene("blue", "square", 200, 200, 60)
    degenerate = [
        stimuli.Item(
            item_id=f"bad-{i}", seed=i, mode="distinct",
            scenes=(scene_a, scene_b),
            paths=(f"images/bad-{i}_img0.png", f"images/bad-{i}_img1.png"),
        )
        for i in range(8)
    ]
    report = stimuli.check_set(degenerate, "distinct")
    assert not report["ok"]
    assert any("only ever in slot" in problem for problem in report["problems"])


def test_split_refuses_an_empty_test_set(tmp_path: Path):
    with pytest.raises(ValueError):
        stimuli.write_set(tmp_path / "s", n=4, seed=1, fit_fraction=1.0)


def test_confidence_gate_actually_excludes_indifferent_cells():
    """CONTROL 10, the preference-shift confidence gate. Expected: noise is excluded.

    The failing input is a floor of zero, which admits indifferent cells as changes.
    """
    rows = [{"clean_pref": 0.001 * (1 if i % 2 else -1),
             "patched_pref": -0.001 * (1 if i % 2 else -1)} for i in range(10)]
    gated = engine.preference_shift_summary(rows, confidence_floor=0.2)
    ungated = engine.preference_shift_summary(rows, confidence_floor=0.0)
    assert gated["n_confident"] == 0 and gated["choice_change_rate"] is None
    assert ungated["choice_change_rate"] == 1.0, (
        "with the gate removed these pure-noise cells would be reported as a 100 "
        "percent choice change; that is what the gate is preventing"
    )


class _FakeInnerRope:
    """Position ids that actually vary with position, so zeroing them is a change."""

    @staticmethod
    def get_rope_index(input_ids=None, **_):
        length = input_ids.shape[1]
        ids = torch.arange(length, dtype=torch.long).view(1, 1, length).repeat(3, 1, 1)
        return ids, None


class _WrappedModel:
    """Base wrapper that leaves ``runner`` able to find parameters and the rope index."""

    def __init__(self, inner):
        self.inner = inner
        self.model = _FakeInnerRope()

    def parameters(self):
        return self.inner.parameters()


class _Mangles(_WrappedModel):
    """A forward that reshapes or re-derives supplied ids: the identity leg fails."""

    def __call__(self, **kwargs):
        position_ids = kwargs.pop("position_ids", None)
        out = self.inner(**kwargs)
        if position_ids is not None:
            out.logits = out.logits + 5.0
        return out


class _Ignores(_WrappedModel):
    """A forward that SWALLOWS position_ids and never reads it.

    This is the disconnected knob. Under the one-sided gate it scored an identity
    delta of exactly 0.0 and was reported as honoured, which would have turned the
    band swap into a no-op whose null was then read as evidence about image identity.
    """

    def __call__(self, **kwargs):
        kwargs.pop("position_ids", None)
        return self.inner(**kwargs)


class _Honours(_WrappedModel):
    """A forward that genuinely consumes position_ids, defaulting to the model's own."""

    def __call__(self, **kwargs):
        position_ids = kwargs.pop("position_ids", None)
        if position_ids is None:
            position_ids, _ = _FakeInnerRope.get_rope_index(
                input_ids=kwargs["input_ids"]
            )
        out = self.inner(**kwargs)
        out.logits = out.logits + 0.001 * position_ids.float().sum()
        return out


def _gate(env, prepared, wrapper_class):
    original = env.runner.model
    env.runner.model = wrapper_class(original)
    try:
        return mrope.verify_position_ids_roundtrip(
            env.runner, prepared.prompt_text, prepared.images
        )
    finally:
        env.runner.model = original


def test_mrope_gate_passes_only_a_model_that_really_uses_position_ids(tmp_path: Path):
    """CONTROL 11, the M-RoPE roundtrip gate. Expected: honoured position ids.

    The gate is two sided and is tested in both directions across this and the two
    tests that follow: a model that MANGLES supplied ids (identity leg fails), a
    model that IGNORES supplied ids (corruption leg fails, and is the case a
    one-sided gate once scored as a perfect pass), and a model that genuinely
    consumes them (must pass).
    """
    env = make_env(tmp_path)
    prepared, _images, _spans, _spec = cell_for(env, env.items[0])

    honours = _gate(env, prepared, _Honours)
    assert honours["honoured"] is True, (
        "the gate must first PASS on a model that genuinely consumes position_ids, "
        f"otherwise it is a gate that can only fail: {honours['reasons']}"
    )
    assert honours["identity_leg_ok"] and honours["corruption_leg_ok"]


def test_mrope_gate_fails_on_a_model_that_mangles_position_ids(tmp_path: Path):
    env = make_env(tmp_path)
    prepared, _images, _spans, _spec = cell_for(env, env.items[0])

    report = _gate(env, prepared, _Mangles)
    assert report["honoured"] is False
    assert report["identity_leg_ok"] is False, (
        "supplying the model's own ids changed the logits and the identity leg did "
        "not notice"
    )


def test_mrope_gate_fails_on_a_model_that_ignores_position_ids(tmp_path: Path):
    """THE DEFECT THE ONE-SIDED GATE SCORED AS A PERFECT PASS."""
    env = make_env(tmp_path)
    prepared, _images, _spans, _spec = cell_for(env, env.items[0])

    report = _gate(env, prepared, _Ignores)
    assert report["identity_max_abs_logit_delta"] == 0.0, (
        "the fixture is meant to be the disconnected-knob case, whose identity delta "
        "is exactly zero. If it is not zero the test is no longer testing that case."
    )
    assert report["corruption_leg_ok"] is False
    assert report["honoured"] is False, (
        "the roundtrip gate reported that position ids were honoured by a model that "
        "demonstrably ignored them, so it can never veto the band-swap condition"
    )
    assert any("IGNORES" in reason for reason in report["reasons"])


def _mrope_row(status="RUN", **extra):
    row = {
        "item_id": "item-000",
        "condition": "mrope",
        "status": status,
        "layer": None,
        "alpha": None,
        "gt_slot": 0,
        "clean_slot": 0,
        "patched_slot": 0,
        "clean_margin": 1.0,
        "patched_margin": 1.0,
    }
    row.update(extra)
    return row


def _payload(rows, gate):
    return {"rows": rows, "question": "index", "mrope_gate": gate}


def test_run_mrope_rows_with_a_null_gate_fail_loudly():
    """CONTROL 12, the M-RoPE gate VERDICT reaching the analysis.

    The verdict must reach the analysis in one of three explicit states, and silence
    must be impossible. The three CONTROL 11 tests above drive
    ``verify_position_ids_roundtrip`` directly against wrapper stubs; they do not
    touch the driver, the artifact, or the merge. THE OBSERVED FAILURE: the gate ran
    on the real model, PASSED, wrote its record into the stage-2 artifact, and the
    merged analysis still reported ``mrope_gate`` null with no verdict, because the
    merge combined rows and conditions but never the ``mrope_gate`` field itself. This
    test and the two below exercise that production path directly: RUN rows next to a
    null gate must never analyse silently, because the gate result exists somewhere
    and the pipeline dropped it.
    """
    import analyse

    with pytest.raises(SystemExit):
        analyse.analyse(_payload([_mrope_row() for _ in range(3)], gate=None))


def test_mrope_verdict_is_one_of_three_explicit_states():
    import analyse

    honoured_gate = {
        "honoured": True,
        "identity_max_abs_logit_delta": 0.0,
        "identity_tolerance": 1e-3,
        "corrupted_max_abs_logit_delta": 14.0,
        "corruption_floor": 1e-2,
        "reasons": [],
    }
    out = analyse.analyse(_payload([_mrope_row()], gate=honoured_gate))
    assert out["mrope_gate_verdict"]["state"] == "HONOURED"

    failed_gate = dict(honoured_gate, honoured=False, reasons=["zeroing changed nothing"])
    out = analyse.analyse(
        _payload([_mrope_row(status="NOT RUN", reason="gate failed")], gate=failed_gate)
    )
    assert out["mrope_gate_verdict"]["state"] == "NOT HONOURED"

    out = analyse.analyse(_payload([], gate=None))
    assert out["mrope_gate_verdict"]["state"] == "NOT RUN"
    assert out["mrope_gate_verdict"]["reason"]

    skipped_gate = {"honoured": None, "skipped": "stub run"}
    out = analyse.analyse(_payload([_mrope_row()], gate=skipped_gate))
    assert out["mrope_gate_verdict"]["state"] == "NOT RUN"
    assert "stub" in out["mrope_gate_verdict"]["reason"]

    out = analyse.analyse(_payload([_mrope_row()], gate=failed_gate))
    assert out["mrope_gate_verdict"]["state"] == "NOT HONOURED"
    assert "INCONSISTENT" in out["mrope_gate_verdict"]["reason"]


def test_merge_carries_the_mrope_gate_through_the_production_path(tmp_path: Path):
    """End to end on the REAL driver and the REAL merge: a stage-1 artifact with no
    gate, merged with a stage-2 artifact whose run carried the mrope condition, must
    produce an analysis whose mrope_gate is not null and whose verdict is explicit.
    This is the path a real run took and the path no earlier test walked."""
    import json

    import analyse
    import run_part_b
    from idxbind.artifacts import load_artifact

    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=8, seed=7, mode="distinct", fit_fraction=0.5)
    common = ["--set", str(setdir), "--layers", "0", "--alphas", "1.0",
              "--limit-test", "2", "--limit-fit", "2", "--stub"]
    s1 = tmp_path / "s1"
    s2 = tmp_path / "s2"
    assert run_part_b.main(["--outdir", str(s1), "--stage", "1",
                            "--conditions", "index"] + common) == 0
    assert run_part_b.main(["--outdir", str(s2), "--stage", "2",
                            "--conditions", "mrope"] + common) == 0

    stage2 = load_artifact(s2 / "part_b.json")["payload"]
    assert stage2["mrope_gate"] is not None, (
        "a driver run that executes the mrope condition must never write a null "
        "mrope_gate; on a stub run it must record the skip explicitly"
    )

    out_file = tmp_path / "analysis.json"
    assert analyse.main([str(s1 / "part_b.json"),
                         "--merge", str(s2 / "part_b.json"),
                         "--out", str(out_file)]) == 0
    merged = load_artifact(out_file)["payload"]
    assert merged["mrope_gate"] is not None, "the merge dropped the gate record again"
    verdict = merged["mrope_gate_verdict"]
    assert verdict["state"] in ("HONOURED", "NOT HONOURED", "NOT RUN")
    assert verdict["state"] == "NOT RUN" and "stub" in verdict["reason"]
