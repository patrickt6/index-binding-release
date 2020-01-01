"""The Part A separator flag: OFF by default, and the default path did not move.

``run_part_a.py`` grew a ``--filler-mid`` option because
LLaVA-OneVision's canonical chat template emits adjacent image placeholders, which
merges the two image spans into one run and makes ``spans.image_spans`` refuse the
encode by design (see ``idxbind/models/llava_onevision.py``,
``requires_separator_between_images``).

The whole risk of that option is that it quietly changes the Qwen runs already banked.
These tests hold the two halves of "it did not":

* THE DEFAULT IS EMPTY, and an empty separator reaches ``engine.prepare`` as the same
  ``filler_mid=""`` the pre-flag code passed by omission, producing the identical
  prompt string. Asserted at the parser and at the prompt builder.
* THE PAYLOAD DOES NOT GROW A KEY when the separator is empty. ``payload_hash`` is
  taken over the payload alone, so one unconditional new key would move the hash of
  every future Qwen artifact away from the recorded fixture.
  ``test_qwen_path_unchanged.py::test_part_a_stub_payload_hash_is_unchanged``
  re-runs the real command end to end and is the stronger statement; this is the
  narrow unit statement of the same thing.

The positive half, that a non-empty separator actually marks the artifact exploratory,
is asserted too, because a caveat that cannot appear is not a caveat.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from conftest import ROOT

from idxbind import prompts

#: The same neutral string the family span tests use. It names no colour, no shape, no
#: number and no ordinal, so ``assert_filler_neutral`` accepts it and it cannot carry
#: the answer to "which picture contains the red circle".
NEUTRAL_FILLER = "the process remains under review"


def test_the_separator_defaults_to_empty_in_the_stub_config():
    """A run with no separator flag records an empty separator in its provenance."""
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
                "2",
                "--stub",
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr[-2000:]
        document = json.loads((outdir / "part_a.json").read_text(encoding="utf-8"))

    assert document["provenance"]["config"]["filler_mid"] == ""
    # THE KEY MUST BE ABSENT, not merely false. Present-and-false would move the hash.
    assert "exploratory" not in document["payload"]
    assert "exploratory_reason" not in document["payload"]
    assert "exploratory" not in document["payload"]["verdict"]


def test_an_empty_separator_renders_the_pre_flag_prompt():
    """``filler_mid=''`` is the same string the pre-flag call site produced."""
    for n_images in (2, 3):
        for question in ("Q?", "which picture contains the red circle?"):
            assert prompts.build_prompt_text(
                question, n_images=n_images, filler_mid=""
            ) == prompts.build_prompt_text(question, n_images=n_images)


def test_a_non_empty_separator_marks_the_artifact_exploratory():
    """The caveat is not decorative: it has to actually land in the payload."""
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
                "2",
                "--stub",
                "--filler-mid",
                NEUTRAL_FILLER,
            ],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr[-2000:]
        document = json.loads((outdir / "part_a.json").read_text(encoding="utf-8"))

    payload = document["payload"]
    assert payload["exploratory"] is True
    assert payload["exploratory_separator"] == NEUTRAL_FILLER
    assert "not pre-registered" in payload["exploratory_reason"].lower()
    assert payload["verdict"]["exploratory"] is True
    assert document["provenance"]["config"]["filler_mid"] == NEUTRAL_FILLER


def test_the_two_stub_runs_differ_only_because_the_prompt_differs():
    """A separator changes the prompt hashes, which is the point of running it."""
    hashes = {}
    for name, extra in (("plain", []), ("sep", ["--filler-mid", NEUTRAL_FILLER])):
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
                    "2",
                    "--stub",
                    *extra,
                ],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
            )
            assert result.returncode == 0, result.stderr[-2000:]
            rows = [
                json.loads(line)
                for line in (outdir / "cells.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            hashes[name] = [row["prompt_sha256"] for row in rows]

    assert len(hashes["plain"]) == len(hashes["sep"])
    assert hashes["plain"] != hashes["sep"], (
        "the separator did not reach the prompt. If these agree the flag is wired to "
        "nothing and any family that needs a separator is still broken."
    )


def test_an_answer_carrying_separator_is_refused_before_any_weights_load():
    """The filler gate is the reason the separator cannot smuggle in the answer."""
    result = subprocess.run(
        [
            sys.executable,
            "run_part_a.py",
            "--set",
            "out/sets/distinct-60",
            "--outdir",
            "out/partA/THIS-RUN-MUST-NOT-BE-CREATED",
            "--limit",
            "2",
            "--stub",
            "--filler-mid",
            "the first picture is under review",
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "not neutral" in (result.stderr + result.stdout)
    assert not (ROOT / "out" / "partA" / "THIS-RUN-MUST-NOT-BE-CREATED" / "part_a.json").exists()
