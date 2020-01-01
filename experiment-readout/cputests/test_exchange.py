"""The exchange driver: row schema, seed recipe, label order, and reuse of Part B."""

from __future__ import annotations

import argparse
from pathlib import Path

import pytest
import torch

import run_part_b as partb
from readout import exchange
from idxbind import engine

from .fixture import LAYERS, make_rig, one_cell


def test_base_specs_matches_part_b(tmp_path: Path) -> None:
    rig = make_rig(tmp_path)
    item = rig.items[sorted(rig.items)[0]]
    mine = [spec.as_dict() for spec in exchange.base_specs(item, "index", "identity")]
    theirs = [spec.as_dict() for spec in partb.base_specs(item, "index", "identity")]
    assert mine == theirs


def test_seed_recipe_reproduces_part_b_exactly() -> None:
    args = argparse.Namespace(seed=20260816)
    for item_id in ("it-0001", "it-0042"):
        for layer in (8, 14):
            for alpha in (1.0, 2.0):
                assert exchange._seed_for(20260816, item_id, layer, alpha, "") == (
                    partb._random_seed_for(args, item_id, layer, alpha)
                )


def test_named_conditions_do_not_share_a_draw() -> None:
    a = exchange._seed_for(1, "it", 8, 2.0, "grad_par")
    b = exchange._seed_for(1, "it", 8, 2.0, "grad_orth")
    assert a != b


def test_label_ids_are_ordered_by_presented_slot_not_by_the_option_block(tmp_path: Path) -> None:
    """Under the swapped legend, presented slot 0 is named by the last letter, so the
    two id lists must be reversals of each other.
    """
    rig = make_rig(tmp_path)
    _item, identity = one_cell(rig, legend="identity")
    _item, swapped = one_cell(rig, legend="swapped")
    identity_ids = exchange.label_ids_for(rig.runner, identity)
    swapped_ids = exchange.label_ids_for(rig.runner, swapped)
    assert swapped_ids == list(reversed(identity_ids))


def test_random_seeds_from_partb_reads_the_artifact_and_refuses_a_gap() -> None:
    payload = {
        "rows": [
            {"condition": "random", "layer": 14, "alpha": 2.0, "random_seed": 7},
            {"condition": "random", "layer": 14, "alpha": 2.0, "random_seed": 9},
            {"condition": "random", "layer": 12, "alpha": 2.0, "random_seed": 5},
            {"condition": "index", "layer": 14, "alpha": 2.0, "random_seed": None},
        ]
    }
    assert exchange.random_seeds_from_partb(payload, 14, 2.0) == [7, 9]
    with pytest.raises(exchange.ExchangeError):
        exchange.random_seeds_from_partb(payload, 8, 2.0)


def test_run_conditions_emits_the_part_b_row_schema(tmp_path: Path) -> None:
    rig = make_rig(tmp_path, n=4)
    test_ids = list(rig.split["test_ids"])
    cells = exchange.test_cells([rig.items[i] for i in test_ids], rig.setdir)
    vectors = {int(l): torch.ones(rig.hidden) * 0.01 for l in LAYERS}
    rows = exchange.run_conditions(
        rig.runner, cells,
        [exchange.Condition("probe", vectors, "swap"),
         exchange.Condition("probe_sham", vectors, "sham"),
         exchange.Condition("probe_random", vectors, "swap", randomise=True)],
        [LAYERS[-1]], [1.0], "index", 20260816,
    )
    required = {
        "item_id", "condition", "layer", "alpha", "gt_slot", "clean_slot",
        "patched_slot", "signs", "random_seed",
    }
    assert rows and all(required <= set(row) for row in rows)
    assert {row["condition"] for row in rows} == {"probe", "probe_sham", "probe_random"}
    shams = [row for row in rows if row["condition"] == "probe_sham"]
    assert all(row["signs"] == [-1.0, -1.0] for row in shams)
    swaps = [row for row in rows if row["condition"] == "probe"]
    assert all(row["signs"] == [-1.0, 1.0] for row in swaps)
    assert all(row["random_seed"] is None for row in swaps)
    assert all(row["random_seed"] is not None
               for row in rows if row["condition"] == "probe_random")


def test_natural_displacement_is_the_clean_between_slot_difference(tmp_path: Path) -> None:
    rig = make_rig(tmp_path, n=4)
    _item, prepared = one_cell(rig)
    captured = exchange.capture_natural_displacement(rig.runner, prepared, LAYERS)
    blocks = exchange.capture_span_blocks(rig.runner, prepared, LAYERS)
    for layer in LAYERS:
        expected = blocks[layer][0].mean(dim=0) - blocks[layer][1].mean(dim=0)
        assert torch.allclose(captured[layer], expected, atol=1e-5)


def test_run_conditions_refuses_a_missing_vector(tmp_path: Path) -> None:
    rig = make_rig(tmp_path, n=4)
    cells = exchange.test_cells([rig.items[sorted(rig.items)[0]]], rig.setdir)
    with pytest.raises(exchange.ExchangeError):
        exchange.run_conditions(
            rig.runner, cells, [exchange.Condition("x", {}, "swap")],
            [LAYERS[-1]], [1.0], "index", 1,
        )
