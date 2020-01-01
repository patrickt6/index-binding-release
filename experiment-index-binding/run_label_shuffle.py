"""LABEL SHUFFLE REFIT. Does the fitted exchange direction track the picture to slot
mapping, or is it a template constant that any two stimulus sets would agree on?

    python run_label_shuffle.py \
        --set out/sets/distinct-60 --outdir out/labelshuffle/<name> \
        --layers 10,12,14 --shuffle-seeds 5 \
        --reference-delta out/partB/main/delta.pt

Pre-registration, PASS and FAIL rules, and the coverage statement:
the label shuffle refit pre-registration. Read that first. This module
implements it and adds nothing to it.

THE OBJECTION THIS ANSWERS. The headline number is that the delta fitted on two
stimulus sets sharing zero pictures agrees at cosine about 0.999. A difference of means
between two image token spans can be near identical across any two sets for a reason
that has nothing to do with picture content: prompt position, slot identity and
template scaffolding are the same in both sets. If that constant dominates, the cross
set agreement says only that the direction is REPRODUCIBLE, not that it encodes WHICH
PICTURE IS WHICH.

WHAT IS SHUFFLED. Part B fits, in ``engine.estimate_delta``,

    delta[layer] = mean over fit cells of ( mean h[slot0 span] - mean h[slot1 span] )

over cells that are both presentation orders of every fit item. The per cell slot
assignment, that is which span of THIS cell is subtracted from which, is the only place
the picture to slot mapping enters the arithmetic. That, and nothing else, is shuffled:

    delta_shuffled[layer] = mean over i of ( eps[i] * ( m0[i] - m1[i] ) )

with eps[i] drawn independently and uniformly from {+1,-1} under a recorded seed. The
honest fit is eps[i] = +1 everywhere. Setting eps[i] = -1 is exactly the statement "record
this cell as though the two pictures had been presented the other way round".

The images are not touched, the prompt text is not touched, the letters shown to the
model are not touched, and no shuffled input is ever fed to the model. Only the fit
split is read. One forward pass over the fit cells captures the per cell span means and
every seed is then arithmetic on those captured means, so every seed sees exactly the
same activations as the honest fit.

WHY A SIGN DRAW AND NOT A CROSS CELL REPAIRING. The first design tried was to pair the
slot0 span of cell i against the slot1 span of a different cell pi(i). Because a
permutation is a bijection,

    mean_i ( m0[i] - m1[pi(i)] ) = mean_i m0[i] - mean_i m1[i] = the honest delta

identically, for every permutation and every input. Cross cell repairing is a control
that cannot fail; it returns cosine 1.0 by arithmetic. It is proved to be a no op in
``tests/test_label_shuffle.py::test_cross_cell_repairing_is_a_no_op_by_construction``
so that nobody reinvents it and reads its 1.0 as a FAIL verdict.

The sign draw is not degenerate that way. Write d[i] = p + c[i] with p the component
shared by every cell, which is what a template or positional constant is, and c[i] the
cell specific remainder, which is where picture content lives. Honest: p + mean(c).
Shuffled: mean(eps)*p + mean(eps[i]*c[i]). mean(eps) is of order 1/sqrt(n) and not zero,
so a shared component survives in DIRECTION while shrinking in norm, and a cell specific
component is rerandomised. Cosine is scale free, so it stays near 1 when p dominates and
falls when c dominates.

The signs are drawn INDEPENDENTLY and not as a balanced permutation. A balanced draw
forces mean(eps) to be exactly zero, cancels the shared component by construction, and
would make the collapse guaranteed arithmetic instead of evidence. The realised balance
sum(eps)/n is recorded for every seed so that this can be checked and not assumed.

READ IT LIKE THIS. A shuffled cosine that stays high means the direction does not know
which picture is in which slot and the content claim dies. A shuffled cosine that falls
to the matched random null band means the mapping is load bearing.

NOTHING IN run_part_b.py OR idxbind IS CHANGED BY THIS FILE. It imports the same fit
cell builder and the same runner builder and writes a separate artifact.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from idxbind import hooks as hooks_mod, stimuli
from idxbind.artifacts import write_artifact

from run_part_b import build_runner, fit_cells, parse_ints, refuse_overwrite

MIN_SHUFFLE_SEEDS = 5


# --------------------------------------------------------------------------- #
# capture
# --------------------------------------------------------------------------- #


def capture_fit_means(
    runner: Any, prepared: Sequence[Any], layers: Sequence[int]
) -> Dict[int, List[Any]]:
    """``layer -> [ (mean h[slot0], mean h[slot1]) per fit cell ]``.

    One forward pass per cell, exactly as ``engine.estimate_delta`` does, but the per
    cell terms are kept instead of accumulated so that every shuffle seed can reuse the
    same activations. ``honest_delta`` over this structure reproduces
    ``engine.estimate_delta`` term for term, which
    ``tests/test_label_shuffle.py::test_honest_delta_matches_estimate_delta`` asserts.
    """
    if not prepared:
        raise ValueError("no fit cells were supplied, so there is no direction")
    per_cell: Dict[int, List[Any]] = {int(layer): [] for layer in layers}
    for prepared_cell in prepared:
        inputs, spans = runner.encode(prepared_cell.prompt_text, prepared_cell.images)
        with hooks_mod.capture_span_means(runner.model, layers, spans) as store:
            runner.forward(inputs)
        for layer in layers:
            means = store[layer]
            per_cell[int(layer)].append(
                (means[0].detach().float().cpu(), means[1].detach().float().cpu())
            )
    return per_cell


def per_cell_differences(per_cell: Dict[int, List[Any]], layer: int) -> List[Any]:
    return [slot0 - slot1 for slot0, slot1 in per_cell[int(layer)]]


# --------------------------------------------------------------------------- #
# the arithmetic
# --------------------------------------------------------------------------- #


def honest_delta(per_cell: Dict[int, List[Any]]) -> Dict[int, Any]:
    """The unshuffled fit, recomputed from the captured means."""
    out: Dict[int, Any] = {}
    for layer in per_cell:
        differences = per_cell_differences(per_cell, layer)
        total = differences[0]
        for difference in differences[1:]:
            total = total + difference
        out[int(layer)] = total / len(differences)
    return out


def sign_draw(n: int, seed: int) -> List[int]:
    """``n`` independent signs in {+1,-1}. Deliberately not forced to balance."""
    import torch

    if n <= 0:
        raise ValueError("cannot draw signs for an empty cell list")
    generator = torch.Generator(device="cpu").manual_seed(int(seed))
    bits = torch.randint(0, 2, (n,), generator=generator).tolist()
    return [1 if bit else -1 for bit in bits]


def shuffled_delta(per_cell: Dict[int, List[Any]], seed: int) -> Dict[str, Any]:
    """Refit the delta with the per cell slot assignment shuffled.

    Returns the per layer vectors plus the exact sign vector used, so the artifact
    carries enough to recompute the number without rerunning the model.
    """
    layers = sorted(int(layer) for layer in per_cell)
    n = len(per_cell[layers[0]])
    signs = sign_draw(n, seed)
    vectors: Dict[int, Any] = {}
    for layer in layers:
        differences = per_cell_differences(per_cell, layer)
        total = signs[0] * differences[0]
        for index in range(1, n):
            total = total + signs[index] * differences[index]
        vectors[layer] = total / n
    return {
        "seed": int(seed),
        "assignment": {
            "signs": signs,
            "n_flipped": sum(1 for sign in signs if sign < 0),
            "sum_signs": int(sum(signs)),
            "balance": float(sum(signs)) / float(n),
        },
        "delta": vectors,
    }


def cosine(a: Any, b: Any) -> float:
    import torch

    a = a.detach().float().cpu().reshape(-1)
    b = b.detach().float().cpu().reshape(-1)
    denominator = float(torch.linalg.vector_norm(a)) * float(torch.linalg.vector_norm(b))
    if denominator == 0.0:
        raise ValueError("cosine against a zero vector is undefined")
    return float(torch.dot(a, b)) / denominator


def per_cell_consistency(per_cell: Dict[int, List[Any]], layer: int) -> Dict[str, float]:
    """A deterministic cross check on the same question. Diagnostic, never a gate.

    A template constant makes every per cell difference nearly parallel to every other
    and makes ``shared_fraction`` near 1. A content code does not.
    """
    import torch

    differences = per_cell_differences(per_cell, layer)
    n = len(differences)
    mean = differences[0]
    for difference in differences[1:]:
        mean = mean + difference
    mean = mean / n
    deviations = [float(torch.linalg.vector_norm(d - mean)) ** 2 for d in differences]
    rms = (sum(deviations) / n) ** 0.5
    mean_norm = float(torch.linalg.vector_norm(mean))
    pairs: List[float] = []
    for i in range(n):
        for j in range(i + 1, n):
            pairs.append(cosine(differences[i], differences[j]))
    return {
        "n_cells": n,
        "mean_norm": mean_norm,
        "rms_deviation": rms,
        "shared_fraction": mean_norm / (mean_norm + rms) if (mean_norm + rms) else 0.0,
        "mean_pairwise_cosine": sum(pairs) / len(pairs) if pairs else float("nan"),
    }


def random_null(reference: Dict[int, Any], draws: int, seed_base: int) -> Dict[str, Any]:
    """Cosine between the reference direction and matched random directions.

    Uses the same helper the Part B random control uses, so the band quoted here is the
    band the rest of the project already quotes rather than a second definition of it.
    """
    out: Dict[str, Any] = {}
    for layer, vector in reference.items():
        values = [
            cosine(
                vector,
                hooks_mod.matched_random_direction(
                    vector, seed_base + 1000 * int(layer) + index
                ),
            )
            for index in range(draws)
        ]
        mean = sum(values) / len(values)
        variance = sum((value - mean) ** 2 for value in values) / max(len(values) - 1, 1)
        out[str(int(layer))] = {
            "n_draws": len(values),
            "mean": mean,
            "sd": variance ** 0.5,
            "min": min(values),
            "max": max(values),
            "max_abs": max(abs(value) for value in values),
        }
    return out


# --------------------------------------------------------------------------- #


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="label shuffle refit of the index direction")
    ap.add_argument("--set", dest="setdir", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--layers", default="10,12,14")
    ap.add_argument("--question", default="index", choices=("index", "ambiguous"))
    ap.add_argument("--legend", default="identity", choices=("identity", "swapped"))
    ap.add_argument("--limit-fit", type=int, default=0)
    ap.add_argument(
        "--shuffle-seeds",
        type=int,
        default=MIN_SHUFFLE_SEEDS,
        help="how many shuffle seeds; the pre-registered minimum is 5",
    )
    ap.add_argument("--shuffle-seed-base", type=int, default=20260819)
    ap.add_argument("--null-draws", type=int, default=200)
    ap.add_argument(
        "--reference-delta",
        default=None,
        help="an existing delta.pt to also compare against, e.g. the published fit",
    )
    ap.add_argument("--canvas", type=int, default=stimuli.CANVAS)
    ap.add_argument("--model", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--stub", action="store_true")
    args = ap.parse_args(argv)
    if args.model is None:
        from idxbind.model import ANCHOR_MODEL_ID

        args.model = ANCHOR_MODEL_ID

    import torch

    if args.shuffle_seeds < MIN_SHUFFLE_SEEDS:
        raise SystemExit(
            f"the pre-registration fixes at least {MIN_SHUFFLE_SEEDS} shuffle seeds so "
            "the result is a distribution and not one draw. Refusing to run fewer."
        )

    setdir = Path(args.setdir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    refuse_overwrite(outdir / "label_shuffle.json", args.force)

    split = stimuli.load_split(setdir)
    items = {item.item_id: item for item in stimuli.load_items(setdir)}
    fit_ids = list(split["fit_ids"])
    if args.limit_fit:
        fit_ids = fit_ids[: args.limit_fit]
    layers = parse_ints(args.layers)

    built = build_runner(args)
    runner = built["runner"]
    n_layers_present = hooks_mod.n_layers(runner.model)
    bad = [layer for layer in layers if layer >= n_layers_present]
    if bad:
        raise SystemExit(
            f"layers {bad} do not exist; this model has {n_layers_present} layers"
        )

    started = time.time()
    prepared_fit = fit_cells([items[i] for i in fit_ids], setdir, args.question, args.legend)
    per_cell = capture_fit_means(runner, prepared_fit, layers)
    honest = honest_delta(per_cell)

    torch.save(
        {
            "delta": {str(k): v for k, v in honest.items()},
            "provenance": {
                "fit_ids": fit_ids,
                "n_fit_cells": len(prepared_fit),
                "layers": layers,
                "question": args.question,
                "legend": args.legend,
                "setdir": str(setdir),
                "transferred_from": None,
                "fitted_by": "run_label_shuffle.py honest_delta",
            },
        },
        outdir / "delta_honest.pt",
    )

    reference_delta: Optional[Dict[int, Any]] = None
    reference_provenance: Optional[Dict[str, Any]] = None
    if args.reference_delta:
        loaded = torch.load(args.reference_delta, map_location="cpu")
        reference_delta = {int(k): v for k, v in loaded["delta"].items()}
        reference_provenance = dict(loaded["provenance"])
        reference_provenance["loaded_from"] = str(args.reference_delta)

    rows: List[Dict[str, Any]] = []
    for index in range(args.shuffle_seeds):
        seed = args.shuffle_seed_base + index
        drawn = shuffled_delta(per_cell, seed)
        row: Dict[str, Any] = {
            "seed": seed,
            "assignment": drawn["assignment"],
            "cosine_vs_honest": {},
            "norm_ratio_vs_honest": {},
            "cosine_vs_reference": {},
        }
        for layer in layers:
            vector = drawn["delta"][layer]
            row["cosine_vs_honest"][str(layer)] = cosine(vector, honest[layer])
            row["norm_ratio_vs_honest"][str(layer)] = (
                float(torch.linalg.vector_norm(vector))
                / float(torch.linalg.vector_norm(honest[layer]))
            )
            if reference_delta is not None and layer in reference_delta:
                row["cosine_vs_reference"][str(layer)] = cosine(
                    vector, reference_delta[layer]
                )
        rows.append(row)

    honest_vs_reference: Dict[str, float] = {}
    if reference_delta is not None:
        for layer in layers:
            if layer in reference_delta:
                honest_vs_reference[str(layer)] = cosine(honest[layer], reference_delta[layer])

    null = random_null(honest, args.null_draws, args.seed)
    consistency = {str(layer): per_cell_consistency(per_cell, layer) for layer in layers}

    payload = {
        "part": "label-shuffle-refit",
        "model": built["stamp"],
        "layers": layers,
        "shuffle_seeds": args.shuffle_seeds,
        "shuffle_seed_base": args.shuffle_seed_base,
        "split": {"fit_ids": fit_ids, "mode": split["mode"]},
        "n_fit_cells": len(prepared_fit),
        "honest_delta_norms_by_layer": {
            str(layer): float(torch.linalg.vector_norm(honest[layer])) for layer in layers
        },
        "honest_vs_reference_cosine": honest_vs_reference,
        "reference_provenance": reference_provenance,
        "matched_random_null": null,
        "per_cell_consistency": consistency,
        "rows": rows,
        "wall_clock_seconds": time.time() - started,
        "prereg": "label shuffle refit pre-registration",
        "note": (
            "The shuffle relabels which span of each fit cell is subtracted from which, "
            "with independently drawn signs. It touches no image, no prompt and no "
            "letter shown to the model, and only the fit split is read. A cosine that "
            "stays high means the direction does not depend on which picture is in "
            "which slot. Cross cell repairing is NOT used because it is a no op on a "
            "difference of means; see the module docstring."
        ),
    }
    write_artifact(
        outdir / "label_shuffle.json",
        payload,
        config={
            "part": "label-shuffle-refit",
            "setdir": str(setdir),
            "layers": layers,
            "question": args.question,
            "legend": args.legend,
            "reference_delta": args.reference_delta,
            "stub": bool(args.stub),
        },
        seeds={
            "stimulus_seed": split["seed"],
            "shuffle_seed_base": args.shuffle_seed_base,
            "random_null_seed_base": args.seed,
        },
    )

    print(f"fit cells: {len(prepared_fit)}   layers: {layers}")
    if honest_vs_reference:
        print("honest refit vs reference delta, cosine:")
        for layer in layers:
            if str(layer) in honest_vs_reference:
                print(f"  L{layer}: {honest_vs_reference[str(layer)]:+.4f}")
    print("matched random null, cosine vs honest:")
    for layer in layers:
        band = null[str(layer)]
        print(
            f"  L{layer}: mean {band['mean']:+.4f}  sd {band['sd']:.4f}  "
            f"max abs {band['max_abs']:.4f}  n {band['n_draws']}"
        )
    print("per cell consistency (diagnostic, not a gate):")
    for layer in layers:
        stats = consistency[str(layer)]
        print(
            f"  L{layer}: shared_fraction {stats['shared_fraction']:.4f}  "
            f"mean_pairwise_cosine {stats['mean_pairwise_cosine']:+.4f}"
        )
    print("SHUFFLED refit, cosine vs honest, every seed:")
    for row in rows:
        cells = "  ".join(
            f"L{layer} {row['cosine_vs_honest'][str(layer)]:+.4f}" for layer in layers
        )
        print(f"  seed {row['seed']} (flipped {row['assignment']['n_flipped']}): {cells}")
    print(f"artifact: {outdir / 'label_shuffle.json'}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
