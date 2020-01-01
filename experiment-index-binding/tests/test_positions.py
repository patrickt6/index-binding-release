"""CPU tests for the token position resolution route. No model is loaded.

Two of these are the pre-registered correctness gates.

GATE 1, ``all`` REPRODUCES THE FULL SPAN. The scheme ``all`` must produce exactly the
spans Part B patches, and the resulting logits and chosen label must be bit identical to
the existing full span exchange run through ``patch_directional`` directly. If the new
driver's ``all`` differed from the old path by so much as a label, every other scheme's
number would be measuring the driver rather than the model.

GATE 2, THE EXISTING PATH IS UNTOUCHED. The route claimed to need zero edits to the
patching machinery. The claim is enforced by pinning the sha256 of the files it must not
have changed. ``idxbind/hooks.py`` is deliberately NOT pinned: a different agent is
adding ``patch_project_out`` there for the necessity test, and pinning a file another
worker owns would produce a failure that says nothing about this route. What is pinned
instead is that ``patch_directional``'s own source text is unchanged, which is the part
this route depends on.
"""

from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import pytest

from idxbind import engine, hooks as hooks_mod, positions as positions_mod
from idxbind.spans import Span

from .harness import cell_for, fit_pairs, make_env

ROOT = Path(__file__).resolve().parents[1]

#: Files this route must not change, and the sha256 they had when it was built.
#: Recorded from the working tree before run_positions.py existed.
PINNED_SOURCES = {
    "run_part_b.py": "0" * 64,
    "idxbind/spans.py": "0" * 64,
    "idxbind/engine.py": "0" * 64,
    "idxbind/scoring.py": "0" * 64,
}
PIN_FILE = Path(__file__).with_name("pinned_sources.json")


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------------------- #
# scheme arithmetic, pure and model free
# --------------------------------------------------------------------------- #


def test_parse_scheme_forms():
    assert positions_mod.parse_scheme("all") == ("all", 0)
    assert positions_mod.parse_scheme("first-16") == ("first", 16)
    assert positions_mod.parse_scheme("LAST-4") == ("last", 4)
    assert positions_mod.parse_scheme("boundary-1") == ("boundary", 1)
    assert positions_mod.parse_scheme("random-64") == ("random", 64)


@pytest.mark.parametrize("bad", ["", "firstn", "first-0", "first-x", "middle-4", "all-4"])
def test_parse_scheme_rejects(bad):
    with pytest.raises(positions_mod.SchemeError):
        positions_mod.parse_scheme(bad)


def test_select_indices_shapes():
    assert positions_mod.select_indices("first", 4, 256, 0) == [0, 1, 2, 3]
    assert positions_mod.select_indices("last", 4, 256, 0) == [252, 253, 254, 255]
    assert positions_mod.select_indices("boundary", 2, 256, 0) == [0, 1, 254, 255]
    assert positions_mod.select_indices("all", 0, 8, 0) == list(range(8))
    # clamping is total coverage, never an error and never a silent partial set
    assert positions_mod.select_indices("first", 64, 16, 0) == list(range(16))
    assert positions_mod.select_indices("boundary", 64, 16, 0) == list(range(16))


def test_random_is_seeded_sized_and_inside():
    a = positions_mod.select_indices("random", 16, 256, 7)
    b = positions_mod.select_indices("random", 16, 256, 7)
    c = positions_mod.select_indices("random", 16, 256, 8)
    assert a == b and a != c
    assert len(a) == 16 and len(set(a)) == 16
    assert all(0 <= i < 256 for i in a)
    assert a == sorted(a)


def test_compress_is_lossless_and_offset():
    spans = positions_mod.compress([0, 1, 2, 7, 9, 10], start=100)
    assert [s.as_tuple() for s in spans] == [(100, 103), (107, 108), (109, 111)]
    assert sum(len(s) for s in spans) == 6


def test_compress_rejects_empty_and_duplicates():
    with pytest.raises(positions_mod.SchemeError):
        positions_mod.compress([], 0)
    with pytest.raises(positions_mod.SchemeError):
        positions_mod.compress([3, 3], 0)


def test_plan_all_is_exactly_the_original_span():
    span = Span(40, 296)
    plan = positions_mod.plan_for_span("all", span, 0)
    assert [s.as_tuple() for s in plan.spans] == [span.as_tuple()]
    assert plan.n_positions == 256 and plan.clamped is False


def test_plan_counts_and_clamping():
    span = Span(40, 296)
    assert positions_mod.plan_for_span("first-64", span, 0).n_positions == 64
    assert positions_mod.plan_for_span("boundary-64", span, 0).n_positions == 128
    assert positions_mod.plan_for_span("boundary-64", span, 0).clamped is False
    short = Span(0, 16)
    clamped = positions_mod.plan_for_span("first-64", short, 0)
    assert clamped.n_positions == 16 and clamped.clamped is True


def test_injection_norm_is_the_stated_formula():
    import math

    assert positions_mod.injection_norm(13.86, 2.5, 512) == pytest.approx(
        2.5 * 13.86 * math.sqrt(512)
    )
    # equal counts give equal budgets: this is the whole point of the matched control
    assert positions_mod.injection_norm(3.0, 2.0, 8) == positions_mod.injection_norm(
        3.0, 2.0, 8
    )


def test_matched_random_budget_equals_the_scheme_budget():
    span = Span(40, 296)
    for scheme in ("first-1", "first-4", "first-16", "first-64",
                   "last-1", "last-4", "last-16", "last-64",
                   "boundary-1", "boundary-4", "boundary-16", "boundary-64"):
        plan = positions_mod.plan_for_span(scheme, span, 0)
        name = positions_mod.matched_random_name(plan.n_positions)
        control = positions_mod.plan_for_span(name, span, 11)
        assert control.n_positions == plan.n_positions, scheme
        assert positions_mod.injection_norm(5.0, 2.0, control.n_positions) == (
            positions_mod.injection_norm(5.0, 2.0, plan.n_positions)
        )


# --------------------------------------------------------------------------- #
# the driver's own wiring
# --------------------------------------------------------------------------- #


def test_flatten_gives_the_exchange_sign_pattern():
    import run_positions

    spans = [Span(0, 16), Span(20, 36)]
    plans = run_positions.plans_for("first-4", spans, [1, 2])
    sub, signs = run_positions.flatten(plans)
    assert [s.as_tuple() for s in sub] == [(0, 4), (20, 24)]
    assert signs == [-1.0, 1.0]
    scattered = run_positions.plans_for("random-4", spans, [1, 2])
    sub2, signs2 = run_positions.flatten(scattered)
    assert len(sub2) == len(signs2)
    assert sum(len(s) for s in sub2) == 8
    assert set(signs2) <= {-1.0, 1.0}
    assert sum(1 for s in signs2 if s < 0) == len(scattered[0].spans)


def test_companion_schedule_pairs_every_positional_scheme():
    import run_positions

    schedule = run_positions.companion_schemes(
        list(positions_mod.DEFAULT_SCHEMES), span_length=256
    )
    names = [s for s, _ in schedule]
    for scheme, matched in schedule:
        kind, _ = positions_mod.parse_scheme(scheme)
        if kind in ("all", "random"):
            assert matched is None
        else:
            assert matched is not None and matched in names
    # the random companions really are present as run conditions
    assert "random-1" in names and "random-128" in names


def test_position_seed_is_deterministic_and_varies():
    import run_positions

    a = run_positions.position_seed(1, "i0", 12, 2.5, "random-4", 0)
    assert a == run_positions.position_seed(1, "i0", 12, 2.5, "random-4", 0)
    assert a != run_positions.position_seed(1, "i0", 12, 2.5, "random-4", 1)
    assert a != run_positions.position_seed(1, "i1", 12, 2.5, "random-4", 0)


# --------------------------------------------------------------------------- #
# GATE 1: all reproduces the full span
# --------------------------------------------------------------------------- #


def test_gate_all_reproduces_the_full_span_patch(tmp_path):
    """The scheme ``all`` and the Part B exchange must give the same numbers."""
    env = make_env(tmp_path, n=6, seed=3)
    import run_positions

    layers = [0, 1]
    delta = engine.estimate_delta(env.runner, fit_pairs(env, env.split["fit_ids"]), layers)
    item = {i.item_id: i for i in env.items}[env.split["test_ids"][0]]
    prepared, _images, spans, _spec = cell_for(env, item)

    for layer in layers:
        for alpha in (1.0, 2.5):
            with hooks_mod.patch_directional(
                env.runner.model, layer, spans, delta[layer], alpha,
                hooks_mod.swap_signs(len(spans), 0, 1),
            ):
                reference = env.runner.score(
                    prepared.prompt_text, prepared.images, prepared.labels
                )
            plans = run_positions.plans_for("all", spans, [0, 0])
            sub, signs = run_positions.flatten(plans)
            assert [s.as_tuple() for s in sub] == [s.as_tuple() for s in spans]
            assert signs == [-1.0, 1.0]
            with hooks_mod.patch_directional(
                env.runner.model, layer, sub, delta[layer], alpha, signs,
            ):
                got = env.runner.score(
                    prepared.prompt_text, prepared.images, prepared.labels
                )
            assert got.chosen == reference.chosen
            assert got.logits == reference.logits
            assert got.margin == reference.margin


def test_gate_all_matches_run_part_b_end_to_end(tmp_path):
    """Full CLI comparison: positions ``all`` rows equal Part B's ``index`` rows."""
    import run_part_b
    import run_positions
    from idxbind import stimuli

    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=6, seed=4, mode="distinct", fit_fraction=0.5)
    common = ["--set", str(setdir), "--stub", "--canvas", str(stimuli.CANVAS),
              "--layers", "0,1", "--alphas", "1.0,2.5", "--seed", "99"]

    b_out = tmp_path / "b"
    assert run_part_b.main(common + ["--outdir", str(b_out), "--conditions", "index"]) == 0
    p_out = tmp_path / "p"
    assert run_positions.main(
        common + ["--outdir", str(p_out), "--schemes", "all", "--no-matched-random"]
    ) == 0

    def key(row):
        return (row["item_id"], tuple(row["order"]), row["query_scene"],
                row["layer"], row["alpha"])

    b_rows = {key(r): r for r in json.loads((b_out / "part_b.json").read_text())["payload"]["rows"]}
    p_rows = {key(r): r for r in json.loads((p_out / "positions.json").read_text())["payload"]["rows"]}
    assert b_rows and set(b_rows) == set(p_rows)
    for k, b in b_rows.items():
        p = p_rows[k]
        assert p["clean_label"] == b["clean_label"], k
        assert p["clean_slot"] == b["clean_slot"], k
        assert p["patched_label"] == b["patched_label"], k
        assert p["patched_slot"] == b["patched_slot"], k
        assert p["patched_margin"] == b["patched_margin"], k
        assert p["spans"] == b["spans"], k


def test_driver_runs_every_scheme_and_reports_budgets(tmp_path):
    """A whole small sweep, including the mandatory matched random companions."""
    import run_positions
    from idxbind import stimuli

    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=6, seed=4, mode="distinct", fit_fraction=0.5)
    outdir = tmp_path / "pos"
    assert run_positions.main([
        "--set", str(setdir), "--outdir", str(outdir), "--stub",
        "--layers", "1", "--alphas", "2.0", "--seed", "99",
        "--schemes", "all,first-1,first-4,last-1,last-4,boundary-1,boundary-4",
    ]) == 0
    payload = json.loads((outdir / "positions.json").read_text())["payload"]
    schemes = {r["scheme"] for r in payload["rows"]}
    assert {"all", "first-1", "first-4", "last-1", "last-4",
            "boundary-1", "boundary-4"} <= schemes
    assert {"random-2", "random-8", "random-4"} <= schemes

    by_scheme = {}
    for row in payload["rows"]:
        by_scheme.setdefault(row["scheme"], row)
    # budgets: a scheme and its companion inject the same norm on the same count
    for scheme, row in by_scheme.items():
        matched = row["matched_random_scheme"]
        if matched is None:
            continue
        control = by_scheme[matched]
        assert control["n_positions_total"] == row["n_positions_total"], scheme
        assert control["injection_norm"] == pytest.approx(row["injection_norm"]), scheme
    # all is the largest budget and the only unrestricted one
    assert by_scheme["all"]["n_positions_total"] == 2 * by_scheme["all"]["span_length"]
    assert by_scheme["first-1"]["n_positions_total"] == 2

    analysis = json.loads((outdir / "analysis.json").read_text())
    cell = analysis["cells"]["L1_a2.0"]
    assert set(cell) == schemes
    for scheme, entry in cell.items():
        if entry["matched_random_scheme"] is not None:
            assert entry["budget_matched"] is True
    assert analysis["verdict_hint"].startswith(("LOCALISED", "DISTRIBUTED"))


def test_driver_refuses_an_unknown_scheme_before_loading_anything(tmp_path):
    import run_positions
    from idxbind import stimuli

    setdir = tmp_path / "set"
    stimuli.write_set(setdir, n=4, seed=4, mode="distinct", fit_fraction=0.5)
    with pytest.raises(positions_mod.SchemeError):
        run_positions.main([
            "--set", str(setdir), "--outdir", str(tmp_path / "x"), "--stub",
            "--schemes", "middle-4",
        ])


# --------------------------------------------------------------------------- #
# GATE 2: the existing additive path is untouched
# --------------------------------------------------------------------------- #


def test_gate_pinned_sources_are_byte_identical():
    """Every file this route promised not to edit still hashes to its pinned value."""
    pins = json.loads(PIN_FILE.read_text(encoding="utf-8"))["sha256"]
    assert set(pins) == set(PINNED_SOURCES)
    mismatches = {
        name: (pins[name], sha256_of(ROOT / name))
        for name in sorted(pins)
        if pins[name] != sha256_of(ROOT / name)
    }
    assert not mismatches, (
        f"these files changed since the position route was built: {mismatches}. "
        "The route's whole claim is that it needs no change to the existing patching "
        "path, so a change here invalidates the comparison, not the pin."
    )


def test_gate_patch_directional_source_is_unchanged():
    """hooks.py as a whole is owned by another route tonight; this function is not."""
    source = inspect.getsource(hooks_mod.patch_directional)
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    expected = json.loads(PIN_FILE.read_text(encoding="utf-8"))["patch_directional_sha256"]
    assert digest == expected, (
        "hooks.patch_directional changed. The position route patches through it "
        "unmodified, so its numbers and Part B's are only comparable while this holds."
    )
