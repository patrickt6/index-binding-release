"""THE FRAME PROBE'S GOLD LABEL MUST COME FROM THE PIXELS, NOT FROM A MANIFEST FIELD.

Part C once derived the frame probe's gold from the manifest's ``anchor_slot``. That
field is NOT the framed slot on this stimulus set: it is the complement of it on 120 of
120 items, with zero ambiguous cases, and it disagrees with the generating pipeline's
own per-cell ``anchor_slot`` on all 120 as well. Under that derivation a model answering
the probe perfectly would have scored 0.0 and been reported as not knowing which picture
is which, which is the most damaging row of the pre-specified Part C table, reached from
a field-naming mismatch rather than from the model.

The detector is a control and it is capable of failing: an item whose two pictures are
not clearly separated at the border raises rather than guessing.

The stimulus manifest is located from the ``IDXBIND_STIMULI_MANIFEST`` environment
variable. The manifest-backed check below skips when that is unset or does not resolve,
so a checkout without a generated stimulus ladder is not a failure.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

import run_part_c

_MANIFEST_ENV = "IDXBIND_STIMULI_MANIFEST"


def _resolve_manifest() -> Path:
    """The stimulus manifest this check reads, or a path that does not exist."""
    override = os.environ.get(_MANIFEST_ENV)
    if override:
        return Path(override)
    return Path(__file__).resolve().parent / "_no_stimulus_manifest_configured"


MANIFEST = _resolve_manifest()


def _framed_image(frame: bool, size: int = 64):
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (size, size), (160, 160, 160))
    draw = ImageDraw.Draw(image)
    draw.ellipse([20, 20, 44, 44], fill=(200, 30, 30))
    if frame:
        for offset in range(5):
            draw.rectangle(
                [offset, offset, size - 1 - offset, size - 1 - offset],
                outline=(0, 0, 0),
            )
    return image


def test_detector_finds_the_framed_picture_in_either_slot():
    for framed_index in (0, 1):
        images = [_framed_image(index == framed_index) for index in (0, 1)]
        slot, scores = run_part_c.framed_slot(images)
        assert slot == framed_index, scores


def test_detector_refuses_when_neither_picture_is_framed():
    """The failing inputs: neither picture framed, and both framed.

    Either case is the same absence of a gold label, and both must raise.
    """
    images = [_framed_image(False), _framed_image(False)]
    with pytest.raises(ValueError) as error:
        run_part_c.framed_slot(images)
    assert "dropped, not guessed" in str(error.value)

    with pytest.raises(ValueError):
        run_part_c.framed_slot([_framed_image(True), _framed_image(True)])


@pytest.mark.skipif(
    not MANIFEST.exists(),
    reason=f"no stimulus manifest; set {_MANIFEST_ENV} to enable this check",
)
def test_the_manifest_anchor_slot_field_is_not_the_framed_slot():
    """The regression itself, asserted against the real stimuli.

    If this ever starts failing because the manifest field agrees, the generator has
    changed its convention and Part C's provenance block must be revisited before any
    probe number is read.
    """
    from PIL import Image

    rows = [json.loads(line) for line in MANIFEST.read_text(encoding="utf-8").splitlines() if line.strip()]
    disagreements = 0
    for row in rows[:20]:
        images = [
            Image.open(MANIFEST.parent / row["img0_path"]).convert("RGB"),
            Image.open(MANIFEST.parent / row["img1_path"]).convert("RGB"),
        ]
        detected, _scores = run_part_c.framed_slot(images)
        if detected != int(row["anchor_slot"]):
            disagreements += 1
    assert disagreements == 20, (
        "the manifest's anchor_slot agreed with the detected framed slot on some "
        f"items ({20 - disagreements} of 20). The convention has changed and Part C's "
        "frame gold provenance must be re-checked before the run."
    )
