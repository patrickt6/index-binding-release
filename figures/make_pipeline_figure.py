#!/usr/bin/env python
"""Workflow pipeline figure for the Experimental Setup section.

Every number is taken from the shipped artifacts of the index-binding bundle:
  out/sets/distinct-60/split.json          seed, canvas, split sizes
  out/partA/main/cells.jsonl               480 rows, both legends
  out/partB/main/{part_b,analysis}.json    stage-1 grid, 18,144 rows, delta provenance
  out/partB/main-stage2/part_b.json        stage-2 grid, 11,088 rows
  experiment-readout/out/*/                v_grad, decomposition, whitening
Renders to PDF (vector, for \\includegraphics) and PNG.
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["mathtext.fontset"] = "stix"
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch

SERIF = ["Times New Roman", "DejaVu Serif"]
BLUE, ORANGE, GREEN = "#1B5AA8", "#C85A0C", "#1A7A3A"
INK, BODY, RULE, MUTED = "#141414", "#2b2b2b", "#9a9a9a", "#555555"

W, H = 2000.0, 800.0
MARGIN, GAP = 35.0, 75.0
BW = (W - 2 * MARGIN - 3 * GAP) / 4.0
COLX = [MARGIN + i * (BW + GAP) for i in range(4)]
COLC = [x + BW / 2 for x in COLX]

R1_TOP, R2_TOP, BOXH = 745.0, 405.0, 175.0
R1_BOT, R2_BOT = R1_TOP - BOXH, R2_TOP - BOXH
R1_MID, R2_MID = R1_TOP - BOXH / 2, R2_TOP - BOXH / 2
BAND_Y, RAIL_Y = 488.0, 172.0

fig = plt.figure(figsize=(20, 8), dpi=150)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
fig.patch.set_facecolor("white")


def stage(n, x, ytop, title, lines, accent):
    ax.add_patch(FancyBboxPatch(
        (x, ytop - BOXH), BW, BOXH,
        boxstyle="round,pad=0,rounding_size=9",
        facecolor="white", edgecolor=RULE, linewidth=0.9, zorder=2))
    ax.add_patch(FancyBboxPatch(
        (x, ytop - BOXH), 7.0, BOXH,
        boxstyle="round,pad=0,rounding_size=3",
        facecolor=accent, edgecolor=accent, linewidth=0, zorder=3))
    cy = ytop - 40
    ax.add_patch(Circle((x + 36, cy), 14.5, facecolor=accent,
                        edgecolor="none", zorder=4))
    ax.text(x + 36, cy - 0.5, str(n), color="white", fontsize=10,
            fontweight="bold", ha="center", va="center",
            family=SERIF, zorder=5)
    ax.text(x + 60, cy, title, color=INK, fontsize=13.5, fontweight="bold",
            ha="left", va="center", family=SERIF, zorder=5)
    for i, ln in enumerate(lines):
        ax.text(x + 24, ytop - 84 - i * 28, ln, color=BODY, fontsize=10.2,
                ha="left", va="center", family=SERIF, zorder=5)


def arrow(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch(
        (x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=15,
        linewidth=1.15, color=INK, shrinkA=0, shrinkB=0, zorder=6))


def line(x0, y0, x1, y1):
    ax.plot([x0, x1], [y0, y1], color=INK, linewidth=1.15,
            solid_capstyle="butt", zorder=6)


# ---- row 1: everything fixed before the intervention runs -------------------
stage(1, COLX[0], R1_TOP, "Stimulus generation", [
    "60 image pairs, seed 20260816",
    "448 × 448 canvas · 6 colours × 6 shapes",
    "colour and shape both differ within a pair"], BLUE)
stage(2, COLX[1], R1_TOP, "Split frozen on disk", [
    "split.json written before any model runs",
    "24 fit / 36 test, disjoint",
    "both id lists copied into every artifact"], BLUE)
stage(3, COLX[2], R1_TOP, "Behavioural gate", [
    "60 items × 8 cells = 480 forward passes",
    "both legends, A-first and B-first",
    "accuracy 1.000 — gate to proceed"], BLUE)
stage(4, COLX[3], R1_TOP, "Direction fit", [
    "24 fit items × 2 orders = 48 fit cells, 14 layers",
    "δ = mean( h[slot 0] − h[slot 1] )",
    "over image tokens, at the output of layer ℓ"], BLUE)

for i in range(3):
    arrow(COLX[i] + BW, R1_MID, COLX[i + 1] - 2, R1_MID)

# ---- the frozen-direction band ---------------------------------------------
line(COLC[3], R1_BOT, COLC[3], BAND_Y)
PILL_W, PILL_H, PILL_CX = 700.0, 54.0, 1000.0
line(COLC[3], BAND_Y, PILL_CX + PILL_W / 2, BAND_Y)
line(PILL_CX - PILL_W / 2, BAND_Y, COLC[0], BAND_Y)
for c in COLC[:3]:
    arrow(c, BAND_Y, c, R2_TOP + 2)
ax.add_patch(FancyBboxPatch(
    (PILL_CX - PILL_W / 2, BAND_Y - PILL_H / 2), PILL_W, PILL_H,
    boxstyle="round,pad=0,rounding_size=27",
    facecolor="#EAF1FB", edgecolor=BLUE, linewidth=1.0, zorder=7))
ax.text(PILL_CX, BAND_Y, "δ fitted on the 24 fit items — reused unrefitted from here on",
        color=BLUE, fontsize=12, fontweight="bold", ha="center", va="center",
        family=SERIF, zorder=8)

# ---- row 2: the intervention, its controls, and the readout ----------------
stage(5, COLX[0], R2_TOP, "Exchange and nulls", [
    "h[slot 0] −= αδ ;  h[slot 1] += αδ",
    "layers {0, 2, …, 26} × α {0.5, 1, 2} = 42 cells",
    "index / matched-random / sham — 18,144 rows"], BLUE)
stage(6, COLX[1], R2_TOP, "Controls and ceiling", [
    "layers fixed by split-half rule, 18 sel / 18 est",
    "content ceiling · presence · filler · M-RoPE",
    "{6, 10, 12, 14} × α {1, 2} — 11,088 rows"], ORANGE)
stage(7, COLX[2], R2_TOP, "Read-alignment and whitening", [
    r"$v_{\mathrm{grad}}$ from one backward pass, layers {8, 10, 12, 14}",
    "read-aligned vs orthogonal at matched norm",
    "LEACE whitening, γ ∈ {0.01, 0.05, 0.20}"], ORANGE)
stage(8, COLX[3], R2_TOP, "Analysis and verification", [
    "144 cells per (layer, α, condition)",
    "BCa bootstrap over 36 items, 10,000 resamples",
    "2,026 + 262 checks re-derived, CPU only"], GREEN)

for i in range(3):
    arrow(COLX[i] + BW, R2_MID, COLX[i + 1] - 2, R2_MID)

# ---- return rail: every per-cell row is re-derived, not summarised ---------
line(COLC[0], R2_BOT, COLC[0], RAIL_Y)
line(COLC[1], R2_BOT, COLC[1], RAIL_Y)
line(COLC[0], RAIL_Y, COLC[3], RAIL_Y)
arrow(COLC[3], RAIL_Y, COLC[3], R2_BOT - 2)
ax.text((COLC[1] + COLC[3]) / 2, RAIL_Y + 14, "raw per-cell rows",
        color=MUTED, fontsize=9.8, ha="center", va="bottom",
        family=SERIF, style="italic", zorder=7)

# ---- caption ---------------------------------------------------------------
ax.text(MARGIN, 96,
        "Stages 1–6 run in experiment-index-binding, stage 7 in experiment-readout. "
        "Stages 1–2 and 8 are CPU-only; stages 3–7 use one CUDA device "
        "(Qwen2-VL-7B-Instruct, bfloat16, transformers 4.57.6).",
        color=MUTED, fontsize=10.2, ha="left", va="center", family=SERIF)
ax.text(MARGIN, 66,
        "Every condition in stages 5–7 is applied through a single patching code path, "
        "differing only in the injected vector and its per-slot sign pattern. "
        "A cell enters a flip denominator only if its unperturbed run was correct.",
        color=MUTED, fontsize=10.2, ha="left", va="center", family=SERIF)

_ap = argparse.ArgumentParser(description=__doc__)
_ap.add_argument("--outdir", default=".", help="where to write pipeline.pdf and pipeline.png")
_args = _ap.parse_args()

_pdf = os.path.join(_args.outdir, "pipeline.pdf")
_png = os.path.join(_args.outdir, "pipeline.png")
# Metadata suppressed at the point of writing, matching make_figure.py: the PDF
# creation date carries the local timezone offset and the local hour of day.
fig.savefig(_pdf, format="pdf", facecolor="white",
            metadata={"Creator": None, "Producer": None, "CreationDate": None})
fig.savefig(_png, format="png", dpi=150, facecolor="white",
            metadata={"Software": None})
print("wrote " + _pdf)
print("wrote " + _png)
