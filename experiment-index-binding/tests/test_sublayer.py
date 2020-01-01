"""SUBLAYER GRANULARITY: the whole-layer path is unchanged, and every new arm can FAIL.

Two jobs, and the file is worthless if either is skipped.

JOB ONE. Prove the whole-layer path that produced every published number here is
untouched. Two independent proofs: the SOURCE of the four layer-level functions is pinned
by sha256, and the layer-level swap still returns the same logits it returned before the
edit, pinned as literals.

JOB TWO. For every new arm, show the exact input on which it FAILS. The routes file named
this route as the one where a rushed build most easily produces a control that cannot
fail, and eighteen such controls have already been found in this project. The specific
failure modes screened here:

  * an arm that CANNOT RETURN A POSITIVE, because its hook silently did not land. That
    returns a clean 0.0000 which reads as an honest null. Screened by asserting the hook
    changes the layer output, and by driving the arm with the fixture's true slot
    direction and requiring a flip.
  * an arm that CANNOT RETURN A NEGATIVE, because it is scaled so hard that anything
    flips. Screened by driving the arm with a direction ORTHOGONAL to the fixture's slot
    direction at the same alpha and requiring NO flip.
  * an "MLP-only" arm that is secretly the whole-layer arm. Adding a vector to the MLP
    output is arithmetically the same as adding it to the layer output, so that arm cannot
    return a different number. It is kept only as a wiring check and is asserted to AGREE,
    which is the only outcome that can validate it.
  * a matched random control and a sham that pass because of their code path. Both are
    mutated into the real intervention and must then flip.
  * a read statistic pinned high by arithmetic. The cosine decomposition is driven with a
    sublayer that carries no slot signal and must report near zero.
"""

from __future__ import annotations

import hashlib
import inspect
from pathlib import Path

import pytest
import torch

from idxbind import engine, hooks as hooks_mod
from idxbind.spans import Span

from .harness import make_env, cell_for, fit_pairs


# --------------------------------------------------------------------------- #
# JOB ONE: the whole-layer path is byte identical
# --------------------------------------------------------------------------- #

#: sha256 of the source of each layer-level function, taken BEFORE the sublayer code was
#: added in the later round. If any of these move, the whole-layer path was edited and every
#: published number in this experiment needs re-checking. Do not "update" a hash to make
#: this pass.
PINNED_SOURCE_SHA256 = {
    "patch_directional":
        "ba3a7618ac6fc70bbb0843e945e8b578016d0bdbdb0a9e5c3243713d8a7c62ee",
    "capture_span_means":
        "eeb5121f4ff2004cf61f6e992dd93d147eea228a4466995b534a3a29406701d1",
    "patch_swap":
        "0c9bccbe8a53ef1dc83fbb0a1e014473531c9e8c98aba16f5c5ac6e5bad5fbc1",
    "matched_random_direction":
        "c134efacad472a2e981b7856f94e735f0b4ede14d23991eaa82ab8cbe7347d56",
    "swap_signs":
        "c232db1d1bd03800ca90428cfa769751695e044a4d5b9bdfd7917311942c8ead",
    "sham_signs":
        "4ffcd02adfaf20fd613ef9a55119cb50c966e2ef51bb76e50677aa0f4f197fc5",
}

#: The logits returned by the layer-level swap on the pinned stub fixture, recorded
#: BEFORE the sublayer code was added. A source hash proves the text did not move; this
#: proves the arithmetic did not either.
GOLDEN_LAYER_SWAP_LOGITS = (-5.800387382507324, 5.800387382507324)


def test_layer_level_function_source_is_byte_identical():
    for name, expected in PINNED_SOURCE_SHA256.items():
        source = inspect.getsource(getattr(hooks_mod, name))
        actual = hashlib.sha256(source.encode("utf-8")).hexdigest()
        assert actual == expected, (
            f"hooks.{name} was edited. The whole-layer path produced every published "
            f"number in this experiment. Expected {expected}, got {actual}."
        )


def _layer_env(tmp_path: Path, **kwargs):
    env = make_env(tmp_path, **kwargs)
    delta = engine.estimate_delta(
        env.runner, fit_pairs(env, env.split["fit_ids"]), layers=[0, 1, 2, 3]
    )
    by_id = {item.item_id: item for item in env.items}
    item = by_id[env.split["test_ids"][0]]
    prepared, images, span_list, spec = cell_for(env, item)
    return env, delta, prepared, span_list


def _score(env, prepared, context=None):
    if context is None:
        return env.runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    with context:
        return env.runner.score(prepared.prompt_text, prepared.images, prepared.labels)


def test_golden_layer_swap_logits_unchanged(tmp_path: Path):
    env, delta, prepared, span_list = _layer_env(tmp_path)
    cell = _score(env, prepared, hooks_mod.patch_swap(
        env.runner.model, 2, span_list, delta[2], 2.0))
    assert tuple(float(x) for x in cell.logits) == GOLDEN_LAYER_SWAP_LOGITS, (
        "the layer-level swap no longer returns the logits it returned before the "
        "sublayer code was added"
    )


def test_patch_directional_at_layer_reproduces_patch_directional(tmp_path: Path):
    """The new function at ``site='layer'`` must be the old one, bit for bit.

    Same site, same tensor, same single addition, so exact equality IS the right bar
    here, unlike the MLP identity check below.
    """
    env, delta, prepared, span_list = _layer_env(tmp_path)
    signs = hooks_mod.swap_signs(2, 0, 1)
    old = _score(env, prepared, hooks_mod.patch_directional(
        env.runner.model, 2, span_list, delta[2], 2.0, signs))
    new = _score(env, prepared, hooks_mod.patch_directional_at(
        env.runner.model, 2, span_list, delta[2], 2.0, signs, site="layer"))
    assert tuple(old.logits) == tuple(new.logits)
    assert old.chosen == new.chosen


# --------------------------------------------------------------------------- #
# site resolution
# --------------------------------------------------------------------------- #


def test_sublayer_module_refuses_a_missing_site(tmp_path: Path):
    """No silent fallback to the whole layer when the sublayer is absent.

    The original fixture block has no ``self_attn``. A fallback would make an
    "attention-only" arm quietly report the whole-layer number.
    """
    env = make_env(tmp_path)  # sublayers=False: the original block
    assert hooks_mod.sublayer_module(env.runner.model, 2, "layer") is not None
    with pytest.raises(hooks_mod.HookError):
        hooks_mod.sublayer_module(env.runner.model, 2, "attn")
    with pytest.raises(hooks_mod.HookError):
        hooks_mod.sublayer_module(env.runner.model, 2, "nonsense")


def test_sublayer_modules_resolve_on_the_two_sublayer_fixture(tmp_path: Path):
    env = make_env(tmp_path, sublayers=True)
    block = hooks_mod.sublayer_module(env.runner.model, 2, "layer")
    attn = hooks_mod.sublayer_module(env.runner.model, 2, "attn")
    mlp = hooks_mod.sublayer_module(env.runner.model, 2, "mlp")
    assert attn is block.self_attn
    assert mlp is block.mlp
    assert attn is not block and mlp is not block


# --------------------------------------------------------------------------- #
# JOB TWO, part 1: the MLP identity. The arm that CANNOT return a different number.
# --------------------------------------------------------------------------- #


def test_mlp_site_is_the_layer_path_and_is_a_wiring_check_only(tmp_path: Path):
    """Adding v at the MLP output IS adding v at the layer output.

    Layer output = residual + mlp_out, so the two differ only by float
    non-associativity. This arm therefore CANNOT return a different number, which is
    exactly why it is never reported as a decomposition. Its only admissible outcome is
    agreement, and that is what is asserted, at the float32 tolerance the fixture runs in.
    """
    env, delta, prepared, span_list = _layer_env(tmp_path, sublayers=True)
    signs = hooks_mod.swap_signs(2, 0, 1)
    at_layer = _score(env, prepared, hooks_mod.patch_directional_at(
        env.runner.model, 2, span_list, delta[2], 2.0, signs, site="layer"))
    at_mlp = _score(env, prepared, hooks_mod.patch_directional_at(
        env.runner.model, 2, span_list, delta[2], 2.0, signs, site="mlp"))
    assert at_layer.chosen == at_mlp.chosen
    worst = max(abs(a - b) for a, b in zip(at_layer.logits, at_mlp.logits))
    scale = max(abs(a) for a in at_layer.logits)
    assert worst <= 1e-4 * max(1.0, scale), (
        f"the MLP site and the layer site disagree by {worst}, which they cannot do by "
        "arithmetic. The new hook site is wired wrong."
    )


def test_attn_site_is_NOT_the_layer_path(tmp_path: Path):
    """The attention site must be genuinely different, or there is nothing to decompose.

    A perturbation at the attention output passes through post_attention_layernorm and
    the MLP before reaching the layer output. If this test ever showed equality, the
    attention hook would be landing somewhere it should not.
    """
    env, delta, prepared, span_list = _layer_env(tmp_path, sublayers=True)
    signs = hooks_mod.swap_signs(2, 0, 1)
    at_layer = _score(env, prepared, hooks_mod.patch_directional_at(
        env.runner.model, 2, span_list, delta[2], 2.0, signs, site="layer"))
    at_attn = _score(env, prepared, hooks_mod.patch_directional_at(
        env.runner.model, 2, span_list, delta[2], 2.0, signs, site="attn"))
    worst = max(abs(a - b) for a, b in zip(at_layer.logits, at_attn.logits))
    assert worst > 0.0, (
        "patching the attention output gave exactly the layer-output result, which "
        "means the attention hook is not where it is claimed to be"
    )


# --------------------------------------------------------------------------- #
# JOB TWO, part 2: the hook lands, and each arm can return BOTH signs
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_hook_actually_lands(tmp_path: Path, site: str):
    """A hook that does not land returns 0.0000 and reads as an honest null."""
    env, delta, prepared, span_list = _layer_env(tmp_path, sublayers=True)
    signs = hooks_mod.swap_signs(2, 0, 1)
    record = {}
    with hooks_mod.patch_directional_at(
        env.runner.model, 2, span_list, delta[2], 2.0, signs, site=site, record=record
    ):
        env.runner.score(prepared.prompt_text, prepared.images, prepared.labels)
    assert record["landed"] is True
    assert record["site"] == site
    assert record["max_abs_change"] > 0.0
    assert record["token_norm_mean_before"] != record["token_norm_mean_after"]


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_arm_can_return_a_positive(tmp_path: Path, site: str):
    """Driven by the fixture's TRUE slot direction at that site, the arm must flip."""
    env, _delta, prepared, span_list = _layer_env(tmp_path, sublayers=True)
    clean = engine.chosen_slot(_score(env, prepared), prepared.legend)
    assert clean == 0, "the fixture's clean run must be correct for a flip to be defined"
    signs = hooks_mod.swap_signs(2, 0, 1)
    patched = engine.chosen_slot(
        _score(env, prepared, hooks_mod.patch_directional_at(
            env.runner.model, 2, span_list, env.stub.slot_vec, 2.0, signs, site=site)),
        prepared.legend,
    )
    assert patched == 1, (
        f"the {site} arm did not flip even when handed the fixture's own slot "
        "direction, so it is incapable of registering a positive and no null from it "
        "means anything"
    )


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_arm_can_return_a_negative(tmp_path: Path, site: str):
    """Driven by a direction ORTHOGONAL to the fixture's slot direction, it must NOT flip.

    This is the screen against an arm scaled so hard that everything flips. The vector is
    a unit basis direction orthogonal to both the slot and content directions, injected at
    the SAME alpha as the positive-capability test above.
    """
    env, _delta, prepared, span_list = _layer_env(tmp_path, sublayers=True)
    orthogonal = torch.zeros_like(env.stub.slot_vec)
    orthogonal[5] = 1.0
    assert float(torch.dot(orthogonal, env.stub.probe)) == 0.0
    signs = hooks_mod.swap_signs(2, 0, 1)
    patched = engine.chosen_slot(
        _score(env, prepared, hooks_mod.patch_directional_at(
            env.runner.model, 2, span_list, orthogonal, 2.0, signs, site=site)),
        prepared.legend,
    )
    assert patched == 0, (
        f"the {site} arm flipped on a direction orthogonal to anything the fixture's "
        "readout can see, so it flips on everything and is incapable of returning a "
        "negative"
    )


# --------------------------------------------------------------------------- #
# JOB TWO, part 3: the sublayer controls, each shown failing
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_sublayer_matched_random_can_fail(tmp_path: Path, site: str):
    """Passes on a genuine draw; FAILS when handed the real slot direction."""
    env, _delta, prepared, span_list = _layer_env(tmp_path, sublayers=True)
    signs = hooks_mod.swap_signs(2, 0, 1)
    random = hooks_mod.matched_random_direction(env.stub.slot_vec, seed=0)
    assert pytest.approx(float(random.norm()), rel=1e-5) == float(
        env.stub.slot_vec.norm()
    ), "the control is not norm matched, so it is not matched to anything"
    passed = engine.chosen_slot(
        _score(env, prepared, hooks_mod.patch_directional_at(
            env.runner.model, 2, span_list, random, 2.0, signs, site=site)),
        prepared.legend,
    ) == 0
    assert passed, "the control must first PASS on a genuine random draw"

    mutated = engine.chosen_slot(
        _score(env, prepared, hooks_mod.patch_directional_at(
            env.runner.model, 2, span_list, env.stub.slot_vec, 2.0, signs, site=site)),
        prepared.legend,
    )
    assert mutated == 1, (
        f"the matched-random control at the {site} site did not flip even when handed "
        "the real slot direction, so it is incapable of registering a positive"
    )


@pytest.mark.parametrize("site", ["attn", "mlp"])
def test_sublayer_sham_can_fail(tmp_path: Path, site: str):
    """Passes with the same-slot signs; FAILS when handed the exchange signs."""
    env, _delta, prepared, span_list = _layer_env(tmp_path, sublayers=True)
    sham = hooks_mod.sham_signs(2, 0, 1)
    assert list(sham) == [-1.0, -1.0]
    passed = engine.chosen_slot(
        _score(env, prepared, hooks_mod.patch_directional_at(
            env.runner.model, 2, span_list, env.stub.slot_vec, 2.0, sham, site=site)),
        prepared.legend,
    ) == 0
    assert passed, "the sham must first PASS with its own sign pattern"

    swap = hooks_mod.swap_signs(2, 0, 1)
    mutated = engine.chosen_slot(
        _score(env, prepared, hooks_mod.patch_directional_at(
            env.runner.model, 2, span_list, env.stub.slot_vec, 2.0, swap, site=site)),
        prepared.legend,
    )
    assert mutated == 1, (
        f"the same-slot sham at the {site} site did not flip even when given the "
        "exchange sign pattern, so it cannot fail and its null is worthless"
    )


# --------------------------------------------------------------------------- #
# JOB TWO, part 4: the norm mismatch is real, measured, and not assumed away
# --------------------------------------------------------------------------- #


def test_capture_reports_a_different_norm_scale_at_each_site(tmp_path: Path):
    """The whole reason a residual-fitted direction cannot simply be reused downstream."""
    env = make_env(tmp_path, sublayers=True)
    by_id = {item.item_id: item for item in env.items}
    item = by_id[env.split["test_ids"][0]]
    prepared, _images, span_list, _spec = cell_for(env, item)
    inputs, spans = env.runner.encode(prepared.prompt_text, prepared.images)
    seen = {}
    for site in ("layer", "attn", "mlp"):
        with hooks_mod.capture_span_means_at(
            env.runner.model, [2], spans, site=site
        ) as store:
            env.runner.forward(inputs)
        seen[site] = store[2]
        assert seen[site]["site"] == site
        assert len(seen[site]["means"]) == 2
        assert seen[site]["means"][0].shape == (env.stub.hidden,)
    assert seen["attn"]["token_norm_mean"] < seen["layer"]["token_norm_mean"], (
        "the attention output must not have the residual stream's norm scale, or the "
        "norm-mismatch handling is testing nothing"
    )
    assert seen["mlp"]["token_norm_mean"] < seen["layer"]["token_norm_mean"]


# --------------------------------------------------------------------------- #
# JOB TWO, part 5: the read decomposition can return zero
# --------------------------------------------------------------------------- #


def test_read_decomposition_can_return_zero():
    """A sublayer that writes NO slot signal must report a cosine near zero.

    Screens the statistic against being pinned high by arithmetic. Built by hand rather
    than from a fixture run, because the point is to hand it the answer it must report.
    """
    import run_sublayer

    dimension = 8
    layer_delta = torch.zeros(dimension)
    layer_delta[0] = 3.0
    attn_delta = torch.zeros(dimension)
    attn_delta[1] = 1.0          # orthogonal: this sublayer writes no slot signal
    mlp_delta = torch.zeros(dimension)
    mlp_delta[0] = 1.5           # aligned: this one does
    fitted = {
        "layer": {"delta": layer_delta},
        "attn": {"delta": attn_delta},
        "mlp": {"delta": mlp_delta},
    }
    out = run_sublayer.read_decomposition_of(fitted)
    assert abs(out["cosine_attn_vs_layer"]) < 1e-6
    assert out["cosine_mlp_vs_layer"] == pytest.approx(1.0, abs=1e-6)
    assert out["norm_fraction_attn"] == pytest.approx(1.0 / 3.0, rel=1e-6)
    assert out["norm_fraction_mlp"] == pytest.approx(0.5, rel=1e-6)


def test_read_decomposition_handles_a_zero_vector():
    import run_sublayer

    fitted = {
        "layer": {"delta": torch.zeros(4)},
        "attn": {"delta": torch.ones(4)},
        "mlp": {"delta": torch.ones(4)},
    }
    out = run_sublayer.read_decomposition_of(fitted)
    assert out["cosine_attn_vs_layer"] is None
    assert out["norm_fraction_attn"] is None


# --------------------------------------------------------------------------- #
# the driver, end to end on the fixture
# --------------------------------------------------------------------------- #


def test_driver_runs_end_to_end_on_the_stub(tmp_path: Path):
    """Shape check only. NOTHING the stub prints is evidence about the real model."""
    import json

    import run_sublayer
    from idxbind import stimuli

    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=8, seed=5, mode="distinct", fit_fraction=0.5)
    outdir = tmp_path / "out"
    code = run_sublayer.main([
        "--set", str(setdir), "--outdir", str(outdir),
        "--layer", "2", "--alphas", "1.0,2.0", "--stub",
    ])
    assert code == 0
    from idxbind.artifacts import load_artifact

    payload = load_artifact(outdir / "sublayer.json")["payload"]
    analysis = json.loads((outdir / "analysis.json").read_text(encoding="utf-8"))

    arms_run = {row["arm"] for row in payload["rows"]}
    assert arms_run == {arm for arm, _, _, _ in run_sublayer.ARMS}
    assert all(row["landed"] for row in payload["rows"]), (
        "some hook did not land, and a hook that did not land returns a clean null"
    )
    assert analysis["wiring_check"]["checked"] is True
    assert analysis["wiring_check"]["passes"] is True, analysis["wiring_check"]
    assert analysis["hook_landed"]["attn_site"]["all_landed"] is True
    assert analysis["hook_landed"]["mlp_site"]["all_landed"] is True
    for entry in analysis["cells"].values():
        assert entry["attn_site"]["relative_injection"] is not None
        assert entry["layer_index"]["relative_injection"] is not None
    assert "verdict_hint" in analysis
    assert analysis["read_decomposition"]["cosine_attn_vs_layer"] is not None


def test_driver_refuses_to_overwrite(tmp_path: Path):
    import run_sublayer
    from idxbind import stimuli

    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=8, seed=5, mode="distinct", fit_fraction=0.5)
    outdir = tmp_path / "out"
    args = ["--set", str(setdir), "--outdir", str(outdir),
            "--layer", "2", "--alphas", "1.0", "--arms", "layer_index", "--stub"]
    assert run_sublayer.main(args) == 0
    with pytest.raises(SystemExit):
        run_sublayer.main(args)


def test_driver_refuses_an_unknown_arm(tmp_path: Path):
    import run_sublayer
    from idxbind import stimuli

    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=8, seed=5, mode="distinct", fit_fraction=0.5)
    with pytest.raises(SystemExit):
        run_sublayer.main([
            "--set", str(setdir), "--outdir", str(tmp_path / "o"),
            "--layer", "2", "--arms", "attn_only_please", "--stub",
        ])
