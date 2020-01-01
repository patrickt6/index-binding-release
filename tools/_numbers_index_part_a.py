"""Re-run every load behind index-partA.md (main.tex lines 1-233).

    set CUDA_VISIBLE_DEVICES=
    set HF_HUB_OFFLINE=1
    python loads-partA.py

CPU only. No model is loaded. Every raw artifact is opened through
idxbind.artifacts.load_artifact, which verifies the payload hash on load.
"""

import csv
import json
import os
import sys
from collections import Counter, defaultdict

REL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(REL, "experiment-index-binding")
sys.path.insert(0, IDX)
from idxbind.artifacts import load_artifact  # noqa: E402

BANK = os.path.join(IDX, "out", "banked-reads")
LADDER_COLLAPSE = [21, 26, 32, 40, 50, 60, 75, 90]


def say(label, value):
    print("%-74s %s" % (label, value))


def read(name):
    with open(os.path.join(BANK, name), encoding="utf-8") as fh:
        return json.load(fh)


def conds(doc):
    return [c for a in doc["artifacts"] for c in a["conditions"]]


print("=" * 110)
print("BLOCK 1  READ-G7.json  collapse ladder, Qwen2.5-VL-3B, 6 cells x 17 doses")
print("=" * 110)
g7 = read("READ-G7.json")
say("gates.gate2_constant_answer_gate  (paper 0.85)", g7["gates"]["gate2_constant_answer_gate"])
say("gates.gate1_mass_gate             (paper 0.90)", g7["gates"]["gate1_mass_gate"])
say("gates.expected_items              (paper 36)", g7["gates"]["expected_items"])
say("gates.expected_rows               (paper 72)", g7["gates"]["expected_rows"])
say("condition_count                   (paper 102 per arm, two arms)", g7["condition_count"])

c7 = conds(g7)
for variant in ("real", "C4_random"):
    sub = [c for c in c7 if c["variant"] == variant]
    say("G7 %s  n conditions                       (paper 102)" % variant, len(sub))
    say("G7 %s  gate2_constant_answer true count   (paper 43 / 0)" % variant,
        sum(1 for c in sub if c["gate2_constant_answer"]))
    say("G7 %s  conditions at non-zero alpha       (paper 96)" % variant,
        sum(1 for c in sub if c["alpha"] != 0.0))
    mass = [c["mean_on_label_mass_derived"] for c in sub]
    say("G7 %s  min / max mean_on_label_mass" % variant,
        "%.6f / %.6f" % (min(mass), max(mass)))

print("-- per cell mean of mean_on_label_mass, real arm (paper: every cell at least 0.9960)")
for a in g7["artifacts"]:
    m = [c["mean_on_label_mass_derived"] for c in a["conditions"] if c["variant"] == "real"]
    say("  %s  cell mean / cell min" % a["artifact"], "%.6f / %.6f" % (sum(m) / len(m), min(m)))

print("-- onset by cell and sign, letter_share at or above 0.85, dose = |alpha| * ||d||")
onsets = {}
for a in g7["artifacts"]:
    for sign, keep in (("negative", lambda x: x < 0), ("positive", lambda x: x > 0)):
        hit = [c for c in a["conditions"]
               if c["variant"] == "real" and keep(c["alpha"]) and c["letter_share"] >= 0.85]
        val = min((round(c["realised_dose"]) for c in hit), default=None)
        onsets[(a["artifact"], sign)] = val
        say("  %s %s" % (a["artifact"], sign), val)

print("-- rung gap between the two signs per cell (paper says one to two)")
for a in g7["artifacts"]:
    n = onsets[(a["artifact"], "negative")]
    p = onsets[(a["artifact"], "positive")]
    say("  %s  neg %s pos %s  gap in rungs" % (a["artifact"], n, p),
        abs(LADDER_COLLAPSE.index(n) - LADDER_COLLAPSE.index(p)))

print("-- figure 1: layer 29, effective dose 90")
for a in g7["artifacts"]:
    if "L29" not in a["artifact"]:
        continue
    for c in a["conditions"]:
        if abs(c["realised_dose"] - 90) < 0.5:
            say("  %s %s alpha %+.5f  letter_share / accuracy / n_rows / n_items"
                % (a["artifact"], c["variant"], c["alpha"]),
                "%.4f / %.4f / %d / %d" % (c["letter_share"], c["accuracy"],
                                           c["n_rows"], c["n_items"]))

print()
print("=" * 110)
print("BLOCK 2  provenance/summary.csv  onset, derived independently of the banked read")
print("=" * 110)
with open(os.path.join(IDX, "out", "provenance", "summary.csv"), encoding="utf-8") as fh:
    srows = list(csv.DictReader(fh))
for r in srows:
    if "/g7/" in r["artifact_path"] and r["alpha_sign"] != "zero":
        say("  %s %s %s" % (r["artifact_path"], r["arm"], r["real_or_control"]),
            "%s onset=%s" % (r["alpha_sign"], r["collapse_onset_effective_dose_DERIVED"]))

print()
print("=" * 110)
print("BLOCK 3  READ-G1.json  sub-saturation ladder, 11 cells x 17 doses")
print("=" * 110)
g1 = read("READ-G1.json")
say("dose_ladder (paper 1.5 to 21)", g1["dose_ladder"])
say("n cells (paper eleven)", len(g1["artifacts"]))
c1 = conds(g1)
for variant in ("real", "C4_random"):
    sub = [c for c in c1 if c["variant"] == variant]
    dep = [c for c in sub if abs(c["letter_share"] - 0.5) > 1e-9]
    say("G1 %s  n conditions (paper 187)" % variant, len(sub))
    say("G1 %s  conditions departing from letter share 0.5000 (paper 15 / 0)" % variant, len(dep))
    say("G1 %s  max letter_share (paper 0.5278)" % variant,
        "%.4f" % max(c["letter_share"] for c in sub))
    say("G1 %s  min accuracy (paper 0.9722)" % variant,
        "%.4f" % min(c["accuracy"] for c in sub))
    say("G1 %s  gate2 true count" % variant, sum(1 for c in sub if c["gate2_constant_answer"]))
b2 = [c for a in g1["artifacts"] if "B2-" in a["artifact"]
      for c in a["conditions"] if c["variant"] == "real"]
say("G1 off-target arm B2, real, n conditions (paper 51)", len(b2))
say("G1 off-target arm B2, real, departures (paper 0)",
    sum(1 for c in b2 if abs(c["letter_share"] - 0.5) > 1e-9))
say("letter share 0.5278 expressed as a row count out of 72", round(0.5278 * 72))
say("baseline letter share 0.5000 as a row count out of 72", round(0.5 * 72))

print()
print("=" * 110)
print("BLOCK 4  READ-G4C.json  second stimulus set, B1 arm, onset agreement")
print("=" * 110)
g4c = read("READ-G4C.json")
say("stimulus set g4c ran on (provenance argv)",
    load_artifact(os.path.join(IDX, "out", "g4c", "B1-L27", "contrastive.json"))
    ["provenance"]["argv"][2])
for a in g4c["artifacts"]:
    for sign, keep in (("negative", lambda x: x < 0), ("positive", lambda x: x > 0)):
        hit = [c for c in a["conditions"]
               if c["variant"] == "real" and keep(c["alpha"]) and c["letter_share"] >= 0.85]
        say("  %s %s onset" % (a["artifact"], sign),
            min((round(c["realised_dose"]) for c in hit), default=None))
print("compare against the G7 B1 onsets printed in block 1: gap must be at most one rung")

print()
print("=" * 110)
print("BLOCK 5  READ-G2.json  cosine-matched control, sub-saturation regime")
print("=" * 110)
g2 = read("READ-G2.json")
for a in g2["artifacts"]:
    for variant in ("real", "C4_random", "C6_cosmatched"):
        sub = [c for c in a["conditions"] if c["variant"] == variant]
        dep = [c for c in sub if abs(c["letter_share"] - 0.5) > 1e-9]
        say("  %s %s  doses departing from 0.5000" % (a["artifact"], variant), len(dep))
        for c in sorted(dep, key=lambda c: c["alpha"]):
            say("     alpha %+.5f dose %.1f  letter_share / accuracy"
                % (c["alpha"], c["realised_dose"]),
                "%.4f / %.4f" % (c["letter_share"], c["accuracy"]))
say("G2 conditions reaching the constant-answer gate (paper none)",
    sum(1 for c in conds(g2) if c["gate2_constant_answer"]))

print()
print("=" * 110)
print("BLOCK 6  cosines, payload.geometry.cosines")
print("=" * 110)
norms = load_artifact(os.path.join(IDX, "out", "g1-norms", "contrastive.json"))["payload"]
say("armA_vs_armB1 at L29 (paper 0.9902)",
    norms["geometry"]["cosines"]["armA_vs_armB1"]["29"])
say("armAletter_vs_armA at L29 (paper 0.94)",
    norms["geometry"]["cosines"]["armAletter_vs_armA"]["29"])
say("armAletter_vs_armA at L31 (paper 0.96)",
    norms["geometry"]["cosines"]["armAletter_vs_armA"]["31"])
g2l17 = load_artifact(os.path.join(IDX, "out", "g2", "7B-L17-Aid", "contrastive.json"))["payload"]
say("7B armAletter_vs_armA at L17 (paper 0.34)",
    g2l17["geometry"]["cosines"]["armAletter_vs_armA"]["17"])

print()
print("=" * 110)
print("BLOCK 7  direction norms by layer, Qwen2.5-VL-3B")
print("=" * 110)
nc = load_artifact(os.path.join(IDX, "out", "q25vl3b-normcheck", "contrastive.json"))["payload"]
for arm in ("A_identity", "B1"):
    say("  ||d|| by layer, %s" % arm,
        {k: round(v, 2) for k, v in sorted(nc["directions_l2"][arm].items(),
                                           key=lambda kv: int(kv[0]))})

print()
print("=" * 110)
print("BLOCK 8  necessity, experiment-readout/out/necessity-main")
print("=" * 110)
with open(os.path.join(REL, "experiment-readout", "out", "necessity-main",
                       "necessity.json"), encoding="utf-8") as fh:
    nec = json.load(fh)["payload"]
say("n_rows (paper 1,296)", nec["n_rows"])
for key in ("L10|s1.0", "L12|s1.0", "L14|s1.0"):
    m = nec["results"][key]["margins"]
    say("  %s intact mean margin (paper 6.2257)" % key, "%.6f" % m["intact"]["mean"])
    say("  %s intact minus remove_delta (paper 0.1745 / 0.7457 / 0.6094)" % key,
        "%.6f" % (m["intact"]["mean"] - m["remove_delta"]["mean"]))
    say("  %s intact minus remove_random (paper 0.0043 at L12)" % key,
        "%.6f" % (m["intact"]["mean"] - m["remove_random"]["mean"]))
mL12 = nec["results"]["L12|s1.0"]["margins"]
say("largest removal cost as a fraction of the mean margin (paper 0.1198)",
    "%.6f" % ((mL12["intact"]["mean"] - mL12["remove_delta"]["mean"]) / mL12["intact"]["mean"]))

with open(os.path.join(REL, "experiment-readout", "out", "necessity-main",
                       "cells.jsonl"), encoding="utf-8") as fh:
    cells = [json.loads(line) for line in fh]
say("cells.jsonl row count (paper 1,296)", len(cells))
say("answers changed by removal (paper none)",
    sum(1 for r in cells if r["clean_label"] != r["patched_label"]))
say("min clean_margin over all cells (paper 4.0)",
    "%.6f" % min(r["clean_margin"] for r in cells))
say("max single item removal cost (paper 3.5)",
    "%.6f" % max(r["clean_margin"] - r["patched_margin"] for r in cells))

print()
print("=" * 110)
print("BLOCK 9  sham and legend arms, out/analysis/legend/legend.json")
print("=" * 110)
with open(os.path.join(IDX, "out", "analysis", "legend", "legend.json"), encoding="utf-8") as fh:
    leg = json.load(fh)
for run in ("legend-dose-identity", "legend-dose-swapped"):
    r = leg["runs"][run]
    say("%s n_rows (three arms, 864 each)" % run, r["n_rows"])
    rows = defaultdict(int)
    land = defaultdict(Counter)
    for cell, body in r["cells"].items():
        arm = cell.split("|")[2]
        for side in ("cs0", "cs1"):
            v = body[side]
            rows[arm] += v["n"]
            other = "B" if v["clean_labels"] == ["A"] else "A"
            land[arm][other] += v["letter_changes"]
    for arm in sorted(rows):
        total = sum(land[arm].values())
        share = "%.4f" % (max(land[arm].values()) / total) if total else "n/a"
        say("  %s %s  rows / answer changes / landing letters / modal share"
            % (run, arm), "%d / %d / %s / %s" % (rows[arm], total, dict(land[arm]), share))
say("norm-matched random rows over both legends (paper 1728)", 864 * 2)

print()
print("=" * 110)
print("BLOCK 10  the legend-swap stimulus set, out/sets/distinct-60/split.json")
print("=" * 110)
with open(os.path.join(IDX, "out", "sets", "distinct-60", "split.json"), encoding="utf-8") as fh:
    split = json.load(fh)
say("canvas (paper 448)", split["canvas"])
say("n_items (paper 60)", split["n_items"])
say("seed (paper 20260816)", split["seed"])
say("fit items (paper 24)", len(split["fit_ids"]))
say("test items (paper 36)", len(split["test_ids"]))
setroot = os.path.join(IDX, "out", "sets")
say("canvas of every set present in the bundle (paper also wants 224)", sorted({
    json.load(open(os.path.join(setroot, d, "split.json"), encoding="utf-8"))["canvas"]
    for d in os.listdir(setroot)
    if os.path.isfile(os.path.join(setroot, d, "split.json"))}))
say("out/sets directories present", sorted(
    d for d in os.listdir(setroot) if os.path.isdir(os.path.join(setroot, d))))

print()
print("done")
