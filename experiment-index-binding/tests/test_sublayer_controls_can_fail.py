"""EVERY SUBLAYER ARM, SHOWN FAILING ON THE INPUT THAT SHOULD MAKE IT FAIL.

Same contract as ``tests/test_controls_can_fail.py``, applied to the sublayer arms:

1. show the arm or control PASSING on the input the design expects,
2. construct the specific input its own documentation names as the one that should
   break it,
3. assert that it then FAILS.

The mutation legs drive the PRODUCTION path, ``hooks.patch_directional_at`` and
``run_sublayer.main`` / ``run_sublayer.analyse_sublayer``, never a re-implementation.
The repeated defect in this codebase is a mutation leg that goes through a different
branch than the run does, so it passes while the real control could not have failed.

The specific incapable-of-failing risks on this route, and where each is screened:

  * an "MLP-only" arm that is secretly the whole-layer arm. Adding a vector to the MLP
    output IS adding it to the layer output, so that arm cannot return a different
    number. CONTROL S1.
  * an arm whose hook silently did not land, returning a clean 0.0000 that reads as an
    honest null. CONTROLS S2 and S3.
  * an arm scaled so hard that everything flips, which cannot return a negative.
    CONTROL S4.
  * a matched random control silently mis-scaled to near zero, which is the classic
    incapable-of-failing control and the specific risk of injecting a residual-stream
    direction at a sublayer whose norm scale is smaller. CONTROLS S5 and S6.
  * a norm-handling claim that is asserted rather than measured. CONTROL S7.
  * an arm driven by the wrong site's vector, or a random control matched to the wrong
    site's norm. CONTROL S8.
  * an interval rule that cannot say no. CONTROL S9.

Nothing here is evidence about any model. The rig is the two-sublayer stub fixture.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Sequence

import pytest
import torch

import run_sublayer
from idxbind import engine, hooks as hooks_mod, stimuli
from idxbind.artifacts import load_artifact

from .harness import make_env, cell_for, fit_pairs

LAYER = 2
ALPHA = 2.0


def _setup(tmp_path: Path, **kwargs):
    env = make_env(tmp_path, sublayers=True, **kwargs)
    delta = engine.estimate_delta(
        env.runner, fit_pairs(env, env.split["fit_ids"]), layers=[0, 1, 2, 3]
    )
    by_id = {item.item_id: item for item in env.items}
    item = by_id[env.split["test_ids"][0]]
    prepared, images, span_list, spec = cell_for(env, item)
    return env, delta, prepared, span_list


def _slot(env, prepared, context=None) -> int:
    if context is None:
        cell = env.runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    else:
        with context:
            cell = env.runner.score(
                prepared.prompt_text, prepared.images, prepared.labels
            )
    return engine.chosen_slot(cell, prepared.legend)


def _drive(env, prepared, span_list, vector, alpha, site, signs=None, record=None):
    signs = signs if signs is not None else hooks_mod.swap_signs(2, 0, 1)
    return _slot(env, prepared, hooks_mod.patch_directional_at(
        env.runner.model, LAYER, span_list, vector, alpha, signs,
        site=site, record=record,
    ))


def _run_driver(tmp_path: Path, name: str, extra: List[str] = ()) -> Dict[str, Any]:
    setdir = tmp_path / "set"
    if not setdir.exists():
        stimuli.write_set(setdir, n=8, seed=5, mode="distinct", fit_fraction=0.5)
    outdir = tmp_path / name
    code = run_sublayer.main([
        "--set", str(setdir), "--outdir", str(outdir),
        "--layer", str(LAYER), "--alphas", str(ALPHA), "--stub", *extra,
    ])
    assert code == 0
    return {
        "payload": load_artifact(outdir / "sublayer.json")["payload"],
        "analysis": json.loads(
            (outdir / "analysis.json").read_text(encoding="utf-8")
        ),
    }


# --------------------------------------------------------------------------- #
# CONTROL S1: the MLP-only arm. Expectation: it CANNOT differ from the whole layer.
# Failing input: the attention site, which is a genuinely different computation.
# --------------------------------------------------------------------------- #


def test_the_mlp_site_cannot_differ_from_the_layer_and_the_attn_site_can(tmp_path: Path):
    """The arm that cannot fail, named as such and used only as a wiring check.

    Layer output = residual + MLP output, so adding a vector at the MLP output is the
    same arithmetic as adding it at the layer output. The MLP-with-the-layer-vector arm
    therefore CANNOT return a different number, which is exactly why ``run_sublayer``
    keeps it only as ``mlp_identity``, a wiring check, and drives the reported MLP arm
    with a vector fitted at the MLP output instead.

    Failing input for the equality claim: the ATTENTION site, where the same vector must
    NOT reproduce the layer result, because it passes through the MLP nonlinearity first.
    If both sites reproduced the layer, there would be nothing to decompose.
    """
    env, delta, prepared, span_list = _setup(tmp_path)
    signs = hooks_mod.swap_signs(2, 0, 1)

    def logits(site):
        with hooks_mod.patch_directional_at(
            env.runner.model, LAYER, span_list, delta[LAYER], ALPHA, signs, site=site
        ):
            cell = env.runner.score(
                prepared.prompt_text, prepared.images, prepared.labels
            )
        return [float(x) for x in cell.logits]

    at_layer, at_mlp, at_attn = logits("layer"), logits("mlp"), logits("attn")
    scale = max(abs(x) for x in at_layer)

    same = max(abs(a - b) for a, b in zip(at_layer, at_mlp))
    assert same <= 1e-4 * max(1.0, scale), (
        f"the MLP site and the layer site disagree by {same}, which they cannot do by "
        "arithmetic. The new hook site is wired wrong and every sublayer number is void."
    )

    # The mutation: the same comparison at the attention site.
    different = max(abs(a - b) for a, b in zip(at_layer, at_attn))
    assert different > 1e-4 * max(1.0, scale), (
        "the attention site reproduced the layer result exactly, so the equality check "
        "above passes for every site and is incapable of detecting a mis-wired hook"
    )


# --------------------------------------------------------------------------- #
# CONTROL S2: the hook-landed flag. Expectation: True on a real injection.
# Failing input: alpha zero, which injects nothing.
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_the_landed_flag_fails_when_nothing_is_injected(tmp_path: Path, site: str):
    """A hook that does not land returns a clean 0.0000 that reads as an honest null.

    The flag that distinguishes the two is worthless unless it can report False, so the
    failing input is an injection of magnitude zero, which is the observable signature of
    a hook that ran but changed nothing.
    """
    env, delta, prepared, span_list = _setup(tmp_path)
    real: Dict[str, Any] = {}
    _drive(env, prepared, span_list, delta[LAYER], ALPHA, site, record=real)
    assert real["landed"] is True, "the flag must first PASS on a real injection"
    assert real["max_abs_change"] > 0.0

    nothing: Dict[str, Any] = {}
    _drive(env, prepared, span_list, delta[LAYER], 0.0, site, record=nothing)
    assert nothing["landed"] is False, (
        "the landed flag reported True on an injection of magnitude zero, so it is "
        "hard coded and cannot detect a hook that failed to land"
    )
    assert nothing["max_abs_change"] == 0.0
    assert nothing["injected_norm_mean"] == 0.0


def test_the_no_op_guard_still_refuses_an_all_zero_sign_pattern(tmp_path: Path):
    env, delta, prepared, span_list = _setup(tmp_path)
    for site in ("layer", "attn", "mlp"):
        with pytest.raises(hooks_mod.HookError):
            with hooks_mod.patch_directional_at(
                env.runner.model, LAYER, span_list, delta[LAYER], 1.0, (0.0, 0.0),
                site=site,
            ):
                pass


# --------------------------------------------------------------------------- #
# CONTROL S3: each arm can register a POSITIVE. Expectation: the true slot direction flips.
# Failing input: none needed; this IS the failing leg for a hook that did not land.
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_the_arm_fails_to_be_a_null_when_handed_the_real_slot_direction(
    tmp_path: Path, site: str
):
    """An arm that cannot register a positive makes every null it reports worthless.

    Passing leg: the arm reports NO flip on a direction the fixture's readout cannot see.
    Failing leg: handed the fixture's own slot direction at the same alpha and the same
    site, through the same production hook, it must flip.
    """
    env, _delta, prepared, span_list = _setup(tmp_path)
    assert _slot(env, prepared) == 0, "the clean run must be correct for a flip to exist"

    invisible = torch.zeros_like(env.stub.slot_vec)
    invisible[5] = 1.0
    assert float(torch.dot(invisible, env.stub.probe)) == 0.0
    assert _drive(env, prepared, span_list, invisible, ALPHA, site) == 0, (
        "the arm must first PASS by reporting no flip on a direction the readout "
        "cannot see"
    )

    # The mutation: the fixture's own slot direction, same site, same alpha.
    assert _drive(env, prepared, span_list, env.stub.slot_vec, ALPHA, site) == 1, (
        f"the {site} arm did not flip even when handed the fixture's own slot "
        "direction, so it is incapable of registering a positive and no null it "
        "reports means anything"
    )


# --------------------------------------------------------------------------- #
# CONTROL S4: each arm can return a NEGATIVE. Expectation: an invisible direction does
# not move the answer, even at a magnitude far above the one that is reported.
# Failing input: the slot direction at the same inflated magnitude.
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_the_arm_can_return_a_negative_even_at_an_inflated_magnitude(
    tmp_path: Path, site: str
):
    """The screen against an arm scaled so hard that everything flips.

    An arm that flips on ANY direction has no discriminating power and its positive is
    not evidence of a mechanism. The invisible direction is driven at five times the
    reported alpha; the answer must still not move. The mutation leg drives the slot
    direction at that same inflated alpha and requires a flip, which proves the
    magnitude really was large enough to matter.
    """
    env, _delta, prepared, span_list = _setup(tmp_path)
    inflated = 5.0 * ALPHA
    invisible = torch.zeros_like(env.stub.slot_vec)
    invisible[5] = 1.0

    assert _drive(env, prepared, span_list, invisible, inflated, site) == 0, (
        f"the {site} arm flipped on a direction orthogonal to everything the readout "
        "reads, so it flips on magnitude alone and is incapable of returning a negative"
    )
    assert _drive(env, prepared, span_list, env.stub.slot_vec, inflated, site) == 1, (
        "at this magnitude even the real slot direction did not flip, so the negative "
        "above is a property of the magnitude and proves nothing about the direction"
    )


# --------------------------------------------------------------------------- #
# CONTROL S5: the matched random control at a sublayer. Expectation: no flip.
# Failing input: the site's real slot direction passed as the random draw.
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_the_sublayer_random_control_fails_when_fed_the_real_direction(
    tmp_path: Path, site: str
):
    env, _delta, prepared, span_list = _setup(tmp_path)
    random = hooks_mod.matched_random_direction(env.stub.slot_vec, seed=0)
    assert _drive(env, prepared, span_list, random, ALPHA, site) == 0, (
        "the control must first PASS on a genuine random draw"
    )
    assert _drive(env, prepared, span_list, env.stub.slot_vec, ALPHA, site) == 1, (
        f"the matched random control at the {site} site did not flip even when handed "
        "the real slot direction, so it is incapable of registering a positive"
    )


# --------------------------------------------------------------------------- #
# CONTROL S6: the matched random control CAN HURT when it is scaled to matter.
# This is the specific incapable-of-failing risk of this route: a residual-stream
# direction injected at a sublayer whose norm scale is smaller is silently near zero,
# and a near-zero control cannot damage anything, so its null is an artefact of scale.
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_a_random_direction_at_this_site_can_damage_the_answer_when_large_enough(
    tmp_path: Path, site: str
):
    """A random control whose null is real, versus one whose null is a scale artefact.

    Passing leg: the random draw at the reported magnitude does not move the answer,
    which is what the control claims.

    Failing leg, and the point of this test: the SAME draw through the SAME production
    hook at a magnitude large enough to matter DOES move the answer. If it could not,
    the control's null would be a statement about its scale and not about the model, and
    that is the classic mis-scaled control this route invites.

    ``matched_random_direction`` is norm matched, which is checked here rather than
    trusted, because a draw silently scaled to near zero passes every other test in this
    file.
    """
    env, _delta, prepared, span_list = _setup(tmp_path)
    random = hooks_mod.matched_random_direction(env.stub.slot_vec, seed=3)
    assert float(random.norm()) == pytest.approx(
        float(env.stub.slot_vec.norm()), rel=1e-5
    ), (
        "the random draw is not norm matched to the direction it controls for, so it "
        "is not a matched control and its null is a statement about its own magnitude"
    )

    assert _drive(env, prepared, span_list, random, ALPHA, site) == 0, (
        "the control must first PASS at the reported magnitude"
    )

    moved = False
    for scale in (10.0, 50.0, 250.0, 1000.0):
        if _drive(env, prepared, span_list, random, scale, site) != 0:
            moved = True
            break
    assert moved, (
        f"a random direction at the {site} site could not move the answer at any "
        "magnitude up to a thousand times the reported one, so this control is "
        "incapable of damaging anything and its null at the reported magnitude is an "
        "artefact of scale rather than evidence about the direction"
    )


# --------------------------------------------------------------------------- #
# CONTROL S7: the norm handling. Expectation: the magnitude claimed is the magnitude
# injected. Failing input: a claim checked against the WRONG site's scale.
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["layer", "attn", "mlp"])
def test_the_injected_magnitude_is_measured_and_matches_what_is_claimed(
    tmp_path: Path, site: str
):
    """Measured, not assumed.

    ``run_sublayer`` reports ``relative_injection = alpha * ||delta_site|| /
    token_norm_mean_site``. That is a CLAIM about what the hook did. The hook measures
    what it actually added, and this test holds the claim to the measurement.
    """
    env, delta, prepared, span_list = _setup(tmp_path)
    vector = delta[LAYER]
    record: Dict[str, Any] = {}
    _drive(env, prepared, span_list, vector, ALPHA, site, record=record)

    expected = ALPHA * float(vector.norm())
    assert record["injected_norm_mean"] == pytest.approx(expected, rel=1e-4), (
        f"the arm claims to inject {expected} per token at the {site} site but "
        f"actually injected {record['injected_norm_mean']}"
    )
    assert record["token_norm_mean_before"] > 0.0
    measured_relative = record["injected_norm_mean"] / record["token_norm_mean_before"]
    assert measured_relative > 0.0


def test_the_relative_injection_claim_is_site_specific_and_not_interchangeable(
    tmp_path: Path
):
    """The failing input for the norm handling: reading it against the wrong site.

    The three sites must NOT share a norm scale. If they did, the whole site-fitted
    vector design would be unnecessary and the relative-injection column would be a
    constant, which is a column that cannot fail.
    """
    env, delta, prepared, span_list = _setup(tmp_path)
    measured = {}
    for site in ("layer", "attn", "mlp"):
        record: Dict[str, Any] = {}
        _drive(env, prepared, span_list, delta[LAYER], ALPHA, site, record=record)
        measured[site] = record["token_norm_mean_before"]

    assert measured["attn"] < measured["layer"], (
        "the attention output has the same norm scale as the residual stream in this "
        "fixture, so the norm-mismatch handling is testing nothing"
    )
    assert measured["mlp"] < measured["layer"]
    # And the consequence: the SAME alpha lands at a different relative injection.
    at_layer = ALPHA * float(delta[LAYER].norm()) / measured["layer"]
    at_attn = ALPHA * float(delta[LAYER].norm()) / measured["attn"]
    assert at_attn > at_layer * 1.5, (
        "a shared alpha grid lands at nearly the same relative injection at every "
        "site, which would make the site-fitted vector design pointless; if this ever "
        "holds on the real model, say so rather than quietly comparing raw alphas"
    )


# --------------------------------------------------------------------------- #
# CONTROL S8: the driver wires each arm to its OWN site's vector.
# Failing input: an arm reading another site's delta, which is the silent way an
# "attention-only" number becomes the whole-layer number.
# --------------------------------------------------------------------------- #


def test_each_arm_is_driven_by_its_own_sites_vector_through_the_driver(tmp_path: Path):
    run = _run_driver(tmp_path, "wiring")
    rows = run["payload"]["rows"]

    def norm_of(arm: str) -> float:
        values = [row["delta_norm_site"] for row in rows if row["arm"] == arm]
        assert values, f"{arm} did not run"
        # The random arms redraw per item, so their magnitudes agree only to float
        # precision, not exactly. Anything wider than that is a different vector.
        assert max(values) - min(values) <= 1e-6 * max(1.0, max(values)), (
            f"{arm} used more than one vector magnitude: {min(values)} to {max(values)}"
        )
        return sum(values) / len(values)

    def site_of(arm: str) -> str:
        values = {row["site"] for row in rows if row["arm"] == arm}
        assert len(values) == 1
        return values.pop()

    assert site_of("attn_site") == "attn" and site_of("mlp_site") == "mlp"
    assert site_of("layer_index") == "layer"

    # The site arms must NOT carry the residual delta's magnitude.
    assert norm_of("attn_site") != norm_of("layer_index"), (
        "the attention arm is driven by the residual-stream delta, so it is not an "
        "attention arm at all"
    )
    assert norm_of("mlp_site") != norm_of("layer_index")
    # And each matched random must carry ITS OWN site's magnitude, not the layer's.
    assert norm_of("attn_random") == pytest.approx(norm_of("attn_site"), rel=1e-5), (
        "the attention random control is matched to the wrong site's norm, so it is "
        "not a matched control"
    )
    assert norm_of("mlp_random") == pytest.approx(norm_of("mlp_site"), rel=1e-5)
    # The identity arm is the one arm that DOES carry the layer vector, on purpose.
    assert norm_of("mlp_identity") == pytest.approx(norm_of("layer_index"), rel=1e-12)

    # The sham arms must carry the same-slot sign pattern, not the exchange.
    for arm in ("attn_sham", "mlp_sham"):
        signs = {tuple(row["signs"]) for row in rows if row["arm"] == arm}
        assert signs == {(-1.0, -1.0)}, (
            f"{arm} is running the exchange sign pattern, so it is not a sham"
        )
    for arm in ("attn_site", "mlp_site", "layer_index"):
        signs = {tuple(row["signs"]) for row in rows if row["arm"] == arm}
        assert signs == {(-1.0, 1.0)}

    # The measured injection matches the claim on every row of the real run.
    for row in rows:
        assert row["injected_norm_mean"] == pytest.approx(
            row["injected_norm_expected"], rel=1e-3
        ), row["arm"]

    # And every arm PATCHED where it says it did. An arm that names one site and
    # patches another is otherwise invisible in the artifact.
    for row in rows:
        assert row["site_measured"] == row["site"], (
            f"{row['arm']} claims the {row['site']} site but the hook landed on "
            f"{row['site_measured']}"
        )
    scales = {}
    for row in rows:
        scales.setdefault(row["site"], set()).add(
            round(row["token_norm_mean_before"], 9)
        )
    assert len(set().union(*scales.values())) >= 3, (
        "the three sites reported the same activation norm scale, which means every "
        "arm was patched at the same place regardless of the site it names"
    )


def test_the_site_deltas_are_fitted_at_three_different_sites(tmp_path: Path):
    """Failing input: an estimator that captures the layer output for all three sites.

    That mutation would make every arm the whole-layer arm while leaving every flip rate
    looking plausible, which is the most dangerous defect available on this route.
    """
    run = _run_driver(tmp_path, "sites")
    report = run["payload"]["site_report"]
    norms = {site: report[site]["delta_norm"] for site in ("layer", "attn", "mlp")}
    assert len({round(v, 9) for v in norms.values()}) == 3, (
        f"two or more site deltas are identical ({norms}), so the estimator is not "
        "capturing at three different sites"
    )
    token_norms = {
        site: report[site]["token_norm_mean"] for site in ("layer", "attn", "mlp")
    }
    assert len({round(v, 9) for v in token_norms.values()}) == 3, token_norms
    decomposition = run["payload"]["read_decomposition"]
    assert decomposition["cosine_attn_vs_layer"] is not None
    assert -1.0 <= decomposition["cosine_attn_vs_layer"] <= 1.0


# --------------------------------------------------------------------------- #
# --------------------------------------------------------------------------- #
# CONTROL S9: the RECALIBRATED wiring check. Expectation: it still says NO.
#
# The first battery tripped the original gate on 3 of 576 pairs whose margins were
# 0.0000 against 0.1250, one bfloat16 grid step apart. That clause was measuring the
# readout's argmax tie-break, not the wiring. It was recalibrated (see section 11 of
# the sublayer granularity note), and a recalibrated gate is worth nothing until it
# is shown FAILING again. Four failing inputs, one per clause.
# --------------------------------------------------------------------------- #

ATTN_INDEX_OFFSET = 1.0


def _wiring_payload(
    n_items: int = 20,
    identity_offset: float = 0.0,
    attn_index_offset: float = ATTN_INDEX_OFFSET,
    disagree_items: Sequence[int] = (),
    disagree_layer_margin: float = 1.0,
    disagree_identity_margin: float = 1.0,
    layer_margin_default: float = 1.0,
    identity_margin_default: float = 1.0,
) -> Dict[str, Any]:
    """A payload built to drive the wiring check to a chosen answer.

    Hand built rather than run, because the point is to hand the gate the exact numbers
    it must judge. ``disagree_items`` forces ``mlp_identity`` to a different label on
    those items; ``layer_margin`` and ``identity_margin`` decide whether those pairs sit
    inside the near-tie band and are therefore excluded.
    """
    rows: List[Dict[str, Any]] = []
    for index in range(n_items):
        for arm, site in (("layer_index", "layer"), ("mlp_identity", "mlp"),
                          ("attn_index", "attn")):
            label, slot = "B", 1
            margin = 1.0
            logits = [0.0, 1.0]
            if arm == "layer_index":
                margin = (disagree_layer_margin if index in disagree_items
                          else layer_margin_default)
            if arm == "mlp_identity":
                margin = identity_margin_default
                logits = [0.0, 1.0 + identity_offset]
                if index in disagree_items:
                    label, slot = "A", 0
                    margin = disagree_identity_margin
            if arm == "attn_index":
                logits = [0.0, 1.0 + attn_index_offset]
            rows.append({
                "item_id": f"item-{index}", "order": [0, 1], "query_scene": 0,
                "alpha": 2.0, "arm": arm, "site": site,
                "vector_kind": "delta_layer", "sign_kind": "swap",
                "delta_norm_site": 1.0, "token_norm_mean_site": 1.0,
                "relative_injection": 2.0, "landed": True,
                "clean_slot": 0, "gt_slot": 0,
                "patched_slot": slot, "patched_label": label,
                "patched_margin": margin, "patched_logits": logits,
            })
    return {
        "part": "SUBLAYER", "layer": 2, "alphas": [2.0],
        "arms": [["layer_index", "layer", "delta_layer", "swap"],
                 ["mlp_identity", "mlp", "delta_layer", "swap"],
                 ["attn_index", "attn", "delta_layer", "swap"]],
        "wiring_only_arms": ["mlp_identity"], "comparisons": [],
        "model": {"dtype": "bfloat16"}, "rows": rows,
    }


def test_the_wiring_check_passes_when_the_identity_really_holds():
    out = run_sublayer.analyse_sublayer(_wiring_payload())
    check = out["wiring_check"]
    assert check["passes"] is True, check
    assert check["n_label_mismatches_confident"] == 0
    assert check["confident_fraction"] == 1.0
    assert check["discrimination_reference_arm"] == "attn_index"


def test_the_wiring_check_excludes_a_near_tie_disagreement():
    """The recalibration itself, on the shape the battery actually produced.

    A disagreement where one side sits at margin 0.0000 and the other at 0.1250 is the
    argmax being decided by the last representable bit, which the identity cannot
    prevent. It is excluded, and the exclusion is visible in the counts rather than
    silent.
    """
    out = run_sublayer.analyse_sublayer(_wiring_payload(
        disagree_items=(0, 1, 2),
        disagree_layer_margin=0.0, disagree_identity_margin=0.125,
    ))
    check = out["wiring_check"]
    assert check["n_label_mismatches"] == 3, "the raw count must still be reported"
    assert check["n_label_mismatches_confident"] == 0
    assert check["passes"] is True
    assert check["near_tie_margin"] == 0.125


def test_the_wiring_check_still_fails_on_a_CONFIDENT_disagreement():
    """The clause that was loosened, shown still capable of firing.

    Same three disagreeing items, but now both sides are far from the near-tie band, so
    the disagreement is about the computation and not about a tie-break.
    """
    out = run_sublayer.analyse_sublayer(_wiring_payload(
        disagree_items=(0, 1, 2),
        disagree_layer_margin=1.0, disagree_identity_margin=1.0,
    ))
    check = out["wiring_check"]
    assert check["n_label_mismatches_confident"] == 3
    assert check["clauses"]["no_confident_label_disagreement"] is False
    assert check["passes"] is False
    assert out["verdict_hint"].startswith("VOID")


def test_the_wiring_check_fails_when_the_near_tie_exclusion_would_be_vacuous():
    """The first ADDED clause.

    If nearly every pair is a near tie, the confident-disagreement clause has almost
    nothing left to judge and would pass by emptiness. That is precisely how loosening a
    gate turns it into a gate that cannot fail, so the check refuses instead.
    """
    out = run_sublayer.analyse_sublayer(_wiring_payload(
        layer_margin_default=0.0, identity_margin_default=0.0,
    ))
    check = out["wiring_check"]
    assert check["confident_fraction"] == 0.0
    assert check["clauses"]["enough_confident_pairs"] is False
    assert check["passes"] is False
    assert out["verdict_hint"].startswith("VOID")


def test_the_wiring_check_fails_when_the_identity_is_no_tighter_than_a_real_site():
    """The second ADDED clause, and the one no fixed tolerance can provide.

    The identity pair must be clearly tighter than a difference the SAME run knows is
    real. Here the identity difference is 0.8 of the attn_index difference, well inside
    the absolute tolerance for bfloat16 and therefore invisible to every other clause,
    but it means the MLP site is behaving like a genuinely different site, which it
    cannot be.
    """
    out = run_sublayer.analyse_sublayer(_wiring_payload(
        identity_offset=0.04, attn_index_offset=0.05,
    ))
    check = out["wiring_check"]
    assert check["clauses"]["logit_difference_within_tolerance"] is True, (
        "the absolute tolerance must NOT be what catches this, or the test is not "
        "exercising the discrimination clause"
    )
    assert check["discrimination_ratio"] == pytest.approx(0.8)
    assert check["clauses"]["identity_tighter_than_a_real_site_difference"] is False
    assert check["passes"] is False


def test_the_wiring_check_still_fails_on_a_gross_disagreement():
    out = run_sublayer.analyse_sublayer(_wiring_payload(identity_offset=7.5))
    check = out["wiring_check"]
    assert check["clauses"]["logit_difference_within_tolerance"] is False
    assert check["passes"] is False
    assert check["max_abs_logit_difference"] == pytest.approx(7.5)


# --------------------------------------------------------------------------- #
# CONTROL S10: the DIRECTIONAL clause. An exchange must move BOTH ways.
# Failing input: an arm that clears the matched-random bar on a one-way drift, which is
# exactly what the first battery produced and what nothing was checking.
# --------------------------------------------------------------------------- #


def _verdict_payload(
    site_rate: float = 1.0,
    control_rate: float = 0.0,
    landed: bool = True,
    site_one_way: bool = False,
    site_constant: bool = False,
    n_items: int = 10,
) -> Dict[str, Any]:
    """A payload with BOTH ground-truth slots represented, so direction is measurable.

    Each item contributes one cell whose answer is slot 0 and one whose answer is slot 1.
    ``site_one_way`` makes ``attn_site`` move only the slot-0 cells, which is a label
    drift wearing an exchange's flip rate.
    """
    rows: List[Dict[str, Any]] = []
    for index in range(n_items):
        for gt in (0, 1):
            for arm, site, rate in (
                ("layer_index", "layer", 1.0),
                ("mlp_identity", "mlp", 1.0),
                ("attn_index", "attn", 1.0),
                ("attn_site", "attn", site_rate),
                ("attn_random", "attn", control_rate),
            ):
                flipped = index < round(rate * n_items)
                if arm == "attn_site" and site_one_way and gt == 1:
                    flipped = False
                slot = (1 - gt) if flipped else gt
                if arm == "attn_site" and site_constant:
                    slot = 1
                rows.append({
                    "item_id": f"item-{index}", "order": [0, 1], "query_scene": gt,
                    "alpha": 2.0, "arm": arm, "site": site,
                    "vector_kind": "delta_site", "sign_kind": "swap",
                    "delta_norm_site": 1.0, "token_norm_mean_site": 1.0,
                    "relative_injection": 2.0,
                    "landed": landed if arm == "attn_site" else True,
                    "clean_slot": gt, "gt_slot": gt,
                    "patched_slot": slot,
                    "patched_label": "B" if slot == 1 else "A",
                    "patched_margin": 1.0,
                    # attn_index is a genuinely different site, so it must differ from
                    # layer_index. That difference is the wiring check's discrimination
                    # reference; without it the check has no scale to calibrate against
                    # and correctly refuses.
                    "patched_logits": ([0.0, 2.0] if arm == "attn_index"
                                       else [0.0, 1.0]),
                })
    return {
        "part": "SUBLAYER", "layer": 2, "alphas": [2.0],
        "arms": [["layer_index", "layer", "delta_layer", "swap"],
                 ["mlp_identity", "mlp", "delta_layer", "swap"],
                 ["attn_index", "attn", "delta_layer", "swap"],
                 ["attn_site", "attn", "delta_site", "swap"],
                 ["attn_random", "attn", "random_site", "swap"]],
        "wiring_only_arms": ["mlp_identity"],
        "comparisons": [["attn_site", "attn_random"]],
        "model": {"dtype": "bfloat16"}, "rows": rows,
    }


def test_the_directional_summary_distinguishes_an_exchange_from_a_drift():
    """The statistic itself, on inputs whose answer is known by construction."""
    exchange = run_sublayer.directional_summary([
        {"clean_slot": 0, "gt_slot": 0, "patched_slot": 1, "patched_label": "B"},
        {"clean_slot": 1, "gt_slot": 1, "patched_slot": 0, "patched_label": "A"},
    ])
    assert exchange["one_directional"] is False
    assert exchange["constant_answer"] is False
    assert exchange["symmetry"] == 1.0

    drift = run_sublayer.directional_summary([
        {"clean_slot": 0, "gt_slot": 0, "patched_slot": 1, "patched_label": "B"},
        {"clean_slot": 1, "gt_slot": 1, "patched_slot": 1, "patched_label": "B"},
    ])
    assert drift["one_directional"] is True
    assert drift["constant_answer"] is True
    assert drift["flips_slot1_to_slot0"] == 0

    # And the flag must STAY QUIET on an arm that simply does nothing, or every null
    # would be labelled a drift.
    nothing = run_sublayer.directional_summary([
        {"clean_slot": 0, "gt_slot": 0, "patched_slot": 0, "patched_label": "A"},
        {"clean_slot": 1, "gt_slot": 1, "patched_slot": 1, "patched_label": "B"},
    ])
    assert nothing["one_directional"] is False
    assert nothing["constant_answer"] is False


def test_a_bidirectional_arm_still_counts_as_a_localisation():
    """The passing leg. Loosening nothing: a real exchange must still be reportable."""
    out = run_sublayer.analyse_sublayer(_verdict_payload(1.0, 0.0))
    assert out["arms_beating_their_matched_random"] == ["attn_site"]
    assert out["rejected_candidates"] == []
    assert out["verdict_hint"].startswith("SUBLAYER LOCALISED")
    direction = out["cells"]["a2.0"]["attn_site"]["directional"]
    assert direction["flips_slot0_to_slot1"] == 10
    assert direction["flips_slot1_to_slot0"] == 10


def test_a_ONE_DIRECTIONAL_arm_cannot_count_as_a_localisation():
    """The defect the first battery actually contained.

    attn_site clears the matched-random bar with a paired difference that excludes zero,
    and every one of its flips is slot 0 to slot 1. No exchange can do that across every
    opportunity in the other direction, so it is a label drift and must not be reported
    as a localisation.
    """
    out = run_sublayer.analyse_sublayer(_verdict_payload(1.0, 0.0, site_one_way=True))
    comparison = out["cells"]["a2.0"]["attn_site"]["comparisons"]["attn_random"]
    assert comparison["target_exceeds_reference"] is True, (
        "the arm must first CLEAR the matched-random bar, or this test is not "
        "exercising the directional clause at all"
    )
    assert out["arms_beating_their_matched_random"] == []
    assert len(out["rejected_candidates"]) == 1
    assert "ONE DIRECTIONAL" in out["rejected_candidates"][0]["reasons"][0]
    assert out["verdict_hint"].startswith("DISTRIBUTED")


def test_a_CONSTANT_ANSWER_arm_cannot_count_as_a_localisation():
    out = run_sublayer.analyse_sublayer(_verdict_payload(1.0, 0.0, site_constant=True))
    assert out["arms_beating_their_matched_random"] == []
    reasons = " ".join(out["rejected_candidates"][0]["reasons"])
    assert "CONSTANT" in reasons
    assert out["cells"]["a2.0"]["attn_site"]["directional"]["constant_answer"] is True


def test_the_verdict_can_still_be_made_to_say_distributed_the_ordinary_way():
    out = run_sublayer.analyse_sublayer(_verdict_payload(1.0, 1.0))
    assert out["arms_beating_their_matched_random"] == []
    assert out["rejected_candidates"] == []
    assert out["verdict_hint"].startswith("DISTRIBUTED")


def test_the_verdict_refuses_an_arm_whose_hook_never_landed():
    out = run_sublayer.analyse_sublayer(_verdict_payload(1.0, 0.0, landed=False))
    assert out["hook_landed"]["attn_site"]["all_landed"] is False
    assert out["arms_beating_their_matched_random"] == []
    assert any("did not land" in " ".join(r["reasons"])
               for r in out["rejected_candidates"])


def test_the_interval_rule_requires_the_low_end_above_zero():
    """Failing input: a difference whose interval straddles zero.

    The arm wins on odd items and loses on even ones, so the per-item differences
    alternate and the mean is zero with real width. A rule reading the point estimate or
    the interval's high end calls this a win.
    """
    payload = _verdict_payload(1.0, 0.0)
    for row in payload["rows"]:
        index = int(row["item_id"].split("-")[1])
        wins_here = index % 2 == 1
        if row["arm"] == "attn_site":
            flipped = wins_here
        elif row["arm"] == "attn_random":
            flipped = not wins_here
        else:
            continue
        gt = row["gt_slot"]
        row["patched_slot"] = (1 - gt) if flipped else gt
        row["patched_label"] = "B" if row["patched_slot"] == 1 else "A"
    out = run_sublayer.analyse_sublayer(payload)
    comparison = out["cells"]["a2.0"]["attn_site"]["comparisons"]["attn_random"]
    assert comparison["paired_difference_over_items"] == pytest.approx(0.0)
    assert comparison["paired_difference_ci"]["low"] < 0.0
    assert comparison["paired_difference_ci"]["high"] > 0.0, (
        "the constructed straddle has no width, so it cannot distinguish a rule that "
        "reads the low end from one that reads the high end"
    )
    assert comparison["target_exceeds_reference"] is False, (
        "the rule called a difference whose interval straddles zero a win, so it is "
        "incapable of saying no"
    )

# --------------------------------------------------------------------------- #
# CONTROL S10: the whole-layer reference is unchanged, so a difference between arms
# cannot be attributed to changed machinery.
# --------------------------------------------------------------------------- #


def test_the_whole_layer_reference_is_the_existing_path(tmp_path: Path):
    env, delta, prepared, span_list = _setup(tmp_path)
    signs = hooks_mod.swap_signs(2, 0, 1)
    with hooks_mod.patch_directional(
        env.runner.model, LAYER, span_list, delta[LAYER], ALPHA, signs
    ):
        old = env.runner.score(
            prepared.prompt_text, prepared.images, prepared.labels
        )
    with hooks_mod.patch_directional_at(
        env.runner.model, LAYER, span_list, delta[LAYER], ALPHA, signs, site="layer"
    ):
        new = env.runner.score(
            prepared.prompt_text, prepared.images, prepared.labels
        )
    assert tuple(old.logits) == tuple(new.logits), (
        "the whole-layer reference no longer reproduces the existing path bit for bit, "
        "so any difference between the sublayer arms and the reference could be the "
        "machinery rather than the model"
    )
    assert old.chosen == new.chosen
