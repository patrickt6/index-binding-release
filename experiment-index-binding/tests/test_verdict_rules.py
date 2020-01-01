"""THE VERDICT RULES, SHOWN REFUSING TO PASS ON THE INPUTS THAT SHOULD BLOCK THEM.

Three defects are guarded here, each with the exact input that used to slip through.

* F3. A content flip rate of exactly 0.0 is FALSY. The old code let that falsiness
  turn into ``fraction_of_content_ceiling = None`` and then read ``None`` as
  SATISFYING the ceiling requirement, so a layer whose content patch never flipped,
  or at which the content condition was never run at all, was awarded PASS. The
  second case is the normal state of every stage-1 artifact, so this fired on every
  stage-1 run.
* F4. Every interval resamples ITEMS, never cells. A design effect near 4.5 on these
  stimuli makes a cell-level interval far too narrow.
* F5. The cell is chosen on one half of the items and the effect is estimated on the
  other, so the verdict is not a maximum over roughly 42 cells read off the items
  that chose it.
"""

from __future__ import annotations

from typing import Any, Dict, List

import analyse


def _rows(
    n_items: int,
    condition_flips: Dict[str, List[int]],
    layer: int = 4,
    alpha: float = 1.0,
    content_flips: int = 0,
    with_content: bool = True,
) -> List[Dict[str, Any]]:
    """One cell per item per condition, so item-level and cell-level agree in shape."""
    rows: List[Dict[str, Any]] = []
    for condition, flips in condition_flips.items():
        for index in range(n_items):
            rows.append({
                "item_id": f"item-{index:03d}",
                "condition": condition,
                "layer": layer,
                "alpha": alpha,
                "clean_slot": 0,
                "gt_slot": 0,
                "patched_slot": 1 if flips[index] else 0,
                "clean_margin": 3.0,
            })
    if with_content:
        for index in range(n_items):
            rows.append({
                "item_id": f"item-{index:03d}",
                "condition": "content",
                "layer": layer,
                "alpha": None,
                "clean_slot": 0,
                "gt_slot": 0,
                "patched_slot": 1 if index < content_flips else 0,
                "clean_margin": 3.0,
            })
    return rows


def _saturated(n_items: int = 12, **kwargs) -> List[Dict[str, Any]]:
    """Index flips everywhere, both controls flip nowhere. The PASS-shaped input."""
    return _rows(
        n_items,
        {
            "index": [1] * n_items,
            "random": [0] * n_items,
            "sham": [0] * n_items,
        },
        **kwargs,
    )


def _analyse(rows):
    return analyse.analyse({"rows": rows, "question": "index"})


def test_the_verdict_can_reach_pass_when_the_ceiling_is_measured():
    """The rules must first be able to PASS, or nothing below means anything."""
    out = _analyse(_saturated(content_flips=12))
    hint = out["auto_verdict_hint"]
    assert hint["hint"] == "PASS", hint
    assert hint["ceiling_status"] == "MEASURED"
    assert hint["estimation_half_flip_ci_over_items"]["low"] >= analyse.PASS_FLIP


def test_a_zero_content_ceiling_blocks_the_pass_instead_of_granting_it():
    """F3, leg one. Content patch ran and never flipped: flip rate 0.0, which is falsy."""
    out = _analyse(_saturated(content_flips=0))
    cell = out["comparisons"]["L4|a1.0"]
    assert cell["content_ceiling_flip_rate"] == 0.0
    assert cell["fraction_of_content_ceiling"] is None
    assert cell["ceiling_status"] == "CONTENT PATCH DID NOT FLIP AT THIS LAYER"
    hint = out["auto_verdict_hint"]
    assert hint["hint"] == "UNINFORMATIVE", (
        "a layer whose content patch did not flip was awarded "
        f"{hint['hint']}; the run protocol says UNINFORMATIVE"
    )


def test_a_missing_content_condition_blocks_the_pass_instead_of_granting_it():
    """F3, leg two. THE NORMAL STATE OF EVERY STAGE-1 ARTIFACT."""
    out = _analyse(_saturated(with_content=False))
    cell = out["comparisons"]["L4|a1.0"]
    assert cell["ceiling_status"] == "NOT MEASURED AT THIS LAYER"
    hint = out["auto_verdict_hint"]
    assert hint["hint"] == "UNINFORMATIVE", (
        "a stage-1 artifact, which has no content condition at all, was awarded "
        f"{hint['hint']} with the ceiling term never evaluated"
    )
    assert any("NOT MEASURED" in reason for reason in hint["blocked_by"])


def test_every_reported_effect_carries_an_interval_over_items():
    """F4. bootstrap_ci was imported and never called."""
    out = _analyse(_saturated(content_flips=12))
    cell = out["comparisons"]["L4|a1.0"]
    for key in (
        "index_flip_ci_over_items",
        "index_minus_random_ci_over_items",
        "index_minus_sham_ci_over_items",
    ):
        assert cell[key] is not None, f"{key} is missing"
        assert cell[key]["n_items"] == 12, (
            f"{key} resampled {cell[key]['n_items']} units over 12 items, so it is "
            "not resampling items"
        )


def test_the_interval_and_not_the_point_estimate_decides_the_verdict():
    """A point estimate over the bar whose interval is not. Must not PASS.

    The flips give a point estimate of 0.583, comfortably over PASS_FLIP.
    """
    n = 12
    flips = [1] * 7 + [0] * 5
    rows = _rows(
        n,
        {"index": flips, "random": [0] * n, "sham": [0] * n},
        content_flips=n,
    )
    out = _analyse(rows)
    hint = out["auto_verdict_hint"]
    interval = hint["estimation_half_flip_ci_over_items"]
    assert interval["low"] < analyse.PASS_FLIP
    assert hint["hint"] != "PASS", (
        "a flip rate whose item-level interval includes values below the threshold "
        "was awarded PASS on its point estimate"
    )


def test_a_noise_only_sweep_does_not_produce_a_verdict_from_its_maximum():
    """F5. Forty-two cells of pure coin flips must not manufacture a QUALIFIED.

    Selection and estimation share the items in the old rule, so the argmax of many
    noisy cells is reported at its own inflated value. Splitting the items removes
    the inflation: the winning cell was chosen for its selection-half noise and its
    estimation-half rate is unrelated to it.
    """
    import random

    rng = random.Random(7)
    n = 16
    rows: List[Dict[str, Any]] = []
    for layer in range(0, 28, 2):
        for alpha in (0.5, 1.0, 2.0):
            for condition in ("index", "random", "sham"):
                for index in range(n):
                    rows.append({
                        "item_id": f"item-{index:03d}",
                        "condition": condition,
                        "layer": layer,
                        "alpha": alpha,
                        "clean_slot": 0,
                        "gt_slot": 0,
                        "patched_slot": rng.choice((0, 1)),
                        "clean_margin": 3.0,
                    })
    out = _analyse(rows)
    hint = out["auto_verdict_hint"]
    assert hint["n_cells_searched"] == 42
    assert hint["hint"] in ("FAIL", "UNINFORMATIVE"), (
        f"a sweep of pure noise produced {hint['hint']} at its maximum cell"
    )
    assert hint["n_selection_items"] + hint["n_estimation_items"] == n
    assert set(out["item_split"]["selection_items"]).isdisjoint(
        out["item_split"]["estimation_items"]
    ), "the selection and estimation halves overlap, so selection is not split off"


def test_the_near_tie_gate_measures_the_quantity_its_threshold_is_anchored_to():
    """W8. Exact ties are an order of magnitude rarer than two grid steps."""
    rows = [
        {"condition": "index", "layer": 0, "alpha": 1.0, "item_id": "a",
         "clean_slot": 0, "gt_slot": 0, "patched_slot": 0, "clean_margin": margin}
        for margin in (0.0, 0.05, 0.1, 0.2, 3.0)
    ]
    summary = analyse.near_tie_fraction(rows)
    assert summary["exact_tie_fraction"] == 0.2
    assert summary["near_tie_fraction"] == 0.6, (
        "the near-tie fraction must count margins within 0.125, which is the band the "
        "pre-specified 0.10 threshold was anchored to"
    )
