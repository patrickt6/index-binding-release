"""The necessity arm: the projection is a real projection, and the additive path is untouched.

Three jobs.

1. Prove ``hooks.patch_project_out`` removes the component it says it removes, and only
   inside the spans.
2. Prove the additive path used by every existing result is byte identical after the
   edit, by hashing the source of every function that path goes through and by running
   the additive arm end to end.
3. Prove the necessity reading is capable of returning each of its outcomes, and that on
   the stub, whose slot direction is known in closed form, removing the true slot
   direction damages the answer and removing a random direction does not.
"""

from __future__ import annotations

import hashlib
import inspect
from pathlib import Path

import pytest
import torch

from idxbind import engine, hooks
from readout import exchange

from .fixture import LAYERS, make_rig, one_cell, write_delta

import run_necessity


# --------------------------------------------------------------------------- #
# 2. the additive path is untouched
# --------------------------------------------------------------------------- #

#: sha256 prefixes of the additive path's source, taken from the working tree BEFORE
#: ``patch_project_out`` was added in the later round. If any of these move, the necessity
#: work has changed a code path that produced published numbers and this test must fail
#: rather than let the change pass unnoticed.
ADDITIVE_PATH_HASHES = {
    "patch_directional": "ba3a7618ac6fc70b",
    "patch_swap": "0c9bccbe8a53ef1d",
    "patch_overwrite": "8c5e9e956afbfb35",
    "matched_random_direction": "c134efacad472a2e",
    "swap_signs": "c232db1d1bd03800",
    "sham_signs": "4ffcd02adfaf20fd",
}


@pytest.mark.parametrize("name,digest", sorted(ADDITIVE_PATH_HASHES.items()))
def test_additive_path_source_is_unchanged(name: str, digest: str) -> None:
    source = inspect.getsource(getattr(hooks, name))
    assert hashlib.sha256(source.encode("utf-8")).hexdigest()[:16] == digest


def test_additive_arm_still_runs_and_still_flips(tmp_path: Path) -> None:
    """The swap arm through ``run_conditions`` is unaffected by the new branch."""
    rig = make_rig(tmp_path)
    delta_path = write_delta(rig, tmp_path / "delta.pt")
    delta = {int(k): v.float() for k, v in torch.load(
        delta_path, map_location="cpu", weights_only=False)["delta"].items()}
    cells = exchange.test_cells(
        [rig.items[i] for i in rig.split["test_ids"]], rig.setdir
    )[:2]
    rows = exchange.run_conditions(
        rig.runner, cells,
        [exchange.Condition("full", {l: delta[l] for l in LAYERS}, "swap")],
        list(LAYERS), [2.0], "index", 20260816,
    )
    assert rows and all(row["signs"] == [-1.0, 1.0] for row in rows)
    assert any(row["patched_slot"] != row["clean_slot"] for row in rows)


# --------------------------------------------------------------------------- #
# 1. the projection is a projection
# --------------------------------------------------------------------------- #


def test_projection_removes_the_component_inside_the_spans_only(tmp_path: Path) -> None:
    rig = make_rig(tmp_path)
    _item, prepared = one_cell(rig)
    inputs, spans = rig.runner.encode(prepared.prompt_text, prepared.images)
    layer = LAYERS[1]

    direction = torch.randn(rig.hidden, dtype=torch.float32) * 3.0
    unit = direction / torch.linalg.vector_norm(direction)

    with hooks.capture_span_states(rig.runner.model, [layer], spans) as store:
        rig.runner.forward(inputs)
    before = [block.detach().float().clone() for block in store[layer]]

    with hooks.patch_project_out(rig.runner.model, layer, spans, direction, 1.0):
        with hooks.capture_span_states(rig.runner.model, [layer], spans) as store:
            rig.runner.forward(inputs)
    # The capture is registered AFTER the patch on the same module. PyTorch runs forward
    # hooks in registration order and each sees the previous one's return value, so this
    # ordering is what makes the capture see the removed states. Registering the capture
    # first would silently read the pre-removal tensor and this test would be vacuous.
    after = [block.detach().float().clone() for block in store[layer]]

    for block_before, block_after in zip(before, after):
        coefficient_before = block_before @ unit
        coefficient_after = block_after @ unit
        assert coefficient_before.abs().max() > 1e-3, "nothing to remove; test is vacuous"
        assert coefficient_after.abs().max() < 1e-3
        # the orthogonal complement survives untouched
        residual_before = block_before - coefficient_before.unsqueeze(-1) * unit
        residual_after = block_after - coefficient_after.unsqueeze(-1) * unit
        assert torch.allclose(residual_before, residual_after, atol=1e-3)


def test_projection_leaves_tokens_outside_the_spans_alone(tmp_path: Path) -> None:
    rig = make_rig(tmp_path)
    _item, prepared = one_cell(rig)
    inputs, spans = rig.runner.encode(prepared.prompt_text, prepared.images)
    layer = LAYERS[1]
    direction = torch.randn(rig.hidden, dtype=torch.float32)

    captured = {}

    def grab(_module, _args, output):
        tensor = output[0] if isinstance(output, tuple) else output
        captured["h"] = tensor.detach().float().clone()
        return output

    stack = hooks.decoder_layers(rig.runner.model)

    # The observer must be registered AFTER the patch, because forward hooks fire in
    # registration order and an observer registered first reads the tensor before the
    # removal touches it. That mistake makes this test pass vacuously.
    handle = stack[layer].register_forward_hook(grab)
    try:
        rig.runner.forward(inputs)
        clean = captured["h"]
    finally:
        handle.remove()

    with hooks.patch_project_out(rig.runner.model, layer, spans, direction, 1.0):
        handle = stack[layer].register_forward_hook(grab)
        try:
            rig.runner.forward(inputs)
            removed = captured["h"]
        finally:
            handle.remove()

    inside = torch.zeros(clean.shape[1], dtype=torch.bool)
    for span in spans:
        inside[span.start:span.stop] = True
    assert torch.allclose(clean[0, ~inside, :], removed[0, ~inside, :], atol=1e-5)
    assert not torch.allclose(clean[0, inside, :], removed[0, inside, :], atol=1e-3)


def test_zero_scale_and_zero_direction_are_refused(tmp_path: Path) -> None:
    rig = make_rig(tmp_path)
    _item, prepared = one_cell(rig)
    _inputs, spans = rig.runner.encode(prepared.prompt_text, prepared.images)
    with pytest.raises(hooks.HookError):
        with hooks.patch_project_out(
            rig.runner.model, 1, spans, torch.ones(rig.hidden), 0.0
        ):
            pass
    with pytest.raises(hooks.HookError):
        with hooks.patch_project_out(
            rig.runner.model, 1, spans, torch.zeros(rig.hidden), 1.0
        ):
            pass


def test_unknown_sign_mode_is_still_refused(tmp_path: Path) -> None:
    rig = make_rig(tmp_path)
    cells = exchange.test_cells([rig.items[i] for i in rig.split["test_ids"]], rig.setdir)[:1]
    with pytest.raises(exchange.ExchangeError):
        exchange.run_conditions(
            rig.runner, cells,
            [exchange.Condition("bad", {l: torch.ones(rig.hidden) for l in LAYERS}, "nonsense")],
            [LAYERS[1]], [1.0], "index", 1,
        )


# --------------------------------------------------------------------------- #
# 3. the control is capable of failing
# --------------------------------------------------------------------------- #


def test_removing_the_true_slot_direction_damages_the_stub_and_random_does_not(
    tmp_path: Path,
) -> None:
    """The stub's slot signal is known in closed form, so the removal must be visible.

    The fixture is at chance on the ground truth by construction, because its read-out
    is antisymmetric in the slots and carries no representation of which picture is
    correct, so ACCURACY cannot be the assertion here. What is known in closed form is
    that the fitted delta IS this fixture's slot direction, so removing it must collapse
    the decision margin and flip answers, and removing a random direction must not.

    This is the exact input that makes the check fail if the projection is a no-op, is
    applied at the wrong positions, or is silently reading the pre-patch tensor: swap the
    two conditions' vectors and the assertions invert.
    """
    rig = make_rig(tmp_path)
    delta_path = write_delta(rig, tmp_path / "delta.pt")
    delta = {int(k): v.float() for k, v in torch.load(
        delta_path, map_location="cpu", weights_only=False)["delta"].items()}
    layer = LAYERS[2]
    cells = exchange.test_cells([rig.items[i] for i in rig.split["test_ids"]], rig.setdir)
    rows = exchange.run_conditions(
        rig.runner, cells,
        [
            exchange.Condition("remove_delta", {layer: delta[layer]}, "project_out"),
            exchange.Condition(
                "remove_random", {layer: delta[layer]}, "project_out", randomise=True
            ),
        ],
        [layer], [1.0], "index", 20260816,
    )

    def stats(name):
        subset = [row for row in rows if row["condition"] == name]
        assert subset
        return (
            sum(abs(row["patched_margin"]) for row in subset) / len(subset),
            sum(row["patched_slot"] != row["clean_slot"] for row in subset),
        )

    clean_margin = sum(abs(row["clean_margin"]) for row in rows) / len(rows)
    delta_margin, delta_changed = stats("remove_delta")
    random_margin, random_changed = stats("remove_random")

    assert delta_margin < 0.25 * clean_margin
    assert random_margin > 0.9 * clean_margin
    assert delta_changed > 0
    assert random_changed == 0


def test_signed_margin_is_negative_when_wrong() -> None:
    assert run_necessity._signed_margin(1, 1, 2.5) == 2.5
    assert run_necessity._signed_margin(0, 1, 2.5) == -2.5
    assert run_necessity._signed_margin(None, 1, 2.5) is None


def test_verdict_can_return_every_outcome() -> None:
    def block(low):
        return {"interval": {"low": low}} if low is not None else {"interval": None}

    assert run_necessity.necessity_verdict(
        block(0.2), block(0.1), block(0.15)
    )["verdict"] == "NECESSARY"
    assert run_necessity.necessity_verdict(
        block(0.2), block(0.2), block(-0.1)
    )["verdict"] == "NONSPECIFIC"
    assert run_necessity.necessity_verdict(
        block(-0.05), block(-0.05), block(-0.02)
    )["verdict"] == "NOT_NECESSARY"
    assert run_necessity.necessity_verdict(
        block(None), block(0.1), block(0.1)
    )["verdict"] == "UNVERDICTED"


def test_driver_runs_end_to_end_on_the_stub(tmp_path: Path) -> None:
    rig = make_rig(tmp_path)
    delta_path = write_delta(rig, tmp_path / "delta.pt")
    outdir = tmp_path / "out"
    code = run_necessity.main([
        "--set", str(rig.setdir),
        "--outdir", str(outdir),
        "--delta-in", str(delta_path),
        "--layers", ",".join(str(l) for l in LAYERS[1:3]),
        "--scale", "1.0",
        "--stub",
    ])
    assert code == 0
    assert (outdir / "necessity.json").exists()
    assert (outdir / "cells.jsonl").exists()
