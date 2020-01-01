"""The decomposition arithmetic and the rotation versus inflation split."""

from __future__ import annotations

import math

import pytest
import torch

from readout import geometry


def test_decomposition_is_orthogonal_and_magnitude_matched() -> None:
    """The unrescaled parallel and orthogonal pieces still add back to delta."""
    generator = torch.Generator(device="cpu").manual_seed(3)
    delta = torch.randn(64, generator=generator)
    vgrad = torch.randn(64, generator=generator)
    result = geometry.decompose(delta, vgrad)
    par, orth = result["parallel_scaled"], result["orthogonal_scaled"]
    dnorm = float(torch.linalg.vector_norm(delta))
    assert float(torch.linalg.vector_norm(par)) == pytest.approx(dnorm, rel=1e-5)
    assert float(torch.linalg.vector_norm(orth)) == pytest.approx(dnorm, rel=1e-5)
    assert float(torch.dot(par, orth)) == pytest.approx(0.0, abs=1e-3)
    unit = vgrad / torch.linalg.vector_norm(vgrad)
    rebuilt = unit * result["projection"] + (
        orth * (result["orthogonal_norm_before_rescale"] / dnorm)
    )
    assert torch.allclose(rebuilt, delta, atol=1e-4)
    assert result["cos_delta_vgrad"] == pytest.approx(geometry.cosine(delta, vgrad), rel=1e-5)


def test_parallel_arm_is_the_unit_read_direction_at_the_delta_norm() -> None:
    delta = torch.tensor([3.0, 4.0, 0.0])
    vgrad = torch.tensor([1.0, 0.0, 0.0])
    result = geometry.decompose(delta, vgrad)
    assert torch.allclose(result["parallel_scaled"], torch.tensor([5.0, 0.0, 0.0]), atol=1e-6)
    assert torch.allclose(result["orthogonal_scaled"], torch.tensor([0.0, 5.0, 0.0]), atol=1e-6)
    assert result["parallel_fraction_of_norm"] == pytest.approx(0.6)


def test_null_cosines_are_reproducible_and_use_the_harness_draw() -> None:
    from idxbind import hooks as hooks_mod

    generator = torch.Generator(device="cpu").manual_seed(7)
    delta = torch.randn(512, generator=generator)
    vgrad = torch.randn(512, generator=generator)
    vgrad = vgrad / torch.linalg.vector_norm(vgrad)
    seeds = [11, 12, 13, 14, 15]
    first = geometry.null_cosines(delta, vgrad, seeds)
    second = geometry.null_cosines(delta, vgrad, seeds)
    assert first["values"] == second["values"]
    manual = geometry.cosine(hooks_mod.matched_random_direction(delta, 11), vgrad)
    assert first["values"][0] == pytest.approx(manual)
    assert first["abs_p975"] < 0.25


def test_null_cosines_refuses_an_empty_null() -> None:
    with pytest.raises(geometry.GeometryError):
        geometry.null_cosines(torch.ones(4), torch.ones(4), [])


def test_displacement_geometry_splits_rotation_from_inflation() -> None:
    """First case: delta points exactly along the natural displacement but is half as
    long. Second case: a pure rotation with matched length.
    """
    natural = [torch.tensor([2.0, 0.0]), torch.tensor([2.0, 0.0])]
    delta = torch.tensor([1.0, 0.0])
    report = geometry.displacement_geometry(delta, natural, alphas=(1.0, 2.0))
    assert report["mean_cos_delta_natural"] == pytest.approx(1.0)
    assert report["norm_ratio_by_alpha"]["1.0"] == pytest.approx(0.5)
    assert report["norm_ratio_by_alpha"]["2.0"] == pytest.approx(1.0)

    rotated = torch.tensor([0.0, 2.0])
    report = geometry.displacement_geometry(rotated, natural, alphas=(1.0,))
    assert report["mean_cos_delta_natural"] == pytest.approx(0.0, abs=1e-6)
    assert report["norm_ratio_by_alpha"]["1.0"] == pytest.approx(1.0)


def test_geometry_refuses_a_zero_displacement() -> None:
    with pytest.raises(geometry.GeometryError):
        geometry.displacement_geometry(torch.ones(3), [torch.zeros(3)])
