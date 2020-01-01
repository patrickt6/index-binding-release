"""Shared fixture builder: a stub runner over a freshly rendered tiny stimulus set."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from idxbind import engine, stimuli
from idxbind.prompts import PromptSpec
from idxbind.scoring import Runner

from .stub_model import build_stub

TOKENS_PER_IMAGE = 16


@dataclass
class Env:
    runner: Runner
    setdir: Path
    items: List[stimuli.Item]
    split: Dict[str, Any]
    stub: Any


def make_env(
    tmp_path: Path,
    mode: str = "distinct",
    n: int = 8,
    seed: int = 5,
    content_weight: float = 0.2,
    n_images: int = 2,
    sublayers: bool = False,
) -> Env:
    setdir = tmp_path / f"set-{mode}"
    split = stimuli.write_set(setdir, n=n, seed=seed, mode=mode, fit_fraction=0.5)
    stub = build_stub(
        tokens_per_image=TOKENS_PER_IMAGE, seed=seed, content_weight=content_weight,
        sublayers=sublayers,
    )
    runner = Runner(
        model=stub.model,
        processor=stub.processor,
        canvas=stimuli.CANVAS,
        tokens_per_image=TOKENS_PER_IMAGE,
        image_pad_id=stub.image_pad_id,
        n_images=n_images,
    )
    return Env(
        runner=runner,
        setdir=setdir,
        items=stimuli.load_items(setdir),
        split=split,
        stub=stub,
    )


def cell_for(
    env: Env,
    item: stimuli.Item,
    order: Tuple[int, ...] = (0, 1),
    query: int = 0,
    legend: str = "identity",
    kind: str = "index",
    probe_absent: bool = False,
):
    """``(prepared cell, images, spans)`` ready to patch."""
    images = engine.load_images(env.setdir, item)
    spec = PromptSpec(
        item_id=item.item_id,
        order=order,
        query_scene=query,
        legend_id=legend,
        question_kind=kind,
        probe_absent=probe_absent,
    )
    prepared = engine.prepare(item, spec, images)
    _, spans = env.runner.encode(prepared.prompt_text, prepared.images)
    return prepared, images, spans, spec


def fit_pairs(env: Env, item_ids: Sequence[str], kind: str = "index"):
    by_id = {item.item_id: item for item in env.items}
    out = []
    for item_id in item_ids:
        item = by_id[item_id]
        images = engine.load_images(env.setdir, item)
        for order in ((0, 1), (1, 0)):
            spec = PromptSpec(
                item_id=item_id, order=order, query_scene=0,
                legend_id="identity", question_kind=kind,
            )
            out.append(engine.prepare(item, spec, images))
    return out
