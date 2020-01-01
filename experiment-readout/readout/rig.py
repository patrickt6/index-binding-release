"""Model loading, the split, and the disjointness proof. All borrowed, none rewritten.

``run_part_b.build_runner`` is the single loader in this experiment family, including
its stub branch and its preflight refusal of the wrong interpreter, so it is imported
rather than copied. ``run_part_b.refuse_overwrite`` is likewise the single guard
against a small pilot run destroying a full run's artifact.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import _paths  # noqa: F401
import run_part_b as partb
from idxbind import stimuli

__all__ = ["build_runner", "refuse_overwrite", "load_split", "assert_disjoint", "hidden_size"]

refuse_overwrite = partb.refuse_overwrite


def build_runner(
    canvas: int, stub: bool, seed: int, model: Optional[str] = None
) -> Dict[str, Any]:
    """The Part B loader, called with an explicit argument set rather than a Namespace."""
    if model is None and not stub:
        from idxbind.model import ANCHOR_MODEL_ID

        model = ANCHOR_MODEL_ID
    args = argparse.Namespace(
        canvas=int(canvas), stub=bool(stub), seed=int(seed), model=model
    )
    return partb.build_runner(args)


def hidden_size(model: Any) -> int:
    """The residual stream width, read off the model rather than assumed.

    Qwen2-VL-7B is 3584. Assuming it is exactly how a shape bug becomes a silently
    truncated direction, so it is read from a parameter and asserted against the
    delta's own width by the callers.
    """
    config = getattr(model, "config", None)
    for holder in (config, getattr(config, "text_config", None)):
        if holder is None:
            continue
        value = getattr(holder, "hidden_size", None)
        if value:
            return int(value)
    try:
        from idxbind import hooks as hooks_mod

        layer = hooks_mod.decoder_layers(model)[0]
        for parameter in layer.parameters():
            if parameter.ndim == 2:
                return int(parameter.shape[-1])
    except Exception:
        pass
    raise RuntimeError("could not determine the hidden size of this model")


def load_split(
    setdir: Path, limit_fit: int = 0, limit_test: int = 0
) -> Tuple[List[str], List[str], Dict[str, Any], Dict[str, Any]]:
    """``(fit ids, test ids, split, items by id)`` with the overlap refused."""
    split = stimuli.load_split(Path(setdir))
    items = {item.item_id: item for item in stimuli.load_items(Path(setdir))}
    fit_ids = list(split["fit_ids"])
    test_ids = list(split["test_ids"])
    if limit_fit:
        fit_ids = fit_ids[:limit_fit]
    if limit_test:
        test_ids = test_ids[:limit_test]
    assert_disjoint(fit_ids, test_ids)
    return fit_ids, test_ids, split, items


def assert_disjoint(fit_ids: Sequence[str], test_ids: Sequence[str]) -> None:
    overlap = sorted(set(fit_ids) & set(test_ids))
    if overlap:
        raise SystemExit(
            f"fit and test ids overlap on {overlap}. Every quantity in this package, "
            "the read direction and the within class covariance included, is estimated "
            "on the fit items and scored on the test items. Refusing to run."
        )
