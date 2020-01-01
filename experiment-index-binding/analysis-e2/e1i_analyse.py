"""E1 replication on Idefics3: directional split, letter-level check, clean accuracy,
dropped-row counts, and a per-layer hash comparison of the fitted delta tensors.

CPU only. Reads banked rows. No model is loaded.
Pre-registration: the legend swap pre-registration
"""
import hashlib
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTB = os.path.join(ROOT, "out", "partB")
RUNS = {
    "swapped": "idefics3-legend-swapped",
    "identity": "idefics3-legend-identity",
}


def load(run):
    path = os.path.join(PARTB, run, "cells.jsonl")
    with open(path, "r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main():
    report = {}
    for legend, run in RUNS.items():
        rows = load(run)
        cells = defaultdict(lambda: {
            "s0_hit": 0, "s0_n": 0, "s1_hit": 0, "s1_n": 0,
            "letter_changed": 0, "letter_n": 0,
            "bad_clean": 0, "bad_patched": 0, "n": 0,
        })
        clean = {}
        legends = set()
        for r in rows:
            legends.add(r.get("legend_id"))
            key = (r["layer"], r["condition"], r["alpha"])
            c = cells[key]
            c["n"] += 1
            cs, ps = r.get("clean_slot"), r.get("patched_slot")
            cl, pl = r.get("clean_label"), r.get("patched_label")
            # letter-level check, independent of the slot mapping
            if cl is None:
                c["bad_clean"] += 1
            else:
                c["letter_n"] += 1
                if pl is None or pl != cl:
                    c["letter_changed"] += 1
            if ps is None:
                c["bad_patched"] += 1
            if cs not in (0, 1):
                continue
            clean[(r["item_id"], r.get("query_scene"), cs, r.get("gt_slot"))] = None
            if cs == 0:
                c["s0_n"] += 1
                c["s0_hit"] += 1 if (ps is not None and ps != cs) else 0
            else:
                c["s1_n"] += 1
                c["s1_hit"] += 1 if (ps is not None and ps != cs) else 0
        # clean accuracy: one clean decision per (item, query_scene) pair
        seen = {}
        for r in rows:
            k = (r["item_id"], r.get("query_scene"))
            if k not in seen:
                seen[k] = (r.get("clean_slot"), r.get("gt_slot"))
        acc_hits = sum(1 for a, b in seen.values() if a is not None and a == b)
        report[legend] = {
            "run": run,
            "n_rows": len(rows),
            "legend_ids": sorted(str(x) for x in legends),
            "clean_accuracy": {"hits": acc_hits, "n": len(seen)},
            "cells": {"|".join(str(x) for x in k): v for k, v in sorted(cells.items())},
        }

    # delta hash comparison
    import torch
    deltas = {}
    for legend, run in RUNS.items():
        d = torch.load(os.path.join(PARTB, run, "delta.pt"), map_location="cpu")
        deltas[legend] = {int(k): v for k, v in d["delta"].items()}
    hashes = {}
    for legend, dd in deltas.items():
        hashes[legend] = {
            str(layer): {
                "sha256": hashlib.sha256(
                    v.to(torch.float32).contiguous().numpy().tobytes()).hexdigest(),
                "norm": float(torch.linalg.vector_norm(v.to(torch.float32))),
            }
            for layer, v in sorted(dd.items())
        }
    equal = {}
    for layer in sorted(deltas["swapped"]):
        a, b = deltas["swapped"][layer], deltas["identity"][layer]
        cos = float(torch.nn.functional.cosine_similarity(
            a.to(torch.float32).flatten(), b.to(torch.float32).flatten(), dim=0))
        equal[str(layer)] = {"torch_equal": bool(torch.equal(a, b)), "cosine": cos}
    report["delta"] = {"hashes": hashes, "comparison": equal}

    out = os.path.join(ROOT, "out", "idefics3-legend")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "e1i_analysis.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1, sort_keys=True)

    # printed tables, read by hand
    print("DELTA COMPARISON")
    for layer, v in report["delta"]["comparison"].items():
        print("  L%s torch_equal=%s cosine=%.6f sha_sw=%s sha_id=%s norm=%.4f/%.4f" % (
            layer, v["torch_equal"], v["cosine"],
            report["delta"]["hashes"]["swapped"][layer]["sha256"][:16],
            report["delta"]["hashes"]["identity"][layer]["sha256"][:16],
            report["delta"]["hashes"]["swapped"][layer]["norm"],
            report["delta"]["hashes"]["identity"][layer]["norm"]))
    for legend in ("identity", "swapped"):
        d = report[legend]
        print()
        print("== %s  (%s)  rows=%d  legend_ids=%s" % (
            legend, d["run"], d["n_rows"], d["legend_ids"]))
        ca = d["clean_accuracy"]
        print("   clean accuracy %d/%d = %.4f" % (
            ca["hits"], ca["n"], ca["hits"] / ca["n"]))
        print("   | layer | cond | alpha | s0->s1 | s1->s0 | letters changed | bad clean | bad patched |")
        for k, c in d["cells"].items():
            layer, cond, alpha = k.split("|")
            print("   | %s | %-6s | %s | %3d/%-3d | %3d/%-3d | %3d/%-3d | %d | %d |" % (
                layer, cond, alpha,
                c["s0_hit"], c["s0_n"], c["s1_hit"], c["s1_n"],
                c["letter_changed"], c["letter_n"], c["bad_clean"], c["bad_patched"]))


if __name__ == "__main__":
    main()
