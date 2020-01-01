"""Continuous readout of the four late Part B runs.

CPU only. Read only over exactly four out/partB/*/cells.jsonl.
Pre registration: the continuous legend pre-registration, Part 1.
No verdict is emitted by this script.

Conventions are inherited verbatim from analysis-continuous/continuous_readout.py,
with one change: the near miss grid is family dependent (0.125 Qwen, 0.03125 Idefics3).
"""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PARTB = os.path.join(ROOT, "out", "partB")
OUTDIR = os.path.join(ROOT, "out", "legend")

sys.path.insert(0, HERE)
from continuous_readout import bca  # noqa: E402  same BCa, same code path

B = 5000
SEED = 20260819

RUNS = {
    "idefics3-legend-identity": {"family": "idefics3", "grid": 0.03125},
    "idefics3-legend-swapped": {"family": "idefics3", "grid": 0.03125},
    "legend-dose-identity": {"family": "qwen2vl", "grid": 0.125},
    "legend-dose-swapped": {"family": "qwen2vl", "grid": 0.125},
}


def load(run):
    path = os.path.join(PARTB, run, "cells.jsonl")
    rows = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def gates(run, rows, declared_grid):
    ok_c = bad_c = ok_p = bad_p = 0
    clean_ties = 0
    clean_tie_items = set()
    vals = set()
    letter_ne = slot_ne = 0
    disagree = 0
    for r in rows:
        cp, cs = r["clean_pref"], r["clean_slot"]
        if cp == 0.0:
            clean_ties += 1
            clean_tie_items.add(r["item_id"])
        elif (cp > 0 and cs == 0) or (cp < 0 and cs == 1):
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
            vals.add(round(pp, 5))
        lchange = r["clean_label"] != r["patched_label"]
        schange = r["clean_slot"] != r["patched_slot"]
        letter_ne += int(lchange)
        slot_ne += int(schange)
        if lchange != schange:
            disagree += 1
    sv = sorted(vals)
    diffs = sorted({round(sv[i + 1] - sv[i], 5) for i in range(len(sv) - 1)}) if len(sv) > 1 else []
    diffs = [d for d in diffs if d > 0]
    grid = min(diffs) if diffs else None
    return {
        "G1_clean_sign_ok_bad": [ok_c, bad_c],
        "G1_clean_exact_ties": clean_ties,
        "G1_clean_tie_items": sorted(clean_tie_items),
        "G1_patched_sign_ok_bad": [ok_p, bad_p],
        "G2_empirical_grid": grid,
        "G2_declared_grid": declared_grid,
        "G2_pass": (grid is not None and abs(grid - declared_grid) < 1e-9),
        "G4_letter_changes": letter_ne,
        "G4_slot_changes": slot_ne,
        "G4_disagreements": disagree,
        "G4_pass": disagree == 0,
        "n_rows": len(rows),
        "legend_ids": sorted({r["legend_id"] for r in rows}),
        "clean_slot_counts_per_cell": None,
    }


def analyse_cell(rows, rng, grid):
    out = {"n": len(rows)}
    by_slot = {0: [r for r in rows if r["clean_slot"] == 0],
               1: [r for r in rows if r["clean_slot"] == 1]}
    mean = lambda a: float(np.mean(a)) if a.size else None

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
        letters = np.array([1.0 if r["clean_label"] != r["patched_label"] else 0.0 for r in sub])

        items = {}
        for r, dv in zip(sub, d):
            items.setdefault(r["item_id"], []).append(dv)
        d_items = [np.array(v) for v in items.values()]
        ad_items = [np.abs(a) for a in d_items]

        _, mlo, mhi, mflag = bca(d_items, mean, rng, b=B)
        _, alo, ahi, aflag = bca(ad_items, mean, rng, b=B)

        out[key] = {
            "n": len(sub),
            "n_items": len(items),
            "flips": int(flips.sum()),
            "flip_rate": float(flips.mean()),
            "letter_changes": int(letters.sum()),
            "clean_labels": sorted({r["clean_label"] for r in sub}),
            "mean_dpref": float(d.mean()),
            "median_dpref": float(np.median(d)),
            "dpref_bca": [mlo, mhi], "dpref_flag": mflag,
            "mean_abs_dpref": float(np.abs(d).mean()),
            "abs_dpref_bca": [alo, ahi], "abs_dpref_flag": aflag,
            "mean_clean_pref": float(cp.mean()),
            "mean_patched_pref": float(pp.mean()),
            "d_absmargin": float(np.abs(pp).mean() - np.abs(cp).mean()),
            "min_abs_patched_pref": float(np.abs(pp).min()),
            "n_within_one_step": int(np.sum(np.abs(pp) <= grid + 1e-9)),
            "n_exact_ties": int(np.sum(pp == 0.0)),
        }

    dall = np.array([r["patched_pref"] - r["clean_pref"] for r in rows])
    ppall = np.array([r["patched_pref"] for r in rows])
    fall = np.array([1.0 if r["patched_slot"] != r["clean_slot"] else 0.0 for r in rows])
    lall = np.array([1.0 if r["clean_label"] != r["patched_label"] else 0.0 for r in rows])
    items = {}
    for r, dv in zip(rows, dall):
        items.setdefault(r["item_id"], []).append(dv)
    ad_items = [np.abs(np.array(v)) for v in items.values()]
    _, alo, ahi, aflag = bca(ad_items, mean, rng, b=B)
    out["pooled"] = {
        "flips": int(fall.sum()), "n": len(rows), "flip_rate": float(fall.mean()),
        "letter_changes": int(lall.sum()),
        "mean_abs_dpref": float(np.abs(dall).mean()),
        "abs_dpref_bca": [alo, ahi], "abs_dpref_flag": aflag,
        "min_abs_patched_pref": float(np.abs(ppall).min()),
        "n_within_one_step": int(np.sum(np.abs(ppall) <= grid + 1e-9)),
        "n_exact_ties": int(np.sum(ppall == 0.0)),
    }

    c0, c1 = out.get("cs0", {}), out.get("cs1", {})
    if c0.get("n") and c1.get("n"):
        m0, m1 = c0["mean_dpref"], c1["mean_dpref"]
        drift = 0.5 * (m0 + m1)
        erosion = 0.5 * (m1 - m0)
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
        denom = abs(drift) + abs(erosion)
        out["decomp"] = {
            "drift": drift, "erosion": erosion,
            "shape_erosion_frac": (abs(erosion) / denom) if denom > 0 else None,
            "drift_pct": [float(np.percentile(db, 2.5)), float(np.percentile(db, 97.5))] if db else None,
            "erosion_pct": [float(np.percentile(eb, 2.5)), float(np.percentile(eb, 97.5))] if eb else None,
            "mean_clean_margin": 0.5 * (abs(c0["mean_clean_pref"]) + abs(c1["mean_clean_pref"])),
        }
    else:
        out["decomp"] = None
    return out


def fmt(x, n=3):
    return "n/a" if x is None else ("%." + str(n) + "f") % x


def iv(pair, n=2):
    if not pair or pair[0] is None:
        return "[n/a]"
    return "[%s, %s]" % (fmt(pair[0], n), fmt(pair[1], n))


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    rng = np.random.default_rng(SEED)
    payload = {"bootstrap": {"B": B, "seed": SEED, "unit": "item_id within run"},
               "runs": {}, "gates": {}}

    for run, meta in RUNS.items():
        rows = load(run)
        payload["gates"][run] = gates(run, rows, meta["grid"])
        keys = {}
        for r in rows:
            keys.setdefault((r["layer"], r["alpha"], r["condition"]), []).append(r)
        cells = {}
        for k in sorted(keys):
            cells["L%d|a%s|%s" % k] = analyse_cell(keys[k], rng, meta["grid"])
        payload["runs"][run] = {"family": meta["family"], "grid": meta["grid"],
                                "n_rows": len(rows), "n_cells": len(cells), "cells": cells}
        print("done", run, len(cells), "cells", file=sys.stderr)

    with open(os.path.join(OUTDIR, "legend.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, sort_keys=True)

    # ---------------- full table
    lines = ["# LEGEND READOUT TABLE, four late runs", "",
             "Generated by `analysis-continuous/legend_readout.py`. No verdict here.",
             "`dpref` is on the fixed slot 0 minus slot 1 axis. Denominators are printed, never assumed.",
             ""]
    lines.append("## Gates\n")
    lines.append("| run | rows | legend | G1 clean ok/bad (clean ties) | G1 patched ok/bad | G2 grid emp/decl | G4 letter/slot/disagree |")
    lines.append("|---|---|---|---|---|---|---|")
    for run, g in payload["gates"].items():
        lines.append("| %s | %d | %s | %d/%d (%d) | %d/%d | %s / %s | %d/%d/%d |" % (
            run, g["n_rows"], ",".join(g["legend_ids"]),
            g["G1_clean_sign_ok_bad"][0], g["G1_clean_sign_ok_bad"][1], g["G1_clean_exact_ties"],
            g["G1_patched_sign_ok_bad"][0], g["G1_patched_sign_ok_bad"][1],
            fmt(g["G2_empirical_grid"], 5), fmt(g["G2_declared_grid"], 5),
            g["G4_letter_changes"], g["G4_slot_changes"], g["G4_disagreements"]))
    lines.append("")

    for run, rd in payload["runs"].items():
        lines.append("## %s (%s, grid %s)\n" % (run, rd["family"], rd["grid"]))
        lines.append("| cell | dir | flips | letter chg | mean dpref [BCa] | mean abs dpref [BCa] | clean to patched | min abs patched | <=1 step | ties | drift [pct] | erosion [pct] | shape | clean margin |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for ck in sorted(rd["cells"], key=lambda s: (int(s.split("|")[0][1:]), float(s.split("|")[1][1:]), s.split("|")[2])):
            c = rd["cells"][ck]
            dec = c["decomp"] or {}
            for cs, lab in ((0, "s0 to s1"), (1, "s1 to s0")):
                s = c["cs%d" % cs]
                if not s.get("n"):
                    continue
                first = cs == 0
                lines.append("| %s | %s | %d/%d | %d/%d | %s %s | %s %s | %s to %s | %s | %d | %d | %s %s | %s %s | %s | %s |" % (
                    ck if first else "", lab,
                    s["flips"], s["n"], s["letter_changes"], s["n"],
                    fmt(s["mean_dpref"]), iv(s["dpref_bca"]),
                    fmt(s["mean_abs_dpref"]), iv(s["abs_dpref_bca"]),
                    fmt(s["mean_clean_pref"], 2), fmt(s["mean_patched_pref"], 2),
                    fmt(s["min_abs_patched_pref"], 5),
                    s["n_within_one_step"], s["n_exact_ties"],
                    fmt(dec.get("drift")) if first else "", iv(dec.get("drift_pct")) if first else "",
                    fmt(dec.get("erosion")) if first else "", iv(dec.get("erosion_pct")) if first else "",
                    fmt(dec.get("shape_erosion_frac")) if first else "",
                    fmt(dec.get("mean_clean_margin"), 2) if first else ""))
        lines.append("")
    with open(os.path.join(OUTDIR, "LEGEND-TABLE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    # ---------------- non inert zeros
    z = ["# ZERO FLIP BUT NON INERT CELLS, four late runs", "",
         "O1: sham and random both 0 flips pooled, mean abs dpref BCa intervals disjoint.",
         "O4: a zero flip cell within one grid step of the boundary, or containing an exact tie.",
         "Grid is family specific: 0.125 Qwen2-VL, 0.03125 Idefics3.", ""]
    tally = {"zero_cells": 0, "o1_fires": 0, "o4_fires": 0, "non_inert_union": 0}
    z.append("| run | cell | pooled flips | sham abs dpref [BCa] | random abs dpref [BCa] | ratio | O1 | O4 detail |")
    z.append("|---|---|---|---|---|---|---|---|")
    for run, rd in payload["runs"].items():
        groups = {}
        for ck, c in rd["cells"].items():
            layer, alpha, cond = ck.split("|")
            groups.setdefault((layer, alpha), {})[cond] = c
        for (layer, alpha), byc in sorted(groups.items()):
            for cond, c in sorted(byc.items()):
                if c["pooled"]["flips"] != 0:
                    continue
                tally["zero_cells"] += 1
                o4 = []
                if c["pooled"]["min_abs_patched_pref"] <= rd["grid"] + 1e-9:
                    o4.append("min |patched| %s <= one step" % fmt(c["pooled"]["min_abs_patched_pref"], 5))
                if c["pooled"]["n_exact_ties"]:
                    o4.append("%d exact ties" % c["pooled"]["n_exact_ties"])
                o1 = ""
                ratio = ""
                sh, rn = byc.get("sham"), byc.get("random")
                if cond == "sham" and sh and rn and sh["pooled"]["flips"] == 0 and rn["pooled"]["flips"] == 0:
                    a, b = sh["pooled"]["abs_dpref_bca"], rn["pooled"]["abs_dpref_bca"]
                    if a[0] is not None and b[0] is not None:
                        disjoint = a[0] > b[1] or b[0] > a[1]
                        o1 = "FIRES" if disjoint else "no"
                        if disjoint:
                            tally["o1_fires"] += 1
                        rr = sh["pooled"]["mean_abs_dpref"] / rn["pooled"]["mean_abs_dpref"] if rn["pooled"]["mean_abs_dpref"] else None
                        ratio = fmt(rr, 2)
                if o4:
                    tally["o4_fires"] += 1
                if o4 or o1 == "FIRES":
                    tally["non_inert_union"] += 1
                z.append("| %s | %s %s %s | 0/%d | %s | %s | %s | %s | %s |" % (
                    run, layer, alpha, cond, c["pooled"]["n"],
                    (fmt(sh["pooled"]["mean_abs_dpref"]) + " " + iv(sh["pooled"]["abs_dpref_bca"])) if (cond == "sham" and sh) else "",
                    (fmt(rn["pooled"]["mean_abs_dpref"]) + " " + iv(rn["pooled"]["abs_dpref_bca"])) if (cond == "sham" and rn) else "",
                    ratio, o1, "; ".join(o4)))
    z.append("")
    z.append("Tally over these four runs: %s" % json.dumps(tally))
    with open(os.path.join(OUTDIR, "NON-INERT-ZEROS-LEGEND.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(z))
    print(json.dumps(tally), file=sys.stderr)


if __name__ == "__main__":
    main()
