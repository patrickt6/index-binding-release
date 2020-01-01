#!/usr/bin/env python
"""Build the summary figure.

Run with any Python that has matplotlib and numpy. No GPU, no model, no download:

    python make_figure.py --outdir .

Every number in the DATA section below was re-derived from its source artifact. The
artifact each block came from is identified by the dictionary name and the layer keys
it carries. Nothing is read from the artifacts at render time, because the large run
outputs are not distributed with this script; the values are transcribed so that the
figure rebuilds anywhere from this file alone.

Design notes, greyscale first. The target medium prints in black and white, so no
distinction is carried by hue. Every distinction is carried by at least two of: fill,
hatching, line style, marker shape, position, and printed text. The verdict matrix
uses exactly three fill states rather than one per verdict word, because six shades of
grey are not distinguishable in print:

    white, no hatch      the control is passed
    mid grey, diagonal   the control is failed
    light grey, stipple  no verdict is available (unstable, unresolved,
                         collapsed, uninformative, or not run)

The precise stored verdict word is then printed in the cell. The fill tells the reader
the shape of the result at a glance; the word tells them exactly which kind of
non-result it is. No verdict is communicated by fill alone.

Every output is written metadata-free by construction. Each backend is given an explicit
metadata mapping that suppresses the fields it would otherwise stamp: the PDF creation
and modification dates, which carry the local timezone offset and the local hour of day,
along with the writing tool's name and version; the SVG date and creator; and the PNG
software chunk. The suppression is applied at the point of writing rather than by a
later cleanup step, so a rebuild cannot reintroduce it by being run a different way.

Provenance and encoding of each data block, since none of it is recomputed here.

``LAYERS``/``INDEX_FLIP``/``RANDOM_FLIP``/``CONTENT`` come from the index-swap
analysis artifact, tables ``index``, ``random`` and ``content``, cell keys of the form
``L<layer>|a<alpha>``, field ``flip_rate``, 144 scored items per cell. The matched
random direction is 0.000 at all fourteen layers and 0.000 across all forty two
layer-by-magnitude cells of the sweep; that null covers the distinct image regime
only. The content patch entries carry no alpha, being a full patch rather than a
scaled edit.

``ROW_POSITION`` comes from table ``filler_mid`` at 0 and 128 filler tokens, except
the layer 8 entry, which is re-derived from the raw per cell rows of a dedicated run
(12 of 144 at k0, 32 of 144 at k128). Retention over k is not monotone at layer 8
(0.2986 at k8, 0.4375 at k32, 0.2917 at k64), which is why that cell carries no
verdict.

``ROW_TWIN`` is the byte identical twin image control at alpha 2.0, using
``choice_change_rate`` from the preference shift summary at a confidence floor of 0.2.
These are point estimates and no intervals exist for them. The matched random
direction is 0.000 in all four cells.

``ROW_READ`` comes from the decomposition artifact, ``payload.results``, keys
``L<layer>|a2.0``. The quantity of record is ``orth_minus_par``, with a BCa interval
over 36 items and 10000 resamples at a fixed seed. ``par_minus_orth`` is estimated
separately and is not the negation of it, so it is not used here. The FILL encodes the
``orth_minus_par`` test only: a cell is hatched as failed where the orthogonal
component beats the read aligned one with an interval excluding zero, which is two
layers, 12 and 14. Layer 10 contains zero and is therefore not hatched. The WORD in
the cell is the artifact's own stored verdict, which is a separate label decided by a
separate rule, so word and fill need not agree.

``ROW_WHITEN`` comes from the whitening artifact. That arm has NO POSITIVE CONDITION:
``whitened_random`` and ``whitened_sham`` are 0.0000 in all twelve of their cells
(three layers by two magnitudes by two conditions), so nothing in the arm was capable
of failing, every cell is uninformative, and the row carries no evidential weight. The
arm was never run at layer 8. The whitened effect is 0.0000 at 17 of 18 cells, the one
exception being 0.0069 at layer 12, alpha 2.0, gamma 0.20, which is a single flip in
144.

``DISCRIM`` is re-derived from the raw per cell rows of two positive control runs, 480
rows and 96 rows respectively: the minimum absolute answer margin and the count of bit
identical ties. ``BF16_STEP`` is the bf16 logit grid step, so 2.75 is 44 grid steps and
the passing margin is not a quantisation artifact.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

INK = "#111111"
INK_2 = "#555555"
INK_3 = "#8a8a8a"
GRID = "#dcdcdc"
FILL_FAIL = "#b4b4b4"
FILL_NONE = "#ececec"
FILL_PASS = "#ffffff"

PASS, FAIL, NONE = "pass", "fail", "none"

PDF_METADATA = {"CreationDate": None, "Creator": None, "Producer": None}
SVG_METADATA = {"Date": None, "Creator": ""}
PNG_METADATA = {"Software": None}

LAYERS = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26]
INDEX_FLIP = [0.0, 0.0, 0.0, 0.0, 0.0833, 0.5000, 0.7917, 0.8750,
              0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

RANDOM_FLIP = [0.0] * 14

CONTENT = {6: 1.0000, 10: 1.0000, 12: 1.0000, 14: 0.9306}

COLS = [8, 10, 12, 14]

ROW_POSITION = {
    8:  (NONE, "2.667", "UNSTABLE, NO VERDICT", "0.083 to 0.222\n12 of 144, non monotone"),
    10: (PASS, "0.958", "retained", "0.500 to 0.479"),
    12: (PASS, "1.210", "retained, EXPLORATORY", "0.792 to 0.958\neffect grows"),
    14: (FAIL, "0.302", "position code", "0.875 to 0.264"),
}

ROW_TWIN = {
    8:  (PASS, "0.000", "sham silent", "index 0.542"),
    10: (NONE, "0.208", "sham moves", "index 0.500"),
    12: (FAIL, "0.667", "sham contaminates", "index 0.792"),
    14: (FAIL, "0.042", "effect dead on twins", "index 0.042"),
}

ROW_READ = {
    8:  (NONE, "-0.222", "COLLAPSED", "[-0.292, -0.160]\naligned 0.292 exceeds full 0.083"),
    10: (NONE, "+0.035", "UNRESOLVED", "[-0.028, +0.097]\ncontains zero"),
    12: (FAIL, "+0.278", "NONSPECIFIC", "[+0.215, +0.326]\northogonal wins"),
    14: (FAIL, "+0.236", "UNRESOLVED", "[+0.167, +0.319]\northogonal wins"),
}

ROW_WHITEN = {
    8:  (NONE, "n/a", "NOT RUN", "arm covers L10, L12, L14"),
    10: (NONE, "0.0000", "uninformative", "no positive condition"),
    12: (NONE, "0.0000", "uninformative", "0.0069 at gamma 0.20"),
    14: (NONE, "0.0000", "uninformative", "no positive condition"),
}

ROWS = [
    ("Position dissociation\nretention at 128\nfiller tokens (k128/k0)", ROW_POSITION),
    ("Twin picture sham\nsham rate on byte\nidentical images", ROW_TWIN),
    ("Read alignment\nat matched norm\northogonal minus aligned,\nBCa 95%", ROW_READ),
    ("Within class whitening\nflip rate at\nidentical norm", ROW_WHITEN),
]

DISCRIM = [
    ("Qwen2-VL-7B\npositive control 1.000", 2.75, 0, 480),
    ("LLaVA-1.5-7B\npositive control 0.500", 0.00, 10, 96),
]
BF16_STEP = 0.0625


def _fill(state: str):
    """Return (facecolor, hatch) for a verdict state. Three states only."""
    if state == FAIL:
        return FILL_FAIL, "////"
    if state == PASS:
        return FILL_PASS, None
    return FILL_NONE, "...."


def panel_a(ax):
    """Flip rate against layer. The shape that makes 'an effect exists' believable."""
    x = np.array(LAYERS)

    ax.plot(x, INDEX_FLIP, color=INK, lw=2.0, marker="o", ms=5.5,
            mfc=INK, mec=INK, zorder=5, clip_on=False)
    ax.plot(x, RANDOM_FLIP, color=INK_3, lw=1.6, ls="--", marker="s", ms=5.0,
            mfc="white", mec=INK_3, mew=1.3, zorder=4, clip_on=False)
    cx = sorted(CONTENT)
    ax.plot(cx, [CONTENT[k] for k in cx], ls="none", marker="P", ms=8.5,
            mfc=INK_2, mec=INK_2, zorder=6, clip_on=False)

    ax.annotate("index swap", xy=(14, 0.875), xytext=(15.6, 0.80),
                fontsize=8, color=INK, fontweight="bold", va="center", ha="left")
    ax.annotate("matched random\n(distinct-image regime)", xy=(20, 0.0),
                xytext=(17.4, 0.10), fontsize=7, color=INK_3, va="bottom", ha="left")
    ax.annotate("content patch ceiling", xy=(6, 1.0), xytext=(0.2, 0.90),
                fontsize=7.5, color=INK_2, va="center", ha="left")

    ax.annotate("0.875", xy=(14, 0.875), xytext=(14.9, 0.955), fontsize=8.5,
                fontweight="bold", color=INK, ha="center")
    ax.annotate("0.792", xy=(12, 0.7917), xytext=(10.6, 0.845), fontsize=8.5,
                fontweight="bold", color=INK, ha="center")
    ax.annotate("0.083", xy=(8, 0.0833), xytext=(7.4, 0.21), fontsize=8,
                color=INK_2, ha="center")

    ax.set_ylim(-0.02, 1.06)
    ax.set_xlim(-0.8, 26.8)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0", "0.25", "0.50", "0.75", "1.00"], fontsize=8)
    ax.set_xticks(LAYERS)
    ax.set_xticklabels([str(v) for v in LAYERS], fontsize=8)
    ax.set_ylabel("flip rate  (alpha = 2.0)", fontsize=8.5, color=INK)
    ax.yaxis.set_label_coords(-0.062, 0.5)

    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=GRID, lw=0.7)
    ax.xaxis.grid(False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK_3)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=INK_2, length=3, width=0.8)

    for layer in COLS:
        ax.axvline(layer, color=GRID, lw=0.7, ls=":", zorder=0)

    ax.set_title(
        "A.  A large effect, and a matched random direction that does nothing",
        fontsize=9, fontweight="bold", color=INK, loc="left", pad=7)


def panel_b(ax):
    """The verdict matrix. A table wearing figure clothes."""
    n_rows, n_cols = len(ROWS), len(COLS)
    ax.set_xlim(0, n_cols)
    ax.set_ylim(0, n_rows)
    ax.invert_yaxis()
    ax.axis("off")

    for r, (label, row) in enumerate(ROWS):
        ax.text(-0.04, r + 0.5, label, transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=6.7, color=INK_2, linespacing=1.4)
        for c, layer in enumerate(COLS):
            state, stat, word, sub = row[layer]
            face, hatch = _fill(state)
            ax.add_patch(Rectangle(
                (c + 0.012, r + 0.035), 1 - 0.024, 1 - 0.07,
                facecolor=face, edgecolor=INK_3, lw=0.7,
                hatch=hatch, zorder=2))
            ax.text(c + 0.5, r + 0.26, stat, ha="center", va="center",
                    fontsize=9, fontweight="bold", color=INK, zorder=4,
                    bbox=dict(boxstyle="round,pad=0.12", fc=face, ec="none"))
            ax.text(c + 0.5, r + 0.50, word, ha="center", va="center",
                    fontsize=6.2, color=INK, zorder=4,
                    bbox=dict(boxstyle="round,pad=0.08", fc=face, ec="none"))
            ax.text(c + 0.5, r + 0.755, sub, ha="center", va="center",
                    fontsize=5.2, color=INK_2, zorder=4, linespacing=1.4,
                    bbox=dict(boxstyle="round,pad=0.08", fc=face, ec="none"))

    for c, layer in enumerate(COLS):
        ax.text(c + 0.5, -0.06, f"layer {layer}", ha="center", va="bottom",
                fontsize=8.5, fontweight="bold", color=INK)

    ax.set_title(
        "B.  Every follow-up control fragments it, and none favours the peak",
        fontsize=9, fontweight="bold", color=INK, loc="left", pad=15)


def panel_c(ax):
    """The positive control discriminates. The cleanest asset in the paper."""
    ax.set_title("C.  The positive control is capable of failing",
                 fontsize=9, fontweight="bold", color=INK, loc="left", pad=6)
    x0, x1, span = 0.30, 0.66, 3.0
    ys = [0.70, 0.30]
    for (name, margin, ties, n), y in zip(DISCRIM, ys):
        ax.text(x0 - 0.02, y, name, fontsize=7.0, color=INK_2,
                va="center", ha="right", linespacing=1.35)
        width = (margin / span) * (x1 - x0)
        ax.add_patch(Rectangle((x0, y - 0.075), max(width, 0.005), 0.15,
                               facecolor=INK if margin > 0 else FILL_FAIL,
                               edgecolor=INK_3, lw=0.7,
                               hatch=None if margin > 0 else "////"))
        ax.text(x0 + max(width, 0.005) + 0.012, y + 0.035,
                f"min |margin| {margin:.2f}", fontsize=7.4,
                fontweight="bold", color=INK, va="center", ha="left")
        ax.text(x0 + max(width, 0.005) + 0.012, y - 0.055,
                f"{ties} bit-identical ties in {n} cells", fontsize=6.2,
                color=INK_2, va="center", ha="left")
    ax.plot([x0, x0], [0.14, 0.88], color=INK_3, lw=0.8)
    ax.text(x0, 0.10, "0", fontsize=6.4, color=INK_2, ha="center", va="top")
    ax.text(x0 + (x1 - x0) / 2, 0.10, "1.5", fontsize=6.4, color=INK_2,
            ha="center", va="top")
    ax.text(x1, 0.10, "3.0", fontsize=6.4, color=INK_2, ha="center", va="top")
    ax.text(x0, 0.005,
            "minimum absolute answer margin, in logits. The bf16 logit grid step is "
            "0.0625,\nso 2.75 is 44 grid steps and the pass is not a quantisation "
            "artifact.",
            fontsize=6.0, color=INK_2, ha="left", va="top", linespacing=1.4)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")


def legend_strip(ax):
    ax.axis("off")
    items = [(FILL_PASS, None, "control passed"),
             (FILL_FAIL, "////", "control failed"),
             (FILL_NONE, "....", "no verdict available")]
    for i, (face, hatch, label) in enumerate(items):
        x = i * 0.165
        ax.add_patch(Rectangle((x, 0.34), 0.026, 0.34, facecolor=face,
                               edgecolor=INK_3, lw=0.7, hatch=hatch,
                               transform=ax.transAxes))
        ax.text(x + 0.034, 0.51, label, fontsize=6.6, color=INK_2,
                va="center", transform=ax.transAxes)
    ax.text(1.0, 0.51,
            "fill = verdict class;  word = stored verdict",
            fontsize=6.2, color=INK_3, ha="right", va="center",
            transform=ax.transAxes)


def build(outdir: Path) -> None:
    fig = plt.figure(figsize=(7.5, 8.2), dpi=300)
    gs = fig.add_gridspec(
        4, 1, height_ratios=[2.9, 3.7, 0.10, 1.20],
        hspace=0.52, left=0.255, right=0.975, top=0.950, bottom=0.045)

    panel_a(fig.add_subplot(gs[0]))
    panel_b(fig.add_subplot(gs[1]))
    legend_strip(fig.add_subplot(gs[2]))
    panel_c(fig.add_subplot(gs[3]))

    outdir.mkdir(parents=True, exist_ok=True)
    for name, metadata in (
        ("figure1.pdf", PDF_METADATA),
        ("figure1.svg", SVG_METADATA),
        ("figure1.png", PNG_METADATA),
    ):
        fig.savefig(outdir / name, dpi=300, facecolor="white", metadata=metadata)
        print("wrote", outdir / name)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", default=".", type=Path)
    build(parser.parse_args().outdir)
