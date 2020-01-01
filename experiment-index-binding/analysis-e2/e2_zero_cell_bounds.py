"""Supplement to E2. For every cell direction whose observed count is exactly zero,
the BCa bootstrap interval degenerates to [0, 0], which is a plug-in artifact and not
evidence. This script attaches the exact one sided 97.5 percent Clopper Pearson upper
bound, 1 - 0.025**(1/n), at trial level and at item level, so the PASS threshold of 0.02
can be checked against something that can actually fail.

CPU only. Reads only the E2 JSON artifact.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "out", "directional")
SRC = os.path.join(OUTDIR, "directional_split.json")
DST = os.path.join(OUTDIR, "zero_cell_bounds.json")


def upper(n):
    return None if n <= 0 else 1.0 - 0.025 ** (1.0 / n)


def main():
    d = json.load(open(SRC, encoding="utf-8"))
    rows = []
    for run in sorted(d["runs"]):
        for c in d["runs"][run]["cells"]:
            for k in ("s0_to_s1", "s1_to_s0"):
                r = c[k]
                if r["n"] and r["hits"] == 0:
                    rows.append({
                        "run": run, "layer": c["layer"], "condition": c["condition"],
                        "alpha": c["alpha"], "direction": k,
                        "n_trials": r["n"], "n_items": r["n_items"],
                        "bca_ci": [r["ci_lo"], r["ci_hi"]],
                        "exact_upper_trial_level": upper(r["n"]),
                        "exact_upper_item_level": upper(r["n_items"]),
                        "excludes_above_0.02_trial_level": (upper(r["n"]) or 1.0) <= 0.02,
                        "excludes_above_0.02_item_level": (upper(r["n_items"]) or 1.0) <= 0.02,
                    })
    out = {
        "note": ("BCa on an all zero direction returns [0, 0] by construction. That interval "
                 "cannot fail and must not be read as excluding anything. The exact binomial "
                 "upper bound below is the statistic that can fail."),
        "formula": "one sided 97.5 percent upper bound for 0 successes in n = 1 - 0.025**(1/n)",
        "n_zero_directions": len(rows),
        "n_passing_0.02_at_trial_level": sum(1 for r in rows if r["excludes_above_0.02_trial_level"]),
        "n_passing_0.02_at_item_level": sum(1 for r in rows if r["excludes_above_0.02_item_level"]),
        "rows": rows,
    }
    json.dump(out, open(DST, "w", encoding="utf-8"), indent=1)
    print("zero directions:", len(rows),
          "pass 0.02 trial-level:", out["n_passing_0.02_at_trial_level"],
          "pass 0.02 item-level:", out["n_passing_0.02_at_item_level"])
    ns = sorted({r["n_trials"] for r in rows})
    for n in ns:
        print("  n_trials=%d -> exact upper %.4f" % (n, upper(n)))


if __name__ == "__main__":
    main()
