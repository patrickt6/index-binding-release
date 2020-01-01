# ZERO FLIP BUT NON INERT CELLS, four late runs

O1: sham and random both 0 flips pooled, mean abs dpref BCa intervals disjoint.
O4: a zero flip cell within one grid step of the boundary, or containing an exact tie.
Grid is family specific: 0.125 Qwen2-VL, 0.03125 Idefics3.

| run | cell | pooled flips | sham abs dpref [BCa] | random abs dpref [BCa] | ratio | O1 | O4 detail |
|---|---|---|---|---|---|---|---|
| idefics3-legend-identity | L12 a1.0 random | 0/144 |  |  |  |  |  |
| idefics3-legend-identity | L12 a1.5 random | 0/144 |  |  |  |  | min |patched| 0.00000 <= one step; 1 exact ties |
| idefics3-legend-identity | L12 a3.0 random | 0/144 |  |  |  |  | min |patched| 0.00000 <= one step; 1 exact ties |
| legend-dose-identity | L10 a3.0 random | 0/144 |  |  |  |  |  |
| legend-dose-identity | L10 a3.5 random | 0/144 |  |  |  |  |  |
| legend-dose-identity | L12 a3.0 random | 0/144 |  |  |  |  |  |
| legend-dose-identity | L12 a3.5 random | 0/144 |  |  |  |  |  |
| legend-dose-identity | L14 a3.0 random | 0/144 |  |  |  |  |  |
| legend-dose-identity | L14 a3.5 random | 0/144 |  |  |  |  |  |
| legend-dose-swapped | L12 a3.0 random | 0/144 |  |  |  |  |  |
| legend-dose-swapped | L12 a3.0 sham | 0/144 | 3.288 [3.17, 3.40] | 0.815 [0.70, 0.96] | 4.03 | FIRES | min |patched| 0.00000 <= one step; 1 exact ties |
| legend-dose-swapped | L14 a3.0 random | 0/144 |  |  |  |  |  |
| legend-dose-swapped | L14 a3.5 random | 0/144 |  |  |  |  |  |

Tally over these four runs: {"zero_cells": 13, "o1_fires": 1, "o4_fires": 3, "non_inert_union": 3}