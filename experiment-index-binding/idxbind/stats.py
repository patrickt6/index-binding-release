"""The small amount of statistics this experiment needs. No scipy.

Two rules, not negotiable here.

* THE RESAMPLING UNIT IS THE ITEM, never the cell. Cells within an item are
  dependent, with a measured design effect near 4.5 on these stimuli, so a
  cell-level interval is far too narrow to be trusted.
* AN INTERVAL THAT CONTAINS ITS OWN NULL IS A NULL. The point estimate is never the
  verdict.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence

__all__ = ["BootstrapCI", "bootstrap_ci", "fisher_exact_2x2", "wilson_interval"]


@dataclass(frozen=True)
class BootstrapCI:
    point: float
    low: float
    high: float
    method: str
    n_items: int
    n_resamples: int
    seed: int
    alpha: float

    def contains(self, value: float) -> bool:
        return self.low <= value <= self.high

    def as_dict(self) -> Dict[str, float]:
        return {
            "point": self.point,
            "low": self.low,
            "high": self.high,
            "method": self.method,
            "n_items": self.n_items,
            "n_resamples": self.n_resamples,
            "seed": self.seed,
            "alpha": self.alpha,
        }


def _percentile(sorted_values: Sequence[float], q: float) -> float:
    if not sorted_values:
        raise ValueError("no values")
    if len(sorted_values) == 1:
        return sorted_values[0]
    position = q * (len(sorted_values) - 1)
    low = int(math.floor(position))
    high = int(math.ceil(position))
    if low == high:
        return sorted_values[low]
    weight = position - low
    return sorted_values[low] * (1 - weight) + sorted_values[high] * weight


def _normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _normal_ppf(p: float) -> float:
    """Inverse normal CDF via Acklam's rational approximation.

    Accurate to about 1.15e-9, which is far more precision than an interval endpoint
    needs.
    """
    if not 0.0 < p < 1.0:
        raise ValueError(f"p must be in (0, 1), got {p}")
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
                ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / \
           (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def bootstrap_ci(
    values: Sequence[float],
    statistic: Callable[[Sequence[float]], float] = lambda x: sum(x) / len(x),
    n_resamples: int = 10000,
    alpha: float = 0.05,
    seed: int = 20260816,
    method: str = "bca",
) -> BootstrapCI:
    """Bootstrap interval over ITEMS. BCa where the acceleration is finite."""
    values = list(values)
    if len(values) < 2:
        raise ValueError(f"need at least 2 items to bootstrap, got {len(values)}")
    rng = random.Random(seed)
    n = len(values)
    point = float(statistic(values))
    boots = []
    for _ in range(n_resamples):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        boots.append(float(statistic(sample)))
    boots.sort()
    used = "percentile"
    lo_q, hi_q = alpha / 2.0, 1.0 - alpha / 2.0

    if method == "bca":
        n_less = sum(1 for value in boots if value < point)
        proportion = n_less / len(boots)
        if 0.0 < proportion < 1.0:
            z0 = _normal_ppf(proportion)
            jack = []
            for i in range(n):
                subset = values[:i] + values[i + 1:]
                jack.append(float(statistic(subset)))
            jack_mean = sum(jack) / n
            num = sum((jack_mean - value) ** 3 for value in jack)
            den = 6.0 * (sum((jack_mean - value) ** 2 for value in jack) ** 1.5)
            if den != 0.0 and math.isfinite(num / den):
                acceleration = num / den
                z_lo, z_hi = _normal_ppf(alpha / 2.0), _normal_ppf(1 - alpha / 2.0)

                def adjust(z: float) -> float:
                    return _normal_cdf(z0 + (z0 + z) / (1 - acceleration * (z0 + z)))

                candidate_lo, candidate_hi = adjust(z_lo), adjust(z_hi)
                if 0.0 < candidate_lo < candidate_hi < 1.0:
                    lo_q, hi_q = candidate_lo, candidate_hi
                    used = "bca"
    return BootstrapCI(
        point=point,
        low=_percentile(boots, lo_q),
        high=_percentile(boots, hi_q),
        method=used,
        n_items=n,
        n_resamples=n_resamples,
        seed=seed,
        alpha=alpha,
    )


def wilson_interval(successes: int, n: int, z: float = 1.959963985) -> Dict[str, float]:
    """Wilson score interval, for a quick per-cell sanity bound. Not the headline."""
    if n == 0:
        return {"point": float("nan"), "low": float("nan"), "high": float("nan")}
    p = successes / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return {"point": p, "low": max(0.0, centre - half), "high": min(1.0, centre + half)}


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for the table ``[[a, b], [c, d]]``.

    Used for index versus matched-random at a single cell. Exact, integer
    arithmetic, no scipy.
    """
    from math import comb

    row1, row2 = a + b, c + d
    col1 = a + c
    total = a + b + c + d
    if total == 0:
        return 1.0

    def probability(x: int) -> float:
        return comb(row1, x) * comb(row2, col1 - x) / comb(total, col1)

    observed = probability(a)
    lo = max(0, col1 - row2)
    hi = min(row1, col1)
    tolerance = observed * (1 + 1e-9)
    return float(min(1.0, sum(
        probability(x) for x in range(lo, hi + 1) if probability(x) <= tolerance
    )))
