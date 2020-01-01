"""E2: directional split of the Part B flip rate, with BCa intervals over items.

CPU only. Re-analysis of existing rows. No model is loaded.

Pre-registration: the directional split pre-registration
"""
import json
import os
import glob
import math
import random

import numpy as np
from collections import defaultdict

B_RESAMPLES = 10000
SEED = 20260819
ALPHA_CI = 0.05

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTB = os.path.join(ROOT, "out", "partB")
OUTDIR = os.path.join(ROOT, "out", "directional")


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p):
    # Acklam's inverse normal CDF approximation
    if p <= 0.0:
        return -float("inf")
    if p >= 1.0:
        return float("inf")
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow = 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > 1 - plow:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
                ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / \
           (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def rate_from_clusters(clusters):
    """clusters: list of (hits, n) per item. Returns pooled rate or None."""
    h = sum(c[0] for c in clusters)
    n = sum(c[1] for c in clusters)
    if n == 0:
        return None
    return h / n


def bca_interval(clusters, rng):
    """BCa CI for the pooled rate, resampling whole items (clusters)."""
    k = len(clusters)
    theta = rate_from_clusters(clusters)
    if theta is None or k < 2:
        return None, None, theta
    h = np.array([c[0] for c in clusters], dtype=np.float64)
    n = np.array([c[1] for c in clusters], dtype=np.float64)
    idx = rng.integers(0, k, size=(B_RESAMPLES, k))
    hs = h[idx].sum(axis=1)
    ns = n[idx].sum(axis=1)
    ok = ns > 0
    boots = np.sort(hs[ok] / ns[ok])
    nb = boots.size
    if nb == 0:
        return None, None, theta
    # bias correction
    n_less = int(np.count_nonzero(boots < theta))
    n_eq = int(np.count_nonzero(boots == theta))
    prop = (n_less + 0.5 * n_eq) / nb
    prop = min(max(prop, 1.0 / (2 * nb)), 1.0 - 1.0 / (2 * nb))
    z0 = norm_ppf(prop)
    # acceleration via jackknife over items
    H, N = h.sum(), n.sum()
    jn = N - n
    keep = jn > 0
    if int(np.count_nonzero(keep)) < 2:
        return None, None, theta
    jack = (H - h)[keep] / jn[keep]
    jm = jack.mean()
    num = float(((jm - jack) ** 3).sum())
    den = 6.0 * float(((jm - jack) ** 2).sum()) ** 1.5
    a = num / den if den != 0 else 0.0
    zl = norm_ppf(ALPHA_CI / 2.0)
    zu = norm_ppf(1.0 - ALPHA_CI / 2.0)

    def adj(z):
        d = 1.0 - a * (z0 + z)
        if d == 0:
            return None
        return norm_cdf(z0 + (z0 + z) / d)

    a1, a2 = adj(zl), adj(zu)
    if a1 is None or a2 is None:
        return None, None, theta
    lo = float(boots[min(nb - 1, max(0, int(math.floor(a1 * nb))))])
    hi = float(boots[min(nb - 1, max(0, int(math.ceil(a2 * nb)) - 1))])
    return lo, hi, theta


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    runs = sorted(glob.glob(os.path.join(PARTB, "*", "cells.jsonl")))
    out = {
        "generated": "[redacted for release]",
        "analysis": "E2 directional split",
        "bootstrap": {"resamples": B_RESAMPLES, "seed": SEED, "type": "BCa",
                      "resample_unit": "item_id", "ci": 0.95},
        "runs": {},
    }
    for path in runs:
        run = os.path.basename(os.path.dirname(path))
        cells = defaultdict(lambda: {"s0": defaultdict(lambda: [0, 0]),
                                     "s1": defaultdict(lambda: [0, 0]),
                                     "all": defaultdict(lambda: [0, 0]),
                                     "legends": set(), "questions": set(),
                                     "bad": 0})
        nrows = 0
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                nrows += 1
                cs, ps = r.get("clean_slot"), r.get("patched_slot")
                key = (r.get("layer"), r.get("condition"), r.get("alpha"))
                c = cells[key]
                c["legends"].add(r.get("legend_id"))
                c["questions"].add(r.get("question"))
                if cs not in (0, 1):
                    c["bad"] += 1
                    continue
                item = r.get("item_id")
                flipped = 1 if (ps is not None and ps != cs) else 0
                c["all"][item][0] += flipped
                c["all"][item][1] += 1
                side = "s0" if cs == 0 else "s1"
                hit = 1 if (ps is not None and ps != cs) else 0
                c[side][item][0] += hit
                c[side][item][1] += 1
        rng = np.random.default_rng(SEED)
        run_cells = []
        for key in sorted(cells.keys(), key=lambda k: (k[0] if k[0] is not None else -1,
                                                       str(k[1]),
                                                       k[2] if k[2] is not None else -1)):
            layer, cond, alpha = key
            c = cells[key]
            rec = {"layer": layer, "condition": cond, "alpha": alpha,
                   "legend_ids": sorted(str(x) for x in c["legends"]),
                   "questions": sorted(str(x) for x in c["questions"]),
                   "unparsed_clean_slot": c["bad"]}
            for side, label in (("s0", "s0_to_s1"), ("s1", "s1_to_s0"), ("all", "pooled")):
                clusters = [tuple(v) for v in c[side].values()]
                hits = sum(x[0] for x in clusters)
                n = sum(x[1] for x in clusters)
                lo, hi, th = bca_interval(clusters, rng)
                rec[label] = {"rate": th, "hits": hits, "n": n,
                              "n_items": len(clusters), "ci_lo": lo, "ci_hi": hi}
            if rec["s0_to_s1"]["rate"] is not None and rec["s1_to_s0"]["rate"] is not None:
                rec["asymmetry"] = rec["s0_to_s1"]["rate"] - rec["s1_to_s0"]["rate"]
            else:
                rec["asymmetry"] = None
            run_cells.append(rec)
        out["runs"][run] = {"n_rows": nrows, "cells": run_cells}
        print("done", run, nrows, len(run_cells))

    with open(os.path.join(OUTDIR, "directional_split.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)

    def fmt(x, nd=3):
        return "n/a" if x is None else ("%." + str(nd) + "f") % x

    lines = ["# E2 directional split, per condition table", "",
             "Bootstrap: BCa, %d resamples, seed %d, resampled over item_id, 95 percent."
             % (B_RESAMPLES, SEED),
             "Rates are keyed on clean_slot and patched_slot. asym = s0to1 minus s1to0.", ""]
    for run in sorted(out["runs"]):
        d = out["runs"][run]
        lines.append("## %s  (%d rows)" % (run, d["n_rows"]))
        lines.append("")
        lines.append("| layer | cond | alpha | s0to1 [CI] | n0/items | s1to0 [CI] | n1/items | pooled [CI] | asym |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for c in d["cells"]:
            lines.append("| %s | %s | %s | %s [%s, %s] | %d/%d | %s [%s, %s] | %d/%d | %s [%s, %s] | %s |" % (
                c["layer"], c["condition"], c["alpha"],
                fmt(c["s0_to_s1"]["rate"]), fmt(c["s0_to_s1"]["ci_lo"]), fmt(c["s0_to_s1"]["ci_hi"]),
                c["s0_to_s1"]["n"], c["s0_to_s1"]["n_items"],
                fmt(c["s1_to_s0"]["rate"]), fmt(c["s1_to_s0"]["ci_lo"]), fmt(c["s1_to_s0"]["ci_hi"]),
                c["s1_to_s0"]["n"], c["s1_to_s0"]["n_items"],
                fmt(c["pooled"]["rate"]), fmt(c["pooled"]["ci_lo"]), fmt(c["pooled"]["ci_hi"]),
                fmt(c["asymmetry"])))
        lines.append("")
    with open(os.path.join(OUTDIR, "DIRECTIONAL-TABLE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("wrote", OUTDIR)


if __name__ == "__main__":
    main()
