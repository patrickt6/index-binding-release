"""Turn Part B rows into the per-condition table, and nothing else.

Two rules this file exists to enforce.

* THE AUTO VERDICT IS A HINT, NEVER THE ANSWER. Every function here emits the full
  per-condition table alongside any label it computes, and the label is written into
  a field called ``auto_verdict_hint``. That verdict has been wrong or misleading
  before, so it must never be trusted without reading the per-condition table.
* EFFECT SIZE, NOT ONLY SIGNIFICANCE. Every index cell is reported as a FRACTION OF
  THE CONTENT-PATCH CEILING at the same layer, because a flip rate that is real but
  small relative to what overwriting the pixels' activations achieves is a different
  and weaker claim than one that saturates. 2603.22278 reports that content
  independent binding in the backbone can be causally secondary to a signal inherited
  from the vision encoder, which is exactly the case a bare significance test hides.

The pass/qualified thresholds below (``PASS_FLIP``, ``PASS_MARGIN_OVER_CONTROL``,
``QUALIFIED_FLIP``, ``QUALIFIED_MARGIN_OVER_CONTROL``, ``CEILING_FRACTION_FLOOR``)
were fixed in the run protocol before any real run, and are applied to the lower
bound of a bootstrap interval rather than to a point estimate.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from idxbind.artifacts import load_artifact, write_artifact
from idxbind.engine import flip_summary, preference_shift_summary, presence_summary
from idxbind.stats import bootstrap_ci, fisher_exact_2x2

PASS_FLIP = 0.50
PASS_MARGIN_OVER_CONTROL = 0.35
QUALIFIED_FLIP = 0.25
QUALIFIED_MARGIN_OVER_CONTROL = 0.15
CEILING_FRACTION_FLOOR = 0.50
BOOTSTRAP_RESAMPLES = 10000
BOOTSTRAP_ALPHA = 0.05


def item_ids(rows: Sequence[Dict[str, Any]], condition: str = "index") -> List[str]:
    """The sorted unique item ids that carry rows of ``condition``."""
    return sorted({row["item_id"] for row in rows if row.get("condition") == condition})


def split_items(ids: Sequence[str]) -> Tuple[List[str], List[str]]:
    """The pre-registered SELECTION and ESTIMATION halves of the test items.

    Selection takes the even positions of the sorted id list and estimation the odd
    ones. Sorted ids are content free, the interleave keeps the two halves the same
    size to within one item, and the rule is fixed here rather than drawn, so it can
    be reproduced from the artifact and cannot be re-rolled after a number is seen.

    This exists because the Part B verdict is otherwise a maximum over roughly 42
    grid cells chosen and estimated on the same items. The maximum of 42 noisy rates
    at this sample size overshoots substantially, and a reviewer calls that selection
    on the maximum. Choosing the cell on one half and reporting it on the other costs
    no extra forwards, because the forwards are spent on every cell either way.
    """
    ordered = list(ids)
    return ordered[0::2], ordered[1::2]


def item_flip_rates(
    rows: Sequence[Dict[str, Any]],
    condition: str,
    cell: str,
    only_items: Optional[Sequence[str]] = None,
) -> Dict[str, float]:
    """Per-item flip rate at one cell. THE RESAMPLING UNIT IS THE ITEM.

    Cells within an item are dependent, with a measured design effect near 4.5 on
    these stimuli, so an interval computed over cells is far too narrow to be
    trusted. Every interval in this file is built from the values this function
    returns.

    An item with no scored cells at this condition and cell, that is an item the model
    got wrong on its clean run everywhere, contributes nothing and is absent from the
    result rather than counted as a zero.
    """
    keep = set(only_items) if only_items is not None else None
    layer_part, alpha_part = cell.split("|")
    layer, alpha = layer_part[1:], alpha_part[1:]
    per_item: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if row.get("condition") != condition:
            continue
        if str(row.get("layer")) != layer or str(row.get("alpha")) != alpha:
            continue
        if keep is not None and row["item_id"] not in keep:
            continue
        per_item[row["item_id"]].append(row)
    out: Dict[str, float] = {}
    for item_id, item_rows in per_item.items():
        summary = flip_summary(item_rows)
        if summary.flip_rate is not None:
            out[item_id] = summary.flip_rate
    return out


def interval(values: Sequence[float], seed: int) -> Optional[Dict[str, Any]]:
    """A BCa bootstrap over items, or None when there are too few items to have one.

    None is never read as "fine". Every consumer of this function treats a missing
    interval as a blocked verdict, because a point estimate with no sampling
    distribution is exactly how a confident number gets reported from noise.
    """
    values = list(values)
    if len(values) < 2:
        return None
    return bootstrap_ci(
        values,
        n_resamples=BOOTSTRAP_RESAMPLES,
        alpha=BOOTSTRAP_ALPHA,
        seed=seed,
        method="bca",
    ).as_dict()


def paired_difference(
    left: Dict[str, float], right: Dict[str, float]
) -> List[float]:
    """Per-item index-minus-control differences, over items present in BOTH."""
    return [left[item_id] - right[item_id] for item_id in sorted(set(left) & set(right))]


def cell_key(row: Dict[str, Any]) -> Tuple[Any, Any]:
    return (row.get("layer"), row.get("alpha"))


def group(rows: Iterable[Dict[str, Any]], condition: str) -> Dict[Tuple[Any, Any], List[Dict[str, Any]]]:
    out: Dict[Tuple[Any, Any], List[Dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if row.get("condition") == condition:
            out[cell_key(row)].append(row)
    return dict(out)


def flip_table(rows: Sequence[Dict[str, Any]], condition: str) -> Dict[str, Dict[str, Any]]:
    """Flip rate per (layer, alpha) cell, with the denominator rule applied."""
    table: Dict[str, Dict[str, Any]] = {}
    for key, cells in sorted(group(rows, condition).items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
        summary = flip_summary(cells)
        table[f"L{key[0]}|a{key[1]}"] = summary.as_dict()
    return table


def presence_table(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The specificity control, per cell and pooled, WITH its two failure legs.

    ``engine.presence_summary`` is the single implementation and it is what the unit
    tests drive too, so there is no parallel path. A cell whose ``status`` is
    UNINFORMATIVE has a probe that cannot be shown to read the pictures, and its null
    under the index swap must not be reported as the specificity control passing.
    """
    per_cell: Dict[str, Any] = {}
    for key, cells in sorted(
        group(rows, "presence").items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))
    ):
        per_cell[f"L{key[0]}|a{key[1]}"] = presence_summary(cells)
    all_presence = [row for row in rows if row.get("condition") == "presence"]
    return {
        "pooled": presence_summary(all_presence),
        "per_cell": per_cell,
        "reading": (
            "read pooled.status FIRST. UNINFORMATIVE means the probe was not shown to "
            "read the pictures at all, and a probe that reads nothing cannot show that "
            "the swap left content intact."
        ),
    }


def mrope_verdict(
    gate: Optional[Dict[str, Any]], rows: Sequence[Dict[str, Any]]
) -> Dict[str, Any]:
    """One of THREE explicit states for the M-RoPE gate. Null is not a state.

    This exists because the gate once ran on the real model, PASSED, and the merged
    analysis still reported ``mrope_gate: null`` with no verdict anywhere: the merge
    in ``main`` carried rows and conditions from the stage-2 artifact but never its
    ``mrope_gate`` field, and nothing downstream noticed the silence. The states:

    * HONOURED: the gate ran and both legs cleared. Band-swap rows are readable.
    * NOT HONOURED: the gate ran and a leg failed. Band-swap rows must not exist as
      RUN rows, and if they do the inconsistency is stated in the reason.
    * NOT RUN, with a reason: the gate was never executed (no mrope condition, stub
      run, or a driver-side MropeError). This is also the state when ``honoured`` is
      ``None``, meaning the driver recorded the gate itself as skipped.

    RUN rows alongside a missing gate is a pipeline defect, not a data state, so it
    raises instead of returning: silently classifying it would repeat the failure
    this function exists to prevent.
    """
    mrope_rows = [row for row in rows if row.get("condition") == "mrope"]
    run_rows = [row for row in mrope_rows if row.get("status") == "RUN"]
    if gate is None:
        if run_rows:
            raise SystemExit(
                f"{len(run_rows)} mrope rows have status RUN but the payload carries "
                "no mrope_gate record. The gate result exists in the artifact of the "
                "run that produced those rows; a merge dropped it. Re-run analyse "
                "with the artifact that holds the gate merged in, or fix the merge. "
                "Refusing to emit a verdict over gateless rows."
            )
        return {
            "state": "NOT RUN",
            "reason": (
                "no mrope condition ran in these rows and no gate record exists"
                if not mrope_rows
                else "every mrope row is NOT RUN and no gate record exists: "
                + str(mrope_rows[0].get("reason"))
            ),
        }
    honoured = gate.get("honoured")
    if honoured is True:
        return {
            "state": "HONOURED",
            "reason": (
                "both legs cleared: identity delta "
                f"{gate.get('identity_max_abs_logit_delta')} under tolerance "
                f"{gate.get('identity_tolerance')}, corruption delta "
                f"{gate.get('corrupted_max_abs_logit_delta')} over floor "
                f"{gate.get('corruption_floor')}"
            ),
            "n_run_rows": len(run_rows),
        }
    if honoured is False:
        reason = "; ".join(gate.get("reasons") or []) or "a gate leg failed"
        if run_rows:
            reason += (
                f". INCONSISTENT: {len(run_rows)} rows carry status RUN despite the "
                "failed gate; those rows must not be read as evidence."
            )
        return {"state": "NOT HONOURED", "reason": reason, "n_run_rows": len(run_rows)}
    return {
        "state": "NOT RUN",
        "reason": gate.get("skipped")
        or "the gate record carries no honoured field and no skip reason",
    }


def analyse(payload: Dict[str, Any], seed: int = 20260816) -> Dict[str, Any]:
    """Turn one Part B artifact's rows into the full per-condition table and verdict hint.

    For the ``ambiguous`` question there is no ground truth by construction, so the
    readout is the signed preference shift rather than a flip rate.
    """
    rows = payload["rows"]
    question = payload.get("question", "index")

    out: Dict[str, Any] = {
        "part": "B",
        "stage": payload.get("stage"),
        "question": question,
        "model": payload.get("model"),
        "split": payload.get("split"),
        "delta_provenance": payload.get("delta_provenance"),
        "delta_norms_by_layer": payload.get("delta_norms_by_layer"),
        "mrope_gate": payload.get("mrope_gate"),
        "mrope_gate_verdict": mrope_verdict(payload.get("mrope_gate"), rows),
        "tables": {},
        "note": (
            "Every rate here is re-derived from payload.rows by verify_numbers.py. "
            "No number in any prose may be reported unless it appears in this file."
        ),
    }

    if question == "ambiguous":
        for condition in ("index", "random", "sham"):
            per_cell: Dict[str, Any] = {}
            for key, cells in sorted(
                group(rows, condition).items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))
            ):
                per_cell[f"L{key[0]}|a{key[1]}"] = preference_shift_summary(
                    cells, payload.get("confidence_floor", 0.2)
                )
            out["tables"][condition] = per_cell
        out["auto_verdict_hint"] = (
            "identical-content condition. Read the signed mean shift per cell by hand "
            "and compare index against sham at the same cell; a shift that the sham "
            "also produces is not an index effect."
        )
        return out

    for condition in ("index", "random", "sham", "content"):
        if any(row.get("condition") == condition for row in rows):
            out["tables"][condition] = flip_table(rows, condition)
    for condition in ("filler_mid", "filler_pre"):
        cells = [row for row in rows if row.get("condition") == condition]
        if cells:
            by_k: Dict[str, Any] = {}
            for k in sorted({row["filler_k"] for row in cells}):
                subset = [row for row in cells if row["filler_k"] == k]
                by_k[f"k{k}"] = flip_table(subset, condition)
            out["tables"][condition] = by_k
    if any(row.get("condition") == "presence" for row in rows):
        out["tables"]["presence"] = presence_table(rows)
    mrope_rows = [row for row in rows if row.get("condition") == "mrope"]
    if mrope_rows:
        run_rows = [row for row in mrope_rows if row.get("status") == "RUN"]
        out["tables"]["mrope"] = {
            "n_rows": len(mrope_rows),
            "n_run": len(run_rows),
            "status": "RUN" if run_rows else "NOT RUN",
            "summary": flip_summary(run_rows).as_dict() if run_rows else None,
        }

    out["near_tie_fraction"] = near_tie_fraction(rows)
    out["comparisons"] = comparisons(out["tables"], rows, seed=seed)
    out["item_split"] = {
        "selection_items": split_items(item_ids(rows))[0],
        "estimation_items": split_items(item_ids(rows))[1],
        "rule": (
            "sorted unique index-condition item ids, even positions select the cell "
            "and odd positions estimate the effect at it"
        ),
    }
    out["auto_verdict_hint"] = verdict_hint(out["comparisons"], rows, seed=seed)
    out["verdict_warning"] = (
        "auto_verdict_hint is a HINT. Read the per-condition table by hand before "
        "writing anything. Script verdicts have been wrong or misleading before."
    )
    return out


def near_tie_fraction(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The bfloat16 grid gate, measured as the quantity its threshold is anchored to.

    The pre-registered 0.10 threshold comes from a finding that counted margins within
    TWO grid steps, that is ``abs(margin) <= 0.125``. An exact-equality tie is an
    order of magnitude rarer, so a gate judged against exact ties can never fire and
    would import a number from a finding it did not measure.
    """
    scored = [row for row in rows if row.get("clean_margin") is not None]
    if not scored:
        return {"n": 0, "near_tie_fraction": None, "exact_tie_fraction": None}
    near = sum(1 for row in scored if abs(row["clean_margin"]) <= 0.125)
    exact = sum(1 for row in scored if row["clean_margin"] == 0.0)
    return {
        "n": len(scored),
        "near_tie_fraction": near / len(scored),
        "exact_tie_fraction": exact / len(scored),
        "near_tie_margin": 0.125,
        "gate": (
            "the pre-registered 0.10 threshold is judged against near_tie_fraction, "
            "never against exact_tie_fraction"
        ),
    }


def comparisons(
    tables: Dict[str, Any], rows: Sequence[Dict[str, Any]], seed: int
) -> Dict[str, Any]:
    """Index against every control at the SAME cell, with intervals over ITEMS.

    Three things here are load bearing.

    * EVERY rate and every index-minus-control difference carries a BCa bootstrap
      interval resampled over items. Fisher is retained as a secondary line and is
      explicitly labelled cell level and therefore anticonservative, because cells
      within an item are dependent and a Fisher table built from them describes a
      study several times larger than the one that was run.
    * A MISSING OR ZERO CONTENT CEILING IS NOT A PASS. A flip rate of exactly 0.0 is
      falsy, and an earlier version of this function let that falsiness turn into a
      ``None`` fraction which the verdict then read as satisfying the ceiling
      requirement. That inverted the pre-specified rule, which says a layer whose
      content patch does not flip is UNINFORMATIVE. ``ceiling_status`` now carries
      three distinct values and only MEASURED can support a PASS.
    * The full table is reported for every cell. The verdict reads one cell, and which
      one is decided on a disjoint half of the items.
    """
    out: Dict[str, Any] = {}
    index_table = tables.get("index", {})
    for cell, summary in index_table.items():
        if summary["flip_rate"] is None:
            continue
        layer = cell.split("|")[0][1:]
        index_by_item = item_flip_rates(rows, "index", cell)
        entry: Dict[str, Any] = {
            "index_flip_rate": summary["flip_rate"],
            "index_n": summary["n_scored"],
            "index_n_items": len(index_by_item),
            "index_flip_rate_over_items": (
                sum(index_by_item.values()) / len(index_by_item) if index_by_item else None
            ),
            "index_flip_ci_over_items": interval(list(index_by_item.values()), seed),
        }
        for control in ("random", "sham"):
            control_summary = tables.get(control, {}).get(cell)
            if control_summary and control_summary["flip_rate"] is not None:
                control_by_item = item_flip_rates(rows, control, cell)
                differences = paired_difference(index_by_item, control_by_item)
                entry[f"{control}_flip_rate"] = control_summary["flip_rate"]
                entry[f"index_minus_{control}"] = (
                    summary["flip_rate"] - control_summary["flip_rate"]
                )
                entry[f"index_minus_{control}_n_items"] = len(differences)
                entry[f"index_minus_{control}_ci_over_items"] = interval(differences, seed)
                entry[f"fisher_p_vs_{control}"] = fisher_exact_2x2(
                    summary["n_flipped"],
                    summary["n_scored"] - summary["n_flipped"],
                    control_summary["n_flipped"],
                    control_summary["n_scored"] - control_summary["n_flipped"],
                )
        entry["fisher_note"] = (
            "the Fisher p values above are computed over CELLS, not items. Cells "
            "within an item are dependent, so they are anticonservative and are a "
            "secondary line only. The item-level intervals are the evidence."
        )
        content_summary = None
        for key, value in tables.get("content", {}).items():
            if key.split("|")[0][1:] == layer:
                content_summary = value
                break
        if content_summary is None:
            entry["content_ceiling_flip_rate"] = None
            entry["fraction_of_content_ceiling"] = None
            entry["ceiling_status"] = "NOT MEASURED AT THIS LAYER"
            entry["ceiling_note"] = (
                "no content condition exists at this layer, which is the normal state "
                "of a stage-1 artifact. The ceiling requirement is NOT satisfied by "
                "its absence and no PASS may be awarded here. Merge the stage-2 "
                "artifact, or read this cell as unverdicted."
            )
        elif content_summary["flip_rate"]:
            entry["content_ceiling_flip_rate"] = content_summary["flip_rate"]
            entry["fraction_of_content_ceiling"] = (
                summary["flip_rate"] / content_summary["flip_rate"]
            )
            entry["ceiling_status"] = "MEASURED"
        else:
            entry["content_ceiling_flip_rate"] = content_summary["flip_rate"]
            entry["fraction_of_content_ceiling"] = None
            entry["ceiling_status"] = "CONTENT PATCH DID NOT FLIP AT THIS LAYER"
            entry["ceiling_note"] = (
                "the content patch did not flip at this layer, so the image spans are "
                "not causally load bearing here and an index result at this layer is "
                "UNINFORMATIVE rather than positive or negative"
            )
        out[cell] = entry
    return out


def verdict_hint(
    comparisons_table: Dict[str, Any],
    rows: Sequence[Dict[str, Any]],
    seed: int,
) -> Dict[str, Any]:
    """SELECT the cell on one half of the items, ESTIMATE the effect on the other.

    The rule this replaces was "the best index flip rate at any cell", applied at the
    argmax over roughly 42 grid cells that were selected and estimated on the same
    items. That is selection on the maximum and it overshoots. Splitting the items
    costs nothing, because the forwards are spent on every cell regardless.

    The PASS and QUALIFIED thresholds are applied to the LOWER BOUND of the item-level
    interval, not to the point estimate, which is what Part A already does. A missing
    interval blocks the verdict rather than passing it.
    """
    selection, estimation = split_items(item_ids(rows))
    searched = sorted(comparisons_table)
    if not searched:
        return {"hint": "NO DATA"}
    if len(selection) < 1 or len(estimation) < 2:
        return {
            "hint": "UNVERDICTED",
            "reason": (
                f"{len(selection)} selection items and {len(estimation)} estimation "
                "items is not enough to split selection from estimation, and an "
                "interval needs at least two items. Report the full table and no "
                "verdict."
            ),
            "n_cells_searched": len(searched),
            "selection_items": selection,
            "estimation_items": estimation,
        }

    best_cell, best_selection_rate = None, -1.0
    selection_rates: Dict[str, Optional[float]] = {}
    for cell in searched:
        values = item_flip_rates(rows, "index", cell, only_items=selection)
        rate = sum(values.values()) / len(values) if values else None
        selection_rates[cell] = rate
        if rate is not None and rate > best_selection_rate:
            best_selection_rate, best_cell = rate, cell
    if best_cell is None:
        return {
            "hint": "UNVERDICTED",
            "reason": "no cell had a scoreable index rate on the selection half",
            "n_cells_searched": len(searched),
        }

    index_values = item_flip_rates(rows, "index", best_cell, only_items=estimation)
    flip_point = sum(index_values.values()) / len(index_values) if index_values else None
    flip_ci = interval(list(index_values.values()), seed)
    margins: Dict[str, Any] = {}
    lower_bounds: List[float] = []
    for control in ("random", "sham"):
        control_values = item_flip_rates(rows, control, best_cell, only_items=estimation)
        if not control_values:
            margins[control] = None
            continue
        differences = paired_difference(index_values, control_values)
        control_ci = interval(differences, seed)
        margins[control] = {
            "point": (sum(differences) / len(differences)) if differences else None,
            "ci_over_items": control_ci,
            "n_items": len(differences),
        }
        if control_ci is not None:
            lower_bounds.append(control_ci["low"])

    entry = comparisons_table[best_cell]
    fraction = entry.get("fraction_of_content_ceiling")
    ceiling_status = entry.get("ceiling_status", "NOT MEASURED AT THIS LAYER")
    ceiling_ok = fraction is not None and fraction >= CEILING_FRACTION_FLOOR
    both_controls = all(margins.get(control) is not None for control in ("random", "sham"))
    worst_low = min(lower_bounds) if len(lower_bounds) == 2 else None

    hint = "FAIL"
    blocked: List[str] = []
    if flip_ci is None:
        hint = "UNVERDICTED"
        blocked.append("no item-level interval on the estimation half")
    elif not both_controls or worst_low is None:
        hint = "UNVERDICTED"
        blocked.append(
            "one or both controls are missing at the selected cell, so there is no "
            "margin to test"
        )
    elif flip_ci["low"] >= PASS_FLIP and worst_low >= PASS_MARGIN_OVER_CONTROL:
        if ceiling_ok:
            hint = "PASS"
        else:
            hint = "UNINFORMATIVE"
            blocked.append(
                f"the flip and margin bars are cleared but the content ceiling is "
                f"{ceiling_status}. A layer whose content patch did not flip, or at "
                "which it was never run, cannot support a PASS: the image spans are "
                "not shown to be causally load bearing there."
            )
    elif (
        flip_ci["low"] >= QUALIFIED_FLIP
        and worst_low >= QUALIFIED_MARGIN_OVER_CONTROL
    ):
        hint = "QUALIFIED"
        if not ceiling_ok:
            blocked.append(f"content ceiling is {ceiling_status}")
    return {
        "hint": hint,
        "blocked_by": blocked,
        "best_cell": best_cell,
        "selected_on": "selection half",
        "selection_half_flip_rate_at_best_cell": best_selection_rate,
        "n_cells_searched": len(searched),
        "n_selection_items": len(selection),
        "n_estimation_items": len(estimation),
        "estimation_half_flip_rate": flip_point,
        "estimation_half_flip_ci_over_items": flip_ci,
        "estimation_half_margins_over_controls": margins,
        "worst_control_margin_ci_low": worst_low,
        "fraction_of_content_ceiling": fraction,
        "ceiling_status": ceiling_status,
        "selection_half_rates_all_cells": selection_rates,
        "rule": (
            "thresholds are applied to the LOWER BOUND of a BCa bootstrap over items "
            "on the estimation half, at the cell chosen by the selection half"
        ),
        "thresholds": {
            "PASS_FLIP": PASS_FLIP,
            "PASS_MARGIN_OVER_CONTROL": PASS_MARGIN_OVER_CONTROL,
            "QUALIFIED_FLIP": QUALIFIED_FLIP,
            "QUALIFIED_MARGIN_OVER_CONTROL": QUALIFIED_MARGIN_OVER_CONTROL,
            "CEILING_FRACTION_FLOOR": CEILING_FRACTION_FLOOR,
        },
    }


def select_stage2(analysis: Dict[str, Any], max_layers: int = 3) -> Dict[str, Any]:
    """The pre-registered stage-2 cell selection rule, computed rather than judged by hand.

    Take the layers with the highest index flip rate at any alpha, up to
    ``max_layers`` of them, and ADD the nearest lower layer whose best index flip
    rate is zero. The zero layer is not optional: without it the expensive controls
    only ever run where the effect is, and a control that is only measured where the
    effect is cannot show that it is absent elsewhere.

    The rates used here are the SELECTION HALF rates, never the pooled ones, so the
    layers at which the expensive stage-2 controls run are not chosen using the items
    the effect will finally be estimated on.
    """
    hint = analysis.get("auto_verdict_hint", {})
    selection_rates = hint.get("selection_half_rates_all_cells")
    if not selection_rates:
        return {
            "layers": [],
            "reason": (
                "no selection-half rates are available, so stage-2 layers cannot be "
                "chosen without peeking at the estimation half"
            ),
        }
    best_by_layer: Dict[int, float] = {}
    for cell, rate in selection_rates.items():
        if rate is None:
            continue
        layer = int(cell.split("|")[0][1:])
        best_by_layer[layer] = max(best_by_layer.get(layer, 0.0), rate)
    if not best_by_layer:
        return {"layers": [], "reason": "no index cells"}
    ranked = sorted(best_by_layer.items(), key=lambda kv: (-kv[1], kv[0]))
    chosen = [layer for layer, _ in ranked[:max_layers]]
    zeros = sorted(
        layer for layer, rate in best_by_layer.items()
        if rate == 0.0 and layer < max(chosen)
    )
    null_layer = zeros[-1] if zeros else min(best_by_layer)
    if null_layer not in chosen:
        chosen.append(null_layer)
    return {
        "layers": sorted(chosen),
        "null_layer_included": null_layer,
        "null_layer_is_fallback": not zeros,
        "null_layer_note": (
            "no layer had a zero best flip rate, so the lowest layer stands in. A "
            "sweep with no null layer anywhere is itself a warning: an effect present "
            "at every depth is more often a patching artifact than a localised "
            "variable, and must be read as such."
            if not zeros else "a genuine zero-flip layer was available"
        ),
        "best_by_layer": best_by_layer,
        "rule": (
            "top layers by best index flip rate at any alpha, plus the nearest lower "
            "layer with a zero best flip rate"
        ),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point: load an artifact, optionally merge others, analyse, write out.

    The M-RoPE gate record lives in the artifact of the run that executed the mrope
    condition, which in the intended workflow is a secondary artifact being merged
    in, not the primary one. Dropping it during a merge has previously caused an
    analysis to report ``mrope_gate: null`` over otherwise healthy rows, so the merge
    below carries the gate record forward explicitly rather than trusting the
    primary payload alone.
    """
    ap = argparse.ArgumentParser(description="analyse a Part B artifact")
    ap.add_argument("artifact")
    ap.add_argument(
        "--merge",
        nargs="*",
        default=[],
        help=(
            "further part_b.json artifacts whose rows are concatenated before "
            "analysis. Stage 2 has no index rows of its own, so its controls can "
            "only be compared against stage 1 by merging the two. Refuses to merge "
            "artifacts that disagree on the model, the question or the split."
        ),
    )
    ap.add_argument("--out", default=None)
    ap.add_argument("--seed", type=int, default=20260816)
    ap.add_argument("--select-stage2", action="store_true")
    args = ap.parse_args(argv)

    document = load_artifact(Path(args.artifact))
    payload = document["payload"]
    merged_sources = [str(args.artifact)]
    for extra in args.merge:
        other = load_artifact(Path(extra))["payload"]
        for field in ("question", "model", "split"):
            if other.get(field) != payload.get(field):
                raise SystemExit(
                    f"refusing to merge {extra}: its {field} differs from "
                    f"{args.artifact}. Pooling rows from two different designs is "
                    "how a number that no design describes gets reported."
                )
        payload = dict(payload)
        payload["rows"] = list(payload["rows"]) + list(other["rows"])
        payload["conditions"] = sorted(
            set(payload.get("conditions", [])) | set(other.get("conditions", []))
        )
        theirs = other.get("mrope_gate")
        mine = payload.get("mrope_gate")
        if mine is None:
            payload["mrope_gate"] = theirs
        elif theirs is not None and theirs != mine:
            raise SystemExit(
                f"refusing to merge {extra}: it carries an mrope_gate record that "
                "disagrees with the one already merged. Two gate runs with different "
                "outcomes cannot share one verdict."
            )
        merged_sources.append(str(extra))
    analysis = analyse(payload, seed=args.seed)
    analysis["merged_sources"] = merged_sources
    if args.select_stage2:
        analysis["stage2_selection"] = select_stage2(analysis)
    target = Path(args.out) if args.out else Path(args.artifact).with_name("analysis.json")
    write_artifact(
        target, analysis, config={"step": "analyse", "source": str(args.artifact)}
    )
    print(json.dumps(analysis.get("auto_verdict_hint", {}), indent=2, sort_keys=True))
    print(
        "mrope gate: "
        + json.dumps(analysis.get("mrope_gate_verdict"), sort_keys=True)
    )
    if "stage2_selection" in analysis:
        print(json.dumps(analysis["stage2_selection"], indent=2, sort_keys=True))
    print(f"\nanalysis: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
