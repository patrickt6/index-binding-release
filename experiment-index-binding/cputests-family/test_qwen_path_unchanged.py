"""THE QWEN PATH DID NOT MOVE. Recorded before the port, asserted after it.

Two fixtures, both recorded from the code as it stood before the family
adapter existed:

* ``fixtures/qwen_prompts.json`` holds 50 rendered strings: ``build_prompt_text`` at
  two and three images across nine filler combinations and two questions, both legend
  blocks, the index and identical-content questions under both legends, and both
  presence questions. If any of these moved by one character, every prompt hash in
  every banked artifact stops matching and Part C loses its licence to compare
  against banked numbers.
* ``fixtures/qwen_part_a_stub_payload_hash.json`` holds the sha256 of the Part A
  payload from a 3-item stub run, which is the whole pipeline end to end: prompts,
  processor encode, span location, span-count assertion, scoring, flip accounting and
  every summary number. It is the strongest single statement available on a machine
  with no card, and it is checked by re-running that exact command here.

A failure of the second with the first passing means the change is downstream of the
template. A failure of both means the template moved.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from conftest import FIXTURES, ROOT

from idxbind import prompts
from idxbind.prompts import Legend


def _recorded():
    return json.loads((FIXTURES / "qwen_prompts.json").read_text(encoding="utf-8"))


def test_every_recorded_prompt_renders_identically():
    misses = []
    for row in _recorded():
        if "text" not in row:
            continue
        got = prompts.build_prompt_text(
            row["q"],
            n_images=row["n"],
            filler_mid=row["mid"],
            filler_pre=row["pre"],
        )
        if got != row["text"]:
            misses.append((row, got))
    assert not misses, (
        f"{len(misses)} of the recorded Qwen prompts no longer render byte for byte. "
        f"First: recorded {misses[0][0]['text']!r} vs now {misses[0][1]!r}"
    )


def test_every_recorded_question_and_legend_block_is_identical():
    for row in _recorded():
        if "block" in row:
            legend = Legend(row["legend"], row["n"])
            assert legend.block() == row["block"]
            assert list(legend.labels_by_position()) == row["labels"]
        if "kind" in row:
            legend = Legend(row["legend"], row["n"])
            fn = (
                prompts.index_question
                if row["kind"] == "index"
                else prompts.ambiguous_index_question
            )
            assert fn("red", "circle", legend) == row["q"]
        if "presence2" in row:
            assert prompts.presence_question("red", "circle", 2) == row["presence2"]
        if "presence3" in row:
            assert prompts.presence_question("red", "circle", 3) == row["presence3"]


def test_the_qwen_builder_and_the_default_route_are_the_same_string():
    """The default route must BE the Qwen builder, not merely agree with it today."""
    for n_images in (2, 3):
        for mid in ("", "the process remains"):
            assert prompts.build_prompt_text(
                "Q?", n_images=n_images, filler_mid=mid
            ) == prompts.build_prompt_text_qwen2vl(
                "Q?", n_images=n_images, filler_mid=mid
            )


def test_part_a_stub_payload_hash_is_unchanged():
    """End to end. Re-runs the recorded command and compares the payload hash."""
    recorded = json.loads(
        (FIXTURES / "qwen_part_a_stub_payload_hash.json").read_text(encoding="utf-8")
    )["part_a_stub_payload_hash"]
    with tempfile.TemporaryDirectory() as tmp:
        outdir = Path(tmp) / "partA"
        result = subprocess.run(
            [
                sys.executable,
                "run_part_a.py",
                "--set",
                "out/sets/distinct-60",
                "--outdir",
                str(outdir),
                "--limit",
                "3",
                "--stub",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr[-2000:]
        payload = json.loads((outdir / "part_a.json").read_text(encoding="utf-8"))
    assert payload["payload_hash"] == recorded, (
        "the Part A stub payload hash moved. Nothing in the family port is allowed to "
        f"change a Qwen number. recorded {recorded}, now {payload['payload_hash']}"
    )


def test_the_default_active_family_is_qwen():
    from idxbind import models as families

    assert families.active_key() == "qwen2vl"
    assert families.resolve_expected_tokens(256) == 256


def test_the_pinning_error_message_survived_the_move():
    """``spans.pin_processor`` still raises SpanError, with the original wording."""
    from idxbind import spans

    with pytest.raises(spans.SpanError, match="no image_processor to pin"):
        spans.pin_processor(object(), 448)
