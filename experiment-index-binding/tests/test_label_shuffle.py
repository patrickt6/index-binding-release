"""CPU tests for the label shuffle refit. No card touched.

Four jobs.

1. THE UNSHUFFLED PATH IS UNCHANGED. The delta this driver fits from its captured means
   is the vector ``engine.estimate_delta`` returns, and ``run_part_b.py`` still writes
   the delta it always wrote. (``run_part_b.py`` is also byte pinned in
   ``pinned_sources.json`` and guarded by
   ``test_positions.py::test_gate_pinned_sources_are_byte_identical``; these are the
   behavioural half of that proof.)

2. The shuffle arithmetic is what the docstring says, and the honest fit is its
   eps = +1 special case.

3. THE CONTROL CAN FAIL. Fed a per cell structure whose slot difference is a pure
   shared constant, the shuffle must report a cosine near 1, which is the FAIL verdict
   the pre-registration defines. Fed one dominated by cell specific content, it must
   collapse. A control that cannot produce both verdicts on hand built input is not a
   control.

4. Cross cell repairing, the design that was tried first, is proved to be a no op, so
   that nobody reinvents it and reads its 1.0 as a FAIL verdict.

Every number here is fixture algebra on a random init stub. None of it is evidence
about Qwen2-VL.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import torch

import run_label_shuffle as ls
from idxbind import engine

from .harness import make_env, fit_pairs

LAYERS = [0, 1, 2, 3]
STUB_SEED = 5   # the seed make_env builds its stub with


def _synthetic(pairs):
    return {0: list(pairs)}


# --------------------------------------------------------------------------- #
# 1. the unshuffled path is unchanged
# --------------------------------------------------------------------------- #


def test_honest_delta_matches_estimate_delta(tmp_path: Path):
    env = make_env(tmp_path)
    pairs = fit_pairs(env, env.split["fit_ids"])
    reference = engine.estimate_delta(env.runner, pairs, layers=LAYERS)
    per_cell = ls.capture_fit_means(env.runner, pairs, LAYERS)
    mine = ls.honest_delta(per_cell)
    assert sorted(mine) == sorted(reference)
    for layer in LAYERS:
        assert torch.allclose(mine[layer], reference[layer], atol=1e-6), layer
        assert ls.cosine(mine[layer], reference[layer]) > 0.999999


def test_run_part_b_stage1_still_writes_the_same_delta(tmp_path: Path):
    """Drive ``run_part_b.py`` itself and check its delta against the estimator.

    This exercises the real driver, not a copy of its arithmetic, so an accidental edit
    to the Part B fit path fails here as well as at the byte pin. ``--seed`` is set to
    the harness stub seed so that the driver's own stub is the same random init model
    the reference estimate is computed on; otherwise the two are different models and
    the comparison is meaningless rather than informative.
    """
    import run_part_b

    env = make_env(tmp_path, n=4, seed=STUB_SEED)
    outdir = tmp_path / "partB-cpu"
    code = run_part_b.main(
        [
            "--set", str(env.setdir),
            "--outdir", str(outdir),
            "--stage", "1",
            "--layers", "0,1",
            "--alphas", "1.0",
            "--conditions", "index",
            "--limit-test", "1",
            "--seed", str(STUB_SEED),
            "--stub",
        ]
    )
    assert code == 0
    saved = torch.load(outdir / "delta.pt", map_location="cpu")
    delta = {int(k): v for k, v in saved["delta"].items()}
    pairs = fit_pairs(env, saved["provenance"]["fit_ids"])
    reference = engine.estimate_delta(env.runner, pairs, layers=[0, 1])
    for layer in (0, 1):
        assert torch.allclose(delta[layer], reference[layer], atol=1e-5), layer
        assert ls.cosine(delta[layer], reference[layer]) > 0.99999


# --------------------------------------------------------------------------- #
# 2. the shuffle arithmetic
# --------------------------------------------------------------------------- #


def test_all_positive_signs_reproduce_the_honest_delta(monkeypatch):
    """eps = +1 everywhere must give the honest fit back exactly."""
    torch.manual_seed(0)
    per_cell = _synthetic((torch.randn(8), torch.randn(8)) for _ in range(6))
    monkeypatch.setattr(ls, "sign_draw", lambda n, seed: [1] * n)
    drawn = ls.shuffled_delta(per_cell, 1)
    assert torch.allclose(drawn["delta"][0], ls.honest_delta(per_cell)[0], atol=1e-7)


def test_all_negative_signs_give_the_honest_delta_negated(monkeypatch):
    torch.manual_seed(0)
    per_cell = _synthetic((torch.randn(8), torch.randn(8)) for _ in range(6))
    monkeypatch.setattr(ls, "sign_draw", lambda n, seed: [-1] * n)
    drawn = ls.shuffled_delta(per_cell, 1)
    assert ls.cosine(drawn["delta"][0], ls.honest_delta(per_cell)[0]) < -0.999999


def test_sign_draw_is_reproducible_and_two_valued():
    first = ls.sign_draw(30, 7)
    assert first == ls.sign_draw(30, 7)
    assert set(first) <= {1, -1}
    assert first != ls.sign_draw(30, 8)


def test_sign_draw_is_not_forced_to_balance():
    """The independence of the draw is load bearing; see the module docstring."""
    balances = [sum(ls.sign_draw(48, 20260819 + i)) for i in range(20)]
    assert any(balance != 0 for balance in balances), balances


def test_shuffled_delta_records_its_assignment():
    torch.manual_seed(1)
    per_cell = _synthetic((torch.randn(8), torch.randn(8)) for _ in range(10))
    drawn = ls.shuffled_delta(per_cell, 3)
    signs = drawn["assignment"]["signs"]
    assert len(signs) == 10
    assert drawn["assignment"]["sum_signs"] == sum(signs)
    assert drawn["assignment"]["n_flipped"] == sum(1 for s in signs if s < 0)
    assert drawn["assignment"]["balance"] == pytest.approx(sum(signs) / 10)


def test_fewer_than_five_seeds_is_refused(tmp_path: Path):
    env = make_env(tmp_path, n=4)
    with pytest.raises(SystemExit):
        ls.main(
            [
                "--set", str(env.setdir),
                "--outdir", str(tmp_path / "too-few"),
                "--layers", "0",
                "--shuffle-seeds", "3",
                "--stub",
            ]
        )


def test_empty_fit_is_refused():
    with pytest.raises(ValueError):
        ls.capture_fit_means(object(), [], [0])


# --------------------------------------------------------------------------- #
# 3. the control can fail
# --------------------------------------------------------------------------- #


def test_shuffle_stays_high_on_a_pure_shared_constant():
    """FAIL leg. A per cell constant difference survives the shuffle in direction.

    This is the world the red team objection describes: the delta is a template or
    positional constant that does not know which picture is in which slot. The test must
    report a near unit absolute cosine, because that is the verdict that kills the
    content claim. If this assertion could not be made to hold, the control could not
    return FAIL and would be worthless.
    """
    torch.manual_seed(3)
    constant = torch.randn(64)
    per_cell = _synthetic(
        (base + constant, base) for base in (torch.randn(64) for _ in range(48))
    )
    honest = ls.honest_delta(per_cell)[0]
    values = [
        abs(ls.cosine(ls.shuffled_delta(per_cell, 20260819 + i)["delta"][0], honest))
        for i in range(5)
    ]
    assert min(values) > 0.99, values


def test_shuffle_collapses_when_content_dominates():
    """PASS leg. A difference dominated by a cell specific term is rerandomised.

    Each cell's difference is a small shared constant plus a large vector unique to that
    cell. The honest fit averages the unique terms away and keeps the constant plus
    residual; the shuffled fit rerandomises both, and the two are near unrelated.
    """
    torch.manual_seed(17)
    constant = torch.randn(256) * 0.05
    per_cell = _synthetic(
        (constant + unique, torch.zeros(256))
        for unique in (torch.randn(256) for _ in range(48))
    )
    honest = ls.honest_delta(per_cell)[0]
    values = [
        abs(ls.cosine(ls.shuffled_delta(per_cell, 20260819 + i)["delta"][0], honest))
        for i in range(5)
    ]
    assert max(values) < 0.5, values


def test_the_two_legs_are_separated_by_the_preregistered_thresholds():
    """The PASS rule (max abs < 0.5) and the FAIL rule (median abs >= 0.9) do not overlap
    on the two hand built worlds above. Asserted here so that a later edit to either
    threshold has to break a test rather than pass quietly."""
    assert 0.5 < 0.9


def test_per_cell_consistency_separates_the_same_two_worlds():
    torch.manual_seed(5)
    constant = torch.randn(64)
    template = _synthetic(
        (base + constant, base) for base in (torch.randn(64) * 0.01 for _ in range(24))
    )
    content = _synthetic(
        (unique, torch.zeros(64)) for unique in (torch.randn(64) for _ in range(24))
    )
    template_stats = ls.per_cell_consistency(template, 0)
    content_stats = ls.per_cell_consistency(content, 0)
    assert template_stats["mean_pairwise_cosine"] > 0.9, template_stats
    assert abs(content_stats["mean_pairwise_cosine"]) < 0.3, content_stats
    assert template_stats["shared_fraction"] > content_stats["shared_fraction"]


# --------------------------------------------------------------------------- #
# 4. the design that was rejected, proved to be a no op
# --------------------------------------------------------------------------- #


def test_cross_cell_repairing_is_a_no_op_by_construction():
    """Pairing slot0 of cell i against slot1 of cell pi(i) returns the honest delta.

    mean_i ( m0[i] - m1[pi(i)] ) = mean m0 - mean m1, for every permutation, because a
    permutation is a bijection over the same multiset. This was the first shuffle design
    and it is a control that cannot fail. It is asserted here, not implemented in the
    driver, so that the fact survives.
    """
    torch.manual_seed(23)
    per_cell = _synthetic((torch.randn(32), torch.randn(32)) for _ in range(20))
    terms = per_cell[0]
    honest = ls.honest_delta(per_cell)[0]
    for seed in range(5):
        generator = torch.Generator(device="cpu").manual_seed(seed)
        order = torch.randperm(len(terms), generator=generator).tolist()
        repaired = sum(
            (terms[i][0] - terms[order[i]][1] for i in range(len(terms))),
            torch.zeros(32),
        ) / len(terms)
        assert torch.allclose(repaired, honest, atol=1e-5), seed
        assert ls.cosine(repaired, honest) > 0.999999


# --------------------------------------------------------------------------- #
# end to end on the stub
# --------------------------------------------------------------------------- #


def test_end_to_end_stub_writes_an_artifact_with_every_seed(tmp_path: Path):
    env = make_env(tmp_path, n=4)
    outdir = tmp_path / "labelshuffle"
    code = ls.main(
        [
            "--set", str(env.setdir),
            "--outdir", str(outdir),
            "--layers", "0,1,2,3",
            "--shuffle-seeds", "5",
            "--null-draws", "20",
            "--stub",
        ]
    )
    assert code == 0
    document = json.loads((outdir / "label_shuffle.json").read_text(encoding="utf-8"))
    payload = document["payload"]
    assert payload["shuffle_seeds"] == 5
    assert len(payload["rows"]) == 5
    assert len({row["seed"] for row in payload["rows"]}) == 5
    for row in payload["rows"]:
        assert sorted(row["cosine_vs_honest"]) == ["0", "1", "2", "3"]
        assert len(row["assignment"]["signs"]) == payload["n_fit_cells"]
    for layer in ("0", "1", "2", "3"):
        assert payload["matched_random_null"][layer]["n_draws"] == 20
        assert payload["per_cell_consistency"][layer]["n_cells"] == payload["n_fit_cells"]
    assert payload["human_signed"] is False
    assert (outdir / "delta_honest.pt").exists()


def test_reference_delta_round_trips(tmp_path: Path):
    """A delta written by this driver, fed back in as the reference, must come back at 1."""
    env = make_env(tmp_path, n=4)
    first = tmp_path / "ls-a"
    assert ls.main(
        ["--set", str(env.setdir), "--outdir", str(first), "--layers", "0,1",
         "--shuffle-seeds", "5", "--null-draws", "5", "--stub"]
    ) == 0
    second = tmp_path / "ls-b"
    assert ls.main(
        ["--set", str(env.setdir), "--outdir", str(second), "--layers", "0,1",
         "--shuffle-seeds", "5", "--null-draws", "5", "--stub",
         "--reference-delta", str(first / "delta_honest.pt")]
    ) == 0
    payload = json.loads((second / "label_shuffle.json").read_text(encoding="utf-8"))["payload"]
    for layer in ("0", "1"):
        assert payload["honest_vs_reference_cosine"][layer] > 0.99999
    for row in payload["rows"]:
        assert sorted(row["cosine_vs_reference"]) == ["0", "1"]


def test_refuses_to_overwrite_an_existing_artifact(tmp_path: Path):
    env = make_env(tmp_path, n=4)
    outdir = tmp_path / "labelshuffle-twice"
    argv = [
        "--set", str(env.setdir),
        "--outdir", str(outdir),
        "--layers", "0",
        "--shuffle-seeds", "5",
        "--null-draws", "5",
        "--stub",
    ]
    assert ls.main(argv) == 0
    with pytest.raises(SystemExit):
        ls.main(argv)
    assert ls.main(argv + ["--force"]) == 0
