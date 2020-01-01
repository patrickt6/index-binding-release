"""Re-derive every reported number from the artifacts. Nothing is trusted.

    python verify_numbers.py out/partA/<name>/part_a.json ...

This exists because the recurring defect class here is prose citing
numbers that no artifact holds. The checker RE-DERIVES rather than compares: it
recomputes each summary statistic from the per-cell rows in the same file and asserts
the stored value matches. A stored summary that was hand-edited, or computed by a
function that has since changed, fails here.

Exit code 0 means every check passed. Any failure exits 1 and prints the check.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from idxbind.artifacts import load_artifact
from idxbind.engine import flip_summary
from idxbind.stats import bootstrap_ci, fisher_exact_2x2

TOLERANCE = 1e-9


class Checker:
    def __init__(self) -> None:
        self.passed = 0
        self.failures: List[str] = []

    def check(self, name: str, got: Any, want: Any, tolerance: float = TOLERANCE) -> None:
        ok = False
        if got is None and want is None:
            ok = True
        elif isinstance(got, (int, float)) and isinstance(want, (int, float)):
            ok = abs(float(got) - float(want)) <= tolerance
        else:
            ok = got == want
        if ok:
            self.passed += 1
        else:
            self.failures.append(f"{name}: stored {want!r}, re-derived {got!r}")

    def report(self) -> int:
        print(f"checks passed: {self.passed}")
        if self.failures:
            print(f"checks FAILED: {len(self.failures)}")
            for failure in self.failures:
                print("  " + failure)
            return 1
        print("checks failed: 0")
        return 0


def rate(rows: Sequence[Dict[str, Any]], key: str) -> Optional[float]:
    subset = [row for row in rows if row.get(key) is not None]
    return (sum(1 for row in subset if row[key]) / len(subset)) if subset else None


def verify_part_a(payload: Dict[str, Any], checker: Checker) -> None:
    """Re-derive the Part A verdict from its stored item accuracies.

    This function is written assuming the Part A artifact carries no ``rows`` key;
    its cells live in a sibling ``cells.jsonl`` instead, and the artifact itself
    carries the item-level accuracies that the confidence interval is built on. If a
    ``rows`` key is ever present, the checks below would silently apply to nothing
    while the run still exited 0, so that case is rejected explicitly rather than
    letting its checks be skipped in silence.
    """
    rows = payload.get("rows")
    if rows is not None:
        checker.failures.append(
            "part A artifact carries a 'rows' key, which verify_part_a was written "
            "assuming it does not. Update the verifier rather than letting its checks "
            "be skipped in silence."
        )
        return
    if rows is None:
        item_accuracies = payload["item_accuracies"]
        checker.check(
            "part A accuracy from item accuracies",
            sum(item_accuracies) / len(item_accuracies),
            payload["verdict"]["accuracy"],
            tolerance=1e-9,
        )
        interval = payload["verdict"]["accuracy_ci"]
        if interval:
            redone = bootstrap_ci(
                item_accuracies,
                n_resamples=interval["n_resamples"],
                alpha=interval["alpha"],
                seed=interval["seed"],
                method="bca",
            )
            checker.check("part A CI low", redone.low, interval["low"], 1e-9)
            checker.check("part A CI high", redone.high, interval["high"], 1e-9)
            checker.check("part A CI point", redone.point, interval["point"], 1e-9)
        checker.check(
            "part A n_items",
            len(item_accuracies),
            payload["verdict"]["n_items"],
        )


def verify_part_a_cells(payload: Dict[str, Any], cells: List[Dict[str, Any]], checker: Checker) -> None:
    checker.check("part A n_cells", len(cells), payload["verdict"]["n_cells"])
    checker.check(
        "part A accuracy",
        sum(1 for row in cells if row["correct"]) / len(cells),
        payload["verdict"]["accuracy"],
    )
    for slot in (0, 1):
        subset = [row for row in cells if row["gt_slot"] == slot]
        checker.check(
            f"part A accuracy gt slot {slot}",
            rate(subset, "correct"),
            payload["accuracy_by_gt_slot"][f"slot{slot}"],
        )
    checker.check(
        "part A answers-first rate",
        sum(1 for row in cells if row["chosen_slot"] == 0) / len(cells),
        payload["answers_first_rate"],
    )
    checker.check(
        "part A tie fraction",
        sum(1 for row in cells if row["is_tie"]) / len(cells),
        payload["tie_fraction"],
    )
    checker.check(
        "part A near tie fraction",
        sum(1 for row in cells if row["near_tie"]) / len(cells),
        payload["near_tie_fraction"],
    )
    checker.check(
        "part A near tie is re-derivable from the stored margins",
        sum(1 for row in cells if abs(row["margin"]) <= 0.125) / len(cells),
        payload["near_tie_fraction"],
    )
    histogram = dict(Counter(row["chosen_label"] for row in cells))
    checker.check("part A letter histogram", histogram, payload["letter_histogram"])
    for legend, stored in payload["by_legend"].items():
        subset = [row for row in cells if row["legend_id"] == legend]
        checker.check(f"part A {legend} n", len(subset), stored["n_cells"])
        checker.check(f"part A {legend} accuracy", rate(subset, "correct"), stored["accuracy"])


def verify_analysis(analysis: Dict[str, Any], part_b: Dict[str, Any], checker: Checker) -> None:
    """Re-derive the analysis tables and confidence intervals from Part B rows.

    The confidence intervals are re-derived over items from the same cells rather
    than compared to themselves: the bootstrap is seeded, so recomputing it from the
    raw per-item rows is a genuine independent recomputation, not a trivial
    self-comparison.
    """
    import analyse as analyse_mod
    from idxbind.engine import preference_shift_summary, presence_summary

    rows = part_b["rows"]
    seed = 20260816

    if "near_tie_fraction" in analysis:
        redone = analyse_mod.near_tie_fraction(rows)
        for field in ("n", "near_tie_fraction", "exact_tie_fraction"):
            checker.check(
                f"analysis near tie {field}",
                redone.get(field),
                analysis["near_tie_fraction"].get(field),
            )

    presence_table = analysis["tables"].get("presence")
    if presence_table:
        redone_presence = presence_summary(
            [row for row in rows if row.get("condition") == "presence"]
        )
        for field in (
            "n_present_trials",
            "n_absent_trials",
            "clean_accuracy_present_and_absent",
            "content_patch_change_rate",
            "swap_change_rate",
            "status",
        ):
            checker.check(
                f"presence pooled {field}",
                redone_presence.get(field),
                presence_table["pooled"].get(field),
            )

    for condition, table in analysis["tables"].items():
        if condition in ("presence", "mrope"):
            continue
        if condition.startswith("filler"):
            for k_key, sub in table.items():
                k = int(k_key[1:])
                for cell, stored in sub.items():
                    subset = _cells_for(rows, condition, cell, filler_k=k)
                    checker.check(
                        f"{condition} {k_key} {cell} flip rate",
                        flip_summary(subset).flip_rate,
                        stored["flip_rate"],
                    )
            continue
        for cell, stored in table.items():
            subset = _cells_for(rows, condition, cell)
            if "flip_rate" in stored:
                summary = flip_summary(subset)
                checker.check(
                    f"{condition} {cell} n_scored", summary.n_scored, stored["n_scored"]
                )
                checker.check(
                    f"{condition} {cell} flip rate", summary.flip_rate, stored["flip_rate"]
                )
            elif "choice_change_rate" in stored:
                redone = preference_shift_summary(subset, stored["confidence_floor"])
                for field in (
                    "n_cells",
                    "mean_signed_shift",
                    "n_confident",
                    "n_choice_changed",
                    "choice_change_rate",
                ):
                    checker.check(
                        f"{condition} {cell} {field}", redone.get(field), stored.get(field)
                    )
            else:
                checker.failures.append(
                    f"{condition} {cell}: this table cell carries neither a flip_rate nor "
                    "a choice_change_rate, so no verifier in this script knows how to "
                    "re-derive it. Refusing to treat an unrecognised schema as a pass. "
                    f"Keys present: {sorted(stored)}"
                )

    for cell, entry in analysis.get("comparisons", {}).items():
        index_cells = _cells_for(rows, "index", cell)
        index_summary = flip_summary(index_cells)
        checker.check(f"comparison {cell} index rate", index_summary.flip_rate,
                      entry["index_flip_rate"])
        for control in ("random", "sham"):
            if f"{control}_flip_rate" not in entry:
                continue
            control_summary = flip_summary(_cells_for(rows, control, cell))
            checker.check(f"comparison {cell} {control} rate",
                          control_summary.flip_rate, entry[f"{control}_flip_rate"])
            checker.check(
                f"comparison {cell} fisher vs {control}",
                fisher_exact_2x2(
                    index_summary.n_flipped,
                    index_summary.n_scored - index_summary.n_flipped,
                    control_summary.n_flipped,
                    control_summary.n_scored - control_summary.n_flipped,
                ),
                entry[f"fisher_p_vs_{control}"],
                tolerance=1e-12,
            )
        if entry.get("fraction_of_content_ceiling") is not None:
            ceiling = entry["content_ceiling_flip_rate"]
            checker.check(
                f"comparison {cell} ceiling fraction",
                index_summary.flip_rate / ceiling,
                entry["fraction_of_content_ceiling"],
            )
        index_by_item = analyse_mod.item_flip_rates(rows, "index", cell)
        checker.check(
            f"comparison {cell} n_items",
            len(index_by_item),
            entry.get("index_n_items"),
        )
        redone_ci = analyse_mod.interval(list(index_by_item.values()), seed)
        stored_ci = entry.get("index_flip_ci_over_items")
        if stored_ci is None or redone_ci is None:
            checker.check(f"comparison {cell} index CI presence", redone_ci, stored_ci)
        else:
            for bound in ("low", "high", "point", "n_items"):
                checker.check(
                    f"comparison {cell} index CI {bound}",
                    redone_ci[bound],
                    stored_ci[bound],
                )
        for control in ("random", "sham"):
            key = f"index_minus_{control}_ci_over_items"
            if key not in entry:
                continue
            control_by_item = analyse_mod.item_flip_rates(rows, control, cell)
            differences = analyse_mod.paired_difference(index_by_item, control_by_item)
            redone = analyse_mod.interval(differences, seed)
            stored = entry[key]
            if stored is None or redone is None:
                checker.check(f"comparison {cell} {control} CI presence", redone, stored)
                continue
            for bound in ("low", "high", "point"):
                checker.check(
                    f"comparison {cell} index minus {control} CI {bound}",
                    redone[bound],
                    stored[bound],
                )

    hint = analysis.get("auto_verdict_hint", {})
    if isinstance(hint, dict) and hint.get("best_cell"):
        selection, estimation = analyse_mod.split_items(analyse_mod.item_ids(rows))
        checker.check(
            "verdict n_selection_items", len(selection), hint.get("n_selection_items")
        )
        checker.check(
            "verdict n_estimation_items", len(estimation), hint.get("n_estimation_items")
        )
        values = analyse_mod.item_flip_rates(
            rows, "index", hint["best_cell"], only_items=estimation
        )
        checker.check(
            "verdict estimation-half flip rate",
            (sum(values.values()) / len(values)) if values else None,
            hint.get("estimation_half_flip_rate"),
        )
        best_selection = analyse_mod.item_flip_rates(
            rows, "index", hint["best_cell"], only_items=selection
        )
        checker.check(
            "verdict selection-half flip rate at the chosen cell",
            (sum(best_selection.values()) / len(best_selection)) if best_selection else None,
            hint.get("selection_half_flip_rate_at_best_cell"),
        )


def _resolve_declared_source(source_path: str, analysis_path: Path) -> Optional[Path]:
    """Locate one ``merged_sources`` entry by its FULL relative path.

    The entry is tried as given, relative to the working directory, and then joined
    onto the analysis file's own directory and each of that directory's parents. The
    whole relative path has to match at one of those roots.

    Resolution by file name alone is deliberately NOT attempted. The shards of a
    merged run share the name ``part_b.json``, so a name-only match collapses two
    distinct shards onto one file, and the verifier then re-derives every count at
    exactly double and reports plausible wrong numbers instead of raising. Returning
    ``None`` here makes an unresolvable entry a loud failure at the call site.
    """
    candidate = Path(source_path)
    if candidate.is_absolute():
        return candidate if candidate.exists() else None
    if candidate.exists():
        return candidate
    for ancestor in [analysis_path.parent, *analysis_path.parent.parents]:
        probe = ancestor / candidate
        if probe.exists():
            return probe
    return None


def _cells_for(
    rows: Sequence[Dict[str, Any]], condition: str, cell: str, filler_k: Optional[int] = None
) -> List[Dict[str, Any]]:
    layer_part, alpha_part = cell.split("|")
    layer = layer_part[1:]
    alpha = alpha_part[1:]
    out = []
    for row in rows:
        if row.get("condition") != condition:
            continue
        if str(row.get("layer")) != layer or str(row.get("alpha")) != alpha:
            continue
        if filler_k is not None and row.get("filler_k") != filler_k:
            continue
        out.append(row)
    return out


def verify_part_c(payload: Dict[str, Any], checker: Checker) -> None:
    records = payload["records"]
    clean = [r for r in records if r["arm"] == "clean"]
    checker.check("part C n_items", len(clean), payload["n_items"])
    summary = payload["summary"]
    checker.check("part C binding clean accuracy", rate(clean, "binding_clean_correct"),
                  summary["binding_clean_accuracy"])
    checker.check("part C index probe accuracy", rate(clean, "probe_clean_correct"),
                  summary["index_probe_clean_accuracy"])
    checker.check("part C binding other rate", rate(clean, "binding_clean_is_other"),
                  summary["binding_clean_other_rate"])
    for key, stored in payload["per_cell"].items():
        arm, layer_part, alpha_part = key.split("|")
        layer, alpha = layer_part[1:], alpha_part[1:]
        group = [
            r for r in records
            if r["arm"] == arm and str(r["layer"]) == layer and str(r["alpha"]) == alpha
        ]
        checker.check(f"part C {key} n", len(group), stored["n"])
        eligible = [r for r in group if r["probe_clean_correct"]]
        checker.check(f"part C {key} probe flip rate", rate(eligible, "probe_flipped"),
                      stored["probe_flip_rate"])
        checker.check(f"part C {key} binding other rate",
                      rate(group, "binding_patched_is_other"),
                      stored["binding_other_rate"])


def verify_part_d(payload: Dict[str, Any], checker: Checker) -> None:
    rows = payload["rows"]
    checker.check("part D n_rows", len(rows), payload["n_rows"])
    for key, stored in payload["destination_histograms"].items():
        layer_part, alpha_part = key.split("|")
        layer, alpha = int(layer_part[1:]), float(alpha_part[1:])
        subset = [
            r for r in rows
            if r["layer"] == layer and r["alpha"] == alpha
            and r["gt_slot"] == 0 and r["clean_slot"] == 0
        ]
        checker.check(f"part D {key} n_eligible", len(subset), stored["n_eligible"])
        histogram = {str(k): v for k, v in Counter(r["patched_slot"] for r in subset).items()}
        stored_histogram = {str(k): v for k, v in stored["destination_histogram"].items()}
        checker.check(f"part D {key} histogram", histogram, stored_histogram)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Load each artifact, verify its hash, and re-derive its reported numbers.

    Dispatch onto a verifier is done on the payload's own declared shape, not on the
    file name: an analysis written to a differently named file is still an analysis,
    and skipping it because of its name is exactly how an unverified number would
    reach prose. Similarly, when an analysis declares ``merged_sources``, numbers are
    re-derived from those declared sources rather than from whatever files happen to
    sit beside it on disk, because a merged analysis that quietly dropped a source
    would otherwise verify against only a subset of its own rows.
    """
    ap = argparse.ArgumentParser(description="re-derive every reported number")
    ap.add_argument("artifacts", nargs="+")
    args = ap.parse_args(argv)
    checker = Checker()
    analyses: List[Tuple[Path, Dict[str, Any]]] = []
    part_bs: Dict[str, Dict[str, Any]] = {}

    for raw in args.artifacts:
        path = Path(raw)
        document = load_artifact(path)
        checker.passed += 1
        payload = document["payload"]
        if payload.get("human_signed") is not False:
            checker.failures.append(f"{path}: human_signed is not False")
        else:
            checker.passed += 1
        name = path.name
        if "tables" in payload and payload.get("part") == "B":
            analyses.append((path, payload))
        elif name == "part_a.json":
            verify_part_a(payload, checker)
            cells_path = path.with_name("cells.jsonl")
            if cells_path.exists():
                import json

                cells = [json.loads(line) for line in
                         cells_path.read_text(encoding="utf-8").splitlines() if line.strip()]
                verify_part_a_cells(payload, cells, checker)
        elif name == "part_b.json" or "rows" in payload and payload.get("part") == "B":
            part_bs[str(path.parent)] = payload
        elif name == "part_c.json" or payload.get("part") == "C":
            verify_part_c(payload, checker)
        elif name == "part_d.json" or payload.get("part") == "D":
            verify_part_d(payload, checker)
        else:
            print(f"note: {path} has no verifier and was only hash checked")

    for path, analysis in analyses:
        declared = analysis.get("merged_sources")
        if declared:
            rows: List[Dict[str, Any]] = []
            missing = []
            resolved: List[Tuple[str, Path]] = []
            for source_path in declared:
                candidate = _resolve_declared_source(source_path, path)
                if candidate is None:
                    missing.append(source_path)
                    continue
                resolved.append((source_path, candidate))
            if missing:
                checker.failures.append(
                    f"{path}: declared sources not found on disk: {missing}. Each entry "
                    "is resolved by its FULL relative path, against the working "
                    "directory and then against each parent of the analysis file. It is "
                    "never resolved by file name alone. Re-run from the experiment "
                    "directory, or supply the missing shard."
                )
                continue
            seen: Dict[Path, str] = {}
            collisions = []
            for source_path, candidate in resolved:
                key = candidate.resolve()
                if key in seen:
                    collisions.append(f"{seen[key]!r} and {source_path!r} both -> {key}")
                else:
                    seen[key] = source_path
            if collisions:
                checker.failures.append(
                    f"{path}: two declared sources resolved to the SAME file: "
                    f"{collisions}. Refusing to continue. Merging a shard with itself "
                    "would double every re-derived count and report confident wrong "
                    "numbers rather than an error."
                )
                continue
            for _source_path, candidate in resolved:
                rows.extend(load_artifact(candidate)["payload"]["rows"])
                checker.passed += 1
            verify_analysis(analysis, {"rows": rows}, checker)
            continue
        source = part_bs.get(str(path.parent))
        if source is None:
            checker.failures.append(
                f"{path}: no part_b.json was supplied from the same directory and it "
                "declares no merged_sources, so its tables could not be re-derived"
            )
            continue
        verify_analysis(analysis, source, checker)

    return checker.report()


if __name__ == "__main__":
    sys.exit(main())
