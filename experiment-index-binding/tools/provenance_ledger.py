"""Machine-checkable provenance ledger for the index-binding paper.

Walks every results artifact named in the paper's numbers pipeline and emits, per
condition cell, every number a paper draft could cite: base rate, per-alpha
accuracy, letter share, flip rate, on-label mass, effective dose, and the reading
gate that number falls under. Nothing here is hand-typed from a table; every value
is either read straight out of an artifact (STORED) or computed from stored values
by a documented formula (DERIVED). See out/provenance/LEDGER-README.md.

Which artifacts get walked is FOUND ON DISK, not hand typed. `find_cells()` used to
return a hand-typed list of 31 paths; that list is exactly how 19 causal artifacts
went unledgered without anything noticing. Discovery is now a walk of `out/`, and
the ledger's own definition of a causal artifact is the filter: a loadable artifact
whose `payload["causal"]` is not null.

Discovery finds artifacts. It does NOT invent their target alpha grid. A family that
is not in FAMILY_REGISTRY has an UNKNOWN grid, its grid columns read GRID_UNMAPPED,
and the run exits non-zero. Guessing a grid there would fabricate
`on_target_grid_DERIVED`, which is the one thing this file exists to prevent.

Run with any interpreter that can import the project package. No GPU work is done:
  python tools/provenance_ledger.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from idxbind.artifacts import ArtifactIntegrityError, load_artifact  # noqa: E402

OUT_DIR = ROOT / "out" / "provenance"

# Decoder layer counts, verified from each model's config.json (num_hidden_layers).
DECODER_LAYERS = {
    "Qwen/Qwen2.5-VL-3B-Instruct": 36,
    "Qwen/Qwen2-VL-7B-Instruct": 28,
}

# Intended alpha target grids, in effective-dose units (abs(alpha) * direction L2 norm).
GRID_WIDE = [6, 12, 25, 40, 60, 100, 150]     # demo, E9, E10
GRID_NARROW = [12, 25, 40, 60, 100]           # collapse runs, E2, E11

GRID_WIDE_LABEL = "wide(6/12/25/40/60/100/150)"
GRID_NARROW_LABEL = "narrow(12/25/40/60/100)"
GRID_UNMAPPED = "GRID_UNMAPPED"

GRID_TOL = 0.02  # relative tolerance for "on grid"

# READABLE gate is emitted for causal cells.
MASS_GATE = 0.90
CONSTANT_ANSWER_GATE = 0.85
TASK_INVERSION_GATE = 0.25

NORM_ABSENT = "NORM_ABSENT"

# The declared per-cell row count for the families whose design fixes it: 36 items
# scored in both label orders. Only declared where it is actually known.
DECLARED_ROWS = 72

# out/<dir> -> (family_label, grid_label, grid, declared_rows_per_cell)
#
# family_label is kept at the SHORT name the hand-typed version used, so that the
# `family` column of an already-published ledger row does not change value.
#
# A directory absent from this map is discovered anyway, gets family_label = the
# directory name, and its grid columns read GRID_UNMAPPED. Adding an entry here is
# an OPERATOR decision that requires knowing which alpha grid that run was
# calibrated against. Do not add one by inference from the alphas on disk.
FAMILY_REGISTRY: Dict[str, Tuple[str, str, List[int], Optional[int]]] = {
    "soln-demo-2026-08-24": ("soln-demo", GRID_WIDE_LABEL, GRID_WIDE, DECLARED_ROWS),
    "e2-refine": ("e2-refine", GRID_NARROW_LABEL, GRID_NARROW, DECLARED_ROWS),
    "e11-refine": ("e11-refine", GRID_NARROW_LABEL, GRID_NARROW, DECLARED_ROWS),
    "e9-structured-2026-08-24": ("e9-structured", GRID_WIDE_LABEL, GRID_WIDE, DECLARED_ROWS),
    "e10-neutral-2026-08-24": ("e10-neutral", GRID_WIDE_LABEL, GRID_WIDE, DECLARED_ROWS),
    "q25vl3b-collapse": ("q25vl3b-collapse", GRID_NARROW_LABEL, GRID_NARROW, DECLARED_ROWS),
    "collapse-2026-08-23": ("collapse-2026-08-23", GRID_NARROW_LABEL, GRID_NARROW, DECLARED_ROWS),
}

# Artifacts produced under the label-token bug of 2026-08-24, which makes their
# `on_label_mass` field read a hard 0.0. The mass column of these artifacts is VOID:
# it is not a measurement of anything and the mass gate cannot be applied to it. The
# artifacts are NOT deleted and their other columns are still reported; agent A4 is
# writing the bug up separately.
VOID_MASS_REASON = "VOID_LABEL_TOKEN_BUG_2026-08-24"
VOID_MASS_ARTIFACTS = {
    "out/idefics3-partA-2026-08-24/part_a.json",
    "out/idefics3-collapse-2026-08-24/L18/contrastive.json",
    "out/idefics3-collapse-2026-08-24/L20/contrastive.json",
    "out/idefics3-normcheck-2026-08-24/contrastive.json",
}

MASS_OK = "OK"
GATE_VOID = "VOID_MASS_COLUMN"


class DiscoveredCell(object):
    """One causal artifact found on disk, plus what is and is not known about it."""

    def __init__(self, family: str, out_dir: str, path: Path, grid_label: str,
                 grid: Optional[List[int]], declared_rows: Optional[int], registered: bool):
        self.family = family
        self.out_dir = out_dir
        self.path = path
        self.grid_label = grid_label
        self.grid = grid
        self.declared_rows = declared_rows
        self.registered = registered


def discover_artifacts() -> Tuple[List[Path], List[str], List[str], List[str]]:
    """Walk out/ and return (causal paths, non-causal paths, hash problems, unreadable).

    The filter is the ledger's own definition of causal, `payload["causal"]` is not
    null, applied to every file that is an artifact envelope at all. A file that
    fails its hash is reported as a problem and is NOT treated as either causal or
    non-causal, because nothing in it may be read.

    The envelope keys are checked here BEFORE `load_artifact` is called, because
    `load_artifact` raises the same `ArtifactIntegrityError` for "this file is not an
    artifact at all" as it does for "this artifact's hash does not match". Dozens of
    files under out/ are plain analysis dumps and are not artifacts; calling them
    hash mismatches would make the exit code meaningless.
    """
    causal: List[Path] = []
    noncausal: List[str] = []
    problems: List[str] = []
    unreadable: List[str] = []
    out = ROOT / "out"
    if not out.is_dir():
        return causal, noncausal, problems, unreadable

    for path in sorted(out.rglob("*.json")):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith("out/provenance/"):
            continue  # this script's own outputs
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            # Could be a genuinely truncated file, or a file another process is
            # mid-write on. Reported loudly, not fatal, because this script cannot
            # tell those two apart.
            unreadable.append(f"{rel}: file is not readable JSON: {exc}")
            continue
        if not (isinstance(document, dict) and "payload" in document and "payload_hash" in document):
            continue  # not an artifact envelope, nothing to hash-check
        try:
            doc = load_artifact(path)
        except ArtifactIntegrityError as exc:
            problems.append(f"{rel}: HASH MISMATCH, refusing to read numbers: {exc}")
            continue
        payload = doc.get("payload")
        if not isinstance(payload, dict):
            continue
        if payload.get("causal") is None:
            noncausal.append(rel)
        else:
            causal.append(path)
    return causal, noncausal, problems, unreadable


def find_cells() -> Tuple[List[DiscoveredCell], List[str], List[str], List[str]]:
    """Every causal artifact on disk, grouped into families, grids only where known.

    Returns (cells, noncausal_rel_paths, hash_problems, unreadable). Cells are ordered
    registered families first, in the order FAMILY_REGISTRY declares them, then every
    unregistered family in sorted order, so a diff of ledger.csv stays readable.
    """
    causal_paths, noncausal, problems, unreadable = discover_artifacts()

    by_dir: Dict[str, List[Path]] = {}
    for path in causal_paths:
        rel = path.relative_to(ROOT).as_posix()
        parts = rel.split("/")
        out_dir = parts[1] if len(parts) > 2 else parts[-1]
        by_dir.setdefault(out_dir, []).append(path)

    cells: List[DiscoveredCell] = []
    for out_dir in FAMILY_REGISTRY:
        if out_dir not in by_dir:
            continue
        label, grid_label, grid, rows = FAMILY_REGISTRY[out_dir]
        for path in sorted(by_dir[out_dir]):
            cells.append(DiscoveredCell(label, out_dir, path, grid_label, grid, rows, True))

    for out_dir in sorted(set(by_dir) - set(FAMILY_REGISTRY)):
        for path in sorted(by_dir[out_dir]):
            cells.append(DiscoveredCell(out_dir, out_dir, path, GRID_UNMAPPED, None, None, False))

    return cells, noncausal, problems, unreadable


def find_norm_reference_artifacts(noncausal: List[str]) -> List[Tuple[str, Path]]:
    """Causal-null artifacts that still carry a directions_l2 norm table.

    Also discovered rather than hand typed. These contribute no ledger row, only a
    digest note, because there is no per-condition number in them to report.
    """
    refs: List[Tuple[str, Path]] = []
    for rel in noncausal:
        path = ROOT / rel
        try:
            doc = load_artifact(path)
        except Exception:
            continue
        payload = doc.get("payload") or {}
        if payload.get("directions_l2"):
            refs.append((rel.split("/")[1] if rel.count("/") > 1 else rel, path))
    return refs


def relative_depth(model: str, layer: int) -> Any:
    n = DECODER_LAYERS.get(model)
    if n is None:
        return "MODEL_UNKNOWN"
    return round(layer / n, 4)


def on_grid(dose: float, grid: Optional[List[int]]) -> Tuple[Any, Optional[int]]:
    """True/False against a known grid, GRID_UNMAPPED when the family has none.

    Never returns False for an unmapped family. False is a claim that the dose missed
    a target, and there is no target to have missed.
    """
    if grid is None:
        return GRID_UNMAPPED, None
    for target in grid:
        if target == 0:
            continue
        if abs(dose - target) / target <= GRID_TOL:
            return True, target
    return False, None


def cell_stats(rows: List[Dict[str, Any]]) -> Tuple[int, float, float]:
    n = len(rows)
    chosen = [r["chosen"] for r in rows]
    correct = sum(1 for r in rows if r["chosen"] == r["gt_label"])
    letter_share = max(Counter(chosen).values()) / n if n else float("nan")
    accuracy = correct / n if n else float("nan")
    return n, letter_share, accuracy


def cell_stats3(rows):
    n, letter_share, accuracy = cell_stats(rows)
    return n, letter_share, accuracy


def alpha_sign(alpha: float) -> str:
    """Positive and negative alpha are ALWAYS separate rows, never pooled.

    Zero is its own label rather than being folded into "negative", which is what the
    old `"positive" if alpha > 0 else "negative"` did to an alpha of exactly 0.0.
    """
    if alpha > 0:
        return "positive"
    if alpha < 0:
        return "negative"
    return "zero"


def gate_for(mean_mass: float, letter_share: float, accuracy: float) -> str:
    if mean_mass < MASS_GATE:
        return "UNREADABLE"
    if letter_share >= CONSTANT_ANSWER_GATE:
        return "CONSTANT_ANSWER"
    if accuracy <= TASK_INVERSION_GATE:
        return "TASK_INVERSION"
    return "READABLE_OK"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ledger_rows: List[Dict[str, Any]] = []
    failures: List[str] = []
    missing_norms: List[str] = []
    uncomputable: List[str] = []
    nonstandard_base_n: List[str] = []

    cells, noncausal, load_problems, unreadable_files = find_cells()
    uncomputable.extend(load_problems)

    unmapped_families: Dict[str, int] = {}
    for cell in cells:
        if not cell.registered:
            unmapped_families[cell.out_dir] = unmapped_families.get(cell.out_dir, 0) + 1

    for cell in cells:
        path = cell.path
        family = cell.family
        grid = cell.grid
        rel = path.relative_to(ROOT).as_posix()
        if not path.exists():
            uncomputable.append(f"{rel}: file does not exist")
            continue
        try:
            doc = load_artifact(path)
        except ArtifactIntegrityError as exc:
            uncomputable.append(f"{rel}: HASH MISMATCH, refusing to read numbers: {exc}")
            continue

        payload = doc["payload"]
        config = doc["provenance"]["config"]
        model = config.get("model", "MODEL_UNKNOWN")
        directions_l2 = payload.get("directions_l2") or {}
        n_pairs = payload.get("n_pairs") or {}
        causal = payload.get("causal")

        if causal is None:
            uncomputable.append(f"{rel}: causal is null (sanity/norm-only run), no condition cells")
            continue

        mass_status = VOID_MASS_REASON if rel in VOID_MASS_ARTIFACTS else MASS_OK

        base_rows = causal.get("base_rows", [])
        base_n, base_letter_share, base_accuracy = cell_stats(base_rows)

        # Expected rows per cell. Declared 72 for the registered families, whose design
        # fixes it. For a family with no declared count, the artifact's OWN base_rows
        # length is the expectation, labelled as such, because asserting 72 over a run
        # that was never 36x2 would manufacture a failure rather than find one.
        if cell.declared_rows is not None:
            expected_rows = cell.declared_rows
            expected_src = "DECLARED_72"
            if base_n != cell.declared_rows:
                failures.append(
                    f"{rel}: base_rows has {base_n} rows, expected {cell.declared_rows} "
                    f"(36 items x 2 orders); every number in this artifact is suspect"
                )
        else:
            expected_rows = base_n
            expected_src = f"ARTIFACT_BASE_ROWS_{base_n}"
            if base_n != DECLARED_ROWS:
                nonstandard_base_n.append(
                    f"{rel}: base_rows has {base_n} rows, not the {DECLARED_ROWS} of the "
                    f"paper families; this run is not a 36-item x 2-order design"
                )

        conditions = causal.get("conditions", {})
        for key, cond in conditions.items():
            parts = key.split("|")
            if len(parts) != 4:
                failures.append(f"{rel} :: {key}: condition key is not arm|real_or_control|L#|a#")
                continue
            arm, real_or_control, layer_tag, alpha_tag = parts
            layer = int(layer_tag[1:])
            alpha = float(alpha_tag[1:])
            sign = alpha_sign(alpha)

            rows = cond["rows"]
            n = len(rows)
            row_check = "OK"
            if expected_rows and n == 2 * expected_rows:
                failures.append(
                    f"{rel} :: {key}: {n} rows against an expected {expected_rows}, two "
                    f"direction sets pooled, EVERY NUMBER IN THIS CELL IS AN ARTIFACT"
                )
                row_check = "FAIL_POOLED_2X"
            elif n != expected_rows:
                failures.append(f"{rel} :: {key}: {n} rows, expected {expected_rows}")
                row_check = f"FAIL_UNEXPECTED_N_{n}"

            n_rows, letter_share, accuracy = cell_stats(rows)
            summary = cond.get("summary", {})
            flip_rate = summary.get("flip_rate")
            mean_on_label_mass = summary.get("mean_on_label_mass")

            norm_val = directions_l2.get(arm, {}).get(str(layer))
            if norm_val is None:
                missing_norms.append(f"{rel} :: arm={arm} layer={layer}")
                norm_out: Any = NORM_ABSENT
                eff_dose: Any = "NORM_ABSENT"
                grid_hit: Any = GRID_UNMAPPED if grid is None else False
                grid_target = None
            else:
                norm_out = norm_val
                eff_dose = abs(alpha) * norm_val
                grid_hit, grid_target = on_grid(eff_dose, grid)

            if mass_status != MASS_OK:
                gate = GATE_VOID
            elif mean_on_label_mass is None:
                gate = "NO_SUMMARY_MASS"
            else:
                gate = gate_for(mean_on_label_mass, letter_share, accuracy)

            ledger_rows.append({
                "artifact_path": rel,
                "family": family,
                "model_STORED": model,
                "decoder_layers_DERIVED": DECODER_LAYERS.get(model, "MODEL_UNKNOWN"),
                "layer_STORED": layer,
                "relative_depth_DERIVED": relative_depth(model, layer),
                "arm_STORED": arm,
                "real_or_control_STORED": real_or_control,
                "alpha_STORED": alpha,
                "alpha_sign_DERIVED": sign,
                "norm_used_STORED": norm_out,
                "effective_dose_DERIVED": eff_dose,
                "on_target_grid_DERIVED": grid_hit,
                "grid_target_hit_DERIVED": grid_target,
                "grid_family_DERIVED": cell.grid_label,
                "n_rows_STORED": n,
                "row_count_check_DERIVED": row_check,
                "mean_on_label_mass_STORED": mean_on_label_mass,
                "letter_share_DERIVED": letter_share,
                "accuracy_DERIVED": accuracy,
                "flip_rate_STORED": flip_rate,
                "gate_DERIVED": gate,
                "base_accuracy_DERIVED": base_accuracy,
                "base_letter_share_DERIVED": base_letter_share,
                "base_n_STORED": base_n,
                "n_pairs_arm_STORED": n_pairs.get(arm),
                # ---- columns added 2026-08-25 by the completeness fix ----
                "family_registered_DERIVED": cell.registered,
                "expected_rows_source_DERIVED": expected_src,
                "mass_column_status_DERIVED": mass_status,
                "selector_tuple_multisource_DERIVED": None,  # filled in below
            })

    # ---- selector-tuple ambiguity ----
    # Both current ledger consumers (tools/make_paper_figures.py build_series, and
    # analysis-c3/c3_figure2_sign_split_recompute.py) select rows on
    # (model, layer, arm, real_or_control, alpha_sign) with no artifact or family
    # filter. Disk discovery adds artifacts that share those tuples with artifacts
    # already ledgered, so a selector that used to hit one run now hits several.
    # That is flagged per row and counted in the digest rather than being silently
    # left for a figure to average over.
    selector_sources: Dict[Tuple[Any, ...], set] = {}
    for row in ledger_rows:
        key_t = (row["model_STORED"], row["layer_STORED"], row["arm_STORED"],
                 row["real_or_control_STORED"], row["alpha_sign_DERIVED"])
        selector_sources.setdefault(key_t, set()).add(row["artifact_path"])
    multisource = {k: v for k, v in selector_sources.items() if len(v) > 1}
    for row in ledger_rows:
        key_t = (row["model_STORED"], row["layer_STORED"], row["arm_STORED"],
                 row["real_or_control_STORED"], row["alpha_sign_DERIVED"])
        row["selector_tuple_multisource_DERIVED"] = key_t in multisource

    # Norm-only reference artifacts: no gated cells, but their norm tables are the
    # source the effective-dose column above pulls from for the layers they cover.
    # Recorded here for completeness, not folded into ledger.csv rows.
    norm_ref_notes: List[str] = []
    for family, path in find_norm_reference_artifacts(noncausal):
        rel = path.relative_to(ROOT).as_posix()
        if not path.exists():
            uncomputable.append(f"{rel}: file does not exist")
            continue
        try:
            doc = load_artifact(path)
        except ArtifactIntegrityError as exc:
            uncomputable.append(f"{rel}: HASH MISMATCH: {exc}")
            continue
        payload = doc["payload"]
        config = doc["provenance"]["config"]
        layers_cfg = config.get("layers")
        void = "  MASS COLUMN VOID: " + VOID_MASS_REASON if rel in VOID_MASS_ARTIFACTS else ""
        norm_ref_notes.append(
            f"{rel}: model={config.get('model')} layers={layers_cfg} "
            f"sanity={config.get('sanity')} causal=null (norm table only, no accuracy cells)"
            f"{void}"
        )

    # ---- write ledger.csv ----
    ledger_path = OUT_DIR / "ledger.csv"
    if ledger_rows:
        fieldnames = list(ledger_rows[0].keys())
        with ledger_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames)
            w.writeheader()
            for row in ledger_rows:
                w.writerow(row)
    else:
        ledger_path.write_text("", encoding="utf-8")

    # ---- summary.csv: one row per (artifact, arm, real_or_control, sign) ----
    groups: Dict[Tuple[str, str, str, str], List[Dict[str, Any]]] = {}
    for row in ledger_rows:
        key = (row["artifact_path"], row["arm_STORED"], row["real_or_control_STORED"], row["alpha_sign_DERIVED"])
        groups.setdefault(key, []).append(row)

    summary_rows: List[Dict[str, Any]] = []
    for (artifact_path, arm, real_or_control, sign), rows in sorted(groups.items()):
        readable = [r for r in rows if r["gate_DERIVED"] in ("READABLE_OK", "CONSTANT_ANSWER", "TASK_INVERSION")]
        unreadable_ct = sum(1 for r in rows if r["gate_DERIVED"] == "UNREADABLE")
        void_ct = sum(1 for r in rows if r["gate_DERIVED"] == GATE_VOID)
        constant_cells = [
            r for r in readable
            if r["gate_DERIVED"] == "CONSTANT_ANSWER" and isinstance(r["effective_dose_DERIVED"], (int, float))
        ]
        if constant_cells:
            onset = min(r["effective_dose_DERIVED"] for r in constant_cells)
        else:
            onset = "none"

        readable_with_dose = [r for r in readable if isinstance(r["effective_dose_DERIVED"], (int, float))]
        max_readable_dose = max((r["effective_dose_DERIVED"] for r in readable_with_dose), default="none")

        if readable_with_dose:
            best = max(readable_with_dose, key=lambda r: r["letter_share_DERIVED"])
            max_letter_share = best["letter_share_DERIVED"]
            max_letter_share_dose = best["effective_dose_DERIVED"]
        else:
            max_letter_share = "none"
            max_letter_share_dose = "none"

        summary_rows.append({
            "artifact_path": artifact_path,
            "arm": arm,
            "real_or_control": real_or_control,
            "alpha_sign": sign,
            "n_cells": len(rows),
            "collapse_onset_effective_dose_DERIVED": onset,
            "max_readable_effective_dose_DERIVED": max_readable_dose,
            "max_readable_letter_share_DERIVED": max_letter_share,
            "max_readable_letter_share_dose_DERIVED": max_letter_share_dose,
            "n_cells_excluded_for_mass_DERIVED": unreadable_ct,
            "n_cells_void_mass_DERIVED": void_ct,
        })

    summary_path = OUT_DIR / "summary.csv"
    if summary_rows:
        fieldnames = list(summary_rows[0].keys())
        with summary_path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames)
            w.writeheader()
            for row in summary_rows:
                w.writerow(row)
    else:
        summary_path.write_text("", encoding="utf-8")

    # ---- README ----
    readme = OUT_DIR / "LEDGER-README.md"
    readme.write_text(README_TEXT, encoding="utf-8")

    hash_mismatches = [u for u in uncomputable if "HASH MISMATCH" in u]

    # ---- console digest ----
    print("=" * 72)
    print("PROVENANCE LEDGER DIGEST")
    print("=" * 72)
    print(f"causal artifacts discovered on disk: {len(cells)}")
    print(f"  in registered families (grid known):   {sum(1 for c in cells if c.registered)}")
    print(f"  in unregistered families (grid UNKNOWN): {sum(1 for c in cells if not c.registered)}")
    print(f"causal-null artifacts on disk: {len(noncausal)}")
    print(f"ledger rows (per-condition cells): {len(ledger_rows)}")
    print(f"summary rows (artifact x arm x real/control x sign): {len(summary_rows)}")
    print(f"written: {ledger_path}")
    print(f"written: {summary_path}")
    print(f"written: {readme}")
    print()
    if unmapped_families:
        print(f"-- UNMAPPED GRID FAMILIES ({len(unmapped_families)}) : OPERATOR DECISION REQUIRED --")
        print("   These causal artifacts are on disk and are ledgered, but no alpha target")
        print("   grid is declared for them in FAMILY_REGISTRY. Their on_target_grid_DERIVED")
        print("   and grid_target_hit_DERIVED columns read GRID_UNMAPPED. They are NOT")
        print("   defaulted to wide or narrow. This run exits non-zero until an operator who")
        print("   knows what each run was calibrated against adds the entries.")
        for name in sorted(unmapped_families):
            print(f"   UNMAPPED: out/{name}  ({unmapped_families[name]} causal artifact(s))")
        print()
    print("-- norm-reference artifacts (no causal cells, norm tables only) --")
    for line in norm_ref_notes:
        print(" ", line)
    print()
    void_rows = [r for r in ledger_rows if r["mass_column_status_DERIVED"] != MASS_OK]
    if void_rows:
        void_paths = sorted({r["artifact_path"] for r in void_rows})
        print(f"-- VOID MASS COLUMN ({len(void_rows)} rows over {len(void_paths)} artifacts) --")
        print(f"   reason: {VOID_MASS_REASON} (on_label_mass reads a hard 0.0, not a measurement)")
        print("   these rows are kept, their gate reads " + GATE_VOID + ", the artifacts are NOT deleted")
        for p in void_paths:
            print("   VOID_MASS:", p)
        for p in sorted(VOID_MASS_ARTIFACTS - set(void_paths)):
            print("   VOID_MASS (no causal cells, digest note only):", p)
        print()
    if failures:
        print(f"-- ROW-COUNT / INTEGRITY FAILURES ({len(failures)}) --")
        for line in failures:
            print("  FAIL:", line)
    else:
        print("-- no row-count failures: every condition cell matched its expected row count --")
    print()
    if nonstandard_base_n:
        print(f"-- NON-STANDARD base_rows, not fatal ({len(nonstandard_base_n)}) --")
        for line in nonstandard_base_n:
            print("  NOTE:", line)
        print()
    if multisource:
        print(f"-- AMBIGUOUS SELECTOR TUPLES ({len(multisource)}) --")
        print("   (model, layer, arm, real_or_control, alpha_sign) tuples now served by more")
        print("   than one artifact. A consumer selecting on those five columns alone will")
        print("   mix runs. Add an artifact_path or family filter there.")
        for key_t in sorted(multisource, key=lambda t: tuple(str(x) for x in t))[:20]:
            print(f"   MULTISOURCE: {key_t} <- {len(multisource[key_t])} artifacts")
        if len(multisource) > 20:
            print(f"   ... and {len(multisource) - 20} more, see selector_tuple_multisource_DERIVED in ledger.csv")
        print()
    if missing_norms:
        print(f"-- NORM_ABSENT cells ({len(missing_norms)}) --")
        for line in missing_norms[:20]:
            print("  NORM_ABSENT:", line)
        if len(missing_norms) > 20:
            print(f"  ... and {len(missing_norms) - 20} more")
    else:
        print("-- no missing norms: every cell resolved a stored L2 norm --")
    print()
    if unreadable_files:
        print(f"-- FILES UNDER out/ THAT ARE NOT READABLE JSON ({len(unreadable_files)}) --")
        print("   loud but not fatal: a file being written by another process looks the")
        print("   same as a truncated one from here. Re-run before trusting a clean exit.")
        for line in unreadable_files:
            print("  UNREADABLE:", line)
        print()
    if uncomputable:
        print(f"-- artifacts skipped / uncomputable ({len(uncomputable)}) --")
        for line in uncomputable:
            print("  SKIP:", line)
    print()
    print("-- summary table --")
    for row in summary_rows:
        print(
            f"  {row['artifact_path']:55s} {row['arm']:12s} {row['real_or_control']:9s} "
            f"{row['alpha_sign']:8s} onset={row['collapse_onset_effective_dose_DERIVED']!s:>10} "
            f"max_dose={row['max_readable_effective_dose_DERIVED']!s:>10} "
            f"max_letter_share={row['max_readable_letter_share_DERIVED']!s:>8} "
            f"excluded_for_mass={row['n_cells_excluded_for_mass_DERIVED']}"
        )

    print()
    print("=" * 72)
    print("EXIT")
    print("=" * 72)
    print(f"  row-count / integrity failures : {len(failures)}")
    print(f"  hash mismatches                : {len(hash_mismatches)}")
    print(f"  unmapped grid families         : {len(unmapped_families)}")
    print("  (legitimately absent files and causal-null sanity runs are NOT fatal)")
    exit_code = 1 if (failures or hash_mismatches or unmapped_families) else 0
    print(f"  exit code                      : {exit_code}")

    return exit_code


README_TEXT = """# Provenance ledger, index-binding paper

Generated by `tools/provenance_ledger.py`. Every number in `ledger.csv` and
`summary.csv` comes straight out of an artifact loaded with
`idxbind.artifacts.load_artifact`, which recomputes and checks the payload
hash before any number leaves the file. If a hash does not match, the script
refuses to read that artifact, reports it as skipped, and now also exits
non-zero. It does not report any number from it.

## Which artifacts are in here (disk discovery, 2026-08-25)

The set of artifacts walked is FOUND ON DISK, not hand typed. The script walks
`out/**/*.json`, keeps every file that loads as an artifact envelope and whose
`payload["causal"]` is not null, and ledgers all of them. An earlier version
returned a hand-typed list of 31 paths, and 19 causal artifacts on disk were
silently absent from the ledger as a result. A new run directory now appears in
the ledger the next time this script runs, with no edit to this file.

## Alpha target grids are declared, never inferred

Discovery finds artifacts. It does not know what alpha grid a run was
calibrated against. `FAMILY_REGISTRY` in the script maps an `out/<dir>` to its
grid, and only an operator who knows the calibration may add an entry.

A family with no entry is still ledgered, but:

- `on_target_grid_DERIVED` and `grid_family_DERIVED` read `GRID_UNMAPPED`;
- `grid_target_hit_DERIVED` is empty;
- `family_registered_DERIVED` is False;
- the run prints an `UNMAPPED GRID FAMILIES` block and exits non-zero.

`GRID_UNMAPPED` is not `False`. False would be a claim that the dose missed a
target, and there is no declared target for it to have missed.

## STORED vs DERIVED

Every column name ends in one of two tags.

- STORED: read directly out of the artifact payload with no arithmetic.
  Examples: alpha, model, layer, n_rows, mean_on_label_mass, flip_rate.
- DERIVED: computed by this script from STORED values, by a fixed formula
  written in this file. Examples: effective dose, relative depth, letter
  share, accuracy, the gate, and the summary table's collapse onset.

A number with no tag does not exist in this ledger. Anything a paper draft
wants to cite should trace to one named column here.

## Row-count check

The registered paper families are 72 rows per condition cell: 36 items scored
in both label orders, declared in the script as `DECLARED_ROWS`.
`expected_rows_source_DERIVED` reads `DECLARED_72` for those. A family with no
declared count is checked against its own artifact's `base_rows` length
instead, and `expected_rows_source_DERIVED` reads
`ARTIFACT_BASE_ROWS_<n>`; asserting 72 over a run that was never a 36 by 2
design would manufacture a failure rather than find one. A run whose
`base_rows` is not 72 is reported under `NON-STANDARD base_rows`, which is
loud but not fatal.

`row_count_check_DERIVED` says OK when the cell matches its expectation.
`FAIL_POOLED_2X` means the cell holds exactly twice the expected rows, which
is the signature of two direction sets pooled into one condition, and every
number in that row is an artifact of the pooling bug, not a measurement. Any
such row is also printed as a FAIL and the script exits non-zero.

## Effective dose

`effective_dose_DERIVED = abs(alpha) * norm_used`, where `norm_used` is the
arm's stored L2 direction norm at that layer, taken from the artifact's own
`directions_l2` table. The C4_random control's dose uses the same norm as
the paired real arm, because `run_contrastive.py`'s
`matched_random_direction` constructs the control at the real direction's
norm by construction (equal magnitude, random direction). This is read
from the code path that generated the artifact, not assumed. If a norm is
missing for an (arm, layer) pair, `norm_used_STORED` and
`effective_dose_DERIVED` both read `NORM_ABSENT` rather than being
interpolated or guessed.

## On-grid vs off-grid dose

Several artifacts (the collapse sweeps, E2, E11) inject two arms with one
shared alpha list per file. Each arm's own target-grid alphas are chosen to
hit round doses for THAT arm's norm; the other arm's grid alphas, applied
with the same alpha value but a different norm, land off-grid for it. The
target grids used here:

- wide grid (soln-demo, E9, E10): 6, 12, 25, 40, 60, 100, 150
- narrow grid (collapse runs, E2, E11): 12, 25, 40, 60, 100

`on_target_grid_DERIVED` is true if the row's own effective dose lands
within 2% relative of one of its family's grid targets;
`grid_target_hit_DERIVED` names which target it hit. False means the dose
was calibrated for the OTHER arm sharing the alpha list, not for this one.
`GRID_UNMAPPED` means the family has no declared grid at all.

## Gates (fixed order, do not vary)

1. `UNREADABLE` if `mean_on_label_mass < 0.90`. Below this the model is not
   reliably putting mass on the label tokens at all, so nothing downstream
   is trustworthy.
2. `CONSTANT_ANSWER` if the cell passed (1) and `letter_share >= 0.85`
   (`letter_share = max(Counter(chosen).values()) / n`). Accuracy under a
   near-constant answer is arithmetic (it just reflects the base rate of
   the constant letter across the 72 balanced-order rows), not a
   measurement of anything the injection did.
3. `TASK_INVERSION` if the cell passed (1), is not (2), and
   `accuracy <= 0.25` (`accuracy = mean(chosen == gt_label)`).
4. `READABLE_OK` otherwise: readable, not answering one letter constantly,
   and not below-chance.

Positive and negative alpha are always reported as separate cells/rows,
never pooled, because the two directions of injection are not
interchangeable. An alpha of exactly 0.0 reads `zero` in
`alpha_sign_DERIVED` rather than being filed under `negative`.

## Void mass column

Four artifacts written on 2026-08-24 (`out/idefics3-partA-2026-08-24`,
`out/idefics3-collapse-2026-08-24/L18` and `/L20`, and
`out/idefics3-normcheck-2026-08-24`) were produced under a label-token bug
that makes their `on_label_mass` field read a hard 0.0. That column is VOID
for them: it is not a measurement, and the mass gate cannot be applied to it.
Those rows carry `mass_column_status_DERIVED = VOID_LABEL_TOKEN_BUG_2026-08-24`
and `gate_DERIVED = VOID_MASS_COLUMN`, so the 0.0 is never read as a real
`UNREADABLE` verdict. The artifacts are kept, not deleted; the bug is written
up separately.

## Ambiguous selector tuples

`selector_tuple_multisource_DERIVED` is True when the row's
(model, layer, arm, real_or_control, alpha_sign) tuple is served by more than
one artifact. Downstream code that selects rows on those five columns alone,
with no artifact or family filter, will mix runs on such a tuple. The digest
lists the affected tuples.

## Norm-only reference artifacts

Artifacts run with `causal: null` that still carry a `directions_l2` norm
table across many layers are discovered the same way and listed in the console
digest and in this README for completeness, not as rows in `ledger.csv`, since
there is no per-condition number to report from them.

## Summary table (`summary.csv`)

One row per (artifact, arm, real_or_control, alpha_sign). Columns:

- `collapse_onset_effective_dose_DERIVED`: the smallest effective dose,
  among READABLE cells (gates 3 or 4 above, i.e. mass passed), at which the
  cell is CONSTANT_ANSWER (letter_share >= 0.85). `none` if no such cell
  exists in this group.
- `max_readable_effective_dose_DERIVED`: the largest effective dose among
  cells that passed the mass gate (readable), regardless of which of the
  three sub-gates they landed in.
- `max_readable_letter_share_DERIVED` / `..._dose_DERIVED`: the highest
  letter share seen among readable cells, and the dose at which it
  occurred.
- `n_cells_excluded_for_mass_DERIVED`: how many cells in this group were
  UNREADABLE (mass < 0.90) and therefore excluded from every other summary
  statistic above.
- `n_cells_void_mass_DERIVED`: how many cells in this group had a VOID mass
  column and were therefore excluded for a different reason: not a failed
  gate, an unusable field.

The grouping key includes `real_or_control` (real vs C4_random) even though
the task description names the group as (artifact, arm, sign): collapsing
real and control into one row would silently average a signal condition
with its matched-random control, which is exactly the kind of table this
ledger exists to prevent. Both are present in `summary.csv`, clearly
labelled, so anyone reading it sees the two groups separately.

## Exit code

`0` only when there are no row-count or integrity failures, no hash
mismatches, and no unmapped grid families. A hash mismatch used to be
appended to the `uncomputable` list, printed, and then ignored by the return
statement, so a corrupted artifact exited 0. It no longer does. Legitimately
absent files and causal-null sanity runs share that same `uncomputable` list
and are still non-fatal, which is why the hash mismatches are filtered out of
it by name rather than the whole list being made fatal.
"""


if __name__ == "__main__":
    raise SystemExit(main())
