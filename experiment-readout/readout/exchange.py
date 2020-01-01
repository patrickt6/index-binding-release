"""Run the slot exchange with an arbitrary direction, emitting Part B shaped rows.

Every condition in this package goes through ``idxbind.hooks.patch_directional``, the
same single patching code path Part B used, differing only in the vector and the sign
pattern. That is not a convenience. A control on its own code path can pass because of
the path, and this workspace has already lost one confirmation look to a control that
could not fail.

The emitted rows carry exactly the Part B row schema, ``item_id``, ``condition``,
``layer``, ``alpha``, ``gt_slot``, ``clean_slot``, ``patched_slot``, so the analysis
reuses ``analyse.item_flip_rates``, ``analyse.interval`` and ``analyse.flip_summary``
unchanged. No second flip accountant and no second bootstrap exist in this package.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from . import _paths  # noqa: F401
from idxbind import engine, hooks as hooks_mod, stimuli
from idxbind.prompts import PromptSpec
from idxbind.scoring import Runner

__all__ = [
    "ExchangeError",
    "Condition",
    "base_specs",
    "fit_cells",
    "test_cells",
    "label_ids_for",
    "capture_natural_displacement",
    "capture_span_blocks",
    "run_conditions",
    "random_seeds_from_partb",
]


class ExchangeError(RuntimeError):
    """The exchange could not be run as specified."""


@dataclass(frozen=True)
class Condition:
    """One named arm of the exchange.

    ``signs`` is ``"swap"`` for the exchange pattern ``(-1, +1)``, ``"sham"`` for
    the same slot pattern ``(-1, -1)``, ``"project_out_subspace"`` for the RANK K
    necessity arm, whose ``vectors`` are ``[k, hidden]`` orthonormal bases, and
    ``"project_out"`` for the rank one NECESSITY arm,
    which removes the component along the vector from both spans instead of adding
    anything and reads ``alpha`` as the removal scale. ``randomise`` replaces the vector with
    ``hooks.matched_random_direction`` at the identical norm, seeded exactly the way
    Part B seeds its own matched random control.
    """

    name: str
    vectors: Dict[int, Any]
    signs: str = "swap"
    randomise: bool = False


def base_specs(item: Any, question_kind: str, legend_id: str) -> List[PromptSpec]:
    """The four clean runs that get patched: both orders by both query objects.

    Identical to ``run_part_b.base_specs``. It is duplicated rather than imported
    because ``run_part_b`` is a driver with argparse at import scope in the workspace's
    other conventions, and a driver importing a driver is how two runs end up sharing
    an output directory. ``cputests/test_exchange.py::test_base_specs_matches_part_b``
    asserts the two agree cell for cell.
    """
    specs: List[PromptSpec] = []
    for order in ((0, 1), (1, 0)):
        for query in (0, 1):
            specs.append(
                PromptSpec(
                    item_id=item.item_id,
                    order=order,
                    query_scene=query,
                    legend_id=legend_id,
                    question_kind=question_kind,
                )
            )
            if question_kind == "ambiguous":
                break
    return specs


def fit_cells(
    items: Sequence[Any], setdir: Path, question_kind: str = "index",
    legend_id: str = "identity",
) -> List[Any]:
    """Both orders of every fit item, so object content cancels in any mean."""
    out: List[Any] = []
    for item in items:
        images = engine.load_images(setdir, item)
        for order in ((0, 1), (1, 0)):
            spec = PromptSpec(
                item_id=item.item_id,
                order=order,
                query_scene=0,
                legend_id=legend_id,
                question_kind=question_kind,
            )
            out.append(engine.prepare(item, spec, images))
    return out


def test_cells(
    items: Sequence[Any], setdir: Path, question_kind: str = "index",
    legend_id: str = "identity",
) -> List[Tuple[Any, Any]]:
    """``(item, prepared cell)`` for every test cell, in a fixed order."""
    out: List[Tuple[Any, Any]] = []
    for item in items:
        images = engine.load_images(setdir, item)
        for spec in base_specs(item, question_kind, legend_id):
            out.append((item, engine.prepare(item, spec, images)))
    return out


def label_ids_for(runner: Runner, prepared: Any) -> List[int]:
    """Token ids of the labels for presented slot 0 and presented slot 1, in that order.

    THE ORDER IS BY PRESENTED SLOT AND NOT BY THE OPTION BLOCK. Under the swapped
    legend the option block's first letter is the label of presented slot 1, so a
    read-out built on the option block order would have its sign inverted on exactly
    half the cells and the averaged gradient would cancel toward zero. That inversion
    is constructed in ``cputests/test_controls_can_fail.py`` and asserted to change the
    answer.
    """
    from idxbind.scoring import label_token_ids

    legend = prepared.legend
    labels = [legend.label_for_presented_position(0), legend.label_for_presented_position(1)]
    return label_token_ids(runner.processor_tokenizer(), labels)


def capture_span_blocks(
    runner: Runner, prepared: Any, layers: Sequence[int]
) -> Dict[int, List[Any]]:
    """Full per token activations of both image spans, per layer, on the clean run."""
    inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
    with hooks_mod.capture_span_states(runner.model, list(layers), spans) as store:
        runner.forward(inputs)
    return {int(layer): [block.detach().float().cpu() for block in store[layer]]
            for layer in layers}


def capture_natural_displacement(
    runner: Runner, prepared: Any, layers: Sequence[int]
) -> Dict[int, Any]:
    """``mean h[slot0] - mean h[slot1]`` per layer on the CLEAN run of one test cell.

    This is the displacement a TRUE interchange would apply. The rank-1 edit is
    compared against it in ``geometry.displacement_geometry`` to split the shortfall
    into rotation and inflation.
    """
    inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
    with hooks_mod.capture_span_means(runner.model, list(layers), spans) as store:
        runner.forward(inputs)
    return {int(layer): (store[layer][0] - store[layer][1]).detach().float().cpu()
            for layer in layers}


def _seed_for(base: int, item_id: str, layer: int, alpha: float, name: str) -> int:
    """The Part B seed recipe, extended by the condition name.

    ``run_part_b._random_seed_for`` hashes ``seed|item|layer|alpha``. The name is
    appended here so that two randomised arms in one run do not share a draw, and the
    unit test asserts that with ``name=""`` this reproduces the Part B seeds exactly,
    which is how the null in build one is proved to be the harness's own.
    """
    import hashlib

    key = f"{base}|{item_id}|{layer}|{alpha}"
    if name:
        key = f"{key}|{name}"
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:8], 16)


def random_seeds_from_partb(payload: Dict[str, Any], layer: int, alpha: float) -> List[int]:
    """Every matched random seed the Part B run actually used at one cell.

    Read out of the artifact rather than recomputed, so the null in build one is the
    set of vectors that produced Part B's 0.000 matched random flip rate and not a
    lookalike.
    """
    seeds: List[int] = []
    for row in payload.get("rows", []):
        if row.get("condition") != "random":
            continue
        if row.get("layer") != layer or row.get("alpha") != alpha:
            continue
        seed = row.get("random_seed")
        if seed is not None:
            seeds.append(int(seed))
    if not seeds:
        raise ExchangeError(
            f"the Part B artifact carries no matched random seeds at layer {layer} "
            f"alpha {alpha}, so the null cannot be built the same way the harness "
            "built it. Refusing to substitute a fresh draw."
        )
    return sorted(set(seeds))


def run_conditions(
    runner: Runner,
    cells: Sequence[Tuple[Any, Any]],
    conditions: Sequence[Condition],
    layers: Sequence[int],
    alphas: Sequence[float],
    question: str,
    seed_base: int,
    handle: Optional[Any] = None,
) -> List[Dict[str, Any]]:
    """Score every cell clean, then under every condition, layer and alpha."""
    rows: List[Dict[str, Any]] = []
    for item, prepared in cells:
        inputs, spans = runner.encode(prepared.prompt_text, prepared.images)
        clean = runner.score(prepared.prompt_text, prepared.images, prepared.labels)
        clean_slot = engine.chosen_slot(clean, prepared.legend)
        gt_slot = prepared.spec.gt_presented_position if question == "index" else None
        base = {
            "item_id": item.item_id,
            "order": list(prepared.spec.order),
            "query_scene": prepared.spec.query_scene,
            "legend_id": prepared.spec.legend_id,
            "question": question,
            "gt_slot": gt_slot,
            "clean_slot": clean_slot,
            "clean_label": clean.chosen,
            "clean_margin": clean.margin,
            "clean_near_tie": clean.near_tie,
            "spans": [list(s) for s in clean.spans],
            "n_tokens": clean.n_tokens,
        }
        for condition in conditions:
            for layer in layers:
                if int(layer) not in condition.vectors:
                    raise ExchangeError(
                        f"condition {condition.name!r} has no vector at layer {layer}"
                    )
                for alpha in alphas:
                    vector = condition.vectors[int(layer)]
                    seed = None
                    if condition.randomise:
                        seed = _seed_for(
                            seed_base, item.item_id, layer, alpha, condition.name
                        )
                        if condition.signs == "project_out_subspace":
                            vector = hooks_mod.matched_random_subspace(vector, seed)
                        else:
                            vector = hooks_mod.matched_random_direction(vector, seed)
                    if condition.signs == "project_out_subspace":
                        # RANK K NECESSITY arm. ``condition.vectors[layer]`` is a
                        # ``[k, hidden]`` ORTHONORMAL basis and the component in its span
                        # is removed from every token of both spans. ``randomise`` draws a
                        # matched random orthonormal basis of the SAME k, which is the only
                        # control that means anything here: removing k arbitrary directions
                        # deletes real energy all by itself. The rank one branch below is
                        # not touched and is not routed through this one.
                        signs = tuple([float(alpha)] * len(spans))
                        patcher = hooks_mod.patch_project_out_subspace(
                            runner.model, layer, spans, vector, float(alpha)
                        )
                    elif condition.signs == "project_out":
                        # NECESSITY arm. The component along the vector is REMOVED from
                        # every token of BOTH spans and ``alpha`` is the removal scale,
                        # 1.0 being full removal. It is a different context manager on
                        # purpose: the additive path that produced every existing result
                        # is not touched. ``signs`` is recorded as the removal scale on
                        # both spans so the emitted row still says what was done to each.
                        signs = tuple([float(alpha)] * len(spans))
                        patcher = hooks_mod.patch_project_out(
                            runner.model, layer, spans, vector, float(alpha)
                        )
                    elif condition.signs == "swap":
                        signs = hooks_mod.swap_signs(len(spans), 0, 1)
                        patcher = hooks_mod.patch_directional(
                            runner.model, layer, spans, vector, alpha, signs
                        )
                    elif condition.signs == "sham":
                        signs = hooks_mod.sham_signs(len(spans), 0, 1)
                        patcher = hooks_mod.patch_directional(
                            runner.model, layer, spans, vector, alpha, signs
                        )
                    else:
                        raise ExchangeError(
                            f"unknown sign mode {condition.signs!r}"
                        )
                    with patcher:
                        patched = runner.score(
                            prepared.prompt_text, prepared.images, prepared.labels
                        )
                    row = dict(base)
                    row.update(
                        {
                            "condition": condition.name,
                            "layer": int(layer),
                            "alpha": float(alpha),
                            "signs": list(signs),
                            "random_seed": seed,
                            "patched_label": patched.chosen,
                            "patched_slot": engine.chosen_slot(patched, prepared.legend),
                            "patched_margin": patched.margin,
                            "patched_near_tie": patched.near_tie,
                        }
                    )
                    rows.append(row)
                    if handle is not None:
                        handle.write(json.dumps(row, sort_keys=True) + "\n")
    return rows
