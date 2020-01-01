"""Read alignment and magnitude calibration for the index binding direction.

Two builds, both of them tests of whether the rank-1 exchange effect is a variable the
model reads or a perturbation that happens to move the answer.

* BUILD ONE, ``gradients`` plus ``geometry``: the read alignment test of arXiv
  2311.17030. Compute the direction downstream components actually read from,
  decompose the fitted direction against it, and re-run the exchange with each
  component alone at matched norm.
* BUILD TWO, ``whiten``: the magnitude calibration. Whiten the between class mean
  difference by the within class covariance of the image span activations, estimated
  on the FIT items only, and re-run the exchange at magnitude 1.0.

Nothing in this package loads a model. The drivers do, and every library module here
imports on a machine with no accelerator.

``_paths`` is imported for its side effect only: it puts the sibling package this code
depends on onto ``sys.path``. It must therefore be imported before any module that
reaches into that sibling, which is why the import appears here and at the top of each
module rather than being left to the caller.
"""

from __future__ import annotations

from . import _paths  # noqa: F401

__all__ = ["_paths"]
