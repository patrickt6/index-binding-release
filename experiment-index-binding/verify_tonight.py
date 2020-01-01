"""Check every number reported in prose against the raw artifacts.

Run this yourself. It trusts nothing that was written in prose. It reads the per cell
rows, recomputes each number from scratch, and compares it to the CLAIM that was made.
Any mismatch prints FAIL and the script exits non zero.

    python verify_tonight.py

CPU only. Loads no model. Starts no GPU job. Downloads nothing.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# Every claim made in prose, written here as an expectation.
# (artifact, layer, alpha, condition, expected flips, expected eligible)
CLAIMS = [
    # The original headline cell, from the older run.
    ("main", 14, 2.0, "index", 126, 144),
    ("main", 14, 2.0, "sham", 24, 144),
    ("main", 14, 2.0, "random", 0, 144),
    # The dose sweep that killed layer 14.
    ("dose-sweep", 14, 1.5, "index", 49, 144),
    ("dose-sweep", 14, 2.5, "index", 131, 144),
    ("dose-sweep", 14, 3.0, "index", 76, 144),
    ("dose-sweep", 14, 3.0, "sham", 72, 144),
    ("dose-sweep", 12, 3.0, "index", 126, 144),
    ("dose-sweep", 12, 3.0, "sham", 8, 144),
    # The pre-registered layer 12 confirmation on a fresh set.
    ("l12-prereg", 12, 2.0, "index", 108, 144),
    ("l12-prereg", 12, 2.5, "index", 114, 144),
    ("l12-prereg", 12, 3.0, "index", 123, 144),
    ("l12-prereg", 14, 3.0, "index", 75, 144),
    ("l12-prereg", 14, 3.0, "sham", 72, 144),
]

# The fourth design cell should be zero everywhere it was run.
FOURTH_CELL_DIRS = ["r1-random-sham", "r3-random-sham"]

# The seed contamination claim.
SEED_CLAIMS = [
    ("distinct-60", "distinct-60-seed-b", 59, 60),
    ("distinct-60", "distinct-60-seed-c", 58, 60),
    ("distinct-60", "distinct-60-fresh-2026-08-18", 0, 60),
]


def rows(run):
    path = os.path.join(OUT, "partB", run, "cells.jsonl")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def eligible(row):
    return row["clean_slot"] == row["gt_slot"]


def flipped(row):
    return eligible(row) and row["patched_label"] != row["clean_label"]


def count(data, layer, alpha, condition):
    sel = [
        r for r in data
        if r["layer"] == layer
        and abs(r["alpha"] - alpha) < 1e-9
        and r["condition"] == condition
    ]
    return sum(1 for r in sel if flipped(r)), sum(1 for r in sel if eligible(r))


def seeds(set_name):
    path = os.path.join(OUT, "sets", set_name, "manifest.jsonl")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as handle:
        return {json.loads(line)["seed"] for line in handle}


def main():
    failures = 0
    checks = 0
    missing = []

    print("=" * 78)
    print("PER CELL CLAIMS, recomputed from the raw rows")
    print("=" * 78)
    for run, layer, alpha, cond, want_f, want_n in CLAIMS:
        data = rows(run)
        if data is None:
            missing.append(run)
            print(f"  SKIP  {run} L{layer} a{alpha} {cond}: artifact not on this machine")
            continue
        got_f, got_n = count(data, layer, alpha, cond)
        checks += 1
        ok = (got_f, got_n) == (want_f, want_n)
        if not ok:
            failures += 1
        rate = got_f / got_n if got_n else float("nan")
        print(
            f"  {'PASS' if ok else 'FAIL'}  {run} L{layer} a{alpha} {cond:6s}"
            f" claimed {want_f}/{want_n}  measured {got_f}/{got_n} = {rate:.4f}"
        )

    print()
    print("=" * 78)
    print("FOURTH DESIGN CELL, random vector with sham signs, claimed 0 everywhere")
    print("=" * 78)
    for run in FOURTH_CELL_DIRS:
        data = rows(run)
        if data is None:
            missing.append(run)
            print(f"  SKIP  {run}: artifact not on this machine")
            continue
        total_f = sum(1 for r in data if flipped(r))
        total_n = sum(1 for r in data if eligible(r))
        checks += 1
        ok = total_f == 0
        if not ok:
            failures += 1
        print(f"  {'PASS' if ok else 'FAIL'}  {run}: {total_f} flips over {total_n} eligible rows")

    print()
    print("=" * 78)
    print("SEED CONTAMINATION, per item seed overlap between stimulus sets")
    print("=" * 78)
    for a_name, b_name, want_shared, want_total in SEED_CLAIMS:
        a, b = seeds(a_name), seeds(b_name)
        if a is None or b is None:
            missing.append(b_name if b is None else a_name)
            print(f"  SKIP  {a_name} vs {b_name}: manifest not on this machine")
            continue
        shared = len(a & b)
        checks += 1
        ok = shared == want_shared and len(a) == want_total
        if not ok:
            failures += 1
        print(
            f"  {'PASS' if ok else 'FAIL'}  {a_name} vs {b_name}:"
            f" claimed {want_shared} of {want_total} shared, measured {shared} of {len(a)}"
        )

    print()
    print("=" * 78)
    if missing:
        print(f"NOTE: {len(set(missing))} artifact(s) not found on this machine, listed as SKIP above.")
    print(f"{checks} checks run, {checks - failures} passed, {failures} failed")
    if failures:
        print("RESULT: FAIL. At least one reported number does not match the artifacts.")
        return 1
    print("RESULT: PASS. Every reported number matches the artifacts it was drawn from.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
