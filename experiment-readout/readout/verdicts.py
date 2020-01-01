"""The readings, as code, so no number is judged by prose.

Every threshold in this module is fixed in advance of any run and was written before
any number from this package existed. The functions here are what the drivers call
and what ``cputests/test_verdicts.py`` drives, so there is one implementation of each
reading and it can be made to return every one of its outcomes.

THE AUTO VERDICT IS A HINT AND NEVER THE ANSWER. It requires a human read of the per
condition table to override it: an automated verdict has been wrong on data like this
before, so each returned dict carries the full table it was computed from rather than
just the label.

Every rate carries an item clustered BCa interval from ``idxbind.stats`` by way of
``analyse.item_flip_rates`` and ``analyse.interval``. Nothing in this file computes an
interval itself and Fisher over cells is never the primary.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from . import _paths  # noqa: F401
import analyse as idx_analyse

__all__ = [
    "BOOTSTRAP_SEED",
    "READ_ALIGNMENT_THRESHOLDS",
    "MAGNITUDE_THRESHOLDS",
    "rate",
    "paired_difference_interval",
    "read_alignment_verdict",
    "magnitude_verdict",
]

BOOTSTRAP_SEED = 20260816

#: Thresholds for the read-alignment reading. Fixed before any run and never tuned to
#: the results.
#:
#: ``parallel_low_min``: the read-aligned component must itself flip, on the interval
#: lower bound. ``par_minus_orth_low_min``: it must also beat the orthogonal component
#: by this much, paired over items, on the interval lower bound. ``orthogonal_point_max``:
#: the orthogonal component must collapse to at or below this point estimate; 0.30 is
#: the ratio 13.5/46.7 = 0.289 that arXiv 2311.17030 measured for its illusory
#: direction, rounded up, and applied to the point estimate of the orthogonal arm
#: rather than to a ratio so it is readable directly off the table. ``orth_minus_par_low_min``
#: and ``orthogonal_low_min`` give the mirror-image reading.
READ_ALIGNMENT_THRESHOLDS: Dict[str, float] = {
    "parallel_low_min": 0.50,
    "par_minus_orth_low_min": 0.25,
    "orthogonal_point_max": 0.30,
    "orth_minus_par_low_min": 0.25,
    "orthogonal_low_min": 0.35,
}

#: Thresholds for the magnitude reading. Fixed before any run and never tuned to the
#: results.
#:
#: A whitened direction at alpha 1.0 counts as comparable to the raw direction at
#: alpha 2.0 if its interval lower bound clears ``whitened_low_min`` and its point
#: estimate is within reach of the raw alpha-2.0 point (``whitened_point_min_explained``,
#: ``whitened_point_min_partial``). ``control_point_max`` bounds the controls that rule
#: out a whitened flip being explained by nothing more than a bigger perturbation.
MAGNITUDE_THRESHOLDS: Dict[str, float] = {
    "whitened_low_min": 0.50,
    "whitened_point_min_explained": 0.70,
    "whitened_point_min_partial": 0.30,
    "control_point_max": 0.20,
}


def rate(
    rows: Sequence[Dict[str, Any]],
    condition: str,
    layer: int,
    alpha: float,
    only_items: Optional[Sequence[str]] = None,
    seed: int = BOOTSTRAP_SEED,
) -> Dict[str, Any]:
    """Item clustered flip rate at one cell, with a BCa interval over items.

    ``analyse.item_flip_rates`` applies the fixed denominator rule, that a
    cell enters only if its clean run chose the ground truth slot, and returns one
    value per ITEM. ``analyse.interval`` bootstraps over those values. Both are the
    sibling package's, not copies.
    """
    cell = f"L{layer}|a{alpha}"
    per_item = idx_analyse.item_flip_rates(
        rows, condition, cell, only_items=only_items
    )
    values = [per_item[key] for key in sorted(per_item)]
    interval = idx_analyse.interval(values, seed=seed) if len(values) >= 2 else None
    return {
        "condition": condition,
        "cell": cell,
        "n_items": len(values),
        "point": (sum(values) / len(values)) if values else None,
        "interval": interval,
        "per_item": {key: per_item[key] for key in sorted(per_item)},
    }


def paired_difference_interval(
    left: Dict[str, Any], right: Dict[str, Any], seed: int = BOOTSTRAP_SEED
) -> Dict[str, Any]:
    """Interval on the per item difference of two rates, over items present in both.

    Paired, because the two arms are run on the same items and an unpaired difference
    would throw away the pairing and widen the interval for no reason.
    """
    differences = idx_analyse.paired_difference(left["per_item"], right["per_item"])
    interval = idx_analyse.interval(differences, seed=seed) if len(differences) >= 2 else None
    return {
        "left": left["condition"],
        "right": right["condition"],
        "n_paired_items": len(differences),
        "point": (sum(differences) / len(differences)) if differences else None,
        "interval": interval,
        "differences": differences,
    }


def _low(entry: Optional[Dict[str, Any]]) -> Optional[float]:
    if not entry:
        return None
    interval = entry.get("interval")
    if not interval:
        return None
    return float(interval["low"])


def read_alignment_verdict(
    parallel: Dict[str, Any],
    orthogonal: Dict[str, Any],
    full: Optional[Dict[str, Any]] = None,
    par_minus_orth: Optional[Dict[str, Any]] = None,
    orth_minus_par: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """BUILD ONE's reading. Five outcomes, all of them fixed before any run.

    * FAITHFUL: the flip survives on the read aligned component and collapses on the
      orthogonal one. The direction is a variable the model reads.
    * ILLUSION: the flip survives on the orthogonal component. This is the dormant
      pathway of 2311.17030 and THE ARM DIES.
    * NONSPECIFIC: both components flip. The effect tracks the perturbation magnitude
      rather than either direction, and the rank-1 localisation claim is not supported.
    * COLLAPSED: neither component flips although the undecomposed direction does. The
      effect needs the whole vector, the decomposition itself destroyed it, and the
      test returns no information about faithfulness.
    * UNVERDICTED: an interval is missing. A point estimate with no sampling
      distribution never carries a verdict.
    """
    t = READ_ALIGNMENT_THRESHOLDS
    par_low, orth_low = _low(parallel), _low(orthogonal)
    par_point = parallel.get("point")
    orth_point = orthogonal.get("point")
    table = {
        "parallel": parallel,
        "orthogonal": orthogonal,
        "full": full,
        "par_minus_orth": par_minus_orth,
        "orth_minus_par": orth_minus_par,
        "thresholds": dict(t),
    }
    if par_low is None or orth_low is None:
        return {
            "verdict": "UNVERDICTED",
            "reason": "at least one arm has no item level interval",
            "table": table,
        }
    par_survives = par_low >= t["parallel_low_min"]
    orth_survives = orth_low >= t["orthogonal_low_min"]
    orth_collapsed = (orth_point is not None) and (orth_point <= t["orthogonal_point_max"])
    beats_orth = (
        par_minus_orth is not None
        and _low(par_minus_orth) is not None
        and _low(par_minus_orth) >= t["par_minus_orth_low_min"]
    )
    beats_par = (
        orth_minus_par is not None
        and _low(orth_minus_par) is not None
        and _low(orth_minus_par) >= t["orth_minus_par_low_min"]
    )

    if par_survives and orth_collapsed and beats_orth:
        verdict, reason = "FAITHFUL", (
            "the read aligned component flips with an interval lower bound at or above "
            f"{t['parallel_low_min']}, the orthogonal component sits at or below "
            f"{t['orthogonal_point_max']}, and the paired difference clears "
            f"{t['par_minus_orth_low_min']}"
        )
    elif orth_survives and beats_par:
        verdict, reason = "ILLUSION", (
            "the flip survives on the component the read-out does NOT read from. This "
            "is the dormant pathway signature of 2311.17030 and the arm dies."
        )
    elif par_survives and orth_survives:
        verdict, reason = "NONSPECIFIC", (
            "both components flip at matched norm, so the effect follows the "
            "perturbation magnitude and not either direction"
        )
    elif (par_point is not None and par_point <= t["orthogonal_point_max"]) and orth_collapsed:
        verdict, reason = "COLLAPSED", (
            "neither component reproduces the effect at matched norm. The "
            "decomposition destroyed it and this test returns no information about "
            "faithfulness."
        )
    else:
        verdict, reason = "UNRESOLVED", (
            "the arms fall between the pre-registered bars. Reported as unresolved and "
            "never as support."
        )
    return {"verdict": verdict, "reason": reason, "table": table}


def magnitude_verdict(
    whitened_alpha1: Dict[str, Any],
    raw_alpha1: Optional[Dict[str, Any]],
    raw_alpha2: Optional[Dict[str, Any]],
    whitened_random_alpha1: Optional[Dict[str, Any]] = None,
    whitened_sham_alpha1: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """BUILD TWO's reading. Four outcomes, all fixed before any run.

    The two controls come first. A whitened direction is a ROTATION of the raw one at
    the same norm, and a rotation can find a more damaging direction as easily as a
    more faithful one. If a matched random direction at the whitened norm, or the same
    slot sham with the whitened direction, also flips, then what whitening bought is
    perturbation efficacy and not slot exchange, and the result is UNINFORMATIVE rather
    than an explanation.
    """
    t = MAGNITUDE_THRESHOLDS
    table = {
        "whitened_alpha1": whitened_alpha1,
        "raw_alpha1": raw_alpha1,
        "raw_alpha2": raw_alpha2,
        "whitened_random_alpha1": whitened_random_alpha1,
        "whitened_sham_alpha1": whitened_sham_alpha1,
        "thresholds": dict(t),
    }
    low = _low(whitened_alpha1)
    point = whitened_alpha1.get("point")
    if low is None or point is None:
        return {
            "verdict": "UNVERDICTED",
            "reason": "the whitened arm has no item level interval",
            "table": table,
        }
    for name, control in (
        ("matched random at the whitened norm", whitened_random_alpha1),
        ("same slot sham with the whitened direction", whitened_sham_alpha1),
    ):
        if control is None:
            return {
                "verdict": "UNVERDICTED",
                "reason": f"the control '{name}' was not run, so a whitened flip cannot "
                          "be distinguished from a more damaging perturbation",
                "table": table,
            }
        if control.get("point") is not None and control["point"] > t["control_point_max"]:
            return {
                "verdict": "UNINFORMATIVE",
                "reason": f"the control '{name}' flips at {control['point']:.4g}, above "
                          f"{t['control_point_max']}. Whitening bought perturbation "
                          "efficacy, not slot exchange.",
                "table": table,
            }
    if low >= t["whitened_low_min"] and point >= t["whitened_point_min_explained"]:
        verdict, reason = "EXPLAINED", (
            "the whitened direction at magnitude 1.0 flips at a rate comparable to the "
            "raw direction at 2.0, so the magnitude anomaly is within class covariance "
            "and the write up says so"
        )
    elif point >= t["whitened_point_min_partial"]:
        verdict, reason = "PARTIAL", (
            "whitening moves the magnitude 1.0 flip rate well off the floor but does "
            "not reach the raw alpha 2.0 rate. Within class covariance is part of the "
            "story and the remainder stays unexplained."
        )
    else:
        verdict, reason = "UNEXPLAINED", (
            "whitening does not recover the effect at magnitude 1.0. The anomaly "
            "remains unexplained and must be reported as such."
        )
    return {"verdict": verdict, "reason": reason, "table": table}
