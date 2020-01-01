r"""BUILD ONE, STEP 3. The decisive part: re-run the exchange with each component alone.

    python run_decompose.py ^
        --set ..\experiment-index-binding\out\sets\distinct-60 ^
        --delta-in ..\experiment-index-binding\out\partB\<run-name>\delta.pt ^
        --vgrad-in out\grad\<name>\vgrad.pt ^
        --outdir out\decompose\<name> --layers 8,10,12,14 --alphas 2.0

``delta[L]`` is split into its component along ``v_grad[L]`` and the orthogonal rest,
BOTH RESCALED TO ``||delta[L]||`` so the two arms carry the same perturbation
magnitude, and the slot exchange is re-run with each alone. Four arms per cell:

    full          the undecomposed direction, the replication anchor
    grad_par      the read aligned component at matched norm
    grad_orth     the orthogonal complement at matched norm
    matched_random   a random direction at the same norm, the harness's own control

This reading is fixed in advance of any run and is computed by
``readout.verdicts.read_alignment_verdict``, never by eye.

``--force-vgrad-random`` replaces the read direction with a fixed random unit vector.
It exists so the control failure test can drive the PRODUCTION path into the wrong
answer: with a meaningless read direction the parallel arm is a rescaled sliver and the
orthogonal arm carries essentially all of delta, so the verdict must stop being
FAITHFUL. It is recorded in the artifact and any run that used it is not evidence.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from readout import exchange, geometry, rig, verdicts
from idxbind.artifacts import write_artifact


def parse_ints(text: str) -> List[int]:
    return [int(part) for part in text.split(",") if part.strip()]


def parse_floats(text: str) -> List[float]:
    return [float(part) for part in text.split(",") if part.strip()]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Build one, step 3: the decomposition")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--delta-in", required=True)
    ap.add_argument("--vgrad-in", required=True)
    ap.add_argument("--readout", default=None, help="defaults to the primary in vgrad.pt")
    ap.add_argument("--layers", default="8,10,12,14")
    ap.add_argument("--alphas", default="2.0")
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=448)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--force-vgrad-random", action="store_true",
                    help="TEST ONLY. Substitute a random read direction to prove the "
                         "verdict can fail. Any run using it is not evidence.")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rig.refuse_overwrite(outdir / "decompose.json", args.force)

    layers = parse_ints(args.layers)
    alphas = parse_floats(args.alphas)
    fit_ids, test_ids, split, items = rig.load_split(setdir, limit_test=args.limit_test)

    loaded = torch.load(args.delta_in, map_location="cpu", weights_only=False)
    delta = {int(k): v.float() for k, v in loaded["delta"].items()}
    delta_provenance = dict(loaded["provenance"])
    if delta_provenance.get("fit_ids"):
        rig.assert_disjoint(delta_provenance["fit_ids"], test_ids)

    vgrad_file = torch.load(args.vgrad_in, map_location="cpu", weights_only=False)
    readout = args.readout or vgrad_file.get("primary_readout")
    if readout not in vgrad_file["vgrad"]:
        raise SystemExit(
            f"vgrad.pt has no read-out {readout!r}; it has "
            f"{sorted(vgrad_file['vgrad'])}"
        )
    vgrad = {int(k): v.float() for k, v in vgrad_file["vgrad"][readout].items()}
    if vgrad_file.get("fit_ids"):
        rig.assert_disjoint(vgrad_file["fit_ids"], test_ids)

    if args.force_vgrad_random:
        generator = torch.Generator(device="cpu").manual_seed(int(args.seed) + 1)
        for layer in list(vgrad):
            draw = torch.randn(vgrad[layer].shape, generator=generator, dtype=torch.float32)
            vgrad[layer] = draw / torch.linalg.vector_norm(draw)

    decomposition: Dict[int, Dict[str, Any]] = {}
    for layer in layers:
        if layer not in delta or layer not in vgrad:
            raise SystemExit(f"no delta or no v_grad at layer {layer}")
        decomposition[layer] = geometry.decompose(delta[layer], vgrad[layer])

    built = rig.build_runner(args.canvas, args.stub, args.seed, args.model)
    runner = built["runner"]
    cells = exchange.test_cells(
        [items[i] for i in test_ids], setdir, args.question, args.legend
    )

    conditions = [
        exchange.Condition("full", {l: delta[l] for l in layers}, "swap"),
        exchange.Condition(
            "grad_par", {l: decomposition[l]["parallel_scaled"] for l in layers}, "swap"
        ),
        exchange.Condition(
            "grad_orth", {l: decomposition[l]["orthogonal_scaled"] for l in layers}, "swap"
        ),
        exchange.Condition(
            "matched_random", {l: delta[l] for l in layers}, "swap", randomise=True
        ),
    ]

    started = time.time()
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        rows = exchange.run_conditions(
            runner, cells, conditions, layers, alphas, args.question, args.seed, handle
        )
    finally:
        handle.close()

    per_cell_results: Dict[str, Any] = {}
    for layer in layers:
        for alpha in alphas:
            key = f"L{layer}|a{alpha}"
            rates = {
                name: verdicts.rate(rows, name, layer, alpha)
                for name in ("full", "grad_par", "grad_orth", "matched_random")
            }
            par_minus_orth = verdicts.paired_difference_interval(
                rates["grad_par"], rates["grad_orth"]
            )
            orth_minus_par = verdicts.paired_difference_interval(
                rates["grad_orth"], rates["grad_par"]
            )
            verdict = verdicts.read_alignment_verdict(
                rates["grad_par"], rates["grad_orth"], rates["full"],
                par_minus_orth, orth_minus_par,
            )
            per_cell_results[key] = {
                "rates": rates,
                "par_minus_orth": par_minus_orth,
                "orth_minus_par": orth_minus_par,
                "verdict": verdict,
                "geometry": {
                    k: v for k, v in decomposition[layer].items()
                    if not hasattr(v, "shape")
                },
            }

    payload = {
        "build": "one",
        "step": "decomposition",
        "model": built["stamp"],
        "readout_used": readout,
        "layers": layers,
        "alphas": alphas,
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "fit_test_disjoint": sorted(set(fit_ids) & set(test_ids)) == [],
        "delta_provenance": delta_provenance,
        "vgrad_provenance": {
            "file": str(args.vgrad_in),
            "fit_ids": vgrad_file.get("fit_ids"),
            "forced_random": bool(args.force_vgrad_random),
        },
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "results": per_cell_results,
        "rows": rows,
        "note": (
            "THE AUTO VERDICT IS A HINT. Read the per condition table. Both components "
            "carry the same L2 norm as the undecomposed delta, so a difference between "
            "the arms is a difference of direction and not of magnitude."
        ),
    }
    if args.force_vgrad_random:
        payload["NOT_EVIDENCE"] = (
            "this run substituted a random read direction with --force-vgrad-random "
            "and exists only to prove the verdict can fail"
        )
    write_artifact(
        outdir / "decompose.json",
        payload,
        config={
            "build": "one",
            "setdir": str(setdir),
            "layers": layers,
            "alphas": alphas,
            "readout": readout,
            "delta_in": str(args.delta_in),
            "vgrad_in": str(args.vgrad_in),
            "force_vgrad_random": bool(args.force_vgrad_random),
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "random_control_seed_base": args.seed},
    )
    print(f"rows: {len(rows)}  artifact: {outdir / 'decompose.json'}")
    for key, block in per_cell_results.items():
        rates = block["rates"]
        print(
            f"  {key} full={rates['full']['point']} par={rates['grad_par']['point']} "
            f"orth={rates['grad_orth']['point']} rand={rates['matched_random']['point']} "
            f"-> {block['verdict']['verdict']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
