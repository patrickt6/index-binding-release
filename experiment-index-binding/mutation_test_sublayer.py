"""MUTATION TEST for the sublayer arms and their guard tests.

    python mutation_test_sublayer.py

Reading a control and believing it is not evidence. Breaking the production code the
control guards, one edit at a time, and requiring the control to notice, is.

Each mutant below is ONE textual edit to production code (``idxbind/hooks.py`` or
``run_sublayer.py``) that a plausible careless build could contain, and that would
silently corrupt a sublayer number without raising. A mutant is KILLED if
``tests/test_sublayer.py`` and ``tests/test_sublayer_controls_can_fail.py`` fail while
it is applied. A mutant that SURVIVES means the guard tests cannot detect that defect,
and the arm it guards must not get GPU time.

The originals are restored in a ``finally`` so an interrupted run cannot leave a mutated
tree behind, and the script verifies byte-for-byte restoration before exiting.
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable
GUARD_TESTS = ("tests/test_sublayer.py", "tests/test_sublayer_controls_can_fail.py")

#: ``(id, file, what it breaks, old text, new text)``
MUTANTS: List[Tuple[str, str, str, str, str]] = [
    (
        "M01",
        "idxbind/hooks.py",
        "the sublayer hook runs but discards its edit, so no arm touches the model",
        "        return _rewrap(output, tensor)\n\n    handle = module.register_forward_hook(hook)",
        "        return output\n\n    handle = module.register_forward_hook(hook)",
    ),
    (
        "M02",
        "idxbind/hooks.py",
        "sublayer_module falls back to the whole layer for every site",
        "    attribute = SITE_ATTRIBUTE[site]\n    if attribute is None:\n        return block",
        "    attribute = SITE_ATTRIBUTE[site]\n    if True:\n        return block",
    ),
    (
        "M03",
        "idxbind/hooks.py",
        "the hook-landed flag is hard coded True, so a dead hook reads as a live one",
        '                "landed": max(deltas) > 0.0,',
        '                "landed": True,',
    ),
    (
        "M04",
        "idxbind/hooks.py",
        "the matched random draw is scaled to near zero, the classic control that "
        "cannot damage anything",
        "    return (sample / norm * target).to(direction.dtype)",
        "    return (sample / norm * target * 1e-6).to(direction.dtype)",
    ),
    (
        "M05",
        "idxbind/hooks.py",
        "the per-site token norm is hard coded, so every relative-injection number is "
        "the same fiction",
        '                "token_norm_mean": float(\n'
        "                    torch.cat([block.norm(dim=-1) for block in blocks]).mean()\n"
        "                ),",
        '                "token_norm_mean": 1.0,',
    ),
    (
        "M06",
        "idxbind/hooks.py",
        "every site is CAPTURED at the layer output, so all three site deltas are the "
        "residual delta",
        "                sublayer_module(model, layer_index, site).register_forward_hook(",
        '                sublayer_module(model, layer_index, "layer").register_forward_hook(',
    ),
    (
        "M07",
        "idxbind/hooks.py",
        "the exchange sign is taken as an absolute value, turning every swap into a sham",
        "            tensor[0, span.start : span.stop, :] += vector * float(sign)\n"
        "        if record is not None:",
        "            tensor[0, span.start : span.stop, :] += vector * abs(float(sign))\n"
        "        if record is not None:",
    ),
    (
        "M08",
        "idxbind/hooks.py",
        "the measured injected norm ignores the alpha actually used",
        '                "injected_norm_mean": (\n'
        "                    sum(injected) / len(injected) if injected else 0.0\n"
        "                ),",
        '                "injected_norm_mean": 0.0,',
    ),
    (
        "M09",
        "run_sublayer.py",
        "the site arms are driven by the residual-stream delta, so an attention number "
        "is secretly a whole-layer number",
        '                            vector = fitted[site]["delta"]',
        '                            vector = fitted["layer"]["delta"]',
    ),
    (
        "M10",
        "run_sublayer.py",
        "the matched random control is matched to the WRONG site's norm",
        '                                fitted[site]["delta"], seed=seed',
        '                                fitted["layer"]["delta"], seed=seed',
    ),
    (
        "M11",
        "run_sublayer.py",
        "the sham arms silently run the exchange sign pattern",
        '    if kind == "sham":\n        return hooks_mod.sham_signs(n_spans, 0, 1)',
        '    if kind == "sham":\n        return hooks_mod.swap_signs(n_spans, 0, 1)',
    ),
    (
        "M12",
        "run_sublayer.py",
        "the mlp_identity wiring check always passes",
        '            "passes": bool(pairs) and all(clauses.values()),',
        '            "passes": True,',
    ),
    (
        "M13",
        "run_sublayer.py",
        "an arm whose hook never landed is still allowed to count as a localisation",
        '            if not entry.get("all_landed"):\n'
        '                reasons.append("the hook did not land on every cell")',
        '            if not entry.get("all_landed"):\n                pass',
    ),
    (
        "M14",
        "run_sublayer.py",
        "the interval rule reads the HIGH end, so a difference straddling zero counts "
        "as a win",
        '                "target_exceeds_reference": (\n'
        '                    bool(ci and ci["low"] > 0.0) if ci else None\n'
        "                ),",
        '                "target_exceeds_reference": (\n'
        '                    bool(ci and ci["high"] > 0.0) if ci else None\n'
        "                ),",
    ),
    (
        "M15",
        "run_sublayer.py",
        "every arm is PATCHED at the layer output regardless of the site it claims",
        "                            site=site, record=record,",
        '                            site="layer", record=record,',
    ),
    # ----------------------------------------------------------------------- #
    # Added with the wiring-check recalibration and the directional
    # clause. A gate that was loosened is worth nothing until the loosened version
    # is shown failing, so every clause of the new gate gets its own mutant.
    # ----------------------------------------------------------------------- #
    (
        "M17",
        "run_sublayer.py",
        "the near-tie exclusion swallows every pair, so the confident-disagreement "
        "clause passes by emptiness",
        "MIN_CONFIDENT_FRACTION = 0.5",
        "MIN_CONFIDENT_FRACTION = 0.0",
    ),
    (
        "M18",
        "run_sublayer.py",
        "the near-tie band is widened until every disagreement is excluded",
        "            if (abs(a_row[\"patched_margin\"]) > NEAR_TIE_MARGIN\n"
        "                    and abs(b_row[\"patched_margin\"]) > NEAR_TIE_MARGIN):",
        "            if (abs(a_row[\"patched_margin\"]) > 1e9\n"
        "                    and abs(b_row[\"patched_margin\"]) > 1e9):",
    ),
    (
        "M19",
        "run_sublayer.py",
        "the discrimination clause is dropped, so no fixed tolerance is checked "
        "against the run's own scale for a real site difference",
        '            "identity_tighter_than_a_real_site_difference": (\n'
        "                discrimination_ratio is not None\n"
        "                and discrimination_ratio <= IDENTITY_DISCRIMINATION_RATIO\n"
        "            ),",
        '            "identity_tighter_than_a_real_site_difference": True,',
    ),
    (
        "M20",
        "run_sublayer.py",
        "the confident-disagreement clause reads the RAW mismatch count again, so the "
        "recalibration is undone and near ties void the run",
        '            "no_confident_label_disagreement": mismatched_confident == 0,',
        '            "no_confident_label_disagreement": mismatched == 0,',
    ),
    (
        "M21",
        "run_sublayer.py",
        "the one-directional flag can never fire, so a label drift counts as an exchange",
        '        "one_directional": bool(strongest > 0.0 and weakest == 0.0),',
        '        "one_directional": False,',
    ),
    (
        "M22",
        "run_sublayer.py",
        "the constant-answer flag can never fire, so a collapsed readout counts as a "
        "measurement",
        '        "constant_answer": len(labels) == 1,',
        '        "constant_answer": False,',
    ),
    (
        "M23",
        "run_sublayer.py",
        "the directional and landed rejections are ignored when picking the beaters",
        "            if reasons:",
        "            if False:",
    ),
    (
        "M24",
        "run_sublayer.py",
        "the directional counts are computed over the wrong slot, so an exchange and a "
        "drift give the same numbers",
        '    flips_1_to_0 = sum(1 for row in gt1 if row["patched_slot"] == 0)',
        '    flips_1_to_0 = sum(1 for row in gt1 if row["patched_slot"] == 1)',
    ),
    (
        "M16",
        "run_sublayer.py",
        "the site delta is estimated as a difference of a slot with itself, so every "
        "site vector is zero",
        "                difference = (means[0] - means[1]).detach().float().cpu()",
        "                difference = (means[0] - means[0]).detach().float().cpu()",
    ),
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_source(path: Path) -> str:
    """Read WITHOUT newline translation.

    ``Path.read_text`` / ``write_text`` translate line endings on Windows, so a naive
    read-mutate-restore cycle rewrites every LF in the file as CRLF and the "restore"
    leaves a diff on every line. This project has already been bitten by a line-ending
    trap once, in the release clone. Both ends of the cycle are explicit here.
    """
    with path.open("r", encoding="utf-8", newline="") as handle:
        return handle.read()


def write_source(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def run_guards() -> Tuple[bool, str]:
    process = subprocess.run(
        [PYTHON, "-m", "pytest", *GUARD_TESTS, "-q", "-x", "--no-header"],
        cwd=str(ROOT), capture_output=True, text=True,
    )
    return process.returncode == 0, (process.stdout or "") + (process.stderr or "")


def main() -> int:
    originals = {
        name: read_source(ROOT / name)
        for name in {mutant[1] for mutant in MUTANTS}
    }
    before = {name: digest(ROOT / name) for name in originals}

    passed, output = run_guards()
    if not passed:
        print("BASELINE FAILED. The guard tests must pass before any mutant is applied.")
        print(output[-4000:])
        return 2
    print(f"BASELINE: guard tests pass. {output.strip().splitlines()[-1]}")
    print()

    killed: List[str] = []
    survived: List[str] = []
    try:
        for mutant_id, name, description, old, new in MUTANTS:
            path = ROOT / name
            source = originals[name]
            occurrences = source.count(old)
            if occurrences != 1:
                print(
                    f"{mutant_id}  ERROR: the anchor text occurs {occurrences} times in "
                    f"{name}; the mutant is not well defined"
                )
                survived.append(mutant_id)
                continue
            write_source(path, source.replace(old, new))
            ok, out = run_guards()
            write_source(path, source)
            if ok:
                survived.append(mutant_id)
                verdict = "SURVIVED"
            else:
                killed.append(mutant_id)
                verdict = "killed"
            first_failure = ""
            for line in out.splitlines():
                if line.startswith("FAILED") or line.startswith("ERROR"):
                    first_failure = line.split(" - ")[0].strip()
                    break
            print(f"{mutant_id}  {verdict:9s} {name:20s} {description}")
            if first_failure:
                print(f"          caught by: {first_failure}")
    finally:
        for name, source in originals.items():
            write_source(ROOT / name, source)

    after = {name: digest(ROOT / name) for name in originals}
    for name in originals:
        if before[name] != after[name]:
            print(f"RESTORE FAILED for {name}. Check the tree before doing anything else.")
            return 3

    print()
    print(f"{len(killed)} of {len(MUTANTS)} killed across {len(MUTANTS)} mutants")
    if survived:
        print("SURVIVORS (these defects are not detectable by the guard tests): "
              + ", ".join(survived))
        return 1
    print("Every file restored byte for byte.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
