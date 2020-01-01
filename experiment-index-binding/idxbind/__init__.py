"""Independent reimplementation of the image-index binding experiment, plus a
dissociation test against the cross-image attribute-binding task.

Written from a prose method description only. No source from the harness being
replicated was read, deliberately, so that any agreement between the two is a real
cross-harness replication rather than a shared bug.

Scope difference that must never be collapsed: the harness being replicated ran
Qwen2.5-VL-3B-Instruct on MPS. This package runs Qwen2-VL-7B-Instruct on CUDA.
Different model AND different size. Numbers from the two must never appear in one
table.

Nothing in this package loads a model at import time, so the whole suite runs on a
machine with no card.
"""

__all__ = [
    "artifacts",
    "hooks",
    "mrope",
    "prompts",
    "scoring",
    "spans",
    "stimuli",
]

PACKAGE_VERSION = "idxbind-1.0.0"
