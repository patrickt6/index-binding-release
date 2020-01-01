r"""Re-derive every banked battery reading from the raw per-item rows.

    python verify_batteries.py

The collapse-ladder, transfer and cosine-matched batteries are reported in the paper
through the banked per-condition reads under ``out/banked-reads/``. Those reads are a
convenience, not evidence. This script treats them as claims and re-derives every one of
them from the raw per-item rows in the artifact each read names, using the definitions
the read states about itself in its own ``derivations`` block:

* ``n_rows``              : the number of stored rows in the condition
* ``letter_share``        : max(Counter(chosen).values()) / n_rows
* ``modal_letter``        : the argmax of that counter
* ``accuracy``            : mean(chosen == gt_label)
* ``mean_on_label_mass``  : mean of the per-row ``on_label_mass`` field
* ``realised_dose``       : abs(alpha) * ||d(arm, layer)||, the norm taken from THIS
                            artifact's ``payload.geometry.norms``, never a banked table
* ``gate2_constant_answer``: letter_share >= the read's own gate2 threshold

Every artifact is opened through ``idxbind.artifacts.load_artifact``, so a payload whose
bytes have changed since it was written fails before any number is read.

It then prints the aggregate counts the paper quotes as derived quantities, each with the
filter that produced it, so a reader can see the denominator as well as the numerator.

The banked cosine draw file under ``out/c6-cosine-bank/`` is checked the same way: its
per-layer mean, sd, min and max are recomputed from the per-seed list.

CPU only. Loads no model, reaches no network, reads no ``.pt`` file.
"""

from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from idxbind.artifacts import ArtifactIntegrityError, load_artifact  # noqa: E402

READS_DIR = ROOT / "out" / "banked-reads"
COSINE_BANK = ROOT / "out" / "c6-cosine-bank" / "c6_cosines.json"

TOL = 1e-9          # exact-arithmetic quantities: shares, accuracies, means
DOSE_TOL = 1e-6     # dose is a float product, compared relatively

passed = 0
failed: List[str] = []


def check(label: str, claimed: Any, derived: Any, tol: float = TOL) -> None:
    global passed
    if isinstance(claimed, bool) or isinstance(derived, bool):
        ok = bool(claimed) == bool(derived)
    elif isinstance(claimed, (int, float)) and isinstance(derived, (int, float)):
        ok = math.isclose(float(claimed), float(derived), rel_tol=tol, abs_tol=tol)
    else:
        ok = claimed == derived
    if ok:
        passed += 1
    else:
        failed.append(f"{label}: read claims {claimed!r}, rows give {derived!r}")


def cell_numbers(rows: List[Dict[str, Any]]) -> Tuple[int, float, str, float, float]:
    """The five per-condition quantities, computed only from the stored rows."""
    n = len(rows)
    chosen = [r.get("chosen") for r in rows]
    counts = Counter(chosen)
    # letter_share is tie-independent. modal_letter is not: at an exact tie the
    # producing tool takes Counter.most_common(1), which breaks the tie on first
    # appearance in the rows. That convention is reproduced here rather than
    # replaced, so a tie is not reported as a disagreement it is not.
    top_letter = counts.most_common(1)[0][0]
    letter_share = max(counts.values()) / n
    accuracy = sum(1 for r in rows if r.get("chosen") == r.get("gt_label")) / n
    mass = sum(float(r.get("on_label_mass", 0.0)) for r in rows) / n
    return n, letter_share, top_letter, accuracy, mass


def norm_for(payload: Dict[str, Any], arm: str, layer: int) -> float:
    """||d(arm, layer)|| out of this artifact's own geometry block."""
    norms = payload.get("geometry", {}).get("norms", {})
    per_arm = norms.get(arm, {})
    for key in (str(layer), layer):
        if key in per_arm:
            return float(per_arm[key])
    raise KeyError(f"no stored norm for arm={arm} layer={layer}")


def verify_read(path: Path) -> Dict[str, int]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    gate2 = doc.get("gates", {}).get("gate2_constant_answer_gate")
    tally = {"conditions": 0, "real": 0, "gate2_real": 0, "c6": 0, "random": 0}
    for record in doc.get("artifacts", []):
        rel = record.get("artifact")
        if not rel:
            continue
        target = (path.parent / rel.replace("\\", "/")).resolve()
        if not target.exists():
            failed.append(f"{path.name}: names {rel}, which is not in this bundle")
            continue
        try:
            payload = load_artifact(target)["payload"]
        except ArtifactIntegrityError as exc:
            failed.append(f"{path.name}: {rel} failed its hash check: {exc}")
            continue
        causal = payload.get("causal")
        conds = record.get("conditions") or []
        if causal is None:
            # A norm-table or geometry-only run. It has no per-item answer rows, so
            # there is nothing here to re-derive. It is a check that the read agrees:
            # a geometry-only artifact must carry no condition claims.
            check(f"{path.name} {rel} geometry_only_has_no_conditions", len(conds), 0)
            continue
        cells = causal.get("conditions", {})
        for cond in conds:
            key = cond["condition_key"]
            if key not in cells:
                failed.append(f"{path.name}: condition {key} is not in {rel}")
                continue
            rows = cells[key].get("rows", [])
            n, share, letter, acc, mass = cell_numbers(rows)
            tag = f"{path.name} {key}"
            check(f"{tag} n_rows", cond["n_rows"], n)
            check(f"{tag} letter_share", cond["letter_share"], share)
            check(f"{tag} modal_letter", cond["modal_letter"], letter)
            check(f"{tag} accuracy", cond["accuracy"], acc)
            check(f"{tag} mean_on_label_mass", cond["mean_on_label_mass_derived"], mass)
            if gate2 is not None:
                check(f"{tag} gate2_constant_answer", cond["gate2_constant_answer"], share >= gate2)
            if "direction_norm" in cond and "realised_dose" in cond:
                try:
                    nm = norm_for(payload, cond["arm"], cond["layer"])
                except KeyError as exc:
                    failed.append(f"{tag} norm: {exc}")
                else:
                    check(f"{tag} direction_norm", cond["direction_norm"], nm, DOSE_TOL)
                    check(f"{tag} realised_dose", cond["realised_dose"],
                          abs(float(cond["alpha"])) * nm, DOSE_TOL)
            tally["conditions"] += 1
            variant = cond.get("variant")
            if variant == "real":
                tally["real"] += 1
                if cond["gate2_constant_answer"]:
                    tally["gate2_real"] += 1
            elif variant == "C6_cosmatched":
                tally["c6"] += 1
            elif variant == "C4_random":
                tally["random"] += 1
    claimed_total = doc.get("condition_count")
    if claimed_total is not None:
        check(f"{path.name} condition_count", claimed_total, tally["conditions"])
    return tally


def verify_cosine_bank(path: Path) -> None:
    if not path.exists():
        failed.append(f"{path.name} is not in this bundle")
        return
    doc = json.loads(path.read_text(encoding="utf-8"))
    n_claimed = doc.get("n_draws")
    for layer, block in doc.get("layers", {}).items():
        vals = [float(d["cos_control_vs_arm"]) for d in block["per_seed"]]
        check(f"c6_cosines {layer} n_draws", n_claimed, len(vals))
        mean = sum(vals) / len(vals)
        var = sum((v - mean) ** 2 for v in vals) / (len(vals) - 1)
        check(f"c6_cosines {layer} mean", block["mean"], mean)
        check(f"c6_cosines {layer} sd", block["sd"], math.sqrt(var))
        check(f"c6_cosines {layer} min", block["min"], min(vals))
        check(f"c6_cosines {layer} max", block["max"], max(vals))
        check(f"c6_cosines {layer} mean_rounded_4dp", block["mean_rounded_4dp"], round(mean, 4))
        check(f"c6_cosines {layer} reproduces_paper_to_4dp",
              block["reproduces_paper_to_4dp"], round(mean, 4) == block["paper_value"])


G8_DIR = ROOT / "out" / "g8-cosmatched-collapse"
G8_CELLS = ("A_identity-L27", "A_identity-L29", "A_identity-L31",
            "B1-L27", "B1-L29", "B1-L31")
G8_GATE = 0.85


def report_g8() -> None:
    """The cosine-matched collapse battery has no banked read, so derive it here.

    Nothing in this block is compared against a printed paper value. It reports what
    the raw rows say, per arm, with the filter that produced each count named, so a
    reader can check the paper against the rows rather than against a summary.
    """
    if not G8_DIR.is_dir():
        print(f"  {G8_DIR.name} is not in this bundle")
        return
    per_arm: Dict[str, Dict[str, Any]] = {}
    geometry_rows: List[Tuple[str, float, float, float]] = []
    for cell in G8_CELLS:
        p = G8_DIR / cell / "contrastive.json"
        if not p.exists():
            failed.append(f"g8 cell {cell} is not in this bundle")
            continue
        payload = load_artifact(p)["payload"]
        causal = payload.get("causal", {})
        norms = payload.get("geometry", {}).get("norms", {})
        real_norm = c6_norm = None
        for key, cell_data in causal.get("conditions", {}).items():
            arm, variant, layer_s, alpha_s = key.split("|")
            alpha = float(alpha_s[1:])
            rows = cell_data.get("rows", [])
            n, share, _letter, _acc, mass = cell_numbers(rows)
            slot = per_arm.setdefault(variant, {
                "nonzero": 0, "gate": 0, "moved": 0,
                "mass_floor_cell": 1.0, "mass_floor_row": 1.0,
            })
            slot["mass_floor_cell"] = min(slot["mass_floor_cell"], mass)
            slot["mass_floor_row"] = min(
                [slot["mass_floor_row"]] + [float(r.get("on_label_mass", 1.0)) for r in rows])
            if alpha != 0.0:
                slot["nonzero"] += 1
                if share >= G8_GATE:
                    slot["gate"] += 1
                if abs(share - 0.5) > 1e-12:
                    slot["moved"] += 1
            layer = int(layer_s[1:])
            nm = norms.get(arm, {}).get(str(layer))
            if nm is not None:
                nm = float(nm)
                if variant == "real":
                    real_norm = nm
                elif variant == "C6_cosmatched":
                    c6_norm = nm
        if real_norm and c6_norm:
            geometry_rows.append((cell, real_norm, c6_norm, c6_norm / real_norm))
    print("  per arm, over the six production cells:")
    print(f"    {'arm':<16} {'cells at dose>0':>16} {'letter share >= 0.85':>22} "
          f"{'letter share != 0.5':>21} {'min cell mass':>14} {'min row mass':>13}")
    for variant in ("real", "C6_cosmatched", "C4_random"):
        s = per_arm.get(variant)
        if not s:
            continue
        print(f"    {variant:<16} {s['nonzero']:>16} {s['gate']:>22} {s['moved']:>21} "
              f"{s['mass_floor_cell']:>14.4f} {s['mass_floor_row']:>13.4f}")
    print()
    print("    'cells at dose>0' is the denominator: every non-zero alpha in the six")
    print("    production cells. The gate is the same 0.85 modal-answer share the")
    print("    banked reads use. Mass floors are minima, so they are lower bounds.")
    print()
    if geometry_rows:
        print(f"    {'cell':<18} {'fitted ||d||':>13} {'C6 ||d||':>11} {'C6/real ratio':>14}")
        for cell, rn, cn, ratio in geometry_rows:
            print(f"    {cell:<18} {rn:>13.4f} {cn:>11.4f} {ratio:>14.6f}")
            check(f"g8 {cell} C6 norm matches the fitted arm norm", rn, cn, DOSE_TOL)


def main() -> int:
    if not READS_DIR.is_dir():
        print(f"no banked reads under {READS_DIR}; nothing to verify")
        return 1
    print("=" * 74)
    print("BANKED BATTERY READS, RE-DERIVED FROM THE RAW PER-ITEM ROWS")
    print("=" * 74)
    header = f"  {'read':<22} {'cells':>6} {'real':>6} {'random':>7} {'C6':>5} {'gate2 real':>11}"
    print(header)
    for path in sorted(READS_DIR.glob("READ-*.json")):
        t = verify_read(path)
        print(f"  {path.name:<22} {t['conditions']:>6} {t['real']:>6} "
              f"{t['random']:>7} {t['c6']:>5} {t['gate2_real']:>11}")
    print()
    print("  gate2 real = conditions with variant == 'real' whose modal answer share")
    print("  reaches the read's own constant-answer gate. It is the numerator of the")
    print("  paper's constant-answer counts; 'real' is the denominator.")
    print()
    print("=" * 74)
    print("COSINE-MATCHED COLLAPSE BATTERY, DERIVED FROM THE RAW ROWS (no banked read)")
    print("=" * 74)
    report_g8()
    print()
    print("=" * 74)
    print("BANKED COSINE DRAWS, RE-DERIVED FROM THE PER-SEED LIST")
    print("=" * 74)
    verify_cosine_bank(COSINE_BANK)
    if COSINE_BANK.exists():
        doc = json.loads(COSINE_BANK.read_text(encoding="utf-8"))
        for layer, block in sorted(doc.get("layers", {}).items()):
            flag = "" if block["reproduces_paper_to_4dp"] else "   DOES NOT MATCH THE PAPER TO 4DP"
            print(f"  {layer}: mean {block['mean']:.6f}  sd {block['sd']:.6f}  "
                  f"paper {block['paper_value']}{flag}")
        print()
        print("  The seed range for these draws was declared when the file was banked, not")
        print("  recovered from the original derivation, so a mean that differs in the")
        print("  fourth decimal is a different seed set and not a failed check. The flag")
        print("  above is reported rather than silenced.")
    print()
    print("=" * 74)
    print(f"{passed + len(failed)} checks run, {passed} passed, {len(failed)} failed")
    if failed:
        print("=" * 74)
        for line in failed[:60]:
            print("  FAIL " + line)
        if len(failed) > 60:
            print(f"  ... and {len(failed) - 60} more")
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS. Every banked reading re-derives from the raw per-item rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
