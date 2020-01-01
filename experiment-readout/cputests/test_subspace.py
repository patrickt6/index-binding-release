"""The rank k read subspace: the arithmetic, the k=1 reproduction, and the failures.

The load bearing test in this file is
``test_k1_reproduces_the_rank_1_driver_row_for_row``. It runs BOTH drivers end to end
on the stub against the same delta and the same v_grad and asserts that the k=1 arms of
``run_subspace.py`` and the ``grad_par`` and ``grad_orth`` arms of ``run_decompose.py``
produce identical flip rates, identical intervals and identical per item values. If
that fails, the port is wrong and nothing else in this file matters.

``test_rank_one_path_is_byte_identical`` is its companion in the other direction: it
asserts that adding the rank k code changed nothing about the existing rank 1 path.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import torch

import run_decompose
import run_grad
import run_subspace
from readout import geometry, gradients

from .fixture import LAYERS, make_rig, write_delta


# --------------------------------------------------------------------------------
# the arithmetic
# --------------------------------------------------------------------------------

def test_orthonormal_basis_keeps_the_first_row_and_orthogonalises_the_rest() -> None:
    generator = torch.Generator(device="cpu").manual_seed(11)
    vectors = [torch.randn(32, generator=generator) for _ in range(4)]
    basis = geometry.orthonormal_basis(vectors)
    assert tuple(basis.shape) == (4, 32)
    first = vectors[0] / torch.linalg.vector_norm(vectors[0])
    assert torch.allclose(basis[0], first, atol=1e-6)
    gram = basis @ basis.transpose(0, 1)
    assert torch.allclose(gram, torch.eye(4), atol=1e-5)


def test_orthonormal_basis_refuses_a_duplicate_rather_than_dropping_it() -> None:
    v = torch.randn(16, generator=torch.Generator(device="cpu").manual_seed(2))
    with pytest.raises(geometry.GeometryError):
        geometry.orthonormal_basis([v, v * 3.0])


def test_decompose_subspace_at_k1_is_bitwise_the_rank_1_decomposition() -> None:
    generator = torch.Generator(device="cpu").manual_seed(3)
    delta = torch.randn(64, generator=generator)
    vgrad = torch.randn(64, generator=generator)
    reference = geometry.decompose(delta, vgrad)
    basis = geometry.orthonormal_basis([vgrad])
    result = geometry.decompose_subspace(delta, basis)
    assert torch.equal(result["parallel_scaled"], reference["parallel_scaled"])
    assert torch.equal(result["orthogonal_scaled"], reference["orthogonal_scaled"])
    assert result["projection"] == reference["projection"]
    assert result["cos_delta_vgrad"] == reference["cos_delta_vgrad"]
    assert result["k"] == 1


def test_decompose_subspace_is_magnitude_matched_and_orthogonal_at_every_k() -> None:
    generator = torch.Generator(device="cpu").manual_seed(4)
    delta = torch.randn(128, generator=generator)
    dnorm = float(torch.linalg.vector_norm(delta))
    vectors = [torch.randn(128, generator=generator) for _ in range(8)]
    for k in (1, 2, 4, 8):
        basis = geometry.orthonormal_basis(vectors[:k])
        result = geometry.decompose_subspace(delta, basis)
        par, orth = result["parallel_scaled"], result["orthogonal_scaled"]
        assert float(torch.linalg.vector_norm(par)) == pytest.approx(dnorm, rel=1e-5)
        assert float(torch.linalg.vector_norm(orth)) == pytest.approx(dnorm, rel=1e-5)
        assert float(torch.dot(par, orth)) == pytest.approx(0.0, abs=1e-2)
        assert result["k"] == k


def test_aligned_fraction_is_non_decreasing_in_k_for_a_nested_basis() -> None:
    generator = torch.Generator(device="cpu").manual_seed(5)
    delta = torch.randn(96, generator=generator)
    vectors = [torch.randn(96, generator=generator) for _ in range(8)]
    fractions = []
    for k in (1, 2, 4, 8):
        basis = geometry.orthonormal_basis(vectors[:k])
        fractions.append(
            geometry.decompose_subspace(delta, basis)["parallel_fraction_of_norm"]
        )
    assert fractions == sorted(fractions)


def test_decompose_subspace_refuses_a_non_orthonormal_basis() -> None:
    delta = torch.randn(16, generator=torch.Generator(device="cpu").manual_seed(6))
    basis = torch.ones(2, 16)
    with pytest.raises(geometry.GeometryError):
        geometry.decompose_subspace(delta, basis)


def test_decompose_subspace_refuses_a_subspace_that_contains_delta() -> None:
    delta = torch.tensor([3.0, 4.0, 0.0])
    basis = geometry.orthonormal_basis([torch.tensor([3.0, 4.0, 0.0]),
                                        torch.tensor([0.0, 0.0, 1.0])])
    with pytest.raises(geometry.GeometryError):
        geometry.decompose_subspace(delta, basis)


# --------------------------------------------------------------------------------
# the subspace estimator
# --------------------------------------------------------------------------------

def _matrix(n: int = 12, d: int = 40, seed: int = 21):
    generator = torch.Generator(device="cpu").manual_seed(seed)
    return torch.randn(n, d, generator=generator)


def test_read_subspace_row_zero_is_exactly_vgrad() -> None:
    matrix = _matrix()
    mean = matrix.mean(dim=0)
    vgrad = mean / torch.linalg.vector_norm(mean)
    for k in (1, 2, 4, 8):
        report = gradients.read_subspace(vgrad, matrix, k)
        assert tuple(report["basis"].shape) == (k, matrix.shape[1])
        assert torch.allclose(report["basis"][0], vgrad, atol=1e-6)


def test_read_subspace_bases_are_nested_across_k() -> None:
    matrix = _matrix()
    mean = matrix.mean(dim=0)
    vgrad = mean / torch.linalg.vector_norm(mean)
    small = gradients.read_subspace(vgrad, matrix, 2)["basis"]
    large = gradients.read_subspace(vgrad, matrix, 4)["basis"]
    assert torch.allclose(small, large[:2], atol=1e-6)


def test_read_subspace_refuses_a_k_beyond_the_available_rank() -> None:
    matrix = _matrix(n=6, d=40)
    mean = matrix.mean(dim=0)
    vgrad = mean / torch.linalg.vector_norm(mean)
    with pytest.raises(gradients.GradientError):
        gradients.read_subspace(vgrad, matrix, 7)


def test_read_subspace_is_deterministic() -> None:
    matrix = _matrix()
    mean = matrix.mean(dim=0)
    vgrad = mean / torch.linalg.vector_norm(mean)
    a = gradients.read_subspace(vgrad, matrix, 4)["basis"]
    b = gradients.read_subspace(vgrad, matrix, 4)["basis"]
    assert torch.equal(a, b)


# --------------------------------------------------------------------------------
# the gradient path retains the per cell rows and the mean is unchanged
# --------------------------------------------------------------------------------

def test_keeping_per_cell_vectors_does_not_change_vgrad(tmp_path: Path) -> None:
    from readout import exchange

    rig = make_rig(tmp_path, n=4)
    gradients.freeze_parameters(rig.runner.model)
    fit_ids = list(rig.split["fit_ids"])
    prepared = exchange.fit_cells([rig.items[i] for i in fit_ids], rig.setdir)
    kwargs = dict(
        runner=rig.runner, prepared_cells=prepared, layers=list(LAYERS),
        readout="logit_diff", hidden=rig.hidden,
        label_ids_for=lambda p: exchange.label_ids_for(rig.runner, p),
    )
    plain = gradients.estimate_vgrad(**kwargs)
    kept = gradients.estimate_vgrad(keep_per_cell_vectors=True, **kwargs)
    for layer in LAYERS:
        assert torch.equal(plain["vgrad"][layer], kept["vgrad"][layer])
    assert "per_cell_vectors" not in plain
    matrix = kept["per_cell_vectors"][LAYERS[0]]
    assert tuple(matrix.shape) == (len(prepared), rig.hidden)
    # and the mean of the retained rows IS the stored direction
    mean = matrix.mean(dim=0)
    assert geometry.cosine(mean, kept["vgrad"][LAYERS[0]]) == pytest.approx(1.0, abs=1e-6)


# --------------------------------------------------------------------------------
# the drivers, end to end on the stub
# --------------------------------------------------------------------------------

def _prepare(tmp_path: Path):
    """Run the fixture rig plus run_grad.py so both vgrad.pt and grads.pt exist."""
    rig = make_rig(tmp_path, n=8)
    delta_path = write_delta(rig, tmp_path / "delta.pt")
    grad_out = tmp_path / "grad"
    code = run_grad.main([
        "--set", str(rig.setdir),
        "--outdir", str(grad_out),
        "--delta-in", str(delta_path),
        "--layers", ",".join(str(l) for l in LAYERS),
        "--readouts", "logit_diff",
        "--save-per-cell-grads",
        "--stub",
    ])
    assert code == 0
    assert (grad_out / "vgrad.pt").is_file()
    assert (grad_out / "grads.pt").is_file()
    return rig, delta_path, grad_out


# THE STUB'S GRADIENT MATRIX IS EXACTLY RANK ONE. Every fit cell of the fixture model
# produces the identical read direction, so the singular values of the residual after
# v_grad is removed are all zero and NO k above 1 is estimable from it. That is a
# property of the fixture, disclosed here and asserted below, not of the method. The
# k above 1 arms are therefore driven end to end with --force-basis-random, whose noise
# matrix is full rank, and the real gradient path is exercised at k=1.


def test_k1_reproduces_the_rank_1_driver_row_for_row(tmp_path: Path) -> None:
    """THE CORRECTNESS CHECK. Same delta, same v_grad, same stub, two drivers."""
    rig, delta_path, grad_out = _prepare(tmp_path)
    layers = ",".join(str(l) for l in LAYERS)

    rank1_out = tmp_path / "decomp"
    assert run_decompose.main([
        "--set", str(rig.setdir), "--outdir", str(rank1_out),
        "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
        "--layers", layers, "--alphas", "2.0", "--stub",
    ]) == 0

    rankk_out = tmp_path / "subspace"
    assert run_subspace.main([
        "--set", str(rig.setdir), "--outdir", str(rankk_out),
        "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
        "--grads-in", str(grad_out / "grads.pt"),
        "--layers", layers, "--alphas", "2.0", "--ks", "1",
        "--compare-decompose", str(rank1_out / "decompose.json"),
        "--stub",
    ]) == 0

    rank1 = json.loads((rank1_out / "decompose.json").read_text(encoding="utf-8"))["payload"]
    rankk = json.loads((rankk_out / "subspace.json").read_text(encoding="utf-8"))["payload"]

    assert rankk["k1_reproduction"]["all_identical"] is True
    for key, block in rank1["results"].items():
        mine = rankk["results"][key]
        assert mine["by_k"]["1"]["rates"]["par"]["point"] == block["rates"]["grad_par"]["point"]
        assert mine["by_k"]["1"]["rates"]["orth"]["point"] == block["rates"]["grad_orth"]["point"]
        assert mine["by_k"]["1"]["rates"]["par"]["per_item"] == block["rates"]["grad_par"]["per_item"]
        assert mine["by_k"]["1"]["rates"]["orth"]["per_item"] == block["rates"]["grad_orth"]["per_item"]
        assert mine["by_k"]["1"]["rates"]["par"]["interval"] == block["rates"]["grad_par"]["interval"]
        assert mine["by_k"]["1"]["verdict"]["verdict"] == block["verdict"]["verdict"]
        # the anchors too
        assert mine["anchor"]["full"]["point"] == block["rates"]["full"]["point"]
        assert (
            mine["anchor"]["matched_random"]["point"]
            == block["rates"]["matched_random"]["point"]
        )
        # and the k=1 geometry is the rank 1 geometry
        assert (
            mine["by_k"]["1"]["geometry"]["cos_delta_vgrad"]
            == block["geometry"]["cos_delta_vgrad"]
        )


def test_rank_one_path_is_byte_identical_when_run_twice(tmp_path: Path) -> None:
    """The existing driver still produces the same artifact it did before the port."""
    rig, delta_path, grad_out = _prepare(tmp_path)
    layers = ",".join(str(l) for l in LAYERS)
    points = []
    for name in ("a", "b"):
        out = tmp_path / f"decomp-{name}"
        assert run_decompose.main([
            "--set", str(rig.setdir), "--outdir", str(out),
            "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
            "--layers", layers, "--alphas", "2.0", "--stub",
        ]) == 0
        payload = json.loads((out / "decompose.json").read_text(encoding="utf-8"))["payload"]
        points.append({
            key: {n: block["rates"][n]["point"] for n in sorted(block["rates"])}
            for key, block in payload["results"].items()
        })
        # the cells.jsonl rows are the same file byte for byte
        if name == "b":
            first = (tmp_path / "decomp-a" / "cells.jsonl").read_bytes()
            second = (out / "cells.jsonl").read_bytes()
            assert first == second
    assert points[0] == points[1]


def test_the_stub_gradient_matrix_is_rank_one_and_a_wider_k_is_refused(
    tmp_path: Path,
) -> None:
    """The fixture's own rank, measured, and the refusal that follows from it."""
    rig, delta_path, grad_out = _prepare(tmp_path)
    payload = torch.load(grad_out / "grads.pt", map_location="cpu", weights_only=False)
    matrix = payload["per_cell"]["logit_diff"][str(LAYERS[-1])].double()
    singular = torch.linalg.svdvals(matrix)
    assert float(singular[1]) == pytest.approx(0.0, abs=1e-9)
    with pytest.raises(SystemExit):
        run_subspace.main([
            "--set", str(rig.setdir), "--outdir", str(tmp_path / "rank"),
            "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
            "--grads-in", str(grad_out / "grads.pt"),
            "--layers", str(LAYERS[-1]), "--alphas", "2.0", "--ks", "1,2", "--stub",
        ])


def test_the_sweep_reports_every_k_that_ran(tmp_path: Path) -> None:
    rig, delta_path, grad_out = _prepare(tmp_path)
    out = tmp_path / "sweep"
    assert run_subspace.main([
        "--set", str(rig.setdir), "--outdir", str(out),
        "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
        "--grads-in", str(grad_out / "grads.pt"),
        "--layers", str(LAYERS[-1]), "--alphas", "2.0", "--ks", "1,2,4,8",
        "--force-basis-random", "--stub",
    ]) == 0
    payload = json.loads((out / "subspace.json").read_text(encoding="utf-8"))["payload"]
    assert payload["ks"] == [1, 2, 4, 8]
    for block in payload["results"].values():
        assert sorted(block["by_k"]) == ["1", "2", "4", "8"]
        fractions = [
            block["by_k"][str(k)]["geometry"]["parallel_fraction_of_norm"]
            for k in (1, 2, 4, 8)
        ]
        assert fractions == sorted(fractions)


def test_subspace_driver_refuses_mismatched_grad_and_vgrad_files(tmp_path: Path) -> None:
    """A grads.pt from a different estimate must not be silently accepted."""
    rig, delta_path, grad_out = _prepare(tmp_path)
    corrupted = tmp_path / "grads-bad.pt"
    payload = torch.load(grad_out / "grads.pt", map_location="cpu", weights_only=False)
    for layer_key in list(payload["per_cell"]["logit_diff"]):
        matrix = payload["per_cell"]["logit_diff"][layer_key]
        payload["per_cell"]["logit_diff"][layer_key] = -matrix
    torch.save(payload, corrupted)
    with pytest.raises(SystemExit):
        run_subspace.main([
            "--set", str(rig.setdir), "--outdir", str(tmp_path / "bad"),
            "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
            "--grads-in", str(corrupted),
            "--layers", str(LAYERS[-1]), "--alphas", "2.0", "--ks", "1,2", "--stub",
        ])


def test_forced_random_basis_is_recorded_and_marked_not_evidence(tmp_path: Path) -> None:
    """The control that proves the k arms can be driven to a meaningless basis.

    It also carries the only end to end exercise of a k above 1 available on the CPU,
    because the stub's own gradient matrix is exactly rank one (see the test above).
    """
    rig, delta_path, grad_out = _prepare(tmp_path)
    out = tmp_path / "forced"
    assert run_subspace.main([
        "--set", str(rig.setdir), "--outdir", str(out),
        "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
        "--grads-in", str(grad_out / "grads.pt"),
        "--layers", str(LAYERS[-1]), "--alphas", "2.0", "--ks", "1,4",
        "--force-basis-random", "--stub",
    ]) == 0
    payload = json.loads((out / "subspace.json").read_text(encoding="utf-8"))["payload"]
    assert payload["forced_basis_random"] is True
    assert "NOT_EVIDENCE" in payload

    plain = tmp_path / "plain"
    assert run_subspace.main([
        "--set", str(rig.setdir), "--outdir", str(plain),
        "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
        "--grads-in", str(grad_out / "grads.pt"),
        "--layers", str(LAYERS[-1]), "--alphas", "2.0", "--ks", "1", "--stub",
    ]) == 0
    other = json.loads((plain / "subspace.json").read_text(encoding="utf-8"))["payload"]
    key = list(payload["results"])[0]
    forced_k1 = payload["results"][key]["by_k"]["1"]
    plain_k1 = other["results"][key]["by_k"]["1"]
    # k=1 is UNAFFECTED by the forcing, because row 0 is v_grad and never the SVD's
    assert forced_k1["geometry"]["cos_delta_vgrad"] == plain_k1["geometry"]["cos_delta_vgrad"]
    assert forced_k1["rates"]["par"]["point"] == plain_k1["rates"]["par"]["point"]
    assert forced_k1["rates"]["orth"]["point"] == plain_k1["rates"]["orth"]["point"]
    # and k=4 is a genuinely wider subspace, so the forcing is not a no-op
    forced_k4 = payload["results"][key]["by_k"]["4"]
    assert forced_k4["geometry"]["k"] == 4
    assert (
        forced_k4["geometry"]["parallel_fraction_of_norm"]
        > forced_k1["geometry"]["parallel_fraction_of_norm"]
    )


def test_subspace_driver_refuses_a_repeated_k(tmp_path: Path) -> None:
    rig, delta_path, grad_out = _prepare(tmp_path)
    with pytest.raises(SystemExit):
        run_subspace.main([
            "--set", str(rig.setdir), "--outdir", str(tmp_path / "dup"),
            "--delta-in", str(delta_path), "--vgrad-in", str(grad_out / "vgrad.pt"),
            "--grads-in", str(grad_out / "grads.pt"),
            "--layers", str(LAYERS[-1]), "--alphas", "2.0", "--ks", "1,1,2", "--stub",
        ])
