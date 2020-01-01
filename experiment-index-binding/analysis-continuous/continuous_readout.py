"""Continuous readout of the full Part B corpus.

CPU only. Read only over out/partB/*/cells.jsonl, excluding idefics3-legend-*.
Pre registration: the continuous readout pre-registration, Part 1.
No verdict is emitted by this script.
"""

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PARTB = os.path.join(ROOT, "out", "partB")
OUTDIR = os.path.join(ROOT, "out", "continuous")

B = 5000
SEED = 20260819
GRID = 0.125
EXCLUDE_PREFIX = "idefics3-legend-"


# ---------------------------------------------------------------- bootstrap

def bca(values_by_item, stat, rng, b=B):
    """BCa interval for `stat` over a resample of items.

    values_by_item: list of 1-D arrays, one per item.
    stat: callable taking a concatenated array -> float, or None if undefined.
    Returns (point, lo, hi, flag).
    """
    n = len(values_by_item)
    if n == 0:
        return (None, None, None, "empty")
    full = np.concatenate(values_by_item)
    theta = stat(full)
    if theta is None:
        return (None, None, None, "undefined")
    if n < 3:
        return (theta, None, None, "n_items_lt_3")
    if np.all(full == full[0]):
        return (theta, theta, theta, "degenerate_constant")

    idx = rng.integers(0, n, size=(b, n))
    boots = np.empty(b)
    for i in range(b):
        s = stat(np.concatenate([values_by_item[j] for j in idx[i]]))
        boots[i] = np.nan if s is None else s
    boots = boots[~np.isnan(boots)]
    if boots.size < 100:
        return (theta, None, None, "bootstrap_failed")
    if np.all(boots == boots[0]):
        return (theta, float(boots[0]), float(boots[0]), "degenerate_constant")

    # bias correction
    prop = float(np.mean(boots < theta)) + 0.5 * float(np.mean(boots == theta))
    prop = min(max(prop, 1.0 / (2 * boots.size)), 1.0 - 1.0 / (2 * boots.size))
    z0 = _ppf(prop)

    # acceleration by jackknife over items
    jack = []
    for k in range(n):
        s = stat(np.concatenate([values_by_item[j] for j in range(n) if j != k]))
        if s is not None:
            jack.append(s)
    jack = np.asarray(jack, dtype=float)
    jm = jack.mean()
    num = float(np.sum((jm - jack) ** 3))
    den = 6.0 * (float(np.sum((jm - jack) ** 2)) ** 1.5)
    a = num / den if den != 0 else 0.0

    out = []
    for alpha in (0.025, 0.975):
        z = _ppf(alpha)
        adj = z0 + (z0 + z) / (1.0 - a * (z0 + z)) if (1.0 - a * (z0 + z)) != 0 else z0 + z
        p = _cdf(adj)
        p = min(max(p, 0.0), 1.0)
        out.append(float(np.percentile(boots, 100.0 * p)))
    return (theta, out[0], out[1], "ok")


def _cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _ppf(p):
    # Acklam rational approximation, ample precision for interval endpoints.
    if p <= 0.0:
        return -8.0
    if p >= 1.0:
        return 8.0
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    bb = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
          6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    pl, ph = 0.02425, 1 - 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > ph:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((bb[0]*r+bb[1])*r+bb[2])*r+bb[3])*r+bb[4])*r+1)


# ---------------------------------------------------------------- loading

DROPPED = {}


def load_runs():
    runs = {}
    for name in sorted(os.listdir(PARTB)):
        if name.startswith(EXCLUDE_PREFIX):
            continue
        path = os.path.join(PARTB, name, "cells.jsonl")
        if not os.path.exists(path):
            continue
        rows = []
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        keep, dropped = [], 0
        for r in rows:
            if r.get("patched_pref") is None or r.get("patched_slot") is None                or r.get("clean_pref") is None or r.get("clean_slot") is None                or r.get("layer") is None:
                dropped += 1
                continue
            keep.append(r)
        DROPPED[name] = dropped
        if keep:
            runs[name] = keep
    return runs


# ---------------------------------------------------------------- gates

def gates(runs):
    g = {"G1_sign_clean": {}, "G1_sign_patched": {}, "G2_grid": {},
         "legend_ids": {}, "row_counts": {}}
    for run, rows in runs.items():
        ok_c = bad_c = ok_p = bad_p = 0
        vals = set()
        for r in rows:
            cp, cs = r["clean_pref"], r["clean_slot"]
            if (cp > 0 and cs == 0) or (cp < 0 and cs == 1):
                ok_c += 1
            else:
                bad_c += 1
            pp, ps = r["patched_pref"], r["patched_slot"]
            if pp == 0.0:
                pass
            elif (pp > 0 and ps == 0) or (pp < 0 and ps == 1):
                ok_p += 1
            else:
                bad_p += 1
            if abs(pp) < 2.0:
                vals.add(round(pp, 6))
        g["G1_sign_clean"][run] = [ok_c, bad_c]
        g["G1_sign_patched"][run] = [ok_p, bad_p]
        sv = sorted(vals)
        diffs = sorted({round(sv[i + 1] - sv[i], 6) for i in range(len(sv) - 1)}) if len(sv) > 1 else []
        g["G2_grid"][run] = min(diffs) if diffs else None
        g["legend_ids"][run] = sorted({r.get("legend_id") for r in rows})
        g["row_counts"][run] = len(rows)
    return g


# ---------------------------------------------------------------- per cell

def analyse_cell(rows, rng):
    """rows: all rows of one (run, layer, alpha, condition, legend) cell."""
    out = {"n": len(rows)}
    by_slot = {0: [r for r in rows if r["clean_slot"] == 0],
               1: [r for r in rows if r["clean_slot"] == 1]}

    for cs in (0, 1):
        sub = by_slot[cs]
        key = "cs%d" % cs
        if not sub:
            out[key] = {"n": 0}
            continue
        d = np.array([r["patched_pref"] - r["clean_pref"] for r in sub])
        pp = np.array([r["patched_pref"] for r in sub])
        cp = np.array([r["clean_pref"] for r in sub])
        flips = np.array([1.0 if r["patched_slot"] != cs else 0.0 for r in sub])
        ties = int(np.sum(pp == 0.0))
        near = int(np.sum(np.abs(pp) <= GRID + 1e-9))

        items = {}
        for r, dv, fv in zip(sub, d, flips):
            items.setdefault(r["item_id"], []).append((dv, fv))
        d_items = [np.array([x[0] for x in v]) for v in items.values()]
        f_items = [np.array([x[1] for x in v]) for v in items.values()]
        ad_items = [np.abs(a) for a in d_items]

        mean = lambda a: float(np.mean(a)) if a.size else None
        fp, flo, fhi, fflag = bca(f_items, mean, rng)
        mp, mlo, mhi, mflag = bca(d_items, mean, rng)
        ap, alo, ahi, aflag = bca(ad_items, mean, rng)

        out[key] = {
            "n": len(sub),
            "n_items": len(items),
            "flips": int(flips.sum()),
            "flip_rate": float(flips.mean()),
            "flip_bca": [flo, fhi], "flip_flag": fflag,
            "mean_dpref": float(d.mean()),
            "median_dpref": float(np.median(d)),
            "dpref_bca": [mlo, mhi], "dpref_flag": mflag,
            "mean_abs_dpref": float(np.abs(d).mean()),
            "abs_dpref_bca": [alo, ahi], "abs_dpref_flag": aflag,
            "mean_clean_pref": float(cp.mean()),
            "mean_patched_pref": float(pp.mean()),
            "d_absmargin": float(np.abs(pp).mean() - np.abs(cp).mean()),
            "min_abs_patched_pref": float(np.abs(pp).min()),
            "n_within_one_step": near,
            "n_exact_ties": ties,
        }

    # pooled over the whole cell
    dall = np.array([r["patched_pref"] - r["clean_pref"] for r in rows])
    ppall = np.array([r["patched_pref"] for r in rows])
    fall = np.array([1.0 if r["patched_slot"] != r["clean_slot"] else 0.0 for r in rows])
    items = {}
    for r, dv in zip(rows, dall):
        items.setdefault(r["item_id"], []).append(dv)
    ad_items = [np.abs(np.array(v)) for v in items.values()]
    ap, alo, ahi, aflag = bca(ad_items, lambda a: float(np.mean(a)), rng)
    out["pooled"] = {
        "flips": int(fall.sum()), "n": len(rows), "flip_rate": float(fall.mean()),
        "mean_abs_dpref": float(np.abs(dall).mean()),
        "abs_dpref_bca": [alo, ahi], "abs_dpref_flag": aflag,
        "min_abs_patched_pref": float(np.abs(ppall).min()),
        "n_within_one_step": int(np.sum(np.abs(ppall) <= GRID + 1e-9)),
        "n_exact_ties": int(np.sum(ppall == 0.0)),
    }

    # drift / erosion decomposition, only when both strata exist
    c0, c1 = out.get("cs0", {}), out.get("cs1", {})
    if c0.get("n") and c1.get("n"):
        m0, m1 = c0["mean_dpref"], c1["mean_dpref"]
        drift = 0.5 * (m0 + m1)
        erosion = 0.5 * (m1 - m0)
        # BCa over items, resampling each stratum independently on shared indices
        it0, it1 = {}, {}
        for r in by_slot[0]:
            it0.setdefault(r["item_id"], []).append(r["patched_pref"] - r["clean_pref"])
        for r in by_slot[1]:
            it1.setdefault(r["item_id"], []).append(r["patched_pref"] - r["clean_pref"])
        k0 = [np.array(v) for v in it0.values()]
        k1 = [np.array(v) for v in it1.values()]
        n0, n1 = len(k0), len(k1)
        db, eb = [], []
        if n0 >= 3 and n1 >= 3:
            i0 = rng.integers(0, n0, size=(B, n0))
            i1 = rng.integers(0, n1, size=(B, n1))
            for i in range(B):
                a0 = float(np.mean(np.concatenate([k0[j] for j in i0[i]])))
                a1 = float(np.mean(np.concatenate([k1[j] for j in i1[i]])))
                db.append(0.5 * (a0 + a1))
                eb.append(0.5 * (a1 - a0))
        shape = abs(erosion) / (abs(drift) + abs(erosion)) if (abs(drift) + abs(erosion)) > 0 else None
        out["decomp"] = {
            "drift": drift, "erosion": erosion, "shape_erosion_frac": shape,
            "drift_pct": [float(np.percentile(db, 2.5)), float(np.percentile(db, 97.5))] if db else None,
            "erosion_pct": [float(np.percentile(eb, 2.5)), float(np.percentile(eb, 97.5))] if eb else None,
        }
    else:
        out["decomp"] = None
    return out


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    rng = np.random.default_rng(SEED)
    runs = load_runs()
    g = gates(runs)

    results = {}
    total_cells = 0
    for run, rows in runs.items():
        cells = {}
        keys = {}
        for r in rows:
            k = (r["layer"], r["alpha"], r["condition"], r.get("legend_id"))
            keys.setdefault(k, []).append(r)
        for k in sorted(keys, key=lambda t: tuple(str(x) for x in t)):
            cells["|".join(str(x) for x in k)] = analyse_cell(keys[k], rng)
            total_cells += 1
        results[run] = cells
        print("done", run, len(cells), "cells", file=sys.stderr)

    payload = {"gates": g, "n_runs": len(runs), "n_cells": total_cells,
               "n_rows": sum(len(v) for v in runs.values()),
               "bootstrap": {"B": B, "seed": SEED, "unit": "item_id within run"},
               "grid": GRID, "excluded": EXCLUDE_PREFIX,
               "dropped_rows_missing_fields": DROPPED, "cells": results}
    with open(os.path.join(OUTDIR, "continuous.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, sort_keys=True)
    print("rows", payload["n_rows"], "cells", total_cells, "runs", len(runs), file=sys.stderr)


if __name__ == "__main__":
    main()
