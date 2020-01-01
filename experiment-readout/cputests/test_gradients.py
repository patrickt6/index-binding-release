"""The gradient path, proved on the CPU against the stub.

The strongest test here is the finite difference check: the analytic
``dT/dalpha`` predicted from the injected gradient is compared against the actual
change in the target produced by the PRODUCTION patching path,
``idxbind.hooks.patch_directional``, at a small alpha. If the hook were placed at the
wrong layer, or on the input rather than the output, or the span indices were off, the
two would not agree.
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest
import torch

from readout import exchange, gradients
from idxbind import hooks as hooks_mod

from .fixture import LAYERS, make_rig


def test_forward_raw_matches_runner_forward(tmp_path: Path) -> None:
    """The grad enabled forward is the production forward minus the no_grad, nothing else."""
    rig = make_rig(tmp_path)
    _item, prepared = _one(rig)
    inputs, _spans = rig.runner.encode(prepared.prompt_text, prepared.images)
    reference = rig.runner.forward(inputs)
    out = gradients.forward_raw(rig.runner, inputs)
    live = out.logits if hasattr(out, "logits") else out[0]
    assert torch.equal(reference, live.detach())


def _one(rig):
    from .fixture import one_cell

    return one_cell(rig)


def test_freeze_parameters_leaves_only_eps_requiring_grad(tmp_path: Path) -> None:
    rig = make_rig(tmp_path)
    gradients.freeze_parameters(rig.runner.model)
    assert not any(p.requires_grad for p in rig.runner.model.parameters())


def test_gradient_matches_finite_difference_through_production_patch(tmp_path: Path) -> None:
    """Push along a direction unrelated to the read direction and check the analytic
    slope against a central finite difference.

    Under the module's sign convention, dT/dalpha = -(read_direction . direction) *
    span_length. The step is large and symmetric on purpose: the fixture's stack is
    exactly linear in the patch, so a central difference is exact in real arithmetic,
    and a small step would only add float32 cancellation noise that would turn this
    assertion into a test of the step size rather than of the gradient.
    """
    rig = make_rig(tmp_path)
    gradients.freeze_parameters(rig.runner.model)
    item, prepared = _one(rig)
    label_ids = exchange.label_ids_for(rig.runner, prepared)
    layer = LAYERS[-1]

    result = gradients.cell_gradient(
        rig.runner, prepared.prompt_text, prepared.images, label_ids,
        [layer], "logit_diff", rig.hidden,
    )
    read_direction = result.per_layer[layer]

    generator = torch.Generator(device="cpu").manual_seed(11)
    direction = torch.randn(rig.hidden, generator=generator)
    direction = direction / torch.linalg.vector_norm(direction)

    inputs, spans = rig.runner.encode(prepared.prompt_text, prepared.images)
    span_length = len(spans[0])
    predicted = -float(torch.dot(read_direction, direction)) * span_length

    def target_at(alpha: float) -> float:
        if alpha == 0.0:
            logits = rig.runner.forward(inputs)
        else:
            with hooks_mod.patch_directional(
                rig.runner.model, layer, spans, direction, alpha,
                hooks_mod.swap_signs(len(spans), 0, 1),
            ):
                logits = rig.runner.forward(inputs)
        return float(logits[0, -1, label_ids[0]] - logits[0, -1, label_ids[1]])

    step = 0.5
    measured = (target_at(step) - target_at(-step)) / (2 * step)
    assert measured == pytest.approx(predicted, rel=1e-4)


def test_vgrad_recovers_the_stub_slot_direction(tmp_path: Path) -> None:
    """On the fixture the read direction IS the slot direction, up to sign and scale.

    The fixture reads slot 0 minus slot 1 through the probe, so the read direction is
    expected to point along the probe with a positive sign under the module's
    convention.
    """
    rig = make_rig(tmp_path)
    gradients.freeze_parameters(rig.runner.model)
    fit_ids = list(rig.split["fit_ids"])
    prepared = exchange.fit_cells([rig.items[i] for i in fit_ids], rig.setdir)
    estimate = gradients.estimate_vgrad(
        rig.runner, prepared, list(LAYERS), "logit_diff", rig.hidden,
        label_ids_for=lambda cell: exchange.label_ids_for(rig.runner, cell),
    )
    vgrad = estimate["vgrad"]
    probe = rig.stub.probe / torch.linalg.vector_norm(rig.stub.probe)
    for layer in LAYERS:
        cos = float(torch.dot(vgrad[layer] / torch.linalg.vector_norm(vgrad[layer]), probe))
        assert cos > 0.9, f"layer {layer} cosine with the probe was {cos}"


def test_attention_readout_is_not_run_rather_than_null(tmp_path: Path) -> None:
    """A model returning no attentions must RAISE, never yield a gradient of zeros."""
    rig = make_rig(tmp_path)
    gradients.freeze_parameters(rig.runner.model)
    item, prepared = _one(rig)
    label_ids = exchange.label_ids_for(rig.runner, prepared)
    with pytest.raises(gradients.GradientError) as error:
        gradients.cell_gradient(
            rig.runner, prepared.prompt_text, prepared.images, label_ids,
            list(LAYERS), "attn_mass", rig.hidden,
        )
    assert "attentions" in str(error.value)


def test_attention_readout_arithmetic_on_a_purpose_built_double() -> None:
    """The attention target sums the right heads and the right span columns.

    Two layers are constructed; only the second is downstream of ``from_layer=0``, so
    its mass at columns 1:3 must be excluded from the target. The remaining columns are
    slot 0 (1:3) and slot 1 (5:7) of the second layer; per head the target is
    (0.5+0.5) - (0.25+0.25) = 0.5, summed over three heads.
    """
    from idxbind.spans import Span

    class Out:
        pass

    heads, keys = 3, 10
    out = Out()
    attn0 = torch.zeros((1, heads, keys, keys))
    attn1 = torch.zeros((1, heads, keys, keys))
    attn0[0, :, -1, 1:3] = 1.0
    attn1[0, :, -1, 1:3] = 0.5
    attn1[0, :, -1, 5:7] = 0.25
    out.attentions = (attn0, attn1)
    spans = [Span(1, 3), Span(5, 7)]
    value = gradients.attention_mass_target(out, [0, 1], spans, from_layer=0)
    assert float(value) == pytest.approx(1.5)

    with pytest.raises(gradients.GradientError):
        gradients.attention_mass_target(out, [0, 1], spans, from_layer=1)
