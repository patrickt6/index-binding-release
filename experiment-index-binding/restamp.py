"""Re-stamp ``payload_hash`` on artifacts written before the key-canonicalisation fix.

Background. ``content_hash`` used to hash the payload with ``sort_keys=True`` over the
LIVE key space, in which a dict keyed by layer number sorts 0, 2, 4, 10, 12. JSON has no
integer keys, so the same dict comes back off disk keyed by strings, which sort "0",
"10", "12", "2". Different canonical text, different digest, so ``load_artifact`` raised
``ArtifactIntegrityError`` on a file that was byte-for-byte intact. The fix canonicalises
keys to strings before hashing. Every artifact already on disk therefore carries a hash
computed under the old rule and needs its stamp rewritten.

ORDER MATTERS, AND IT IS THE WHOLE POINT OF THIS SCRIPT. Each file is first proved intact
UNDER THE OLD RULE, by restoring numeric-string keys back to int and re-hashing with
``legacy_content_hash``. Only a file that reproduces its own stored hash that way is
re-stamped. If verification under the old rule fails, the file is genuinely suspect: its
contents do not match what was written, and re-stamping it would launder a corrupt file
into a valid looking one. Such a file is listed and the run stops, changing nothing.

Nothing but ``payload_hash`` is rewritten. ``payload`` and ``provenance`` are dumped back
with the same encoder settings the writer used, so they stay byte-identical.

CPU only. Loads no model, re-runs nothing.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

from idxbind.artifacts import content_hash, legacy_content_hash  # noqa: E402


def restore_numeric_keys(obj: Any) -> Any:
    """Undo the JSON key coercion, so the OLD hash rule can be replayed.

    A dict is treated as having been integer keyed only when EVERY one of its keys is a
    numeric string, which is the shape ``sort_keys=True`` reordered. A dict with any
    non numeric key is left alone, because the old rule would have sorted it as strings
    already and restoring part of it would invent a key space that never existed.
    """
    if isinstance(obj, dict):
        keys = list(obj.keys())
        all_numeric = bool(keys) and all(
            isinstance(k, str) and k.lstrip("-").isdigit() for k in keys
        )
        if all_numeric:
            return {int(k): restore_numeric_keys(v) for k, v in obj.items()}
        return {k: restore_numeric_keys(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [restore_numeric_keys(v) for v in obj]
    return obj


def find_artifacts(root: Path) -> List[Path]:
    out: List[Path] = []
    for path in sorted(root.rglob("*.json")):
        try:
            head = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if '"payload_hash"' not in head:
            continue
        out.append(path)
    return out


def verify_under_old_rule(document: Dict[str, Any]) -> Tuple[bool, str]:
    """Return (verified, hash_that_matched_or_best_attempt) under the pre-fix rule.

    A straight replay is tried first: a payload with no integer keys hashed
    identically before and after the round trip through JSON, so it verifies without
    needing any key restoration.
    """
    payload = document["payload"]
    stored = document["payload_hash"]
    try:
        direct = legacy_content_hash(payload)
    except TypeError:
        direct = None
    if direct == stored:
        return True, direct
    try:
        restored = legacy_content_hash(restore_numeric_keys(payload))
    except TypeError as exc:
        return False, f"TypeError: {exc}"
    if restored == stored:
        return True, restored
    return False, restored


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="out", help="directory to walk (default: out)")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the table but write nothing",
    )
    args = parser.parse_args(argv)

    root = Path(args.root)
    if not root.is_dir():
        print(f"no such directory: {root}")
        return 2

    paths = find_artifacts(root)
    if not paths:
        print(f"no artifacts with a payload_hash under {root}")
        return 0

    rows = []
    suspect = []
    for path in paths:
        document = json.loads(path.read_text(encoding="utf-8"))
        stored = document["payload_hash"]
        ok, got = verify_under_old_rule(document)
        new_hash = content_hash(document["payload"])
        rows.append((path, stored, new_hash, ok, got))
        if not ok:
            suspect.append((path, stored, got))

    width = max(len(str(p)) for p, *_ in rows)
    print(f"{'file'.ljust(width)}  old(verified)  old hash          new hash          changed")
    print("-" * (width + 60))
    for path, stored, new_hash, ok, _got in rows:
        print(
            f"{str(path).ljust(width)}  {'PASS' if ok else 'FAIL':13s}  "
            f"{stored[:16]}  {new_hash[:16]}  {'yes' if new_hash != stored else 'no'}"
        )
    print()

    if suspect:
        print("STOPPING. These files do NOT verify under the OLD rule either, so they")
        print("are genuinely suspect and nothing was re-stamped:")
        for path, stored, got in suspect:
            print(f"  {path}\n    stored     {stored}\n    recomputed {got}")
        return 1

    if args.dry_run:
        print(f"dry run: {len(rows)} artifacts verified under the old rule, none written")
        return 0

    written = 0
    for path, stored, new_hash, _ok, _got in rows:
        if new_hash == stored:
            continue
        document = json.loads(path.read_text(encoding="utf-8"))
        document["payload_hash"] = new_hash
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(
            json.dumps(document, indent=2, sort_keys=True, default=repr),
            encoding="utf-8",
        )
        os.replace(tmp, path)
        written += 1

    print(f"re-stamped {written} of {len(rows)} artifacts; all verified under the old rule first")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
