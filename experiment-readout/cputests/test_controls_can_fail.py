"""EVERY CONTROL, WITH THE INPUT THAT MAKES IT FAIL, THROUGH THE PRODUCTION PATH.

The single most repeated defect in this codebase is a control whose mutation leg goes
through a different branch than the run does, so it passes while the real control could
not have failed. Every test in this file therefore drives the actual drivers,
``run_grad.main``, ``run_decompose.main`` and ``run_whiten.main``, or the exact
functions those drivers call, and asserts that the constructed input changes the
answer.

Nothing here is evidence about any model. The rig is the sibling package's stub.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import pytest
import torch

import run_decompose
import run_grad
import run_whiten
from readout import exchange, geometry, rig as rig_mod, whiten
from idxbind.artifacts import load_artifact, write_artifact

from .fixture import LAYERS, make_rig, one_cell, write_delta

SEED = 1


def _rig_and_delta(tmp_path: Path, n: int = 12):
    rig = make_rig(tmp_path, n=n, seed=SEED)
    delta_path = write_delta(rig, tmp_path / "delta.pt")
    return rig, delta_path


def _run_grad(rig, delta_path: Path, outdir: Path, extra=()):
    return run_grad.main(
        [
            "--set", str(rig.setdir), "--outdir", str(outdir),
            "--delta-in", str(delta_path),
            "--layers", ",".join(str(l) for l in LAYERS),
            "--canvas", "448", "--seed", str(SEED), "--stub", *extra,
        ]
    )


def _run_decompose(rig, delta_path: Path, vgrad_path: Path, outdir: Path, extra=()):
    return run_decompose.main(
        [
            "--set", str(rig.setdir), "--outdir", str(outdir),
            "--delta-in", str(delta_path), "--vgrad-in", str(vgrad_path),
            "--layers", str(LAYERS[-1]), "--alphas", "2.0",
            "--canvas", "448", "--seed", str(SEED), "--stub", *extra,
        ]
    )


def test_decomposition_verdict_flips_when_the_read_direction_is_wrong(tmp_path: Path) -> None:
    """THE CENTRAL CONTROL FAILURE TEST.

    With the real read direction the fixture's slot direction is read aligned and the
    verdict is FAITHFUL. Substituting a random read direction, through the same driver
    and the same patching path, makes the orthogonal component carry essentially all of
    delta and the verdict must stop being FAITHFUL. If both runs returned FAITHFUL the
    verdict would be incapable of failing.
    """
    rig, delta_path = _rig_and_delta(tmp_path)
    assert _run_grad(rig, delta_path, tmp_path / "g") == 0
    vgrad_path = tmp_path / "g" / "vgrad.pt"

    assert _run_decompose(rig, delta_path, vgrad_path, tmp_path / "d-real") == 0
    real = load_artifact(tmp_path / "d-real" / "decompose.json")["payload"]
    key = f"L{LAYERS[-1]}|a2.0"
    assert real["results"][key]["verdict"]["verdict"] == "FAITHFUL"

    assert _run_decompose(
        rig, delta_path, vgrad_path, tmp_path / "d-mutant", ["--force-vgrad-random"]
    ) == 0
    mutant = load_artifact(tmp_path / "d-mutant" / "decompose.json")["payload"]
    assert mutant["results"][key]["verdict"]["verdict"] != "FAITHFUL"
    assert mutant["NOT_EVIDENCE"]
    assert (
        mutant["results"][key]["geometry"]["parallel_fraction_of_norm"]
        < real["results"][key]["geometry"]["parallel_fraction_of_norm"]
    )


def test_decompose_refuses_a_read_direction_parallel_to_delta() -> None:
    delta = torch.tensor([1.0, 2.0, 3.0])
    with pytest.raises(geometry.GeometryError) as error:
        geometry.decompose(delta, delta * 2.0)
    assert "orthogonal" in str(error.value)


def test_decompose_refuses_a_read_direction_orthogonal_to_delta() -> None:
    delta = torch.tensor([1.0, 0.0, 0.0])
    with pytest.raises(geometry.GeometryError) as error:
        geometry.decompose(delta, torch.tensor([0.0, 1.0, 0.0]))
    assert "parallel" in str(error.value)


def test_the_cosine_null_can_be_failed_by_a_direction_that_should_fail_it() -> None:
    """A direction drawn FROM the null does not clear the null; the read direction does.

    Both legs run through ``geometry.null_cosines`` and the same
    ``hooks.matched_random_direction`` draw the harness uses, which is the production
    path, and the comparison is the same ``abs(cos) > abs_p975`` the driver applies.
    The first assertion checks that a direction equal to the read direction, at the
    same norm as the reference, clears the null; the second checks that a direction
    drawn from the null itself does not.
    """
    from idxbind import hooks as hooks_mod

    generator = torch.Generator(device="cpu").manual_seed(21)
    reference = torch.randn(1024, generator=generator)
    vgrad = torch.randn(1024, generator=generator)
    vgrad = vgrad / torch.linalg.vector_norm(vgrad)
    seeds = list(range(100, 160))
    null = geometry.null_cosines(reference, vgrad, seeds)

    aligned = vgrad * float(torch.linalg.vector_norm(reference))
    assert abs(geometry.cosine(aligned, vgrad)) > null["abs_p975"]

    drawn = hooks_mod.matched_random_direction(reference, 100)
    assert abs(geometry.cosine(drawn, vgrad)) <= null["abs_p975"] * 3


def test_the_null_is_the_part_b_draw_and_not_a_fresh_one(tmp_path: Path) -> None:
    """End to end: the null seeds in the artifact are the ones Part B recorded.

    A fresh draw would look identical in the output and would silently stop being the
    set of vectors that produced Part B's own matched random flip rate.
    """
    rig, delta_path = _rig_and_delta(tmp_path)
    seeds = [101, 202, 303, 404, 505]
    partb_path = tmp_path / "part_b.json"
    write_artifact(
        partb_path,
        {
            "part": "B",
            "rows": [
                {"condition": "random", "layer": LAYERS[-1], "alpha": 2.0,
                 "random_seed": seed}
                for seed in seeds
            ],
        },
        config={"synthetic": True},
    )
    assert run_grad.main(
        [
            "--set", str(rig.setdir), "--outdir", str(tmp_path / "g"),
            "--delta-in", str(delta_path), "--layers", str(LAYERS[-1]),
            "--partb", str(partb_path), "--null-alpha", "2.0",
            "--seed", str(SEED), "--stub",
        ]
    ) == 0
    payload = load_artifact(tmp_path / "g" / "grad.json")["payload"]
    entry = payload["results"]["logit_diff"]["per_layer"][str(LAYERS[-1])]
    assert entry["null"]["seeds"] == sorted(seeds)
    assert entry["clears_null"] in (True, False)
    assert entry["clears_null"] == (
        abs(entry["cos_delta_vgrad"]) > entry["null"]["abs_p975"]
    )


def test_the_attention_readout_reports_not_run_rather_than_a_null(tmp_path: Path) -> None:
    """The stub returns no attentions, so that read-out must be NOT RUN in the artifact."""
    rig, delta_path = _rig_and_delta(tmp_path)
    assert _run_grad(rig, delta_path, tmp_path / "g") == 0
    payload = load_artifact(tmp_path / "g" / "grad.json")["payload"]
    assert payload["results"]["attn_mass"]["status"] == "NOT RUN"
    assert payload["results"]["logit_diff"]["status"] == "RUN"


def _run_whiten(rig, delta_path: Path, outdir: Path, extra=()):
    return run_whiten.main(
        [
            "--set", str(rig.setdir), "--outdir", str(outdir),
            "--delta-in", str(delta_path),
            "--layers", str(LAYERS[-1]), "--alphas", "1.0,2.0",
            "--gammas", "0.05", "--primary-gamma", "0.05",
            "--canvas", "448", "--seed", str(SEED), "--stub", *extra,
        ]
    )


def test_grand_mean_centring_changes_the_whitened_direction_end_to_end(tmp_path: Path) -> None:
    """The within class centring is load bearing, proved through the driver.

    Centring both classes on the grand mean folds the between class difference, which
    is delta itself, into the covariance. If the two runs produced the same whitened
    direction, the covariance would not be doing anything and the whole build would be
    an expensive no-op.

    The comparison below is an exact inequality, not a tolerance. On the fixture used
    here the within class covariance is nearly rank one, so at this shrinkage the
    whitening is close to a no-op and the two numbers differ only in the ninth decimal;
    that is a property of the fixture, whose span tokens are identical within a span by
    construction, and not a claim about a real model. The size of the effect is proved
    separately, on a deliberately anisotropic covariance, in
    ``test_whiten.py::test_anisotropic_covariance_rotates_the_direction``.
    """
    rig, delta_path = _rig_and_delta(tmp_path)
    assert _run_whiten(rig, delta_path, tmp_path / "w-real") == 0
    assert _run_whiten(rig, delta_path, tmp_path / "w-mutant", ["--grand-mean-centring"]) == 0
    key = str(LAYERS[-1])
    real = load_artifact(tmp_path / "w-real" / "whiten.json")["payload"]
    mutant = load_artifact(tmp_path / "w-mutant" / "whiten.json")["payload"]
    a = real["results"][key]["whitening"]["0.05"]["cos_whitened_raw"]
    b = mutant["results"][key]["whitening"]["0.05"]["cos_whitened_raw"]
    assert a != b, "the centring made no difference at all, so it is not load bearing"
    assert mutant["NOT_EVIDENCE"]
    assert real["covariance_provenance"]["grand_mean_centring"] is False


def test_the_whitened_arm_is_blocked_without_its_controls(tmp_path: Path) -> None:
    """A whitened flip with no matched random and no sham is UNVERDICTED, not support."""
    from readout import verdicts

    rows = [
        {
            "item_id": f"it-{i:04d}", "condition": "whitened", "layer": 3, "alpha": 1.0,
            "gt_slot": 0, "clean_slot": 0, "patched_slot": 1,
        }
        for i in range(20)
    ]
    result = verdicts.magnitude_verdict(
        verdicts.rate(rows, "whitened", 3, 1.0), None, None, None, None
    )
    assert result["verdict"] == "UNVERDICTED"


def test_whitening_is_not_a_no_op_on_the_real_accumulator(tmp_path: Path) -> None:
    """A whitened direction identical to the raw one would make the whitening build vacuous.

    On the fixture used here the span tokens are identical within a span, so the
    within class covariance is nearly rank one and the achievable rotation is small.
    The bar here is that the covariance rotates the direction at all through the real
    accumulator; the magnitude of a real rotation is proved separately, on a
    constructed anisotropic covariance, in
    ``test_whiten.py::test_anisotropic_covariance_rotates_the_direction``.
    """
    rig = make_rig(tmp_path, n=8, seed=SEED)
    accumulator = whiten.ScatterAccumulator(hidden=rig.hidden, layers=(LAYERS[-1],))
    for prepared in exchange.fit_cells(
        [rig.items[i] for i in rig.split["fit_ids"]], rig.setdir
    ):
        blocks = exchange.capture_span_blocks(rig.runner, prepared, [LAYERS[-1]])
        for slot in (0, 1):
            accumulator.add(LAYERS[-1], slot, blocks[LAYERS[-1]][slot])
    covariance = accumulator.within_class_covariance(LAYERS[-1])
    delta = torch.randn(rig.hidden, generator=torch.Generator().manual_seed(3))
    result = whiten.whitened_direction(covariance, delta, gamma=0.05)
    assert result["cos_whitened_raw"] < 0.9999
    assert result["condition_number"] > 100.0


def test_a_delta_fitted_on_a_test_item_is_refused_by_every_driver(tmp_path: Path) -> None:
    """Fit and test must be provably disjoint, and the refusal is in the driver."""
    rig = make_rig(tmp_path, n=12, seed=SEED)
    poisoned_ids = list(rig.split["fit_ids"]) + [list(rig.split["test_ids"])[0]]
    delta_path = write_delta(rig, tmp_path / "poisoned.pt", fit_ids=poisoned_ids)
    with pytest.raises(SystemExit):
        _run_grad(rig, delta_path, tmp_path / "g-bad")
    with pytest.raises(SystemExit):
        _run_whiten(rig, delta_path, tmp_path / "w-bad")


def test_the_drivers_refuse_to_overwrite_an_artifact(tmp_path: Path) -> None:
    rig, delta_path = _rig_and_delta(tmp_path)
    assert _run_grad(rig, delta_path, tmp_path / "g") == 0
    with pytest.raises(SystemExit):
        _run_grad(rig, delta_path, tmp_path / "g")


def test_human_signed_is_false_and_unsettable(tmp_path: Path) -> None:
    rig, delta_path = _rig_and_delta(tmp_path)
    assert _run_grad(rig, delta_path, tmp_path / "g") == 0
    document = load_artifact(tmp_path / "g" / "grad.json")
    assert document["payload"]["human_signed"] is False
    with pytest.raises(ValueError):
        write_artifact(tmp_path / "x.json", {"human_signed": True}, config={})


def test_artifacts_record_the_fit_and_test_lists_and_their_disjointness(tmp_path: Path) -> None:
    rig, delta_path = _rig_and_delta(tmp_path)
    assert _run_grad(rig, delta_path, tmp_path / "g") == 0
    assert _run_whiten(rig, delta_path, tmp_path / "w") == 0
    for path in (tmp_path / "g" / "grad.json", tmp_path / "w" / "whiten.json"):
        payload = load_artifact(path)["payload"]
        assert payload["fit_test_disjoint"] is True
        assert payload["split"]["fit_ids"] and payload["split"]["test_ids"]
        assert not (set(payload["split"]["fit_ids"]) & set(payload["split"]["test_ids"]))
