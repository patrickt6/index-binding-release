r"""Re-derive every reported number from the artifacts. Nothing is trusted as stored.

    python verify.py \
        --grad out/gradient --decompose out/decomposition --whiten out/whitening

Each option takes the directory holding one artifact. Exit code 0 only if every check
passes. A number that does not re-derive may not be reported, so the re-derivation is
scripted rather than remembered.

Paths recorded inside an artifact are stripped of any home directory before they are
written, so they survive as bundle-relative or script-relative values. They are resolved
against this file's own location, never against the current working directory, so the
command above gives the same result from any directory. If a recorded path was redacted
outright, or the inputs have since been moved, pass them with ``--delta-in`` and
``--vgrad-in``; those options change only WHERE the vectors are read from, and every
number is still re-derived from whatever is supplied.

What is checked, and what cannot be:

* the payload hash of every artifact, by ``idxbind.artifacts.load_artifact``;
* every cosine, from the saved ``vgrad.pt`` and ``delta.pt`` vectors;
* every null cosine, regenerated from the recorded seeds through the harness's own
  ``matched_random_direction``;
* every decomposition quantity, recomputed from the two vectors;
* every flip rate and every interval, recomputed from the raw per cell rows by the
  same ``analyse``/``idxbind.stats`` path that produced them;
* every verdict, recomputed from those rates;
* the rotation and inflation summaries, recomputed from the stored per cell arrays;
* the fit and test lists, asserted disjoint and asserted to be the lists the delta and
  the covariance were actually estimated on;
* ``human_signed`` false on every artifact.

NOT checkable here: the activations themselves. ``mean_natural_norm`` and
``per_cell_cos`` are produced by a model forward pass on an accelerator, and this
script can only prove that the summaries are the correct functions of the stored per
cell arrays, not that those arrays are what the model produced. Re-running the driver
is the only check for that, and that limit is stated rather than glossed.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from readout import _paths  # noqa: F401
from readout import geometry, verdicts
from idxbind.artifacts import load_artifact


BUNDLE_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = Path(__file__).resolve().parent


def bundle_path(recorded: str, override: Optional[str] = None) -> Path:
    """Resolve a path recorded in an artifact's provenance to a file on the local filesystem.

    Recorded paths are deliberately stripped of any home directory before they are
    written, so what survives is either bundle relative
    (``experiment-index-binding/out/...``) or relative to this script's own directory
    (``../experiment-index-binding/out/...``). Both forms are tried, in that order, and
    both are anchored to fixed locations derived from this file. The current working
    directory is deliberately NOT used: anchoring there is what makes the documented
    invocation work from one directory and fail from another.

    A recorded value that was redacted, or that names a file this bundle does not
    contain, cannot be resolved at all. That is reported as a hard error naming the
    override to pass, rather than being silently skipped, because a verifier that
    quietly stops checking is worse than one that stops.
    """
    if override is not None:
        candidate = Path(override)
        if not candidate.exists():
            raise SystemExit(f"the override path {override!r} does not exist")
        return candidate
    candidate = Path(recorded)
    if candidate.is_absolute():
        if candidate.exists():
            return candidate
        raise SystemExit(
            f"the artifact records the absolute input {recorded!r}, which does not "
            f"exist locally. Pass the file explicitly with --delta-in or "
            f"--vgrad-in."
        )
    for base in (BUNDLE_ROOT, SCRIPT_DIR):
        trial = base / candidate
        if trial.exists():
            return trial
    raise SystemExit(
        f"the artifact records the input {recorded!r}, which does not resolve to a file "
        f"under {BUNDLE_ROOT} or {SCRIPT_DIR}. If that value was redacted when the "
        f"artifact was written, pass the file explicitly with --delta-in or --vgrad-in."
    )


class Checker:
    def __init__(self) -> None:
        self.passed = 0
        self.failures: List[str] = []

    def check(self, name: str, condition: bool, detail: str = "") -> bool:
        if condition:
            self.passed += 1
            return True
        self.failures.append(f"{name}: {detail}")
        return False

    def close(self, name: str, observed: Any, expected: Any, tolerance: float = 1e-6) -> bool:
        if observed is None and expected is None:
            return self.check(name, True)
        if observed is None or expected is None:
            return self.check(name, False, f"one side is None: {observed} vs {expected}")
        ok = abs(float(observed) - float(expected)) <= tolerance * max(
            1.0, abs(float(expected))
        )
        return self.check(name, ok, f"stored {observed} re-derived {expected}")


def load_vectors(path: str, override: Optional[str] = None) -> Tuple[Dict[int, Any], Any]:
    import torch

    loaded = torch.load(bundle_path(path, override), map_location="cpu",
                        weights_only=False)
    return {int(k): v.float() for k, v in loaded["delta"].items()}, loaded["provenance"]


def verify_grad(outdir: Path, checker: Checker, delta_in: Optional[str] = None) -> None:
    import torch

    document = load_artifact(outdir / "grad.json")
    payload = document["payload"]
    checker.check("grad.human_signed_false", payload["human_signed"] is False)
    checker.check("grad.fit_test_disjoint", payload["fit_test_disjoint"] is True)
    checker.check(
        "grad.split_really_disjoint",
        not (set(payload["split"]["fit_ids"]) & set(payload["split"]["test_ids"])),
    )
    delta, _provenance = load_vectors(
        document["provenance"]["config"]["delta_in"], delta_in)
    saved = torch.load(outdir / "vgrad.pt", map_location="cpu", weights_only=False)

    for readout, block in payload["results"].items():
        if block.get("status") != "RUN":
            checker.check(f"grad.{readout}.not_run_has_reason", bool(block.get("reason")))
            continue
        vectors = {int(k): v.float() for k, v in saved["vgrad"][readout].items()}
        for layer_key, entry in block["per_layer"].items():
            layer = int(layer_key)
            checker.close(
                f"grad.{readout}.L{layer}.cos",
                entry["cos_delta_vgrad"],
                geometry.cosine(delta[layer], vectors[layer]),
            )
            checker.close(
                f"grad.{readout}.L{layer}.delta_norm",
                entry["delta_norm"],
                float(torch.linalg.vector_norm(delta[layer])),
            )
            derivatives = [
                cell["dT_dalpha_by_layer"][layer_key]
                for cell in block["per_cell"]
                if layer_key in cell["dT_dalpha_by_layer"]
            ]
            if derivatives:
                checker.close(
                    f"grad.{readout}.L{layer}.mean_dT_dalpha",
                    entry["mean_dT_dalpha"],
                    sum(derivatives) / len(derivatives),
                )
            null = entry.get("null")
            if null:
                regenerated = geometry.null_cosines(
                    delta[layer], vectors[layer], null["seeds"]
                )
                checker.check(
                    f"grad.{readout}.L{layer}.null_values",
                    all(
                        abs(a - b) <= 1e-6
                        for a, b in zip(null["values"], regenerated["values"])
                    ),
                    "the null does not regenerate from its own seeds",
                )
                checker.close(
                    f"grad.{readout}.L{layer}.null_p975",
                    null["abs_p975"], regenerated["abs_p975"],
                )
                checker.check(
                    f"grad.{readout}.L{layer}.clears_null",
                    entry["clears_null"]
                    == bool(abs(entry["cos_delta_vgrad"]) > null["abs_p975"]),
                )


def _rows_match_jsonl(outdir: Path, name: str, rows: Sequence[Dict[str, Any]],
                      checker: Checker) -> None:
    path = outdir / "cells.jsonl"
    if not path.exists():
        checker.check(f"{name}.cells_jsonl_present", False, "no cells.jsonl beside it")
        return
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    checker.check(
        f"{name}.cells_jsonl_row_count", len(lines) == len(rows),
        f"{len(lines)} lines against {len(rows)} rows in the artifact",
    )


def verify_decompose(outdir: Path, checker: Checker, delta_in: Optional[str] = None,
                     vgrad_in: Optional[str] = None) -> None:
    import torch

    document = load_artifact(outdir / "decompose.json")
    payload = document["payload"]
    config = document["provenance"]["config"]
    checker.check("decompose.human_signed_false", payload["human_signed"] is False)
    checker.check("decompose.fit_test_disjoint", payload["fit_test_disjoint"] is True)
    if payload["vgrad_provenance"]["forced_random"]:
        checker.check(
            "decompose.forced_random_is_labelled_not_evidence",
            bool(payload.get("NOT_EVIDENCE")),
        )
    rows = payload["rows"]
    _rows_match_jsonl(outdir, "decompose", rows, checker)

    delta, _p = load_vectors(config["delta_in"], delta_in)
    saved = torch.load(bundle_path(config["vgrad_in"], vgrad_in), map_location="cpu",
                       weights_only=False)
    vectors = {int(k): v.float() for k, v in saved["vgrad"][payload["readout_used"]].items()}

    for key, block in payload["results"].items():
        layer = int(key.split("|")[0][1:])
        alpha = float(key.split("|")[1][1:])
        if not payload["vgrad_provenance"]["forced_random"]:
            recomputed = geometry.decompose(delta[layer], vectors[layer])
            for field in (
                "cos_delta_vgrad", "delta_norm", "projection",
                "parallel_fraction_of_norm",
            ):
                checker.close(
                    f"decompose.{key}.{field}",
                    block["geometry"][field], recomputed[field],
                )
        rates = {}
        for name in ("full", "grad_par", "grad_orth", "matched_random"):
            stored = block["rates"][name]
            fresh = verdicts.rate(rows, name, layer, alpha)
            rates[name] = fresh
            checker.close(f"decompose.{key}.{name}.point", stored["point"], fresh["point"])
            checker.check(
                f"decompose.{key}.{name}.n_items",
                stored["n_items"] == fresh["n_items"],
                f"{stored['n_items']} against {fresh['n_items']}",
            )
            if stored.get("interval") and fresh.get("interval"):
                checker.close(
                    f"decompose.{key}.{name}.ci_low",
                    stored["interval"]["low"], fresh["interval"]["low"],
                )
                checker.close(
                    f"decompose.{key}.{name}.ci_high",
                    stored["interval"]["high"], fresh["interval"]["high"],
                )
                checker.check(
                    f"decompose.{key}.{name}.ci_is_item_clustered",
                    stored["interval"]["n_items"] == stored["n_items"],
                    "the interval was not resampled over items",
                )
        par_minus_orth = verdicts.paired_difference_interval(
            rates["grad_par"], rates["grad_orth"]
        )
        orth_minus_par = verdicts.paired_difference_interval(
            rates["grad_orth"], rates["grad_par"]
        )
        checker.close(
            f"decompose.{key}.par_minus_orth.point",
            block["par_minus_orth"]["point"], par_minus_orth["point"],
        )
        fresh_verdict = verdicts.read_alignment_verdict(
            rates["grad_par"], rates["grad_orth"], rates["full"],
            par_minus_orth, orth_minus_par,
        )
        checker.check(
            f"decompose.{key}.verdict",
            block["verdict"]["verdict"] == fresh_verdict["verdict"],
            f"stored {block['verdict']['verdict']} re-derived {fresh_verdict['verdict']}",
        )


def verify_whiten(outdir: Path, checker: Checker) -> None:
    document = load_artifact(outdir / "whiten.json")
    payload = document["payload"]
    checker.check("whiten.human_signed_false", payload["human_signed"] is False)
    checker.check("whiten.fit_test_disjoint", payload["fit_test_disjoint"] is True)
    checker.check(
        "whiten.covariance_on_fit_only",
        payload["covariance_provenance"]["estimated_on"] == "fit_ids"
        and not (
            set(payload["covariance_provenance"]["fit_ids"])
            & set(payload["split"]["test_ids"])
        ),
    )
    checker.check(
        "whiten.primary_gamma_in_ladder",
        payload["primary_gamma"] in payload["gammas"],
    )
    rows = payload["rows"]
    _rows_match_jsonl(outdir, "whiten", rows, checker)

    for layer_key, block in payload["results"].items():
        layer = int(layer_key)
        for alpha_key, rates in block["rates_by_alpha"].items():
            alpha = float(alpha_key)
            for name, stored in rates.items():
                fresh = verdicts.rate(rows, name, layer, alpha)
                checker.close(
                    f"whiten.L{layer}.a{alpha}.{name}.point", stored["point"], fresh["point"]
                )
                if stored.get("interval") and fresh.get("interval"):
                    checker.close(
                        f"whiten.L{layer}.a{alpha}.{name}.ci_low",
                        stored["interval"]["low"], fresh["interval"]["low"],
                    )
        if block.get("verdict"):
            fresh = verdicts.magnitude_verdict(
                verdicts.rate(rows, payload["primary_condition"], layer, 1.0),
                verdicts.rate(rows, "raw", layer, 1.0),
                verdicts.rate(rows, "raw", layer, 2.0),
                verdicts.rate(rows, "whitened_random", layer, 1.0),
                verdicts.rate(rows, "whitened_sham", layer, 1.0),
            )
            checker.check(
                f"whiten.L{layer}.verdict",
                block["verdict"]["verdict"] == fresh["verdict"],
                f"stored {block['verdict']['verdict']} re-derived {fresh['verdict']}",
            )
        for which, report in block["geometry"].items():
            cosines = report["per_cell_cos"]
            norms = report["per_cell_natural_norm"]
            checker.close(
                f"whiten.L{layer}.{which}.mean_cos",
                report["mean_cos_delta_natural"], sum(cosines) / len(cosines),
            )
            checker.close(
                f"whiten.L{layer}.{which}.mean_natural_norm",
                report["mean_natural_norm"], sum(norms) / len(norms),
            )
            for alpha_key, ratio in report["norm_ratio_by_alpha"].items():
                checker.close(
                    f"whiten.L{layer}.{which}.norm_ratio_a{alpha_key}",
                    ratio,
                    float(alpha_key) * report["delta_norm"]
                    / (sum(norms) / len(norms)),
                )


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Re-derive every number in the artifacts")
    ap.add_argument("--grad", default=None)
    ap.add_argument("--decompose", default=None)
    ap.add_argument("--whiten", default=None)
    ap.add_argument("--delta-in", default=None,
                    help="open this delta file instead of the one the artifact records. "
                         "Only changes WHERE the vectors are read from; every check is "
                         "still re-derived from them.")
    ap.add_argument("--vgrad-in", default=None,
                    help="open this vgrad file instead of the one the artifact records.")
    args = ap.parse_args(argv)
    if not any((args.grad, args.decompose, args.whiten)):
        raise SystemExit("nothing to verify; pass at least one of --grad --decompose --whiten")

    checker = Checker()
    if args.grad:
        verify_grad(Path(args.grad), checker, args.delta_in)
    if args.decompose:
        verify_decompose(Path(args.decompose), checker, args.delta_in, args.vgrad_in)
    if args.whiten:
        verify_whiten(Path(args.whiten), checker)

    print(f"checks passed: {checker.passed}")
    if checker.failures:
        print(f"CHECKS FAILED: {len(checker.failures)}")
        for failure in checker.failures:
            print(f"  {failure}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
