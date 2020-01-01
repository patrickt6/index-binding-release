"""The within class covariance and the whitened direction."""

from __future__ import annotations

import pytest
import torch

from readout import whiten


def _accumulator(a_blocks, b_blocks, hidden, layer=0):
    accumulator = whiten.ScatterAccumulator(hidden=hidden, layers=(layer,))
    for block in a_blocks:
        accumulator.add(layer, 0, block)
    for block in b_blocks:
        accumulator.add(layer, 1, block)
    return accumulator


def test_streamed_scatter_equals_the_direct_computation() -> None:
    generator = torch.Generator(device="cpu").manual_seed(1)
    hidden = 6
    a = [torch.randn(5, hidden, generator=generator) for _ in range(4)]
    b = [torch.randn(5, hidden, generator=generator) + 3.0 for _ in range(4)]
    accumulator = _accumulator(a, b, hidden)
    streamed = accumulator.within_class_covariance(0)

    A = torch.cat(a).double()
    B = torch.cat(b).double()
    direct = (
        (A - A.mean(0)).T @ (A - A.mean(0)) + (B - B.mean(0)).T @ (B - B.mean(0))
    ) / (A.shape[0] + B.shape[0] - 2)
    assert torch.allclose(streamed, direct, atol=1e-8)


def test_grand_mean_centring_is_a_different_matrix() -> None:
    """The mutation that folds the between class difference into the covariance.

    The between class difference sits on every coordinate, so the grand mean version
    is expected to be uniformly larger in trace.
    """
    generator = torch.Generator(device="cpu").manual_seed(2)
    hidden = 6
    a = [torch.randn(20, hidden, generator=generator)]
    b = [torch.randn(20, hidden, generator=generator) + 5.0]
    accumulator = _accumulator(a, b, hidden)
    within = accumulator.within_class_covariance(0)
    grand = accumulator.within_class_covariance(0, grand_mean_centred=True)
    assert not torch.allclose(within, grand, atol=1e-3)
    assert float(torch.diagonal(grand).sum()) > float(torch.diagonal(within).sum())


def test_isotropic_covariance_leaves_the_direction_alone() -> None:
    hidden = 8
    covariance = torch.eye(hidden, dtype=torch.float64) * 2.5
    delta = torch.arange(1.0, hidden + 1.0)
    result = whiten.whitened_direction(covariance, delta, gamma=0.0)
    assert result["cos_whitened_raw"] == pytest.approx(1.0, abs=1e-9)
    assert torch.allclose(
        result["direction"], delta.float(), atol=1e-5
    ), "with an isotropic covariance the norm matched whitened direction IS the raw one"


def test_anisotropic_covariance_rotates_the_direction() -> None:
    """The high variance coordinate is shrunk relative to the low variance one."""
    hidden = 4
    diagonal = torch.tensor([100.0, 1.0, 1.0, 1.0], dtype=torch.float64)
    covariance = torch.diag(diagonal)
    delta = torch.tensor([1.0, 1.0, 0.0, 0.0])
    result = whiten.whitened_direction(covariance, delta, gamma=0.0)
    direction = result["direction"]
    assert float(direction[0]) < float(direction[1])
    assert result["cos_whitened_raw"] < 0.9
    assert float(torch.linalg.vector_norm(direction)) == pytest.approx(
        float(torch.linalg.vector_norm(delta)), rel=1e-5
    )


def test_shrinkage_moves_toward_isotropy() -> None:
    hidden = 4
    covariance = torch.diag(torch.tensor([100.0, 1.0, 1.0, 1.0], dtype=torch.float64))
    delta = torch.tensor([1.0, 1.0, 0.0, 0.0])
    weak = whiten.whitened_direction(covariance, delta, gamma=0.01)
    strong = whiten.whitened_direction(covariance, delta, gamma=0.9)
    assert strong["cos_whitened_raw"] > weak["cos_whitened_raw"]
    assert strong["condition_number"] < weak["condition_number"]


def test_shrinkage_ladder_is_fixed_and_the_primary_is_in_it() -> None:
    assert whiten.SHRINKAGE_LADDER == (0.01, 0.05, 0.20)
    assert whiten.PRIMARY_SHRINKAGE in whiten.SHRINKAGE_LADDER


def test_accumulator_refuses_a_wrong_shape_and_a_thin_class() -> None:
    accumulator = whiten.ScatterAccumulator(hidden=4, layers=(0,))
    with pytest.raises(whiten.WhitenError):
        accumulator.add(0, 0, torch.zeros(3, 5))
    with pytest.raises(whiten.WhitenError):
        accumulator.add(1, 0, torch.zeros(3, 4))
    accumulator.add(0, 0, torch.zeros(3, 4))
    with pytest.raises(whiten.WhitenError):
        accumulator.within_class_covariance(0)
