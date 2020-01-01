"""Re-run every load behind NUMBERS-INDEX.md and print each value beside its label.

    cd <the release root>
    python numbers_index_loads.py

CPU only. No model is loaded, no network is reached. Every raw artifact is opened through
idxbind.artifacts.load_artifact, which verifies the stored payload hash before any number
is read. The release root is taken from this file's own location, so the script runs from
any working directory.
"""
import os
import sys

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("HF_HUB_OFFLINE", "1")

_REL = os.path.dirname(os.path.abspath(__file__))


def _run(part, path):
    print()
    print("#" * 110)
    print("#  " + part)
    print("#" * 110)
    src = open(path, encoding="utf-8").read()
    exec(compile(src, path, "exec"), {"__name__": "__main__", "__file__": path})


if __name__ == "__main__":
    here = os.path.join(_REL, "tools")
    _run("main.tex lines 1 to 233", os.path.join(here, "_numbers_index_part_a.py"))
    _run("main.tex lines 234 to 560", os.path.join(here, "_numbers_index_part_b.py"))
