"""A stub rig plus a delta file, so the drivers can be run end to end with no card.

Everything here is a FIXTURE. Nothing it produces is evidence about any model. Its job
is to prove the shapes, the hook placement, the decomposition arithmetic, the whitening
and the verdict logic without touching the card.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import readout  # noqa: F401  (side effect: sibling package on sys.path)
from idxbind import engine, stimuli
from idxbind.prompts import PromptSpec
from idxbind.scoring import Runner
from tests.stub_model import build_stub

from readout import exchange

TOKENS_PER_IMAGE = 16
LAYERS = (0, 1, 2, 3)


@dataclass
class Rig:
    runner: Runner
    setdir: Path
    items: Dict[str, Any]
    split: Dict[str, Any]
    stub: Any
    hidden: int


def make_rig(tmp_path: Path, n: int = 8, seed: int = 5, content_weight: float = 0.2) -> Rig:
    setdir = tmp_path / "set-distinct"
    split = stimuli.write_set(setdir, n=n, seed=seed, mode="distinct", fit_fraction=0.5)
    stub = build_stub(
        tokens_per_image=TOKENS_PER_IMAGE, seed=seed, content_weight=content_weight
    )
    runner = Runner(
        model=stub.model,
        processor=stub.processor,
        canvas=stimuli.CANVAS,
        tokens_per_image=TOKENS_PER_IMAGE,
        image_pad_id=stub.image_pad_id,
    )
    items = {item.item_id: item for item in stimuli.load_items(setdir)}
    return Rig(runner=runner, setdir=setdir, items=items, split=split, stub=stub,
               hidden=stub.hidden)


def write_delta(rig: Rig, path: Path, layers: Sequence[int] = LAYERS,
                fit_ids: Sequence[str] = ()) -> Path:
    """Fit the Part B direction on the stub and save it in the Part B file format."""
    import torch

    fit_ids = list(fit_ids) or list(rig.split["fit_ids"])
    prepared = exchange.fit_cells([rig.items[i] for i in fit_ids], rig.setdir)
    delta = engine.estimate_delta(rig.runner, prepared, list(layers))
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "delta": {str(k): v for k, v in delta.items()},
            "provenance": {
                "fit_ids": fit_ids,
                "n_fit_cells": len(prepared),
                "layers": list(layers),
                "question": "index",
                "legend": "identity",
                "setdir": str(rig.setdir),
                "transferred_from": None,
            },
        },
        path,
    )
    return path


def one_cell(rig: Rig, legend: str = "identity", order: Tuple[int, int] = (0, 1)):
    item = rig.items[sorted(rig.items)[0]]
    images = engine.load_images(rig.setdir, item)
    spec = PromptSpec(
        item_id=item.item_id, order=order, query_scene=0,
        legend_id=legend, question_kind="index",
    )
    return item, engine.prepare(item, spec, images)
