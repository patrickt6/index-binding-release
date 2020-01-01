"""Put this package's root on the path. The sibling root is added by ``readout._paths``.

This package's tests live in ``cputests`` and not in ``tests`` on purpose. The sibling
``experiment-index-binding`` directory, which ``readout._paths`` puts on ``sys.path``,
already owns a top level ``tests`` package. Two packages of the same name on one path
shadow each other and the shadowed one silently stops running.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import readout  # noqa: E402,F401  (side effect: sibling package on sys.path)
