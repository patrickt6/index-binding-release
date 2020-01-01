"""verify.py re-derives the numbers, and it notices when one of them is edited."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import verify
from idxbind.artifacts import ArtifactIntegrityError, load_artifact

from .fixture import LAYERS, make_rig, write_delta
from .test_controls_can_fail import SEED, _run_decompose, _run_grad, _run_whiten


def _full_run(tmp_path: Path):
    rig = make_rig(tmp_path, n=12, seed=SEED)
    delta_path = write_delta(rig, tmp_path / "delta.pt")
    assert _run_grad(rig, delta_path, tmp_path / "g") == 0
    assert _run_decompose(rig, delta_path, tmp_path / "g" / "vgrad.pt", tmp_path / "d") == 0
    assert _run_whiten(rig, delta_path, tmp_path / "w") == 0
    return rig, delta_path


def _inputs(tmp_path: Path):
    """The vector files, passed to the verifier explicitly.

    These tests build their inputs in a pytest temporary directory, which is outside
    the bundle by construction. The recorded provenance path for such a file is
    redacted on purpose, since anything outside the bundle can carry a home directory,
    so the recorded value is not resolvable and must not be made resolvable. Passing
    the files explicitly keeps the test independent of that recorded value while
    leaving the redaction rule and every re-derivation check exactly as they ship.
    """
    return ["--delta-in", str(tmp_path / "delta.pt"),
            "--vgrad-in", str(tmp_path / "g" / "vgrad.pt")]


def test_verify_passes_on_a_clean_run(tmp_path: Path, capsys) -> None:
    """A clean run must verify, and the count guards against a vacuous pass: a
    verifier that silently checked almost nothing would also exit zero.
    """
    _full_run(tmp_path)
    code = verify.main(
        ["--grad", str(tmp_path / "g"), "--decompose", str(tmp_path / "d"),
         "--whiten", str(tmp_path / "w")] + _inputs(tmp_path)
    )
    output = capsys.readouterr().out
    assert code == 0, output
    assert "ALL CHECKS PASSED" in output
    passed = int(output.split("checks passed:")[1].split()[0])
    assert passed > 40, output


def test_verify_catches_an_edited_number(tmp_path: Path) -> None:
    """Editing a stored rate must be caught by the payload hash, which fires before any
    re-derivation and is the stronger of the two guarantees.

    The raised type and the message are both asserted on purpose. A bare
    ``pytest.raises(Exception)`` here would also be satisfied by an unrelated failure,
    a missing input file for instance, and would then pass whether or not the tamper
    detection works at all, which makes it a control that cannot fail.
    """
    _full_run(tmp_path)
    path = tmp_path / "d" / "decompose.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    key = next(iter(document["payload"]["results"]))
    document["payload"]["results"][key]["rates"]["grad_orth"]["point"] = 0.99
    path.write_text(json.dumps(document, indent=2, sort_keys=True), encoding="utf-8")
    with pytest.raises(ArtifactIntegrityError, match="payload hash mismatch"):
        verify.main(["--decompose", str(tmp_path / "d")])


def test_verify_catches_an_edited_number_even_with_a_restamped_hash(tmp_path: Path) -> None:
    """The re-derivation, not only the hash, is what catches a tampered number."""
    from idxbind.artifacts import content_hash

    _full_run(tmp_path)
    path = tmp_path / "d" / "decompose.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    key = next(iter(document["payload"]["results"]))
    document["payload"]["results"][key]["rates"]["grad_orth"]["point"] = 0.99
    document["payload_hash"] = content_hash(document["payload"])
    path.write_text(json.dumps(document, indent=2, sort_keys=True), encoding="utf-8")
    assert verify.main(["--decompose", str(tmp_path / "d")] + _inputs(tmp_path)) == 1
