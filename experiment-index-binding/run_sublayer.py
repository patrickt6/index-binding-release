"""SUBLAYER GRANULARITY. The same exchange, applied to attention output versus MLP output.

    python run_sublayer.py \
        --set out/sets/distinct-60 --outdir out/sublayer/<name> \
        --layer 12 --alphas 1.0,2.5,5.0,10.0 \
        --delta-in out/partB/main/delta.pt

WHY THIS EXISTS. Every intervention in this experiment so far acts on THE OUTPUT OF A
WHOLE DECODER LAYER, which is too coarse to be called a mechanism. The two finer axes
already tried have failed: position localisation is dead (the full span flips 0.8403 at
alpha 2.5 while every subset of 64 positions or fewer flips 0.0000, and matched RANDOM
positions beat structured ones at equal count), and depth localisation is weak (removal
cost rises monotonically with depth instead of peaking where the flip effect peaks).
Sublayer granularity inside layer 12 is the remaining axis.

WHAT THE INSTALLED TRANSFORMERS ACTUALLY DOES. Read, not assumed; the quote and the four
consequences are in the SUBLAYER GRANULARITY comment block at the foot of
``idxbind/hooks.py``. The two that shape this file:

  1. ``self_attn`` returns a 2-tuple and ``mlp`` returns a bare tensor, both ``[1, T, d]``,
     both consumed immediately, so ``_output_tensor`` / ``_rewrap`` carry the existing
     patch arithmetic to either site unchanged.

  2. THE IDENTITY THAT DECIDES THIS DESIGN. The layer output IS residual + MLP output, so
     adding a fixed vector to the MLP OUTPUT is EXACTLY adding it to the LAYER OUTPUT. An
     "MLP-only" arm driven by the layer-fitted vector is not a decomposition; it is the
     whole-layer arm renamed and it CANNOT return a different number. This route's
     invitation to build a control that cannot fail is precisely that arm. It is kept, but
     ONLY as the wiring check ``mlp_identity``, whose sole admissible outcome is AGREEMENT
     with ``layer_index``; it is never reported as a decomposition. The reported MLP arm,
     ``mlp_site``, is driven by a vector estimated AT THE MLP OUTPUT.

     The bar for that agreement is NOT bit equality and is not zero label disagreement;
     see the RECALIBRATED note above ``MIN_CONFIDENT_FRACTION`` and section 11 of
     the sublayer granularity note for why, and for the two clauses added to keep
     the gate capable of failing after the one that was loosened.

DIRECTIONAL READING, added after the first battery. A flip rate cannot tell an
EXCHANGE from a ONE-WAY LABEL DRIFT, and the first battery produced two arms that cleared
the matched-random bar on a drift. ``directional_summary`` reports, per arm and alpha, how
many cells moved slot 0 to slot 1 and how many moved slot 1 to slot 0. An arm whose weaker
direction is EXACTLY ZERO, or whose patched answer is constant across every scored cell,
cannot count as a localisation however large its paired difference. Rejected candidates are
listed with their reason in ``rejected_candidates`` rather than dropped silently.

THE NORM MISMATCH, HANDLED IN THREE PARTS AND STATED ON EVERY ROW.
  * SITE-FITTED VECTORS. ``delta_attn`` and ``delta_mlp`` are estimated by the SAME
    difference-of-means procedure as ``delta_layer``, but captured at the attention output
    and the MLP output respectively, over the same fit items and both orders. Each arm is
    driven by a vector that lives in the space it is injected into. No cross-site
    rescaling is invented anywhere in this file.
  * MATCHED RANDOM PER SITE. The random control at a site is norm-matched to THAT site's
    own delta, never to the residual delta. A random control matched to the wrong site's
    norm is not a control.
  * THE RELATIVE SCALE IS REPORTED, NOT ASSUMED. Every row carries ``delta_norm_site``,
    ``token_norm_mean_site`` (the mean per-token norm of that site's output over the image
    spans, measured on the fit pass) and ``relative_injection`` = alpha * delta_norm_site /
    token_norm_mean_site. Arms are read at matched RELATIVE INJECTION as well as at matched
    alpha, and both readings are printed. A shared alpha grid across sites is NOT a
    comparison and this file never treats it as one.

PRE-REGISTERED READING OF THE RESULT. Fixed before the code was written.
  PASS, a localisation: one sublayer arm reproduces most of the whole-layer flip rate AND
    beats its own matched random control on the PAIRED per-item difference with a BCa
    interval over ITEMS that excludes zero.
  FAIL, a distributed layer computation: neither sublayer reproduces the effect, or both
    do equally, or a matched random direction at that sublayer does as well. That is the
    honest report and it is informative, since position localisation already failed.
Both sublayers and every arm that runs are reported. There is no best-arm selection
anywhere in this file or in its analysis.

HOOK-LANDED DIAGNOSTIC. A hook that silently fails to land returns a clean flip rate of
0.0000 that reads as an honest null. Every patched cell therefore records ``landed`` and
``max_abs_change`` from ``patch_directional_at``'s record, and the analysis refuses to
report an arm whose hook did not land on every cell.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from idxbind import engine, hooks as hooks_mod, stimuli
from idxbind.artifacts import write_artifact
from idxbind.scoring import NEAR_TIE_MARGIN, Runner
from idxbind.stats import bootstrap_ci

from run_part_b import (
    base_specs,
    build_runner,
    fit_cells,
    parse_floats,
    refuse_overwrite,
)

CONDITION = "sublayer"

#: ``(arm, site, vector, signs)``.
#:   vector: "delta_layer" the residual-stream delta, "delta_site" the delta fitted at
#:           that site, "random_site" a matched random draw at that site's norm.
#:   signs:  "swap" the exchange (-1, +1); "sham" the same-slot perturbation (-1, -1).
ARMS: Tuple[Tuple[str, str, str, str], ...] = (
    # the reference, the existing whole-layer path
    ("layer_index", "layer", "delta_layer", "swap"),
    # WIRING CHECK ONLY. Must equal layer_index bit for bit; see the module docstring.
    ("mlp_identity", "mlp", "delta_layer", "swap"),
    # same vector, upstream site: the difference from the reference is exactly the MLP
    # nonlinearity's response to the perturbation
    ("attn_index", "attn", "delta_layer", "swap"),
    # the two decomposition arms
    ("attn_site", "attn", "delta_site", "swap"),
    ("mlp_site", "mlp", "delta_site", "swap"),
    # their matched controls, each matched to its OWN site's norm
    ("attn_random", "attn", "random_site", "swap"),
    ("mlp_random", "mlp", "random_site", "swap"),
    # same-slot shams: the same per-token perturbation, no exchange
    ("attn_sham", "attn", "delta_site", "sham"),
    ("mlp_sham", "mlp", "delta_site", "sham"),
)

#: Arms that are wiring checks and are NEVER reported as evidence of a decomposition.
WIRING_ONLY = ("mlp_identity",)

#: What each reported arm is compared against. No selection: this list is fixed here.
COMPARISONS: Tuple[Tuple[str, str], ...] = (
    ("attn_site", "attn_random"),
    ("mlp_site", "mlp_random"),
    ("attn_site", "attn_sham"),
    ("mlp_site", "mlp_sham"),
    ("attn_site", "layer_index"),
    ("mlp_site", "layer_index"),
    ("attn_index", "layer_index"),
)


def reanalyse(artifact_path: Path, seed: int = 20260819) -> int:
    """Re-derive analysis.json from an EXISTING sublayer.json. No model, no re-scoring.

    The rows are the ones the battery wrote, verified through the artifact envelope's
    payload hash, so a re-analysis cannot quietly be a re-run. The superseded analysis is
    kept beside the new one: an analysis that changed after the numbers were seen has to
    remain auditable, and deleting the old one is how that audit trail disappears.
    """
    from idxbind.artifacts import load_artifact

    payload = load_artifact(artifact_path)["payload"]
    outdir = artifact_path.parent
    target = outdir / "analysis.json"
    if target.exists():
        index = 1
        while (outdir / f"analysis-superseded-{index}.json").exists():
            index += 1
        kept = outdir / f"analysis-superseded-{index}.json"
        kept.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"previous analysis kept at {kept}")
    analysis = analyse_sublayer(payload, seed=seed)
    analysis["reanalysed_from"] = str(artifact_path)
    target.write_text(
        json.dumps(analysis, indent=2, sort_keys=True), encoding="utf-8"
    )
    print(f"rows re-analysed: {payload['n_rows']}   wrote {target}")
    print(json.dumps(analysis.get("wiring_check", {}), indent=2, sort_keys=True))
    print(analysis["verdict_hint"])
    return 0


def build_runner_for_sublayer(args: argparse.Namespace) -> Dict[str, Any]:
    """``run_part_b.build_runner`` for a real model; a TWO-SUBLAYER stub for ``--stub``.

    The real-model branch is delegated untouched, so nothing about how the card is loaded
    changes here. Only the fixture differs: ``run_part_b.build_runner``'s stub has a
    single-linear block with no ``self_attn`` and no ``mlp``, and this route needs the
    two-sublayer fixture. ``run_part_b.py`` is NOT edited (``tests/test_positions.py``
    pins its source hash); the fixture gained an opt-in flag instead.
    """
    if not args.stub:
        return build_runner(args)

    from tests.stub_model import build_stub

    tokens = stimuli.tokens_per_image(args.canvas)
    stub = build_stub(
        tokens_per_image=min(tokens, 16), seed=args.seed, sublayers=True
    )
    runner = Runner(
        model=stub.model,
        processor=stub.processor,
        canvas=args.canvas,
        tokens_per_image=min(tokens, 16),
        image_pad_id=stub.image_pad_id,
    )
    return {
        "runner": runner,
        "stamp": {
            "model_id": "STUB-random-init-two-sublayer",
            "is_anchor_model": False,
            "dtype": "float32",
            "device": "cpu",
            "scope_note": "STUB RUN. Shape check only. No number here is evidence.",
        },
        "is_stub": True,
    }


def arm_seed(base_seed: int, item_id: str, layer: int, alpha: float, arm: str) -> int:
    """Deterministic per-cell draw seed, recorded on the row so it cannot be re-rolled."""
    key = f"{base_seed}|sublayer|{item_id}|{layer}|{alpha}|{arm}".encode("utf-8")
    return int(hashlib.sha256(key).hexdigest()[:8], 16)


def signs_for(kind: str, n_spans: int) -> Tuple[float, ...]:
    if kind == "swap":
        return hooks_mod.swap_signs(n_spans, 0, 1)
    if kind == "sham":
        return hooks_mod.sham_signs(n_spans, 0, 1)
    raise SystemExit(f"unknown sign pattern {kind!r}")


# --------------------------------------------------------------------------- #
# the directions, one per site
# --------------------------------------------------------------------------- #


def estimate_site_deltas(
    runner: Runner,
    prepared: Sequence[Any],
    layer: int,
    sites: Sequence[str],
) -> Dict[str, Dict[str, Any]]:
    """``site -> {"delta": vector, "token_norm_mean": float, "n_cells": int}`` at ``layer``.

    The SAME estimator as ``engine.estimate_delta``: the mean over fit cells of
    ``mean h[slot 0] - mean h[slot 1]``. Only the capture SITE changes, and all sites are
    captured in ONE forward pass per cell so that no site can accidentally be fitted on a
    different set of cells than another.
    """
    import torch
    from contextlib import ExitStack

    totals: Dict[str, Any] = {}
    norm_totals: Dict[str, float] = {site: 0.0 for site in sites}
    count = 0
    for prepared_cell in prepared:
        inputs, spans = runner.encode(prepared_cell.prompt_text, prepared_cell.images)
        with ExitStack() as stack:
            stores = {
                site: stack.enter_context(
                    hooks_mod.capture_span_means_at(
                        runner.model, [layer], spans, site=site
                    )
                )
                for site in sites
            }
            runner.forward(inputs)
            for site in sites:
                captured = stores[site][layer]
                means = captured["means"]
                difference = (means[0] - means[1]).detach().float().cpu()
                totals[site] = (
                    difference if site not in totals else totals[site] + difference
                )
                norm_totals[site] += float(captured["token_norm_mean"])
        count += 1
    if count == 0:
        raise SystemExit("no fit cells were supplied, so there is no direction")
    return {
        site: {
            "delta": totals[site] / count,
            "token_norm_mean": norm_totals[site] / count,
            "n_cells": count,
        }
        for site in sites
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Sublayer granularity of the index exchange")
    ap.add_argument("--set", dest="setdir", default=None,
                    help="required for a run; omitted for --reanalyse")
    ap.add_argument("--outdir", default=None,
                    help="required for a run; omitted for --reanalyse")
    ap.add_argument("--layer", type=int, default=12)
    ap.add_argument("--alphas", default="1.0,2.5,5.0,10.0")
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--arms", default="", help="comma list; empty means every arm")
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260819)
    ap.add_argument(
        "--delta-in",
        default=None,
        help="transfer the RESIDUAL-STREAM delta from a previous run. The attention and "
             "MLP deltas are always fitted here, because no previous run captured them.",
    )
    ap.add_argument(
        "--fit-only",
        action="store_true",
        help="fit the three site deltas, print their norms and the relative injection "
             "each alpha would produce at each site, write site_scales.json and stop. "
             "Run this FIRST: a shared alpha grid across sites is not a comparison until "
             "the per-site norm scale is known.",
    )
    ap.add_argument(
        "--reanalyse",
        default=None,
        metavar="SUBLAYER_JSON",
        help="re-run the analysis over an EXISTING sublayer.json and rewrite its "
             "analysis.json beside it. No model is loaded and no cell is re-scored, so "
             "the rows are exactly the ones the battery produced. Used when the "
             "analysis rules change after a run; the previous analysis.json is kept as "
             "analysis-superseded-<n>.json rather than destroyed.",
    )
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    if args.reanalyse:
        return reanalyse(Path(args.reanalyse), seed=args.seed)
    if not args.setdir or not args.outdir:
        raise SystemExit("--set and --outdir are required unless --reanalyse is used")

    if args.model is None:
        from idxbind.model import ANCHOR_MODEL_ID

        args.model = ANCHOR_MODEL_ID

    import torch

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    refuse_overwrite(outdir / "sublayer.json", args.force)

    layer = int(args.layer)
    alphas = parse_floats(args.alphas)
    requested = [a.strip() for a in args.arms.split(",") if a.strip()]
    known = {arm for arm, _, _, _ in ARMS}
    unknown = [a for a in requested if a not in known]
    if unknown:
        raise SystemExit(f"unknown arms {unknown}; known arms are {sorted(known)}")
    arms = [row for row in ARMS if not requested or row[0] in requested]
    if not arms:
        raise SystemExit("no arms selected")

    split = stimuli.load_split(setdir)
    items = {item.item_id: item for item in stimuli.load_items(setdir)}
    fit_ids = list(split["fit_ids"])
    test_ids = list(split["test_ids"])
    if args.limit_fit:
        fit_ids = fit_ids[: args.limit_fit]
    if args.limit_test:
        test_ids = test_ids[: args.limit_test]
    if set(fit_ids) & set(test_ids):
        raise SystemExit("fit and test ids overlap; refusing to fit on the test set")

    built = build_runner_for_sublayer(args)
    runner: Runner = built["runner"]
    n_layers_present = hooks_mod.n_layers(runner.model)
    if layer >= n_layers_present:
        raise SystemExit(
            f"layer {layer} does not exist; this model has {n_layers_present} layers"
        )
    # Fail before any compute is spent if the architecture does not expose the sites.
    for site in ("attn", "mlp"):
        hooks_mod.sublayer_module(runner.model, layer, site)

    started = time.time()

    prepared_fit = fit_cells(
        [items[i] for i in fit_ids], setdir, args.question, args.legend
    )
    fitted = estimate_site_deltas(
        runner, prepared_fit, layer, sites=("layer", "attn", "mlp")
    )
    delta_provenance: Dict[str, Any] = {
        "fit_ids": fit_ids,
        "n_fit_cells": len(prepared_fit),
        "layer": layer,
        "question": args.question,
        "legend": args.legend,
        "setdir": str(setdir),
        "transferred_from": None,
        "sites_fitted_here": ["layer", "attn", "mlp"],
    }

    if args.delta_in:
        loaded = torch.load(args.delta_in, map_location="cpu")
        transferred = {int(k): v for k, v in loaded["delta"].items()}
        if layer not in transferred:
            raise SystemExit(f"the transferred delta has no vector for layer {layer}")
        prior = dict(loaded["provenance"])
        overlap = sorted(set(prior.get("fit_ids") or []) & set(test_ids))
        if overlap:
            raise SystemExit(
                f"the transferred delta was fitted on items {overlap} that are in this "
                "run's TEST set. Refusing to report a rate on items it was fitted on."
            )
        # The residual-stream delta is REPLACED by the transferred one so that
        # layer_index reproduces the published whole-layer arm exactly. The locally
        # fitted residual delta is kept alongside it as a cross-check, never silently
        # dropped, and their cosine is reported.
        local_layer_delta = fitted["layer"]["delta"]
        transferred_delta = transferred[layer].detach().float().cpu()
        cosine = float(
            torch.dot(local_layer_delta, transferred_delta)
            / (local_layer_delta.norm() * transferred_delta.norm())
        )
        delta_provenance.update({
            "transferred_from": str(args.delta_in),
            "transferred_prior": prior,
            "cosine_local_vs_transferred_layer_delta": cosine,
            "sites_fitted_here": ["attn", "mlp"],
        })
        fitted["layer"] = {
            "delta": transferred_delta,
            "token_norm_mean": fitted["layer"]["token_norm_mean"],
            "n_cells": fitted["layer"]["n_cells"],
        }

    site_report = {
        site: {
            "delta_norm": float(torch.linalg.vector_norm(fitted[site]["delta"])),
            "token_norm_mean": fitted[site]["token_norm_mean"],
            "n_fit_cells": fitted[site]["n_cells"],
        }
        for site in ("layer", "attn", "mlp")
    }
    read_decomposition = read_decomposition_of(fitted)

    torch.save(
        {
            "delta": {site: fitted[site]["delta"] for site in fitted},
            "provenance": delta_provenance,
            "site_report": site_report,
        },
        outdir / "delta_sites.pt",
    )

    # THE SANITY PREVIEW, printed before any battery runs. The alpha grid is only
    # meaningful once these are known: relative_injection = alpha * delta_norm_site /
    # token_norm_mean_site, and a grid that lands every site at a wildly different
    # relative injection is not a comparison. --fit-only stops here so the scales can be
    # read for a few pounds of compute before the battery is committed to.
    print("SITE SCALES (read these before trusting any alpha grid):")
    for site in ("layer", "attn", "mlp"):
        report = site_report[site]
        print(
            f"  {site:>5}: ||delta|| = {report['delta_norm']:.6g}   "
            f"mean per-token norm = {report['token_norm_mean']:.6g}   "
            f"ratio = {report['delta_norm'] / report['token_norm_mean']:.6g}"
        )
        print("           relative injection at " + ", ".join(
            f"alpha {a:g}: {a * report['delta_norm'] / report['token_norm_mean']:.4g}"
            for a in alphas
        ))
    print("READ DECOMPOSITION: " + json.dumps(
        {k: v for k, v in read_decomposition.items() if k != "note"}, sort_keys=True
    ))
    if args.fit_only:
        (outdir / "site_scales.json").write_text(
            json.dumps(
                {
                    "layer": layer,
                    "alphas": alphas,
                    "site_report": site_report,
                    "read_decomposition": read_decomposition,
                    "delta_provenance": delta_provenance,
                },
                indent=2, sort_keys=True,
            ),
            encoding="utf-8",
        )
        print(f"--fit-only: stopped after fitting. {outdir / 'site_scales.json'}")
        return 0

    rows: List[Dict[str, Any]] = []
    handle = (outdir / "cells.jsonl").open("w", encoding="utf-8")
    try:
        for item_id in test_ids:
            item = items[item_id]
            images = engine.load_images(setdir, item)
            for spec in base_specs(item, args.question, args.legend):
                prepared = engine.prepare(item, spec, images)
                _inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
                clean = runner.score(
                    prepared.prompt_text, prepared.images, prepared.labels
                )
                clean_slot = engine.chosen_slot(clean, prepared.legend)
                base = {
                    "item_id": item_id,
                    "order": list(spec.order),
                    "query_scene": spec.query_scene,
                    "legend_id": spec.legend_id,
                    "question": args.question,
                    "gt_slot": (
                        spec.gt_presented_position if args.question == "index" else None
                    ),
                    "clean_slot": clean_slot,
                    "clean_label": clean.chosen,
                    "clean_margin": clean.margin,
                    "spans": [list(s) for s in clean.spans],
                    "n_tokens": clean.n_tokens,
                    "layer": layer,
                }
                for alpha in alphas:
                    for arm, site, vector_kind, sign_kind in arms:
                        seed = arm_seed(args.seed, item_id, layer, alpha, arm)
                        if vector_kind == "delta_layer":
                            vector = fitted["layer"]["delta"]
                            vector_site = "layer"
                        elif vector_kind == "delta_site":
                            vector = fitted[site]["delta"]
                            vector_site = site
                        elif vector_kind == "random_site":
                            vector = hooks_mod.matched_random_direction(
                                fitted[site]["delta"], seed=seed
                            )
                            vector_site = site
                        else:
                            raise SystemExit(f"unknown vector kind {vector_kind!r}")
                        signs = signs_for(sign_kind, len(spans))
                        record: Dict[str, Any] = {}
                        with hooks_mod.patch_directional_at(
                            runner.model, layer, spans, vector, alpha, signs,
                            site=site, record=record,
                        ):
                            cell = runner.score(
                                prepared.prompt_text, prepared.images, prepared.labels
                            )
                        delta_norm = float(torch.linalg.vector_norm(vector))
                        token_norm = float(fitted[site]["token_norm_mean"])
                        row = dict(base)
                        row.update({
                            "condition": CONDITION,
                            "arm": arm,
                            "site": site,
                            "vector_kind": vector_kind,
                            "vector_site": vector_site,
                            "sign_kind": sign_kind,
                            "signs": list(signs),
                            "alpha": alpha,
                            "seed": seed,
                            "delta_norm_site": delta_norm,
                            "token_norm_mean_site": token_norm,
                            "relative_injection": (
                                alpha * delta_norm / token_norm
                                if token_norm > 0.0 else None
                            ),
                            # The site the HOOK reports it landed on, recorded beside
                            # the site the arm table CLAIMS. An arm that names one site
                            # and patches another is otherwise invisible, and it is the
                            # most dangerous defect available here.
                            "site_measured": record.get("site"),
                            "landed": bool(record.get("landed")),
                            "max_abs_change": record.get("max_abs_change"),
                            # MEASURED per-token injected norm. The claim
                            # "relative_injection is what this arm actually did" is
                            # checkable off the artifact against alpha * delta_norm_site.
                            "injected_norm_mean": record.get("injected_norm_mean"),
                            "injected_norm_expected": alpha * delta_norm,
                            "relative_injection_measured": (
                                (record.get("injected_norm_mean") or 0.0)
                                / record["token_norm_mean_before"]
                                if record.get("token_norm_mean_before") else None
                            ),
                            "token_norm_mean_before": record.get(
                                "token_norm_mean_before"
                            ),
                            "token_norm_mean_after": record.get(
                                "token_norm_mean_after"
                            ),
                            "patched_label": cell.chosen,
                            "patched_slot":
                                prepared.legend.presented_position_for_label(
                                    cell.chosen
                                ),
                            "patched_margin": cell.margin,
                            "patched_logits": list(cell.logits),
                            "wiring_check_only": arm in WIRING_ONLY,
                        })
                        rows.append(row)
                        handle.write(json.dumps(row, sort_keys=True) + "\n")
    finally:
        handle.close()

    payload = {
        "part": "SUBLAYER",
        "question": args.question,
        "model": built["stamp"],
        "split": {"fit_ids": fit_ids, "test_ids": test_ids, "mode": split["mode"]},
        "delta_provenance": delta_provenance,
        "site_report": site_report,
        "read_decomposition": read_decomposition,
        "layer": layer,
        "alphas": alphas,
        "arms": [list(row) for row in arms],
        "wiring_only_arms": list(WIRING_ONLY),
        "comparisons": [list(pair) for pair in COMPARISONS],
        "n_rows": len(rows),
        "wall_clock_seconds": time.time() - started,
        "rows": rows,
        "note": (
            "Rates are derived in analyse_sublayer from these rows, never here. "
            "mlp_identity is a WIRING CHECK, not evidence: adding a vector to the MLP "
            "output is arithmetically identical to adding it to the layer output, so its "
            "only admissible outcome is equality with layer_index."
        ),
    }
    write_artifact(
        outdir / "sublayer.json",
        payload,
        config={
            "part": "SUBLAYER",
            "setdir": str(setdir),
            "layer": layer,
            "alphas": alphas,
            "arms": [row[0] for row in arms],
            "question": args.question,
            "legend": args.legend,
            "stub": bool(args.stub),
        },
        seeds={"stimulus_seed": split["seed"], "arm_seed_base": args.seed},
    )
    analysis = analyse_sublayer(payload, seed=args.seed)
    (outdir / "analysis.json").write_text(
        json.dumps(analysis, indent=2, sort_keys=True), encoding="utf-8"
    )
    print(f"rows: {len(rows)}  artifact: {outdir / 'sublayer.json'}")
    print(json.dumps(analysis.get("wiring_check", {}), indent=2, sort_keys=True))
    print(analysis["verdict_hint"])
    return 0


# --------------------------------------------------------------------------- #
# the read decomposition: no extra forward passes, computed from the vectors alone
# --------------------------------------------------------------------------- #


def read_decomposition_of(fitted: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """How much of the layer's slot direction each sublayer CONTRIBUTES.

    This is orthogonal evidence to the patching arms: it says what each sublayer writes,
    not whether writing it suffices. It costs nothing beyond the vectors already fitted.

    It is capable of returning zero: a sublayer that writes no slot signal gives a cosine
    near zero and a norm fraction near zero. ``tests/test_sublayer.py`` builds exactly
    that case and asserts it, so the statistic is not pinned high by arithmetic.
    """
    import torch

    def cosine(a: Any, b: Any) -> Optional[float]:
        na, nb = float(a.norm()), float(b.norm())
        if na == 0.0 or nb == 0.0:
            return None
        return float(torch.dot(a.float(), b.float()) / (na * nb))

    layer_delta = fitted["layer"]["delta"].float()
    attn_delta = fitted["attn"]["delta"].float()
    mlp_delta = fitted["mlp"]["delta"].float()
    layer_norm = float(layer_delta.norm())
    return {
        "cosine_attn_vs_layer": cosine(attn_delta, layer_delta),
        "cosine_mlp_vs_layer": cosine(mlp_delta, layer_delta),
        "cosine_attn_plus_mlp_vs_layer": cosine(attn_delta + mlp_delta, layer_delta),
        "cosine_attn_vs_mlp": cosine(attn_delta, mlp_delta),
        "norm_fraction_attn": (
            float(attn_delta.norm()) / layer_norm if layer_norm else None
        ),
        "norm_fraction_mlp": (
            float(mlp_delta.norm()) / layer_norm if layer_norm else None
        ),
        "note": (
            "The layer's slot delta is NOT the sum of the two sublayer slot deltas in "
            "general: the layer delta accumulates everything the residual stream already "
            "carried on entry to the layer, and the MLP is fed a layer-normed input. "
            "These numbers describe alignment and relative size, not an exact budget, and "
            "must not be reported as one."
        ),
    }


# --------------------------------------------------------------------------- #
# analysis
# --------------------------------------------------------------------------- #


def directional_summary(cells: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Does this arm move answers in BOTH directions, or only one?

    ADDED after the first battery, which produced two arms that cleared the
    matched-random bar on a statistic a ONE-WAY LABEL DRIFT satisfies just as well as an
    exchange does. A flip rate cannot tell the two apart, and nothing else in the
    analysis was looking.

    An EXCHANGE swaps slot identity, so it must move cells whose answer is slot 0 towards
    slot 1 AND cells whose answer is slot 1 towards slot 0. An intervention that only ever
    pushes towards one label is a bias or a collapse, whatever its flip rate.

    Two flags, and NEITHER is an arbitrary threshold, which matters because a threshold
    chosen after seeing the numbers is not a gate:

    * ``one_directional``: the weaker direction moved EXACTLY ZERO cells while the
      stronger one moved some. Zero is not a cutoff, it is the statement that across every
      opportunity the intervention never once moved an answer the other way, which no
      exchange can satisfy.
    * ``constant_answer``: every scored cell returned the SAME label. The readout has
      stopped reading the input, so its flip rate is arithmetic about the ground-truth
      balance rather than a measurement.

    ``symmetry`` is reported as a description and is NOT gated on, precisely because any
    cutoff for it would have to be picked by eye.
    """
    scored = [row for row in cells if row.get("clean_slot") == row.get("gt_slot")]
    if not scored:
        return {"n_scored": 0, "available": False}
    gt0 = [row for row in scored if row["gt_slot"] == 0]
    gt1 = [row for row in scored if row["gt_slot"] == 1]
    flips_0_to_1 = sum(1 for row in gt0 if row["patched_slot"] == 1)
    flips_1_to_0 = sum(1 for row in gt1 if row["patched_slot"] == 0)
    rate_0_to_1 = flips_0_to_1 / len(gt0) if gt0 else None
    rate_1_to_0 = flips_1_to_0 / len(gt1) if gt1 else None
    rates = [r for r in (rate_0_to_1, rate_1_to_0) if r is not None]
    strongest = max(rates) if rates else 0.0
    weakest = min(rates) if rates else 0.0
    labels = {row["patched_label"] for row in scored}
    return {
        "available": True,
        "n_scored": len(scored),
        "n_gt_slot0": len(gt0),
        "n_gt_slot1": len(gt1),
        "flips_slot0_to_slot1": flips_0_to_1,
        "flips_slot1_to_slot0": flips_1_to_0,
        "rate_slot0_to_slot1": rate_0_to_1,
        "rate_slot1_to_slot0": rate_1_to_0,
        "symmetry": (weakest / strongest) if strongest > 0.0 else None,
        "one_directional": bool(strongest > 0.0 and weakest == 0.0),
        "distinct_patched_labels": sorted(labels),
        "constant_answer": len(labels) == 1,
    }


def item_rates(
    rows: Sequence[Dict[str, Any]], alpha: Any, arm: str
) -> Dict[str, float]:
    """Per-item flip rate at one (alpha, arm). THE UNIT IS THE ITEM."""
    by_item: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        if row["alpha"] == alpha and row["arm"] == arm:
            by_item.setdefault(row["item_id"], []).append(row)
    out: Dict[str, float] = {}
    for item_id, cells in by_item.items():
        summary = engine.flip_summary(cells)
        if summary.flip_rate is not None:
            out[item_id] = summary.flip_rate
    return out


#: Relative tolerance for the mlp_identity wiring check, by model dtype. Not a fudge
#: factor: it is the size of the last-bits disagreement that float non-associativity
#: guarantees, and it is recorded on the artifact so a reader can see what bar was used.
IDENTITY_TOLERANCE_BY_DTYPE = {
    "float32": 1e-4,
    "float16": 5e-3,
    "bfloat16": 5e-2,
}
DEFAULT_IDENTITY_TOLERANCE = 5e-2

#: RECALIBRATED after the first battery, see the adjudication in
#: the sublayer granularity note, section 11.
#:
#: The original bar was "zero label disagreements" over ALL pairs. That clause fired on
#: 3 of 576 pairs whose margins were 0.0000 against 0.1250, which is one bfloat16 grid
#: step. It was measuring the readout's argmax tie-break, not the wiring. An arithmetic
#: identity that is exact in real arithmetic can still flip an argmax when the two
#: candidates are EXACTLY TIED, because float addition is not associative and a tie is
#: decided by the last bit. That is a coin the readout has to toss, not a disagreement
#: about the computation.
#:
#: The threshold used to exclude those pairs is NOT invented here. It is
#: ``idxbind.scoring.NEAR_TIE_MARGIN``, which predates this route, is documented as "TWO
#: bfloat16 grid steps at logit magnitude", and is anchored to a measured figure in
#: the defensibility audit, item A2. Importing it rather than declaring a new number is the point.
#:
#: Loosening one clause without adding others would leave a gate that cannot fail, so
#: two clauses were ADDED, and neither is an arbitrary constant:
#:   * MIN_CONFIDENT_FRACTION stops the exclusion from eating the sample. If most pairs
#:     are near ties the confident-mismatch clause is vacuous and the check must refuse.
#:   * IDENTITY_DISCRIMINATION_RATIO makes the bar self-calibrating against the run's own
#:     measured scale for a REAL site difference, so no fixed tolerance can be too loose.
#:     The reference is the tightest genuinely-different comparison available.
MIN_CONFIDENT_FRACTION = 0.5
IDENTITY_DISCRIMINATION_RATIO = 0.5
#: The reference arms for the discrimination clause, most demanding first. attn_index
#: uses the SAME vector at a different site, so it is the smallest real site difference
#: the run contains and therefore the hardest reference to beat.
DISCRIMINATION_REFERENCE_ARMS = ("attn_index", "attn_site", "mlp_site")


def analyse_sublayer(
    payload: Dict[str, Any],
    seed: int = 20260819,
    identity_tolerance: Optional[float] = None,
) -> Dict[str, Any]:
    """Every arm reported. Fixed comparison list. No selection."""
    rows = list(payload["rows"])
    alphas = list(payload["alphas"])
    arm_names = [row[0] for row in payload["arms"]]
    if identity_tolerance is None:
        dtype = str((payload.get("model") or {}).get("dtype", "")).replace("torch.", "")
        identity_tolerance = IDENTITY_TOLERANCE_BY_DTYPE.get(
            dtype, DEFAULT_IDENTITY_TOLERANCE
        )
    out: Dict[str, Any] = {
        "part": "SUBLAYER",
        "layer": payload["layer"],
        "site_report": payload.get("site_report"),
        "read_decomposition": payload.get("read_decomposition"),
        "cells": {},
        "reading": (
            "PASS means one sublayer arm reproduces most of the layer_index flip rate AND "
            "beats its own matched random control on the paired per-item difference with "
            "a BCa interval over ITEMS excluding zero. FAIL means neither does, or both do "
            "equally, or the matched random does as well; that is the distributed-layer "
            "result and is equally reportable. Both are pre-registered."
        ),
    }

    # WIRING CHECK. mlp_identity must equal layer_index cell for cell. It is not evidence.
    wiring: Dict[str, Any] = {"checked": False}
    if "mlp_identity" in arm_names and "layer_index" in arm_names:
        keyed_all: Dict[Tuple[Any, ...], Dict[str, Dict[str, Any]]] = {}
        for row in rows:
            key = (row["item_id"], tuple(row["order"]), row["query_scene"],
                   row["alpha"])
            keyed_all.setdefault(key, {})[row["arm"]] = row
        keyed = {
            key: {arm: row for arm, row in group.items()
                  if arm in ("mlp_identity", "layer_index")}
            for key, group in keyed_all.items()
        }
        pairs = [v for v in keyed.values() if len(v) == 2]
        worst = 0.0
        scale = 0.0
        mismatched = 0
        confident = 0
        mismatched_confident = 0
        for pair in pairs:
            a_row, b_row = pair["layer_index"], pair["mlp_identity"]
            a, b = a_row["patched_logits"], b_row["patched_logits"]
            worst = max(worst, max(abs(x - y) for x, y in zip(a, b)))
            scale = max(scale, max(abs(x) for x in a))
            disagrees = a_row["patched_label"] != b_row["patched_label"]
            if disagrees:
                mismatched += 1
            # A pair is CONFIDENT when neither side sits inside the near-tie band, so
            # the argmax is not being decided by the last representable bit.
            if (abs(a_row["patched_margin"]) > NEAR_TIE_MARGIN
                    and abs(b_row["patched_margin"]) > NEAR_TIE_MARGIN):
                confident += 1
                if disagrees:
                    mismatched_confident += 1
        tolerance = float(identity_tolerance) * max(1.0, scale)
        confident_fraction = confident / len(pairs) if pairs else 0.0

        # The discrimination clause: how big is a difference this run KNOWS is real?
        reference_arm = None
        reference_worst = None
        for candidate in DISCRIMINATION_REFERENCE_ARMS:
            if candidate not in arm_names:
                continue
            values = []
            for key_, group in keyed_all.items():
                if "layer_index" in group and candidate in group:
                    a = group["layer_index"]["patched_logits"]
                    c = group[candidate]["patched_logits"]
                    values.append(max(abs(x - y) for x, y in zip(a, c)))
            if values:
                reference_arm = candidate
                reference_worst = max(values)
                break
        discrimination_ratio = (
            worst / reference_worst
            if reference_worst not in (None, 0.0) else None
        )

        clauses = {
            "logit_difference_within_tolerance": bool(pairs) and worst <= tolerance,
            "no_confident_label_disagreement": mismatched_confident == 0,
            "enough_confident_pairs": confident_fraction >= MIN_CONFIDENT_FRACTION,
            "identity_tighter_than_a_real_site_difference": (
                discrimination_ratio is not None
                and discrimination_ratio <= IDENTITY_DISCRIMINATION_RATIO
            ),
        }
        wiring = {
            "checked": True,
            "n_pairs": len(pairs),
            "max_abs_logit_difference": worst,
            "logit_scale": scale,
            "relative_tolerance": float(identity_tolerance),
            "tolerance": tolerance,
            "n_label_mismatches": mismatched,
            "near_tie_margin": NEAR_TIE_MARGIN,
            "n_confident_pairs": confident,
            "confident_fraction": confident_fraction,
            "min_confident_fraction": MIN_CONFIDENT_FRACTION,
            "n_label_mismatches_confident": mismatched_confident,
            "discrimination_reference_arm": reference_arm,
            "discrimination_reference_max_abs_logit_difference": reference_worst,
            "discrimination_ratio": discrimination_ratio,
            "max_discrimination_ratio": IDENTITY_DISCRIMINATION_RATIO,
            "clauses": clauses,
            "passes": bool(pairs) and all(clauses.values()),
            "why": (
                "Adding a vector to the MLP output is arithmetically identical to adding "
                "it to the layer output, because the layer output IS residual + MLP "
                "output. The two paths must therefore agree. EXACT bit equality is NOT "
                "the bar and is not expected: floating point addition is not associative, "
                "so a + (b + v) and (a + b) + v differ in the last bits, and in bf16 that "
                "is a visible amount. Nor is ZERO label disagreement the bar, because on "
                "an exactly tied cell the argmax is decided by that last bit; those pairs "
                "are excluded by idxbind.scoring.NEAR_TIE_MARGIN, which predates this "
                "route. FOUR clauses must all hold: the max logit difference is within "
                "tolerance; no CONFIDENT pair disagrees on the label; enough pairs are "
                "confident that the previous clause is not vacuous; and the identity "
                "difference is at most half the difference this run measures for a "
                "genuinely different site, so the bar calibrates against the run's own "
                "scale rather than a fixed constant. Any clause failing means the hook "
                "site is wired wrong and every sublayer number in this run is void."
            ),
        }
    out["wiring_check"] = wiring

    # HOOK-LANDED GATE. An arm whose hook did not land on every cell is NOT REPORTED as a
    # null, because a hook that did not land returns 0.0000 and reads as an honest null.
    landed: Dict[str, Any] = {}
    for arm in arm_names:
        cells = [r for r in rows if r["arm"] == arm]
        landed[arm] = {
            "n_cells": len(cells),
            "n_landed": sum(1 for r in cells if r.get("landed")),
            "all_landed": bool(cells) and all(r.get("landed") for r in cells),
            "min_max_abs_change": (
                min((r.get("max_abs_change") or 0.0) for r in cells) if cells else None
            ),
        }
    out["hook_landed"] = landed

    for alpha in alphas:
        entries: Dict[str, Any] = {}
        for arm in arm_names:
            cells = [r for r in rows if r["alpha"] == alpha and r["arm"] == arm]
            if not cells:
                continue
            summary = engine.flip_summary(cells)
            per_item = item_rates(rows, alpha, arm)
            entries[arm] = {
                "flip": summary.as_dict(),
                "directional": directional_summary(cells),
                "site": cells[0]["site"],
                "vector_kind": cells[0]["vector_kind"],
                "sign_kind": cells[0]["sign_kind"],
                "delta_norm_site": cells[0]["delta_norm_site"],
                "token_norm_mean_site": cells[0]["token_norm_mean_site"],
                "relative_injection": cells[0]["relative_injection"],
                "all_landed": landed[arm]["all_landed"],
                "wiring_check_only": arm in payload.get("wiring_only_arms", []),
                "flip_rate_over_items": (
                    sum(per_item.values()) / len(per_item) if per_item else None
                ),
                "flip_ci_over_items": (
                    bootstrap_ci(list(per_item.values()), seed=seed).as_dict()
                    if len(per_item) >= 2 else None
                ),
            }
        # the fixed comparison list
        for target, reference in payload.get("comparisons", COMPARISONS):
            if target not in entries or reference not in entries:
                continue
            a = item_rates(rows, alpha, target)
            b = item_rates(rows, alpha, reference)
            shared = sorted(set(a) & set(b))
            diffs = [a[i] - b[i] for i in shared]
            ci = (
                bootstrap_ci(diffs, seed=seed).as_dict() if len(diffs) >= 2 else None
            )
            entries[target].setdefault("comparisons", {})[reference] = {
                "n_shared_items": len(shared),
                "paired_difference_over_items": (
                    sum(diffs) / len(diffs) if diffs else None
                ),
                "paired_difference_ci": ci,
                "target_exceeds_reference": (
                    bool(ci and ci["low"] > 0.0) if ci else None
                ),
                "fraction_of_reference": (
                    (sum(a[i] for i in shared) / sum(b[i] for i in shared))
                    if shared and sum(b[i] for i in shared) > 0.0 else None
                ),
            }
        if entries:
            out["cells"][f"a{alpha}"] = entries

    #: The ONE comparison that can support a localisation claim for each reported arm.
    #: Fixed here, not chosen after the numbers are in.
    matched_control_of = {"attn_site": "attn_random", "mlp_site": "mlp_random"}
    beaters: List[str] = []
    rejected: List[Dict[str, Any]] = []
    for cell_name, cell in out["cells"].items():
        for arm, entry in cell.items():
            control = matched_control_of.get(arm)
            if control is None or entry.get("wiring_check_only"):
                continue
            comparison = (entry.get("comparisons") or {}).get(control) or {}
            if not comparison.get("target_exceeds_reference"):
                continue
            direction = entry.get("directional") or {}
            # Three ways an arm that CLEARS the matched-random bar is still not a
            # localisation. Each is recorded with its reason rather than dropped
            # silently, because a rejected candidate is part of the result.
            reasons = []
            if not entry.get("all_landed"):
                reasons.append("the hook did not land on every cell")
            if direction.get("one_directional"):
                reasons.append(
                    "the effect is ONE DIRECTIONAL: "
                    f"{direction.get('flips_slot0_to_slot1')} of "
                    f"{direction.get('n_gt_slot0')} cells moved slot 0 to slot 1 and "
                    f"{direction.get('flips_slot1_to_slot0')} of "
                    f"{direction.get('n_gt_slot1')} moved slot 1 to slot 0. That is a "
                    "label drift, not an exchange"
                )
            if direction.get("constant_answer"):
                reasons.append(
                    "the patched answer is CONSTANT across every scored cell, so the "
                    "readout has stopped reading the input and its flip rate is "
                    "arithmetic about the ground-truth balance"
                )
            if reasons:
                rejected.append({
                    "arm": arm, "cell": cell_name, "control": control,
                    "paired_difference": comparison.get(
                        "paired_difference_over_items"
                    ),
                    "reasons": reasons,
                })
                continue
            if arm not in beaters:
                beaters.append(arm)
    beaters = sorted(beaters)
    out["rejected_candidates"] = rejected
    out["arms_beating_their_matched_random"] = beaters
    if not wiring.get("passes", False) and wiring.get("checked"):
        out["verdict_hint"] = (
            "VOID: the mlp_identity wiring check did not return bit equality with "
            "layer_index, so the sublayer hook site is wrong and no number in this run "
            "is interpretable. This is a hint, not the verdict; read the table."
        )
    elif beaters:
        out["verdict_hint"] = (
            f"SUBLAYER LOCALISED at {beaters}. This is a hint, not the verdict; read the "
            "per-arm table, including whether the arm reproduces most of layer_index and "
            "whether its sham also moved."
        )
    elif rejected:
        out["verdict_hint"] = (
            "DISTRIBUTED ACROSS THE LAYER. "
            f"{len(rejected)} arm-by-alpha cell(s) cleared the matched-random bar but "
            "were rejected as localisations for the reasons in rejected_candidates "
            "(one-directional drift, constant answer, or a hook that did not land). "
            "This is a hint, not the verdict; read the per-arm table AND the "
            "directional breakdown."
        )
    else:
        out["verdict_hint"] = (
            "DISTRIBUTED ACROSS THE LAYER: no sublayer arm beat its matched random "
            "control at any alpha. This is a hint, not the verdict; read the per-arm "
            "table."
        )
    return out


if __name__ == "__main__":
    raise SystemExit(main())
