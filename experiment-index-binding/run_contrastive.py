"""Answer-position contrastive directions: fit, control, inject.

Governed by `the contrastive prompt pre-registration`. Read it
first. This script computes numbers; it does not decide a verdict, and the summary it
prints is a table to be read by hand, not an auto-verdict.

    %PY% run_contrastive.py --set out/sets/distinct-60 --outdir out/contrastive-sanity \
        --limit-fit 4 --limit-test 4 --layers 12 --alphas -2,-1,1,2 --sanity

Stages, in order, all written to one artifact:

  1. FIT. Arm A under both legends, Arm B1 and Arm B2, on the FIT ids only.
     Plus the two control fits: grey-image (C2) and label-shuffle (C5).
  2. GEOMETRY. Norms, and every cosine the reading rule needs: legend against legend
     (C1), real against grey (C2), real against shuffled (C5), Arm A against Arm B,
     and, if a Part B artifact is supplied, the answer-position direction against the
     banked IMAGE-TOKEN direction (H2).
  3. CAUSAL. On the TEST ids only: base, then injection at each layer and each alpha,
     for the real direction and for every control direction, all through the same
     code path.

Nothing is claimed here about the real model. Every stub run is labelled as a stub and
is evidence of nothing.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from idxbind import contrastive as ct, engine, hooks as hooks_mod, stats, stimuli
from idxbind.artifacts import write_artifact
from idxbind.scoring import Runner

from run_part_b import build_runner, parse_floats, parse_ints, refuse_overwrite


def load_images_by_item(setdir: Path, items: Sequence[stimuli.Item]) -> Dict[str, List[Any]]:
    return {item.item_id: engine.load_images(setdir, item) for item in items}


def fit_all(
    runner: Runner,
    items: Sequence[stimuli.Item],
    images_by_item: Dict[str, List[Any]],
    layers: Sequence[int],
    seed: int,
) -> Dict[str, Any]:
    """Every fitted direction, real and control, keyed by name."""
    out: Dict[str, Any] = {"directions": {}, "n_pairs": {}, "pairs": {}}

    def record(name: str, pairs) -> None:
        vectors, count = ct.fit_direction(runner, pairs, layers)
        out["directions"][name] = vectors
        out["n_pairs"][name] = count
        out["pairs"][name] = [pair.as_dict() for pair in pairs]

    a_identity = ct.arm_a_pairs(items, images_by_item, legend_id="identity")
    a_swapped = ct.arm_a_pairs(items, images_by_item, legend_id="swapped")
    record("A_identity", a_identity)
    record("A_swapped", a_swapped)

    # C5, the label-shuffle null, on the primary arm.
    record("A_identity_shuffled", ct.shuffle_pairs(a_identity, seed))

    # C2, the no-image gate: identical prompts, uniform grey pictures.
    # Arm A cannot use a uniform grey control: greying both pictures makes the two
    # members the same input and the control direction is zero by arithmetic. Two
    # distinct noise pictures keep the order manipulation and remove the object.
    noise = ct.noise_like(seed)
    record(
        "A_identity_noimg",
        [ct.with_images(pair, noise) for pair in a_identity],
    )

    b1 = ct.arm_b_pairs(items, images_by_item, sub="B1")
    b2 = ct.arm_b_pairs(items, images_by_item, sub="B2")
    record("B1", b1)
    record("B2", b2)
    record("B1_grey", [ct.with_images(pair, ct.grey_like) for pair in b1])
    record("B1_shuffled", ct.shuffle_pairs(b1, seed + 1))

    # Arm C, the object-varied question. Governed by the object arm pre-registration.
    # C1 names the two shapes present, C2 names two shapes present in neither picture
    # and is therefore the off-target object control.
    c1 = ct.arm_c_pairs(items, images_by_item, sub="C1")
    c2 = ct.arm_c_pairs(items, images_by_item, sub="C2")
    record("C1_object", c1)
    record("C2_object", c2)
    record("C1_object_shuffled", ct.shuffle_pairs(c1, seed + 2))

    # C1's decomposition.
    slot, letter = ct.decompose_legends(
        out["directions"]["A_identity"], out["directions"]["A_swapped"]
    )
    out["directions"]["A_slot"] = slot
    out["directions"]["A_letter"] = letter
    out["n_pairs"]["A_slot"] = out["n_pairs"]["A_identity"]
    out["n_pairs"]["A_letter"] = out["n_pairs"]["A_identity"]

    # C3, the text-only gate for Arm B. One representative question pair per item is
    # enough, and the mean over items is the direction.
    out["directions"]["B1_textonly"] = _textonly_direction(runner, b1, layers)
    out["n_pairs"]["B1_textonly"] = len(b1)
    return out


def _textonly_direction(runner: Runner, pairs, layers: Sequence[int]) -> Dict[int, Any]:
    """Control C3: the Arm B contrast with the vision blocks removed entirely."""
    from idxbind.prompts import CHAT_FOOTER, CHAT_HEADER, VISION_END, VISION_START, IMAGE_PAD

    def question_of(text: str) -> str:
        body = text[len(CHAT_HEADER):-len(CHAT_FOOTER)]
        while VISION_START in body:
            start = body.index(VISION_START)
            stop = body.index(VISION_END) + len(VISION_END)
            body = body[:start] + body[stop:]
        return body.replace(IMAGE_PAD, "")

    totals: Dict[int, Any] = {}
    count = 0
    for pair in pairs:
        pos = ct.textonly_last_state(runner, question_of(pair.pos.prompt_text), layers)
        neg = ct.textonly_last_state(runner, question_of(pair.neg.prompt_text), layers)
        for layer in layers:
            difference = pos[layer] - neg[layer]
            totals[layer] = difference if layer not in totals else totals[layer] + difference
        count += 1
    if count == 0:
        raise ValueError("no pairs for the text-only control")
    return {layer: totals[layer] / count for layer in layers}


def geometry(directions: Dict[str, Dict[int, Any]], layers: Sequence[int]) -> Dict[str, Any]:
    """Norms and every pre-registered cosine, per layer."""
    norms = {
        name: {str(layer): ct.l2(vectors[layer]) for layer in layers if layer in vectors}
        for name, vectors in directions.items()
    }
    wanted: Tuple[Tuple[str, str, str], ...] = (
        ("C1_legend", "A_identity", "A_swapped"),
        ("C2_noimg_A", "A_identity", "A_identity_noimg"),
        ("C5_shuffle_A", "A_identity", "A_identity_shuffled"),
        ("C2_grey_B1", "B1", "B1_grey"),
        ("C3_textonly_B1", "B1", "B1_textonly"),
        ("C5_shuffle_B1", "B1", "B1_shuffled"),
        ("armA_vs_armB1", "A_identity", "B1"),
        ("armA_slot_vs_letter", "A_slot", "A_letter"),
        ("armB1_vs_armB2", "B1", "B2"),
        ("armC1_vs_armC2", "C1_object", "C2_object"),
        ("armB1_vs_armC1", "B1", "C1_object"),
        ("armA_vs_armC1", "A_identity", "C1_object"),
        ("C5_shuffle_C1", "C1_object", "C1_object_shuffled"),
    )
    cosines: Dict[str, Dict[str, Optional[float]]] = {}
    for name, left, right in wanted:
        if left not in directions or right not in directions:
            continue
        row: Dict[str, Optional[float]] = {}
        for layer in layers:
            try:
                row[str(layer)] = ct.cosine(directions[left][layer], directions[right][layer])
            except Exception as error:            # zero vector, shape mismatch
                row[str(layer)] = None
                row[str(layer) + "_error"] = str(error)   # type: ignore[assignment]
        cosines[name] = row

    # Cosine is scale blind, and a control direction that is the ZERO vector is the
    # single most informative outcome a control fit can have: it says the contrast is
    # not recoverable at all under that ablation. Cosine cannot express it, so the
    # norm ratio is recorded beside every gate cosine.
    ratios: Dict[str, Dict[str, Optional[float]]] = {}
    for name, left, right in wanted:
        if left not in directions or right not in directions:
            continue
        row2: Dict[str, Optional[float]] = {}
        for layer in layers:
            base = norms.get(left, {}).get(str(layer))
            other = norms.get(right, {}).get(str(layer))
            row2[str(layer)] = None if not base else (other / base if other is not None else None)
        ratios[name] = row2
    return {"norms": norms, "cosines": cosines, "norm_ratios": ratios}


def banked_image_direction(path: Optional[str]) -> Optional[Dict[int, Any]]:
    """H2: the IMAGE-TOKEN direction from an existing Part B artifact, if supplied."""
    if not path:
        return None
    import torch

    from idxbind.artifacts import load_artifact

    # The banked Part B direction is stored as a torch file (`delta.pt`) whose
    # payload is {"delta": {layer: tensor}, "provenance": {...}}. The JSON artifact
    # beside it does NOT carry the vectors, so a .pt path is accepted directly.
    if str(path).endswith(".pt"):
        blob = torch.load(path, map_location="cpu")
        raw_pt = blob["delta"] if isinstance(blob, dict) and "delta" in blob else blob
        return {
            int(layer): vector.detach().to(torch.float32)
            for layer, vector in raw_pt.items()
        }

    document = load_artifact(path)
    payload = document["payload"]
    raw = payload.get("delta") or payload.get("deltas")
    if raw is None:
        raise SystemExit(
            f"{path} carries no 'delta' field, so the image-token comparison cannot be "
            "made from it. Pass a Part B artifact that stores the direction."
        )
    return {int(layer): torch.tensor(vector, dtype=torch.float32) for layer, vector in raw.items()}


def causal(
    runner: Runner,
    items: Sequence[stimuli.Item],
    images_by_item: Dict[str, List[Any]],
    directions: Dict[str, Dict[int, Any]],
    which: Sequence[str],
    layers: Sequence[int],
    alphas: Sequence[float],
    seed: int,
    cosine_ref=None,
) -> Dict[str, Any]:
    """Base plus every injection on the TEST ids. One code path for all conditions."""
    cells = []
    for item in items:
        pairs = ct.arm_a_pairs([item], images_by_item, legend_id="identity")
        cells.append(pairs[0].pos)
        cells.append(pairs[0].neg)

    base_rows = [ct.score_with_injection(runner, cell) for cell in cells]
    conditions: Dict[str, Any] = {}
    control_geometry = {}
    for name in which:
        if name not in directions:
            continue
        for layer in layers:
            if layer not in directions[name]:
                continue
            vector = directions[name][layer]
            random_vector = hooks_mod.matched_random_direction(vector, seed + layer)
            variants = [("real", vector), ("C4_random", random_vector)]
            if cosine_ref is not None:
                reference = directions[cosine_ref][layer]
                record = {
                    "seed": seed + layer,
                    "fitted_norm": ct.l2(vector),
                    "reference_norm": ct.l2(reference),
                }
                if record["fitted_norm"] == 0 or record["reference_norm"] == 0:
                    record.update({
                        "status": "undefined",
                        "reason": "Cosine is undefined for a zero fitted vector or reference axis.",
                    })
                else:
                    control = ct.cosine_matched_direction(vector, reference, seed + layer)
                    variants.append(("C6_cosmatched", control))
                    record.update({
                        "status": "matched",
                        "control_norm": ct.l2(control),
                        "fitted_cosine": ct.cosine(vector, reference),
                        "control_cosine": ct.cosine(control, reference),
                    })
                control_geometry.setdefault(name, {})[str(layer)] = record
            for label, injected in variants:
                for alpha in alphas:
                    rows = [
                        ct.score_with_injection(runner, cell, layer, injected, alpha)
                        for cell in cells
                    ]
                    key = f"{name}|{label}|L{layer}|a{alpha}"
                    summary = ct.flip_rate(base_rows, rows)
                    summary["mean_on_label_mass"] = sum(
                        row["on_label_mass"] for row in rows
                    ) / len(rows)
                    summary["ci95"] = stats.wilson_interval(
                        summary["flips"], summary["n"]
                    )
                    conditions[key] = {"summary": summary, "rows": rows}
    result = {"base_rows": base_rows, "conditions": conditions}
    if cosine_ref is not None:
        result["control_construction"] = {
            "reconstructed": True,
            "reference": cosine_ref,
            "method": "Preserve signed axis projection and norm; redraw orthogonal component.",
            "scope": "New implementation; the source for the released C6 runs is unavailable.",
        }
        result["control_geometry"] = control_geometry
    return result


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Answer-position contrastive directions")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--layers", default="8,12,16,20")
    ap.add_argument("--alphas", default="-3,-2,-1,1,2,3")
    ap.add_argument("--inject", default="A_slot,A_letter,A_identity,B1,B1_grey,A_identity_noimg,A_identity_shuffled,C1_object,C2_object,C1_object_shuffled")
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument("--limit-test", type=int, default=0)
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260819)
    ap.add_argument("--cosine-ref", default=None,
                    help="reconstructed norm-and-cosine matched control using this fitted axis")
    ap.add_argument("--partb", default=None, help="Part B artifact for the image-token comparison")
    ap.add_argument("--sanity", action="store_true", help="print the eyeball block and skip the causal stage")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)

    layers = parse_ints(args.layers)
    alphas = parse_floats(args.alphas)
    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    refuse_overwrite(outdir / "contrastive.json", args.force)

    items = stimuli.load_items(setdir)
    split = stimuli.load_split(setdir)
    by_id = {item.item_id: item for item in items}
    fit_items = [by_id[i] for i in split["fit_ids"] if i in by_id]
    test_items = [by_id[i] for i in split["test_ids"] if i in by_id]
    if args.limit_fit:
        fit_items = fit_items[: args.limit_fit]
    if args.limit_test:
        test_items = test_items[: args.limit_test]
    if not fit_items or not test_items:
        raise SystemExit("the fit or test split is empty after limiting")

    built = build_runner(args)
    runner: Runner = built["runner"]

    started = time.time()
    images_fit = load_images_by_item(setdir, fit_items)
    fitted = fit_all(runner, fit_items, images_fit, layers, args.seed)
    geom = geometry(fitted["directions"], layers)

    banked = banked_image_direction(args.partb)
    if banked is not None:
        row: Dict[str, Any] = {}
        for layer in layers:
            if layer in banked and layer in fitted["directions"]["A_slot"]:
                try:
                    row[str(layer)] = ct.cosine(fitted["directions"]["A_slot"][layer], banked[layer])
                except Exception as error:
                    row[str(layer)] = None
                    row[str(layer) + "_error"] = str(error)
        geom["cosines"]["H2_answerpos_slot_vs_imagetoken"] = row
        row_id: Dict[str, Any] = {}
        for layer in layers:
            if layer in banked and layer in fitted["directions"]["A_identity"]:
                try:
                    row_id[str(layer)] = ct.cosine(
                        fitted["directions"]["A_identity"][layer], banked[layer]
                    )
                except Exception as error:
                    row_id[str(layer)] = None
                    row_id[str(layer) + "_error"] = str(error)
        geom["cosines"]["H2_answerpos_identity_vs_imagetoken"] = row_id
        # H2 also asks whether the banked IMAGE-TOKEN direction reproduces the causal
        # effect when injected at the ANSWER POSITION. It therefore has to travel the
        # same causal code path as everything else, so it joins the fitted directions.
        fitted["directions"]["H2_imagetoken"] = {
            layer: vector for layer, vector in banked.items() if layer in layers
        }
        geom["norms"]["H2_imagetoken"] = {
            str(layer): ct.l2(vector)
            for layer, vector in fitted["directions"]["H2_imagetoken"].items()
        }

    eyeball = sanity_block(fitted, geom, layers)
    print(eyeball)

    causal_out: Optional[Dict[str, Any]] = None
    if not args.sanity:
        images_test = load_images_by_item(setdir, test_items)
        causal_out = causal(
            runner,
            test_items,
            images_test,
            fitted["directions"],
            [name.strip() for name in args.inject.split(",") if name.strip()],
            layers,
            alphas,
            args.seed,
            cosine_ref=args.cosine_ref,
        )

    payload: Dict[str, Any] = {
        "prereg": "the contrastive prompt pre-registration",
        "stamp": built["stamp"],
        "is_stub": built["is_stub"],
        "split": {"fit": [i.item_id for i in fit_items], "test": [i.item_id for i in test_items]},
        "layers": layers,
        "alphas": alphas,
        "n_pairs": fitted["n_pairs"],
        "pairs": fitted["pairs"],
        "geometry": geom,
        "directions_l2": geom["norms"],
        "causal": causal_out,
        "eyeball": eyeball,
        "elapsed_s": time.time() - started,
        "verdict": "NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human.",
    }
    target = write_artifact(
        outdir / "contrastive.json",
        payload,
        config=vars(args),
        seeds={"seed": args.seed},
    )
    print(f"\nwrote {target}")
    return 0


def sanity_block(fitted: Dict[str, Any], geom: Dict[str, Any], layers: Sequence[int]) -> str:
    """The block a human reads before anything else. Raw prompts and raw numbers."""
    lines: List[str] = ["", "=" * 72, "EYEBALL BLOCK. Read this by hand. No verdict below.", "=" * 72]
    for name in ("A_identity", "B1", "B2", "C1_object", "C2_object"):
        pairs = fitted["pairs"].get(name)
        if not pairs:
            continue
        first = pairs[0]
        lines.append(f"\n--- {name} pair 0 ({first['pair_id']}) ---")
        lines.append(f"prompt bytes identical between members: {first['prompt_bytes_identical']}")
        lines.append(f"meta: {json.dumps(first['meta'], sort_keys=True)}")
    lines.append("\n--- direction L2 norms by layer ---")
    for name, row in sorted(geom["norms"].items()):
        lines.append(f"{name:24s} " + "  ".join(f"L{layer}={row.get(str(layer), float('nan')):.4f}" for layer in layers))
    lines.append("\n--- pre-registered cosines by layer ---")
    for name, row in sorted(geom["cosines"].items()):
        rendered = []
        for layer in layers:
            value = row.get(str(layer))
            rendered.append(f"L{layer}=" + ("None" if value is None else f"{value:+.4f}"))
        lines.append(f"{name:32s} " + "  ".join(rendered))
    lines.append("\n--- norm ratio (control direction norm / real direction norm) ---")
    for name, row in sorted(geom.get("norm_ratios", {}).items()):
        rendered = []
        for layer in layers:
            value = row.get(str(layer))
            rendered.append(f"L{layer}=" + ("None" if value is None else f"{value:.4f}"))
        lines.append(f"{name:32s} " + "  ".join(rendered))
    lines.append("=" * 72)
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())
