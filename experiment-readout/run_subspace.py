r"""BUILD ONE, STEP 3k. The RANK K generalisation of the read alignment test.

    python run_subspace.py ^
        --set ..\experiment-index-binding\out\sets\distinct-60 ^
        --delta-in ..\experiment-index-binding\out\partB\main\delta.pt ^
        --vgrad-in out\<grad run>\vgrad.pt ^
        --grads-in out\<grad run>\grads.pt ^
        --outdir out\subspace\<name> --layers 8,10,12,14 --alphas 2.0 --ks 1,2,4,8,16

WHY THIS EXISTS
---------------
``run_decompose.py`` compares the fitted delta against a read direction that is itself
RANK ONE. The pre-registration and the risk register, neither of which ships here, both state, in
advance of any run, that if the model reads slot identity through a subspace of
dimension greater than one then the rank 1 test throws most of the read signal into the
"orthogonal" component and reports a failing signature that is ambiguous between "the
direction is not read" and "the read subspace is wider than this test can see". The
The first decomposition returned exactly that failing signature at every layer. This
driver is the pre-registered fix, named there as "the proper fix, a rank-k gradient
subspace from the per cell gradients' top singular directions".

WHAT IS AND IS NOT NEW MACHINERY
--------------------------------
The exchange, the patching path, the flip accountant, the bootstrap and the verdict
function are all the ones ``run_decompose.py`` uses, imported and not copied, so a
reviewer cannot attribute any difference between the rank 1 and rank k numbers to a
change of machinery. The only new arithmetic is ``gradients.read_subspace`` (the basis)
and ``geometry.decompose_subspace`` (the projection), and the latter DELEGATES TO
``geometry.decompose`` at k equal to one.

THE K SWEEP IS REPORTED IN FULL. Every k that ran appears in the artifact and in the
printed table. Reporting only the best k would be fishing and the artifact makes that
impossible to do quietly.

``--force-basis-random`` replaces the gradient matrix with noise so every basis row
after row 0 is meaningless. It is the control that proves the k arms can fail, it is
recorded in the artifact, and any run that used it is not evidence.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from readout import exchange, geometry, gradients, rig, verdicts
from idxbind.artifacts import load_artifact, write_artifact


def parse_ints(text: str) -> List[int]:
    return [int(part) for part in text.split(",") if part.strip()]


def parse_floats(text: str) -> List[float]:
    return [float(part) for part in text.split(",") if part.strip()]


def build_bases(
    vgrad: Dict[int, Any],
    per_cell: Dict[int, Any],
    layers: Sequence[int],
    ks: Sequence[int],
    force_random: bool = False,
    seed: int = 0,
) -> Dict[int, Dict[int, Dict[str, Any]]]:
    """``layer -> k -> the read subspace report``, bases nested across k by construction."""
    import torch

    out: Dict[int, Dict[int, Dict[str, Any]]] = {}
    for layer in layers:
        if layer not in vgrad:
            raise SystemExit(f"no v_grad at layer {layer}")
        if layer not in per_cell:
            raise SystemExit(
                f"grads.pt carries no per cell matrix at layer {layer}. Re-run "
                "run_grad.py with --save-per-cell-grads; the mean in vgrad.pt is a rank "
                "one summary and no wider subspace can be recovered from it."
            )
        matrix = per_cell[layer]
        if force_random:
            generator = torch.Generator(device="cpu").manual_seed(int(seed) + 977 + layer)
            matrix = torch.randn(matrix.shape, generator=generator, dtype=torch.float32)
        out[layer] = {}
        for k in ks:
            try:
                out[layer][int(k)] = gradients.read_subspace(vgrad[layer], matrix, int(k))
            except (gradients.GradientError, geometry.GeometryError) as error:
                # A k the data cannot support is a REFUSAL and not a silently narrower
                # subspace. Reporting a k that was quietly clipped would put a label on
                # the sweep that the basis does not carry.
                raise SystemExit(
                    f"the rank {k} read subspace at layer {layer} could not be built: "
                    f"{error}"
                )
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build one, step 3k: the rank k read alignment test"
    )
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--delta-in", required=True)
    ap.add_argument("--vgrad-in", required=True)
    ap.add_argument("--grads-in", required=True,
                    help="grads.pt from run_grad.py --save-per-cell-grads")
    ap.add_argument("--readout", default=None, help="defaults to the primary in vgrad.pt")
    ap.add_argument("--layers", default="8,10,12,14")
    ap.add_argument("--alphas", default="2.0")
    ap.add_argument("--ks", default="1,2,4,8,16",
                    help="the full sweep. Every k listed is run and every k that ran is "
                         "reported; there is no best-k selection anywhere in this file.")
    ap.add_argument("--compare-decompose", default=None,
                    help="a decompose.json from the rank 1 run. The k=1 arms are "
                         "checked against its grad_par and grad_orth rates and the "
                         "difference is written into the artifact.")
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=448)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--force-basis-random", action="store_true",
                    help="TEST ONLY. Replace the gradient matrix with noise so the "
                         "extra basis rows are meaningless. Any run using it is not "
                         "evidence.")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rig.refuse_overwrite(outdir / "subspace.json", args.force)

    layers = parse_ints(args.layers)
    alphas = parse_floats(args.alphas)
    ks = parse_ints(args.ks)
    if not ks:
        raise SystemExit("--ks is empty, so there is no sweep to run")
    if sorted(set(ks)) != sorted(ks):
        raise SystemExit(f"--ks has a repeat: {ks}")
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
            f"vgrad.pt has no read-out {readout!r}; it has {sorted(vgrad_file['vgrad'])}"
        )
    vgrad = {int(k): v.float() for k, v in vgrad_file["vgrad"][readout].items()}
    if vgrad_file.get("fit_ids"):
        rig.assert_disjoint(vgrad_file["fit_ids"], test_ids)

    grads_file = torch.load(args.grads_in, map_location="cpu", weights_only=False)
    if readout not in grads_file["per_cell"]:
        raise SystemExit(
            f"grads.pt has no read-out {readout!r}; it has "
            f"{sorted(grads_file['per_cell'])}"
        )
    per_cell = {int(k): v.float() for k, v in grads_file["per_cell"][readout].items()}
    if grads_file.get("fit_ids"):
        rig.assert_disjoint(grads_file["fit_ids"], test_ids)
        # The subspace must be estimated on the SAME fit cells the rank 1 mean was, or
        # k=1 would not reproduce and the sweep would confound k with the fit set.
        if list(grads_file["fit_ids"]) != list(vgrad_file.get("fit_ids") or []):
            raise SystemExit(
                "grads.pt and vgrad.pt were fitted on different item lists. The rank k "
                "subspace must come from the same fit cells as the rank 1 mean."
            )

    # THE RANK 1 SEED IS CHECKED AGAINST THE STORED MEAN, not assumed. If the saved per
    # cell rows do not average to the saved v_grad then the two files are from different
    # runs and every k in the sweep would be built on the wrong matrix.
    mean_check: Dict[str, float] = {}
    for layer in layers:
        if layer not in per_cell or layer not in vgrad:
            continue
        mean = per_cell[layer].mean(dim=0)
        norm = float(torch.linalg.vector_norm(mean))
        if norm == 0.0:
            raise SystemExit(f"the mean of the per cell rows at layer {layer} is zero")
        cos = geometry.cosine(mean / norm, vgrad[layer])
        mean_check[str(layer)] = cos
        if cos < 0.999999:
            raise SystemExit(
                f"at layer {layer} the normalised mean of the rows in grads.pt has "
                f"cosine {cos:.8f} against the direction stored in vgrad.pt. These files "
                "are not from the same estimate. Refusing to run."
            )

    bases = build_bases(
        vgrad, per_cell, layers, ks,
        force_random=bool(args.force_basis_random), seed=args.seed,
    )

    decompositions: Dict[int, Dict[int, Dict[str, Any]]] = {}
    for layer in layers:
        if layer not in delta:
            raise SystemExit(f"no delta at layer {layer}")
        decompositions[layer] = {}
        for k in ks:
            try:
                decompositions[layer][k] = geometry.decompose_subspace(
                    delta[layer], bases[layer][k]["basis"]
                )
            except geometry.GeometryError as error:
                # At a wide enough k the remainder can fall under the rescale floor, and
                # rescaling nothing to the full norm would produce an arm made of
                # numerical noise. That is a refusal, not a k with a small number in it.
                raise SystemExit(
                    f"the rank {k} decomposition at layer {layer} is not interpretable: "
                    f"{error}"
                )

    for layer in layers:
        if delta[layer].numel() != int(per_cell[layer].shape[1]):
            raise SystemExit(
                f"delta at layer {layer} is {delta[layer].numel()} wide but the per "
                f"cell matrix is {int(per_cell[layer].shape[1])} wide"
            )

    built = rig.build_runner(args.canvas, args.stub, args.seed, args.model)
    runner = built["runner"]
    cells = exchange.test_cells(
        [items[i] for i in test_ids], setdir, args.question, args.legend
    )

    # The anchor arms are the SAME two the rank 1 run carried, under the same names and
    # the same seed recipe, so full and matched_random are directly comparable to
    # decompose.json row for row.
    conditions = [
        exchange.Condition("full", {l: delta[l] for l in layers}, "swap"),
        exchange.Condition(
            "matched_random", {l: delta[l] for l in layers}, "swap", randomise=True
        ),
    ]
    for k in ks:
        conditions.append(exchange.Condition(
            f"k{k}_par",
            {l: decompositions[l][k]["parallel_scaled"] for l in layers}, "swap",
        ))
        conditions.append(exchange.Condition(
            f"k{k}_orth",
            {l: decompositions[l][k]["orthogonal_scaled"] for l in layers}, "swap",
        ))

    started = time.time()
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        rows = exchange.run_conditions(
            runner, cells, conditions, layers, alphas, args.question, args.seed, handle
        )
    finally:
        handle.close()

    results: Dict[str, Any] = {}
    for layer in layers:
        for alpha in alphas:
            anchor = {
                "full": verdicts.rate(rows, "full", layer, alpha),
                "matched_random": verdicts.rate(rows, "matched_random", layer, alpha),
            }
            by_k: Dict[str, Any] = {}
            for k in ks:
                par = verdicts.rate(rows, f"k{k}_par", layer, alpha)
                orth = verdicts.rate(rows, f"k{k}_orth", layer, alpha)
                par_minus_orth = verdicts.paired_difference_interval(par, orth)
                orth_minus_par = verdicts.paired_difference_interval(orth, par)
                verdict = verdicts.read_alignment_verdict(
                    par, orth, anchor["full"], par_minus_orth, orth_minus_par,
                )
                interval = par_minus_orth.get("interval")
                by_k[str(k)] = {
                    "k": k,
                    "rates": {"par": par, "orth": orth},
                    "par_minus_orth": par_minus_orth,
                    "orth_minus_par": orth_minus_par,
                    "verdict": verdict,
                    # The pre-registered hypothesis of this build, as code: the aligned
                    # component beats the remainder with a BCa interval over items that
                    # excludes zero.
                    "aligned_beats_remainder_interval_excludes_zero": bool(
                        interval is not None and float(interval["low"]) > 0.0
                    ),
                    "geometry": {
                        key: value
                        for key, value in decompositions[layer][k].items()
                        if not hasattr(value, "shape")
                    },
                    "subspace": {
                        key: value
                        for key, value in bases[layer][k].items()
                        if key != "basis"
                    },
                }
            results[f"L{layer}|a{alpha}"] = {"anchor": anchor, "by_k": by_k}

    # THE K=1 REPRODUCTION CHECK, computed and written rather than eyeballed.
    reproduction: Optional[Dict[str, Any]] = None
    if args.compare_decompose:
        reference = load_artifact(args.compare_decompose)["payload"]
        checks: Dict[str, Any] = {}
        for key, block in results.items():
            if key not in reference.get("results", {}) or "1" not in block["by_k"]:
                continue
            reference_rates = reference["results"][key]["rates"]
            here = block["by_k"]["1"]["rates"]
            entry: Dict[str, Any] = {}
            for mine, theirs in (("par", "grad_par"), ("orth", "grad_orth")):
                a = here[mine].get("point")
                b = reference_rates.get(theirs, {}).get("point")
                entry[mine] = {
                    "rank_k_driver": a,
                    "rank_1_artifact": b,
                    "difference": (None if a is None or b is None else a - b),
                    "identical": (a is not None and b is not None and a == b),
                }
            checks[key] = entry
        reproduction = {
            "reference": str(args.compare_decompose),
            "per_cell": checks,
            "all_identical": bool(
                checks
                and all(
                    entry[name]["identical"]
                    for entry in checks.values()
                    for name in ("par", "orth")
                )
            ),
            "reading": (
                "k=1 must reproduce the rank 1 artifact exactly. It is the same vector "
                "through the same patching path, so anything other than an exact match "
                "means the port is wrong or the two runs used different inputs."
            ),
        }

    payload = {
        "build": "one",
        "step": "rank k decomposition",
        "model": built["stamp"],
        "readout_used": readout,
        "layers": layers,
        "alphas": alphas,
        "ks": ks,
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "fit_test_disjoint": sorted(set(fit_ids) & set(test_ids)) == [],
        "delta_provenance": delta_provenance,
        "vgrad_provenance": {"file": str(args.vgrad_in),
                             "fit_ids": vgrad_file.get("fit_ids")},
        "grads_provenance": {"file": str(args.grads_in),
                             "fit_ids": grads_file.get("fit_ids"),
                             "convention": grads_file.get("convention")},
        "vgrad_mean_agreement_cosine_by_layer": mean_check,
        "forced_basis_random": bool(args.force_basis_random),
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "k1_reproduction": reproduction,
        "results": results,
        "rows": rows,
        "note": (
            "THE AUTO VERDICT IS A HINT. Read the per condition table. Every k that ran "
            "is here; there is no best-k selection in this artifact. The aligned "
            "component's NORM FRACTION rises with k by construction because the bases "
            "are nested, so only the FLIP RATES carry evidence."
        ),
    }
    if args.force_basis_random:
        payload["NOT_EVIDENCE"] = (
            "this run replaced the gradient matrix with noise via --force-basis-random "
            "and exists only to prove the k arms can fail"
        )
    write_artifact(
        outdir / "subspace.json",
        payload,
        config={
            "build": "one",
            "setdir": str(setdir),
            "layers": layers,
            "alphas": alphas,
            "ks": ks,
            "readout": readout,
            "delta_in": str(args.delta_in),
            "vgrad_in": str(args.vgrad_in),
            "grads_in": str(args.grads_in),
            "force_basis_random": bool(args.force_basis_random),
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "random_control_seed_base": args.seed},
    )
    print(f"rows: {len(rows)}  artifact: {outdir / 'subspace.json'}")
    for key, block in results.items():
        anchor = block["anchor"]
        print(
            f"  {key} full={anchor['full']['point']} "
            f"rand={anchor['matched_random']['point']}"
        )
        for k_key, entry in block["by_k"].items():
            rates = entry["rates"]
            interval = entry["par_minus_orth"].get("interval")
            bounds = (
                f"[{interval['low']:+.4f},{interval['high']:+.4f}]" if interval else "none"
            )
            print(
                f"    k={k_key:>2} par={rates['par']['point']} "
                f"orth={rates['orth']['point']} par-orth={bounds} "
                f"cos_sub={entry['geometry']['cos_delta_subspace']:.4f} "
                f"-> {entry['verdict']['verdict']}"
            )
    if reproduction is not None:
        print(
            "  k=1 reproduces the rank 1 artifact exactly: "
            f"{reproduction['all_identical']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
