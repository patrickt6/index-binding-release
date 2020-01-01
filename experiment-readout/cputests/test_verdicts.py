"""Every fixed outcome is reachable, and the thresholds are the ones fixed in advance.

A verdict function that can only ever return one answer is a known defect class for
this kind of decision logic. Each outcome below is constructed from rows that go
through the same ``verdicts.rate`` path a real run uses.
"""

from __future__ import annotations

from typing import Dict, List

import pytest

from readout import verdicts


def rows_for(condition: str, layer: int, alpha: float, flips: List[bool],
             clean_correct: bool = True) -> List[Dict]:
    """One cell per item, flipping or not exactly as asked."""
    out = []
    for index, flipped in enumerate(flips):
        gt = 0
        out.append(
            {
                "item_id": f"it-{index:04d}",
                "condition": condition,
                "layer": layer,
                "alpha": alpha,
                "gt_slot": gt,
                "clean_slot": gt if clean_correct else 1 - gt,
                "patched_slot": (1 - gt) if flipped else gt,
            }
        )
    return out


def build(n: int, par_flips: int, orth_flips: int, full_flips: int = None,
          layer: int = 14, alpha: float = 2.0) -> List[Dict]:
    full_flips = n if full_flips is None else full_flips
    rows: List[Dict] = []
    rows += rows_for("grad_par", layer, alpha, [i < par_flips for i in range(n)])
    rows += rows_for("grad_orth", layer, alpha, [i >= n - orth_flips for i in range(n)])
    rows += rows_for("full", layer, alpha, [i < full_flips for i in range(n)])
    rows += rows_for("matched_random", layer, alpha, [False] * n)
    return rows


def verdict_for(rows, layer=14, alpha=2.0):
    rates = {
        name: verdicts.rate(rows, name, layer, alpha)
        for name in ("full", "grad_par", "grad_orth", "matched_random")
    }
    return verdicts.read_alignment_verdict(
        rates["grad_par"], rates["grad_orth"], rates["full"],
        verdicts.paired_difference_interval(rates["grad_par"], rates["grad_orth"]),
        verdicts.paired_difference_interval(rates["grad_orth"], rates["grad_par"]),
    )


def test_faithful_is_reachable() -> None:
    result = verdict_for(build(30, par_flips=28, orth_flips=2))
    assert result["verdict"] == "FAITHFUL"


def test_illusion_is_reachable() -> None:
    result = verdict_for(build(30, par_flips=2, orth_flips=28))
    assert result["verdict"] == "ILLUSION"


def test_nonspecific_is_reachable() -> None:
    result = verdict_for(build(30, par_flips=28, orth_flips=28))
    assert result["verdict"] == "NONSPECIFIC"


def test_collapsed_is_reachable() -> None:
    result = verdict_for(build(30, par_flips=1, orth_flips=1, full_flips=27))
    assert result["verdict"] == "COLLAPSED"


def test_unverdicted_when_there_is_no_interval() -> None:
    rows = build(1, par_flips=1, orth_flips=0)
    result = verdict_for(rows)
    assert result["verdict"] == "UNVERDICTED"


def test_thresholds_are_the_pre_registered_numbers() -> None:
    assert verdicts.READ_ALIGNMENT_THRESHOLDS == {
        "parallel_low_min": 0.50,
        "par_minus_orth_low_min": 0.25,
        "orthogonal_point_max": 0.30,
        "orth_minus_par_low_min": 0.25,
        "orthogonal_low_min": 0.35,
    }
    assert verdicts.MAGNITUDE_THRESHOLDS == {
        "whitened_low_min": 0.50,
        "whitened_point_min_explained": 0.70,
        "whitened_point_min_partial": 0.30,
        "control_point_max": 0.20,
    }


def _magnitude(n: int, whitened: int, control: int = 0, sham: int = 0,
               raw1: int = 0, raw2: int = None):
    raw2 = n if raw2 is None else raw2
    layer, alpha = 14, 1.0
    rows = []
    rows += rows_for("whitened", layer, alpha, [i < whitened for i in range(n)])
    rows += rows_for("whitened_random", layer, alpha, [i < control for i in range(n)])
    rows += rows_for("whitened_sham", layer, alpha, [i < sham for i in range(n)])
    rows += rows_for("raw", layer, alpha, [i < raw1 for i in range(n)])
    rows += rows_for("raw", layer, 2.0, [i < raw2 for i in range(n)])
    take = lambda name, a: verdicts.rate(rows, name, layer, a)
    return verdicts.magnitude_verdict(
        take("whitened", 1.0), take("raw", 1.0), take("raw", 2.0),
        take("whitened_random", 1.0), take("whitened_sham", 1.0),
    )


def test_magnitude_explained_is_reachable() -> None:
    assert _magnitude(30, whitened=27)["verdict"] == "EXPLAINED"


def test_magnitude_partial_is_reachable() -> None:
    assert _magnitude(30, whitened=12)["verdict"] == "PARTIAL"


def test_magnitude_unexplained_is_reachable() -> None:
    assert _magnitude(30, whitened=2)["verdict"] == "UNEXPLAINED"


def test_a_flipping_control_makes_the_magnitude_arm_uninformative() -> None:
    result = _magnitude(30, whitened=27, control=15)
    assert result["verdict"] == "UNINFORMATIVE"
    result = _magnitude(30, whitened=27, sham=15)
    assert result["verdict"] == "UNINFORMATIVE"


def test_a_missing_control_blocks_the_magnitude_verdict() -> None:
    rows = rows_for("whitened", 14, 1.0, [True] * 30)
    result = verdicts.magnitude_verdict(
        verdicts.rate(rows, "whitened", 14, 1.0), None, None, None, None
    )
    assert result["verdict"] == "UNVERDICTED"


def test_the_denominator_rule_is_the_sibling_package_one() -> None:
    """Items whose clean run was already wrong never enter the denominator."""
    rows = rows_for("grad_par", 14, 2.0, [True] * 10, clean_correct=False)
    rate = verdicts.rate(rows, "grad_par", 14, 2.0)
    assert rate["n_items"] == 0 and rate["point"] is None
