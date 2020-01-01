"""Put the sibling ``experiment-index-binding`` package on the import path.

This package REUSES ``idxbind`` rather than reimplementing it. The hardened artifact
envelope, the item clustered BCa bootstrap, the single patching code path, the span
location with its pinned token count assertion and the scoring module all live there
and none of them is copied here. Nothing in the sibling tree is modified by anything
in this package; it is imported read only.

The sibling directory also contains a top level ``tests`` package, which is why this
package's own tests live in ``cputests`` instead. Two ``tests`` packages on one path
would shadow each other and the shadowed one would silently stop running.
"""

from __future__ import annotations

import sys
from pathlib import Path

IDXBIND_DIR = (Path(__file__).resolve().parent.parent.parent / "experiment-index-binding")

if not IDXBIND_DIR.is_dir():
    raise RuntimeError(
        f"expected the sibling package at {IDXBIND_DIR}, which is not a directory. "
        "This package cannot run without it and must not reimplement it."
    )

if str(IDXBIND_DIR) not in sys.path:
    sys.path.insert(0, str(IDXBIND_DIR))

__all__ = ["IDXBIND_DIR"]
