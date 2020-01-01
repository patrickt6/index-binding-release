r"""BUILD TWO. The magnitude calibration: whiten the direction, re-run at magnitude 1.0.

    python run_whiten.py ^
        --set ..\experiment-index-binding\out\sets\distinct-60 ^
        --delta-in ..\experiment-index-binding\out\partB\<run-name>\delta.pt ^
        --outdir out\whiten\<name> --layers 8,10,12,14 --alphas 1.0,2.0

The within class covariance of the image span activations is estimated ON THE FIT
ITEMS ONLY, streamed one cell at a time, and the run refuses to start if the fit list
touches the test list. The whitened direction is rescaled to the raw direction's norm,
so a whitened flip at magnitude 1.0 is a statement about ROTATION and never about
length.

Two controls run at the whitened norm, both through the same patching path: a matched
random direction and the same slot sham. Without them a whitened flip cannot be told
apart from having found a more damaging direction, and the verdict function refuses to
read the arm at all if either is missing.

Also reported at every layer, from the CLEAN test runs and costing no patched forward:
the achieved angular alignment ``cos(delta, natural)`` and the norm ratio
``alpha * ||delta|| / ||natural||`` at alpha 1.0 and 2.0 separately, which splits the
shortfall of the rank-1 edit into rotation and inflation.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from readout import exchange, geometry, rig, verdicts, whiten
from idxbind.artifacts import write_artifact


def parse_ints(text: str) -> List[int]:
    return [int(part) for part in text.split(",") if part.strip()]


def parse_floats(text: str) -> List[float]:
    return [float(part) for part in text.split(",") if part.strip()]


def gamma_name(gamma: float) -> str:
    return f"whitened_g{gamma:g}".replace(".", "p")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Build two: the magnitude calibration")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--delta-in", required=True)
    ap.add_argument("--layers", default="8,10,12,14")
    ap.add_argument("--alphas", default="1.0,2.0")
    ap.add_argument("--gammas", default=",".join(str(g) for g in whiten.SHRINKAGE_LADDER))
    ap.add_argument("--primary-gamma", type=float, default=whiten.PRIMARY_SHRINKAGE)
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=448)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--grand-mean-centring", action="store_true",
                    help="TEST ONLY. Centre both classes on the grand mean, which folds "
                         "the between class difference into the covariance. Any run "
                         "using it is not evidence.")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rig.refuse_overwrite(outdir / "whiten.json", args.force)

    layers = parse_ints(args.layers)
    alphas = parse_floats(args.alphas)
    gammas = parse_floats(args.gammas)
    if args.primary_gamma not in gammas:
        raise SystemExit(
            f"the primary shrinkage {args.primary_gamma} is not in the ladder {gammas}. "
            "The primary is pre-registered and must be one of the values actually run."
        )
    fit_ids, test_ids, split, items = rig.load_split(
        setdir, limit_fit=args.limit_fit, limit_test=args.limit_test
    )

    loaded = torch.load(args.delta_in, map_location="cpu", weights_only=False)
    delta = {int(k): v.float() for k, v in loaded["delta"].items()}
    delta_provenance = dict(loaded["provenance"])
    if delta_provenance.get("fit_ids"):
        rig.assert_disjoint(delta_provenance["fit_ids"], test_ids)
        fit_ids = [i for i in delta_provenance["fit_ids"] if i in items]
        if args.limit_fit:
            fit_ids = fit_ids[: args.limit_fit]

    built = rig.build_runner(args.canvas, args.stub, args.seed, args.model)
    runner = built["runner"]
    hidden = rig.hidden_size(runner.model)
    started = time.time()

    accumulator = whiten.ScatterAccumulator(hidden=hidden, layers=tuple(int(l) for l in layers))
    for prepared in exchange.fit_cells(
        [items[i] for i in fit_ids], setdir, args.question, args.legend
    ):
        blocks = exchange.capture_span_blocks(runner, prepared, layers)
        for layer in layers:
            for slot in (0, 1):
                accumulator.add(int(layer), slot, blocks[int(layer)][slot])
        accumulator.n_cells += 1

    directions: Dict[float, Dict[int, Any]] = {}
    whitening_report: Dict[str, Any] = {}
    for gamma in gammas:
        directions[gamma] = {}
        whitening_report[str(gamma)] = {}
        for layer in layers:
            covariance = accumulator.within_class_covariance(
                int(layer), grand_mean_centred=bool(args.grand_mean_centring)
            )
            result = whiten.whitened_direction(covariance, delta[int(layer)], gamma)
            directions[gamma][int(layer)] = result.pop("direction")
            whitening_report[str(gamma)][str(layer)] = result

    natural: Dict[int, List[Any]] = {int(layer): [] for layer in layers}
    cells = exchange.test_cells(
        [items[i] for i in test_ids], setdir, args.question, args.legend
    )
    for _item, prepared in cells:
        captured = exchange.capture_natural_displacement(runner, prepared, layers)
        for layer in layers:
            natural[int(layer)].append(captured[int(layer)])
    geometry_report: Dict[str, Any] = {}
    for layer in layers:
        geometry_report[str(layer)] = {
            "raw": geometry.displacement_geometry(
                delta[int(layer)], natural[int(layer)], alphas
            ),
            "whitened_primary": geometry.displacement_geometry(
                directions[args.primary_gamma][int(layer)], natural[int(layer)], alphas
            ),
        }

    conditions = [exchange.Condition("raw", {int(l): delta[int(l)] for l in layers}, "swap")]
    for gamma in gammas:
        conditions.append(
            exchange.Condition(gamma_name(gamma), directions[gamma], "swap")
        )
    primary = directions[args.primary_gamma]
    conditions.append(exchange.Condition("whitened_random", primary, "swap", randomise=True))
    conditions.append(exchange.Condition("whitened_sham", primary, "sham"))

    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        rows = exchange.run_conditions(
            runner, cells, conditions, layers, alphas, args.question, args.seed, handle
        )
    finally:
        handle.close()

    results: Dict[str, Any] = {}
    primary_name = gamma_name(args.primary_gamma)
    for layer in layers:
        rates_by_alpha = {
            str(alpha): {
                condition.name: verdicts.rate(rows, condition.name, layer, alpha)
                for condition in conditions
            }
            for alpha in alphas
        }
        verdict = None
        if "1.0" in rates_by_alpha and "2.0" in rates_by_alpha:
            verdict = verdicts.magnitude_verdict(
                rates_by_alpha["1.0"][primary_name],
                rates_by_alpha["1.0"]["raw"],
                rates_by_alpha["2.0"]["raw"],
                rates_by_alpha["1.0"]["whitened_random"],
                rates_by_alpha["1.0"]["whitened_sham"],
            )
        results[str(layer)] = {
            "rates_by_alpha": rates_by_alpha,
            "verdict": verdict,
            "whitening": {str(g): whitening_report[str(g)][str(layer)] for g in gammas},
            "geometry": geometry_report[str(layer)],
        }

    payload = {
        "build": "two",
        "step": "magnitude calibration",
        "model": built["stamp"],
        "layers": layers,
        "alphas": alphas,
        "gammas": gammas,
        "primary_gamma": args.primary_gamma,
        "primary_condition": primary_name,
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "fit_test_disjoint": sorted(set(fit_ids) & set(test_ids)) == [],
        "covariance_provenance": {
            **accumulator.as_dict(),
            "estimated_on": "fit_ids",
            "fit_ids": fit_ids,
            "grand_mean_centring": bool(args.grand_mean_centring),
        },
        "delta_provenance": delta_provenance,
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "results": results,
        "rows": rows,
        "note": (
            "The shrinkage ladder was fixed before the run and the primary is "
            f"{args.primary_gamma}. All three are reported. Selecting the best gamma "
            "after seeing the flip rates would be selection on the maximum."
        ),
    }
    if args.grand_mean_centring:
        payload["NOT_EVIDENCE"] = (
            "this run centred both classes on the grand mean with "
            "--grand-mean-centring and exists only to prove the centring matters"
        )
    write_artifact(
        outdir / "whiten.json",
        payload,
        config={
            "build": "two",
            "setdir": str(setdir),
            "layers": layers,
            "alphas": alphas,
            "gammas": gammas,
            "primary_gamma": args.primary_gamma,
            "delta_in": str(args.delta_in),
            "grand_mean_centring": bool(args.grand_mean_centring),
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "random_control_seed_base": args.seed},
    )
    print(f"rows: {len(rows)}  artifact: {outdir / 'whiten.json'}")
    for layer_key, block in results.items():
        verdict = block["verdict"]["verdict"] if block["verdict"] else "NO VERDICT"
        for alpha_key, rates in block["rates_by_alpha"].items():
            print(
                f"  L{layer_key} a{alpha_key}: raw={rates['raw']['point']} "
                f"{primary_name}={rates[primary_name]['point']} "
                f"rand={rates['whitened_random']['point']} "
                f"sham={rates['whitened_sham']['point']}"
            )
        print(f"  L{layer_key} -> {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
