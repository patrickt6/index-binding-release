r"""THE RANK K NECESSITY TEST. Cut a WIDER hole and ask whether behaviour finally moves.

    python run_rankk_removal.py ^
        --set ..\experiment-index-binding\out\sets\distinct-60-fresh-2026-08-18 ^
        --delta-in ..\experiment-index-binding\out\partB\main\delta.pt ^
        --grads-in out\gradient-per-cell\grads.pt ^
        --outdir out\rank-k-read-subspace --layers 12 --ks 1,2,4,8,16,32,48 --scale 1.0

The rank one removal (``run_necessity.py``, ``out/necessity-main``) found the
fitted exchange direction READ but NOT NEEDED: zero of 1296 answers changed while the
correct answer lost 0.746 log units of margin at layer 12. Two readings survived it and
the rank one run could not separate them. Either the pathway is redundant, or a rank one
hole is simply too small a hole. This driver cuts holes of dimension k.

The subspace is ANCHORED on the fitted direction and NESTED: row 0 is delta normalised,
rows 1 to k-1 are the top right singular directions of the per cell gradient matrix after
the anchor is projected out. So k = 1 IS the rank one removal, and S_1 subset S_2 subset ...

THE MATCHED RANDOM SUBSPACE AT EQUAL K IS MANDATORY AND IS RUN AT EVERY K. Removing 16
arbitrary directions from a residual stream removes real energy on its own, so a drop at
k = 16 without that arm beside it proves nothing whatsoever.

EVERY K THAT RUNS IS REPORTED. There is no best-k selection anywhere in this file.

THE PRINTED VERDICT IS A HINT. Read the per condition table.
"""

from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from readout import exchange, rig, subspaces
from idxbind import hooks as hooks_mod
from idxbind.artifacts import write_artifact

import run_necessity as nec

BOOTSTRAP_SEED = nec.BOOTSTRAP_SEED


def margins_by_item(rows, condition, layer, alpha) -> Dict[str, float]:
    """Per item MEAN signed margin toward the correct slot. The resampling unit is the item."""
    per_item: Dict[str, List[float]] = defaultdict(list)
    for row in rows:
        if row.get("condition") != condition:
            continue
        if int(row["layer"]) != int(layer) or float(row["alpha"]) != float(alpha):
            continue
        value = nec._signed_margin(
            row.get("patched_slot"), row.get("gt_slot"), row.get("patched_margin")
        )
        if value is not None:
            per_item[row["item_id"]].append(value)
    return {k: sum(v) / len(v) for k, v in sorted(per_item.items())}


def clean_margins_by_item(rows) -> Dict[str, float]:
    """The same for the intact run, deduplicated over the conditions that repeat each cell."""
    seen: Dict[Any, float] = {}
    for row in rows:
        key = nec._cell_id(row)
        if key in seen:
            continue
        value = nec._signed_margin(
            row.get("clean_slot"), row.get("gt_slot"), row.get("clean_margin")
        )
        if value is not None:
            seen[key] = value
    per_item: Dict[str, List[float]] = defaultdict(list)
    for key, value in seen.items():
        per_item[key[0]].append(value)
    return {k: sum(v) / len(v) for k, v in sorted(per_item.items())}


def rankk_verdict(clean_minus_delta, random_minus_delta) -> Dict[str, Any]:
    """The pre-registered reading, on ACCURACY. A HINT ONLY.

    PASS requires accuracy under delta subspace removal to sit below BOTH the intact
    baseline and the matched random subspace of the same k, with both paired BCa
    intervals excluding zero on the low side.
    """
    lows = {
        "clean_minus_delta": nec._low(clean_minus_delta),
        "random_minus_delta": nec._low(random_minus_delta),
    }
    if lows["clean_minus_delta"] is None or lows["random_minus_delta"] is None:
        return {"verdict": "UNVERDICTED", "reason": "an interval is missing", "lows": lows}
    if lows["clean_minus_delta"] > 0.0 and lows["random_minus_delta"] > 0.0:
        return {
            "verdict": "PASS_NECESSARY",
            "reason": "below intact and below the matched random subspace of equal k",
            "lows": lows,
        }
    if lows["clean_minus_delta"] > 0.0:
        return {
            "verdict": "NONSPECIFIC",
            "reason": "accuracy drops but the matched random subspace hurts as much",
            "lows": lows,
        }
    return {
        "verdict": "FAIL_NOT_NECESSARY",
        "reason": "accuracy holds under removal at this k",
        "lows": lows,
    }


def build_bases(delta, per_cell, layers, ks) -> Dict[int, Dict[int, Dict[str, Any]]]:
    """One anchored basis per layer per k. A k the data cannot support is a REFUSAL."""
    out: Dict[int, Dict[int, Dict[str, Any]]] = {}
    for layer in layers:
        out[layer] = {}
        for k in ks:
            try:
                out[layer][k] = subspaces.anchored_subspace(delta[layer], per_cell[layer], k)
            except subspaces.SubspaceError as exc:
                raise SystemExit(
                    f"the rank {k} subspace at layer {layer} could not be built: {exc}\n"
                    "Refusing to run a silently narrower subspace under a wider label."
                )
    return out


def diagnostics(runner, cells, bases, layers, ks, scale, seed_base, n_cells) -> List[Dict[str, Any]]:
    """Did the removal LAND? One instrumented forward per arm per k per layer per cell.

    Reported: the component along the removed subspace before and after, and the fraction
    of the span's total activation energy the removal deleted. A removal that does not
    land is not evidence of anything, and the rank one run reported exactly these numbers.
    """
    out: List[Dict[str, Any]] = []
    for item, prepared in cells[:n_cells]:
        _inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
        for layer in layers:
            for k in ks:
                basis = bases[layer][k]["basis"]
                seed = exchange._seed_for(
                    seed_base, item.item_id, layer, scale, f"remove_random_k{k}"
                )
                arms = {
                    "delta_subspace": basis,
                    "random_subspace": hooks_mod.matched_random_subspace(basis, seed),
                }
                for arm, B in arms.items():
                    record: Dict[str, Any] = {}
                    with hooks_mod.patch_project_out_subspace(
                        runner.model, layer, spans, B, float(scale), record=record
                    ):
                        runner.score(prepared.prompt_text, prepared.images, prepared.labels)
                    for index, entry in enumerate(record.get("spans", [])):
                        out.append(
                            {
                                "item_id": item.item_id,
                                "layer": int(layer),
                                "k": int(k),
                                "arm": arm,
                                "span_index": index,
                                "scale": float(scale),
                                **entry,
                            }
                        )
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="The rank k necessity test: subspace removal")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--delta-in", required=True)
    ap.add_argument("--grads-in", required=True)
    ap.add_argument("--readout", default=None)
    ap.add_argument("--layers", default="12")
    ap.add_argument(
        "--ks",
        default="1,2,4,8,16,32,48",
        help="the full sweep. Every k listed runs and every k that runs is reported.",
    )
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--diag-cells", type=int, default=2)
    ap.add_argument("--canvas", type=int, default=448)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rig.refuse_overwrite(outdir / "rankk.json", args.force)

    layers = nec.parse_ints(args.layers)
    ks = nec.parse_ints(args.ks)
    if len(set(ks)) != len(ks):
        raise SystemExit(f"repeated k in {ks}; a k that ran twice would be reported twice")
    scale = float(args.scale)
    fit_ids, test_ids, split, items = rig.load_split(setdir, limit_test=args.limit_test)

    loaded = torch.load(args.delta_in, map_location="cpu", weights_only=False)
    delta = {int(k): v.float() for k, v in loaded["delta"].items()}
    delta_provenance = dict(loaded["provenance"])
    if delta_provenance.get("fit_ids"):
        rig.assert_disjoint(delta_provenance["fit_ids"], test_ids)

    grads = torch.load(args.grads_in, map_location="cpu", weights_only=False)
    readout = args.readout or grads.get("primary_readout")
    if readout not in grads["per_cell"]:
        raise SystemExit(
            f"grads.pt has no read-out {readout!r}; it has {sorted(grads['per_cell'])}"
        )
    per_cell = {int(k): v.float() for k, v in grads["per_cell"][readout].items()}
    if grads.get("fit_ids"):
        rig.assert_disjoint(grads["fit_ids"], test_ids)
    missing = [l for l in layers if l not in per_cell or l not in delta]
    if missing:
        raise SystemExit(f"no delta or no per cell gradients at layers {missing}")

    bases = build_bases(delta, per_cell, layers, ks)

    conditions: List[exchange.Condition] = []
    for k in ks:
        conditions.append(
            exchange.Condition(
                f"remove_delta_k{k}",
                {l: bases[l][k]["basis"] for l in layers},
                "project_out_subspace",
            )
        )
        conditions.append(
            exchange.Condition(
                f"remove_random_k{k}",
                {l: bases[l][k]["basis"] for l in layers},
                "project_out_subspace",
                randomise=True,
            )
        )

    built = rig.build_runner(args.canvas, args.stub, args.seed, args.model)
    runner = built["runner"]
    hidden = rig.hidden_size(runner.model)
    for layer in layers:
        if int(delta[layer].shape[-1]) != hidden:
            raise SystemExit(
                f"delta at layer {layer} has width {delta[layer].shape[-1]} but the "
                f"residual stream is {hidden} wide"
            )

    cells = exchange.test_cells([items[i] for i in test_ids], setdir, args.question, args.legend)

    started = time.time()
    diag = diagnostics(runner, cells, bases, layers, ks, scale, args.seed, args.diag_cells)
    (outdir / "removal_landed.json").write_text(
        json.dumps(diag, indent=2, sort_keys=True), encoding="utf-8"
    )

    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        rows = exchange.run_conditions(
            runner, cells, conditions, layers, [scale], args.question, args.seed, handle
        )
    finally:
        handle.close()

    clean_acc = nec._rate_block(nec.clean_accuracy_by_item(rows), "intact")
    clean_mar = nec._rate_block(clean_margins_by_item(rows), "intact")
    results: Dict[str, Any] = {}
    for layer in layers:
        for k in ks:
            dname, rname = f"remove_delta_k{k}", f"remove_random_k{k}"
            acc = {
                n: nec._rate_block(nec.accuracy_by_item(rows, n, layer, scale), n)
                for n in (dname, rname)
            }
            mar = {
                n: nec._rate_block(margins_by_item(rows, n, layer, scale), n)
                for n in (dname, rname)
            }
            clean_minus_delta = nec._paired(clean_acc, acc[dname])
            clean_minus_random = nec._paired(clean_acc, acc[rname])
            random_minus_delta = nec._paired(acc[rname], acc[dname])
            results[f"L{layer}|k{k}"] = {
                "layer": layer,
                "k": k,
                "scale": scale,
                "subspace": {
                    x: bases[layer][k][x]
                    for x in (
                        "k",
                        "n_fit_cells",
                        "max_k",
                        "smallest_used_singular_value",
                        "gradient_energy_fraction_captured",
                        "anchor_norm",
                    )
                },
                "accuracy": {"intact": clean_acc, **acc},
                "clean_minus_delta": clean_minus_delta,
                "clean_minus_random": clean_minus_random,
                "random_minus_delta": random_minus_delta,
                "margin_by_item": {"intact": clean_mar, **mar},
                "margin_clean_minus_delta": nec._paired(clean_mar, mar[dname]),
                "margin_clean_minus_random": nec._paired(clean_mar, mar[rname]),
                "margin_random_minus_delta": nec._paired(mar[rname], mar[dname]),
                "margin_distribution": {
                    "intact": nec._summary(nec.clean_margins(rows)),
                    **{
                        n: nec._summary(nec.margins_for(rows, n, layer, scale))
                        for n in (dname, rname)
                    },
                },
                "label_counts": {
                    n: {
                        "slot0": sum(
                            1
                            for r in rows
                            if r["condition"] == n
                            and int(r["layer"]) == layer
                            and r["patched_slot"] == 0
                        ),
                        "slot1": sum(
                            1
                            for r in rows
                            if r["condition"] == n
                            and int(r["layer"]) == layer
                            and r["patched_slot"] == 1
                        ),
                    }
                    for n in (dname, rname)
                },
                "n_cells": {
                    n: sum(
                        1 for r in rows if r["condition"] == n and int(r["layer"]) == layer
                    )
                    for n in (dname, rname)
                },
                "answers_changed": {
                    n: sum(
                        1
                        for r in rows
                        if r["condition"] == n
                        and int(r["layer"]) == layer
                        and r["patched_slot"] != r["clean_slot"]
                    )
                    for n in (dname, rname)
                },
                "verdict": rankk_verdict(clean_minus_delta, random_minus_delta),
            }

    payload = {
        "experiment": "rank k necessity by subspace removal",
        "extends": "out/necessity-main (rank one removal)",
        "model": built["stamp"],
        "layers": layers,
        "ks": ks,
        "scale": scale,
        "question": args.question,
        "legend": args.legend,
        "conditions": [c.name for c in conditions],
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "fit_test_disjoint": sorted(set(fit_ids) & set(test_ids)) == [],
        "delta_provenance": delta_provenance,
        "grads_provenance": {
            "file": str(args.grads_in),
            "readout": readout,
            "fit_ids": grads.get("fit_ids"),
        },
        "subspace_build": {
            str(l): {
                str(k): {x: v for x, v in bases[l][k].items() if x != "basis"} for k in ks
            }
            for l in layers
        },
        "removal_landed": diag,
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "results": results,
        "rows": rows,
        "note": (
            "THE AUTO VERDICT IS A HINT. Read the per condition table, including the label "
            "counts: a collapse to one label on a balanced design is a response bias and "
            "not a competence loss. The random arm is a matched DIMENSION control; "
            "projection removal is invariant to the scale of a basis row."
        ),
    }
    write_artifact(
        outdir / "rankk.json",
        payload,
        config={
            "setdir": str(setdir),
            "layers": layers,
            "ks": ks,
            "scale": scale,
            "delta_in": str(args.delta_in),
            "grads_in": str(args.grads_in),
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "random_control_seed_base": args.seed},
    )

    print(f"rows: {len(rows)}  artifact: {outdir / 'rankk.json'}")
    print(
        f"  intact accuracy = {clean_acc['point']} over {clean_acc['n_items']} items"
        f"  intact mean margin = {clean_mar['point']:.4f}"
    )
    for key, block in results.items():
        k = block["k"]
        d, r = f"remove_delta_k{k}", f"remove_random_k{k}"
        acc = block["accuracy"]
        print(
            f"  {key:>10}  acc delta={acc[d]['point']:.3f} random={acc[r]['point']:.3f}"
            f"  margin delta={block['margin_by_item'][d]['point']:.4f}"
            f" random={block['margin_by_item'][r]['point']:.4f}"
            f"  changed={block['answers_changed'][d]}/{block['n_cells'][d]}"
            f"  -> {block['verdict']['verdict']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
