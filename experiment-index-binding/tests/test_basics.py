"""Stimuli, spans, prompts, scoring and statistics. The unglamorous half.

The hash-invariance section near the end guards a defect where a payload keyed by
layer NUMBER hashed in numeric key order at write time (0, 2, 10) and in string key
order on re-read ("0", "10", "2"), so a perfectly intact file failed its own integrity
check. Each case in ``ROUND_TRIP_CASES`` is a way a live Python payload can differ
from the same payload read back off disk.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from idxbind import prompts, spans, stats, stimuli
from idxbind.artifacts import (
    ArtifactIntegrityError,
    canonicalise,
    content_hash,
    legacy_content_hash,
    load_artifact,
    write_artifact,
)


def test_tokens_per_image_is_256_at_448():
    assert stimuli.tokens_per_image(448) == 256
    assert stimuli.tokens_per_image(224) == 64
    with pytest.raises(ValueError):
        stimuli.tokens_per_image(450)


def test_distinct_items_differ_in_colour_and_shape():
    items = stimuli.build_items(24, seed=1, mode="distinct")
    for item in items:
        assert item.scenes[0].colour != item.scenes[1].colour
        assert item.scenes[0].shape != item.scenes[1].shape
    assert stimuli.check_set(items, "distinct")["ok"]


def test_identical_modes_hold_content_constant():
    nuisance = stimuli.build_items(12, seed=2, mode="identical_nuisance")
    for item in nuisance:
        assert item.scenes[0].colour == item.scenes[1].colour
        assert item.scenes[0].shape == item.scenes[1].shape
        assert (item.scenes[0].cx, item.scenes[0].cy, item.scenes[0].radius) != (
            item.scenes[1].cx, item.scenes[1].cy, item.scenes[1].radius
        )
    byte = stimuli.build_items(12, seed=3, mode="identical_byte")
    for item in byte:
        assert item.scenes[0] == item.scenes[1]


def test_write_set_renders_and_splits(tmp_path: Path):
    split = stimuli.write_set(tmp_path / "set", n=10, seed=7, mode="distinct")
    assert split["tokens_per_image_expected"] == 256
    assert not set(split["fit_ids"]) & set(split["test_ids"])
    assert len(split["fit_ids"]) + len(split["test_ids"]) == 10
    items = stimuli.load_items(tmp_path / "set")
    assert len(items) == 10
    for item in items:
        for rel in item.paths:
            assert (tmp_path / "set" / rel).exists()


def test_identical_byte_files_really_are_byte_identical(tmp_path: Path):
    split = stimuli.write_set(tmp_path / "byte", n=6, seed=11, mode="identical_byte")
    assert split["all_pairs_byte_identical"] is True
    items = stimuli.load_items(tmp_path / "byte")
    for item in items:
        blobs = {(tmp_path / "byte" / rel).read_bytes() for rel in item.paths}
        assert len(blobs) == 1


def test_determinism_of_rendering():
    scene = stimuli.Scene("red", "star", 200, 210, 60)
    first = stimuli.draw_scene(scene).tobytes()
    second = stimuli.draw_scene(scene).tobytes()
    assert first == second


def test_find_runs_and_image_spans():
    ids = [1, 2, 9, 9, 9, 3, 9, 9, 9, 4]
    runs = spans.find_runs(ids, 9)
    assert [r.as_tuple() for r in runs] == [(2, 5), (6, 9)]
    found = spans.image_spans(ids, 9, 3)
    assert [len(r) for r in found] == [3, 3]


def test_image_spans_refuses_the_wrong_token_count():
    ids = [1, 9, 9, 3, 9, 9, 9, 4]
    with pytest.raises(spans.SpanError):
        spans.image_spans(ids, 9, 3)


def test_image_spans_refuses_the_wrong_number_of_images():
    ids = [1, 9, 9, 9, 4]
    with pytest.raises(spans.SpanError):
        spans.image_spans(ids, 9, 3, n_images=2)


def test_legend_maps_slots_to_letters_both_ways():
    identity = prompts.Legend("identity", 2)
    swapped = prompts.Legend("swapped", 2)
    assert identity.label_for_presented_position(0) == "A"
    assert swapped.label_for_presented_position(0) == "B"
    assert identity.presented_position_for_label("B") == 1
    assert swapped.presented_position_for_label("B") == 0
    assert "A. the first picture" in identity.block()
    assert "A. the second picture" in swapped.block()


def test_prompt_has_one_placeholder_per_image():
    text = prompts.build_prompt_text("Q?", n_images=3)
    assert text.count(prompts.IMAGE_PAD) == 3
    assert text.count(prompts.VISION_START) == 3


def test_ground_truth_is_derived_from_the_order():
    spec = prompts.PromptSpec("i", (1, 0), query_scene=1, legend_id="identity")
    assert spec.gt_presented_position == 0
    assert spec.gt_label() == "A"
    spec_swapped = prompts.PromptSpec("i", (1, 0), query_scene=1, legend_id="swapped")
    assert spec_swapped.gt_label() == "B"


def test_ambiguous_spec_refuses_a_ground_truth():
    spec = prompts.PromptSpec(
        "i", (0, 1), query_scene=0, legend_id="identity", question_kind="ambiguous"
    )
    with pytest.raises(ValueError):
        _ = spec.gt_presented_position


def test_filler_is_exact_under_a_word_counter():
    counter = lambda text: len(text.split())
    for k in (1, 5, 32):
        text = prompts.filler_text(k, counter)
        assert counter(text) == k
        prompts.assert_filler_neutral(text)


def test_bootstrap_interval_brackets_the_point():
    values = [1.0] * 18 + [0.0] * 2
    interval = stats.bootstrap_ci(values, n_resamples=2000, seed=1)
    assert interval.low <= interval.point <= interval.high
    assert 0.0 <= interval.low <= 1.0


def test_bootstrap_on_a_chance_sample_contains_chance():
    values = [1.0, 0.0] * 20
    interval = stats.bootstrap_ci(values, n_resamples=2000, seed=2)
    assert interval.contains(0.5)


def test_fisher_exact_on_a_saturated_table_is_tiny():
    p = stats.fisher_exact_2x2(12, 0, 0, 12)
    assert p < 1e-5
    assert stats.fisher_exact_2x2(6, 6, 6, 6) == pytest.approx(1.0)


def test_artifact_roundtrip_and_human_signed_false(tmp_path: Path):
    path = write_artifact(tmp_path / "a.json", {"x": 1}, config={"step": "test"})
    document = load_artifact(path)
    assert document["payload"]["human_signed"] is False
    assert document["payload"]["x"] == 1


def test_artifact_refuses_a_signature(tmp_path: Path):
    with pytest.raises(ValueError):
        write_artifact(tmp_path / "b.json", {"human_signed": True}, config={})


def test_artifact_detects_an_edited_number(tmp_path: Path):
    path = write_artifact(tmp_path / "c.json", {"accuracy": 0.1}, config={})
    document = json.loads(path.read_text(encoding="utf-8"))
    document["payload"]["accuracy"] = 0.9
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(ArtifactIntegrityError):
        load_artifact(path)


def _round_trip(obj):
    """Exactly what the artifact writer then the artifact reader do to a payload."""
    return json.loads(json.dumps(obj, default=repr))


ROUND_TRIP_CASES = {
    "int_keyed_single_and_double_digit": {
        "delta_norms_by_layer": {i: 0.5 * i for i in range(0, 21, 2)}
    },
    "int_keyed_nested": {"by_layer": {0: {10: 1, 2: 2}, 12: {"k": 3}}},
    "tuple_values": {"span": (3, 7), "pairs": [(1, 2), (3, 4)]},
    "set_value": {"heads": {1, 2, 3}},
    "non_json_scalar": {"path": Path("out") / "x.json"},
    "mixed_key_types": {1: "a", "x": "b", 2.5: "c", None: "d"},
    "bool_and_int_keys": {True: 1, 0: 2},
    "float_specials": {"a": float("inf"), "b": -0.0},
    "plain_nested": {"a": 1, "b": [1, 2, {"c": "d"}]},
    "empty": {},
}


@pytest.mark.parametrize("name", sorted(ROUND_TRIP_CASES))
def test_content_hash_survives_the_json_round_trip(name):
    """``int_keyed_single_and_double_digit`` is the exact shape that broke: single and
    double digit integer keys together, so numeric order and lexicographic order
    genuinely disagree. A second round trip is also checked, so verification is
    stable forever and not just for one hop off disk.
    """
    obj = ROUND_TRIP_CASES[name]
    assert content_hash(obj) == content_hash(_round_trip(obj)), name
    assert content_hash(obj) == content_hash(_round_trip(_round_trip(obj)))


def test_integer_keyed_payload_verifies_off_disk(tmp_path: Path):
    """The regression itself, end to end through write_artifact and load_artifact."""
    payload = {"delta_norms_by_layer": {i: 0.25 * i for i in range(0, 21, 2)}}
    path = write_artifact(tmp_path / "layers.json", payload, config={})
    document = load_artifact(path)
    assert set(document["payload"]["delta_norms_by_layer"]) == {
        str(i) for i in range(0, 21, 2)
    }


def test_the_old_rule_really_did_break_on_integer_keys():
    """Guard the diagnosis, so nobody 'simplifies' the fix back into the bug."""
    obj = {"by_layer": {i: i for i in range(0, 21, 2)}}
    assert legacy_content_hash(obj) != legacy_content_hash(_round_trip(obj))
    assert content_hash(obj) == content_hash(_round_trip(obj))


def test_canonicalise_collapses_tuples_and_keys():
    assert canonicalise({1: (2, 3)}) == {"1": [2, 3]}
    assert canonicalise({None: True, False: 1}) == {"null": True, "false": 1}


def test_canonicalise_rejects_a_key_json_cannot_write():
    """default= is not consulted for keys, so an unusable key must still raise."""
    with pytest.raises(TypeError):
        canonicalise({(1, 2): "v"})
    with pytest.raises(TypeError):
        json.dumps({(1, 2): "v"}, default=repr)


def test_integer_keyed_artifact_still_detects_an_edited_number(tmp_path: Path):
    """The fix must not have bought round trip safety by weakening detection."""
    path = write_artifact(tmp_path / "d.json", {"by_layer": {0: 0.1, 10: 0.2}}, config={})
    document = json.loads(path.read_text(encoding="utf-8"))
    document["payload"]["by_layer"]["10"] = 0.9
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(ArtifactIntegrityError):
        load_artifact(path)
