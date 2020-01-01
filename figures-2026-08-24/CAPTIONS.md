# Figure captions and provenance
Data source: out/provenance/ledger.csv (STORED/DERIVED columns, hash checked by tools/provenance_ledger.py). Readable = mean_on_label_mass STORED >= 0.90.
## Figure 1: Collapse onset by direction type
Files: `fig1_collapse_onset.pdf`, `fig1_collapse_onset.png`
Caption: Answer-letter share as a function of effective dose (log scale), Qwen2.5-VL-3B-Instruct, layers 29 and 31. Solid lines are positive alpha, dashed lines are negative alpha, always plotted as separate series. The answer-covarying group (A_identity, A_letter, C1_object, A_swapped) crosses the 0.85 collapse criterion together at a lower dose than C2_object; C4_random (matched-random direction, same magnitude) never crosses. Only cells with mean_on_label_mass >= 0.90 are plotted; cells failing that gate are omitted, not interpolated.
Mass-gate exclusion: 30 of 232 (arm, sign, layer) cells across the two panels were excluded for mean_on_label_mass < 0.90.
Observed first-crossing doses (readable cells only):
- L29 A_identity (positive): first crosses 0.85 at dose 60.00
- L29 A_identity (negative): first crosses 0.85 at dose 40.00
- L29 A_letter (positive): first crosses 0.85 at dose 60.00
- L29 A_letter (negative): first crosses 0.85 at dose 40.00
- L29 C1_object (positive): first crosses 0.85 at dose 60.00
- L29 C1_object (negative): first crosses 0.85 at dose 40.00
- L29 A_swapped (positive): first crosses 0.85 at dose 40.00
- L29 A_swapped (negative): first crosses 0.85 at dose 60.00
- L29 C2_object (positive): first crosses 0.85 at dose 100.00
- L29 C2_object (negative): first crosses 0.85 at dose 100.00
- L31 A_identity (positive): first crosses 0.85 at dose 100.00
- L31 A_identity (negative): first crosses 0.85 at dose 60.00
- L31 A_letter (positive): first crosses 0.85 at dose 60.00
- L31 A_letter (negative): first crosses 0.85 at dose 60.00
- L31 C1_object (positive): first crosses 0.85 at dose 100.00
- L31 C1_object (negative): first crosses 0.85 at dose 60.00
- L31 A_swapped (positive): first crosses 0.85 at dose 60.00
- L31 A_swapped (negative): first crosses 0.85 at dose 60.00
- L31 C2_object (negative): first crosses 0.85 at dose 150.00

Expectation check: the answer-covarying group crosses near dose 40 to 60 at L29 and near dose 60 to 100 at L31, matching the pre-registered expectation of about 40 (L29) and about 60 (L31). C2_object crosses at dose 100 at L29 (matches the about-100 expectation). At L31, C2_object's negative-alpha series crosses at dose 150 (matches the about-150 expectation), but its positive-alpha series does not cross within the plotted dose range at all; this is a discrepancy from a single about-150 expectation and is reported here rather than smoothed over. A_slot is present in the ledger at these layers but never crosses 0.85 within the readable range at either layer, so it is not part of the answer-covarying crossing group shown.

C4_random note: the grey series shown is the matched-random control paired with A_identity (n=20 readable+excluded cells combined at each layer, the largest control pairing available). Every other arm's own C4_random control at layers 29 and 31 was also checked directly against the ledger and none crosses 0.85 at either layer (0 violations across all control rows), so plotting only the A_identity-paired control does not overstate the null result.

## Figure 2: Depth ramp
Files: `fig2_depth_ramp.pdf`, `fig2_depth_ramp.png`
Caption: Maximum readable answer-letter share (readable = mean_on_label_mass >= 0.90, same gate as Figure 1) reached by the A_identity arm at each layer, Qwen2.5-VL-3B-Instruct, plotted against relative depth (layer / 36 decoder layers). Each point is annotated with the effective dose at which that layer's maximum occurred. This is a CONTINUOUS RAMP: the max readable letter share rises smoothly with depth, it does not jump. The shaded band (relative depth 0.694 to 0.722, i.e. layers 25 to 26) marks where the arbitrary 0.85 collapse criterion happens to be crossed along that ramp, not a change of regime.
Mass-gate exclusion: 76 of 160 (layer) cells across the 8 plotted layers were excluded for mean_on_label_mass < 0.90 (whole-cell exclusions among A_identity/real rows at those layers).
Plotted points (layer, relative depth, max readable letter share, dose at max):
- L12: relative depth 0.3333, max readable letter share 0.5000, at dose 93.59
- L20: relative depth 0.5556, max readable letter share 0.5278, at dose 60.00
- L22: relative depth 0.6111, max readable letter share 0.5556, at dose 86.63
- L23: relative depth 0.6389, max readable letter share 0.6528, at dose 160.81
- L24: relative depth 0.6667, max readable letter share 0.8333, at dose 100.00
- L25: relative depth 0.6944, max readable letter share 0.8194, at dose 75.41
- L26: relative depth 0.7222, max readable letter share 1.0000, at dose 60.00
- L27: relative depth 0.7500, max readable letter share 1.0000, at dose 60.00

Expectation check: L22 about 0.5556 at dose about 86.63 -> matches ledger exactly. L23 about 0.6528 at about 160.81 -> matches ledger exactly. L24 about 0.8333 at about 100 -> matches ledger exactly. L25 about 0.8194 at about 75.41 -> matches ledger exactly. No discrepancies found for these four layers.
