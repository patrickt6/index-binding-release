# NUMBERS-INDEX

Every numeric claim in `main.tex`, with the file and the exact key path or CSV column plus
row filter that produces it, and the value that was actually loaded.

**158 VERIFIED / 4 UNRESOLVED / 23 ABSENT / 13 CONTRADICTED, 199 claims.**

The bar for VERIFIED is deliberately high. It requires the file, the exact JSON key path or
the CSV column plus its row filter, and a value loaded with a Python interpreter and
compared to the paper at the precision the paper prints. **A four-decimal string found by
grep is not provenance and earned VERIFIED nowhere.** Where the digits appear somewhere in
the tree but the producing key cannot be named, the row says UNRESOLVED. Where an artifact
carries a different value, the row says CONTRADICTED and gives both.

Every raw artifact is opened through `experiment-index-binding/idxbind/artifacts.py`
`load_artifact`, which verifies the stored payload hash before any number is read.

`numbers_index_loads.py` beside this file re-runs every load in the table and prints each
value next to its label. It is CPU only, loads no model, and reaches no network:

```
cd <the release root>
python numbers_index_loads.py
```

| half | claims | VERIFIED | UNRESOLVED | ABSENT | CONTRADICTED |
|---|---:|---:|---:|---:|---:|
| main.tex lines 1 to 233 | 103 | 90 | 1 | 8 | 4 |
| main.tex lines 234 to 560 | 96 | 68 | 3 | 15 | 9 |
| **total** | **199** | **158** | **4** | **23** | **13** |

---

# Numeric claim index, main.tex lines 1 to 233 (Part A)

Bundle root: ``. All paths below are relative to that root.
Every VERIFIED row was loaded with `python`, CPU only, no model
loaded. Raw artifacts were opened through `experiment-index-binding/idxbind/artifacts.py::load_artifact`,
which verifies the payload hash. The re-runnable script is `loads-partA.py` beside this file.

Shorthand used in the key-path column:
- `G7` = `experiment-index-binding/out/banked-reads/READ-G7.json` (collapse ladder, Qwen2.5-VL-3B, six
  cells `A_identity`/`B1` x L27/L29/L31, 17 doses each, variants `real` and `C4_random`).
- `G1` = `.../READ-G1.json` (sub-saturation ladder, eleven cells, 17 doses).
- `G2` = `.../READ-G2.json` (cosine-matched control, 3B L29/L31 and 7B L17).
- `G4C` = `.../READ-G4C.json` (second stimulus set, B1 at L27/L29/L31, collapse doses).
- `cond[...]` = an element of `artifacts[i].conditions[j]`.

## Table

| main.tex line | number as printed | status | file (bundle-relative) | key path or CSV column + row filter | loaded value |
|---|---|---|---|---|---|
| 31 | 43 of 102 conditions | VERIFIED | `experiment-index-binding/out/banked-reads/READ-G7.json` | count of `cond[variant=="real" and gate2_constant_answer]` over all 6 artifacts; denominator = count of `cond[variant=="real"]` | 43 of 102 |
| 31-32 | random arm reaches the gate in none | VERIFIED | same | count of `cond[variant=="C4_random" and gate2_constant_answer]` | 0 of 102 |
| 37 | cosine $0.9902$ | VERIFIED | `experiment-index-binding/out/g1-norms/contrastive.json` | `payload.geometry.cosines.armA_vs_armB1["29"]` | 0.9902389645576477 |
| 40 | sham letter rate $1.0000$ | VERIFIED | `experiment-index-binding/out/analysis/legend/legend.json` | `runs["legend-dose-identity"].cells[*\|*\|sham].{cs0,cs1}.letter_changes`, grouped by the letter each side's change lands on | 203 of 203 on B, share 1.0000 |
| 40 | sham letter rate $0.8776$ | VERIFIED | same | `runs["legend-dose-swapped"]`, same reduction | 43 of 49 on A, share 0.8776 |
| 41 | 5 of 1728 rows | VERIFIED | same | `runs["legend-dose-*"].cells[*\|*\|random].{cs0,cs1}.letter_changes` summed (0 + 5); denominator `cs*.n` summed over both runs (864 + 864) | 5 of 1728 |
| 60 | layer 29 | VERIFIED | `.../READ-G7.json` | `artifacts[*].layers` for `..\g7\A_identity-L29\` and `..\g7\B1-L29\` | [29] |
| 61 | $\lvert\alpha\rvert\lVert d_\ell\rVert = 90$ | VERIFIED | same | `cond.realised_dose` at max `|alpha|` in the L29 cells | 90.0000 (both L29 cells) |
| 61 | accuracy $0.5000$ | VERIFIED | same | `cond[artifact=="..\g7\A_identity-L29\contrastive.json", variant=="real", realised_dose==90].accuracy` | 0.5000 |
| 62 | letter share $1.0000$ | VERIFIED | same | same condition, `.letter_share` | 1.0000 |
| 63 | 36 items and 72 rows | VERIFIED | same | same condition, `.n_items` / `.n_rows`; also `gates.expected_items` / `gates.expected_rows` | 36 / 72 |
| 72 | 43 of 102 conditions | VERIFIED | `.../READ-G7.json` | as line 31 | 43 of 102 |
| 72 | random reaches the gate in none | VERIFIED | same | as line 31-32 | 0 of 102 |
| 72 | second, disjoint 60-pair stimulus set | UNRESOLVED | `experiment-index-binding/out/g4c/B1-L27/contrastive.json` | `provenance.argv[2]` names `out/sets/collaborator-colour-60`, and that directory is not in the bundle | set name resolves, pair count and disjointness do not |
| 72 | to within one rung of the dose ladder in all six sign-by-layer comparisons | VERIFIED | `.../READ-G4C.json` and `.../READ-G7.json` | onset per cell and sign = min `cond.realised_dose` over `cond[variant=="real", sign, letter_share>=0.85]`, G4C B1 vs G7 B1 | G4C 40/60, 32/50, 50/60 vs G7 40/75, 40/60, 50/60; max gap one rung in all six |
| 74 | accuracy toward $0.0000$ (not observed) | VERIFIED | `.../READ-G7.json` | min `cond.accuracy` over all 204 conditions | 0.5000, never below |
| 74 | accuracy $0.5000$ with letter share $1.0000$ | CONTRADICTED | same | over the 43 gate-reaching `real` conditions, the (letter_share, accuracy) pairs | 39 of 43 are exactly (1.0000, 0.5000); the other four are (0.9861, 0.5139), (0.9444, 0.5556), (0.9028, 0.5972), (0.8611, 0.6389) |
| 74 | $0.7457$ logits | VERIFIED | `experiment-readout/out/necessity-main/necessity.json` | `payload.results["L12\|s1.0"].margins.intact.mean` minus `...remove_delta.mean` | 0.745660 |
| 74 | $6.2257$ logit mean margin | VERIFIED | same | `payload.results["L12\|s1.0"].margins.intact.mean` | 6.225694 |
| 74 | $0.0043$ | VERIFIED | same | `payload.results["L12\|s1.0"].margins.intact.mean` minus `...remove_random.mean` | 0.004340 |
| 74 | cosine $0.9902$ | VERIFIED | `.../g1-norms/contrastive.json` | `payload.geometry.cosines.armA_vs_armB1["29"]` | 0.9902389645576477 |
| 76 | $1.0000$ and $0.8776$ | VERIFIED | `.../analysis/legend/legend.json` | as line 40 | 1.0000 and 0.8776 |
| 76 | 5 of 1728 rows | VERIFIED | same | as line 41 | 5 of 1728 |
| 114 | $60$ pairs (counterbalance experiment) | ABSENT | none | no set directory in `experiment-index-binding/out/sets/` corresponds to this experiment | eight sets present, none matching |
| 114 | $224 \times 224$ images | ABSENT | none | `out/sets/*/split.json` key `canvas` over every set in the bundle | every set is canvas 448 |
| 114 | six colours correct in A exactly ten times and in B exactly ten times | ABSENT | none | no manifest for a counterbalanced colour set is in the bundle. For reference, `out/sets/distinct-60/split.json` `check.slot_counts.colour` is 15/6, 7/10, 7/12, 9/8, 13/9, 9/15, which is not 10/10 | not present |
| 114 | layers $27, 29, 31$, where $\lVert d\rVert$ is largest | CONTRADICTED | `experiment-index-binding/out/q25vl3b-normcheck/contrastive.json` | `payload.directions_l2.A_identity` and `.B1` by layer | A_identity: L31 98.16 but L32 104.92 and L34 122.87. B1: L31 91.56 but L32 96.21 and L34 112.41. L27/29/31 are not the maxima |
| 114 | $\alpha \in \{-2,-1,+1,+2\}$ | ABSENT | none | no artifact in the bundle carries those alphas; every 3B run uses fractional alphas chosen to hit a dose grid (`provenance.config.alphas`) | not present |
| 114 | $1{,}800$ logged rows | ABSENT | none | no artifact or ledger row reports this total | not present |
| 114 | at most $1{,}560$ distinct forward passes | ABSENT | none | no artifact or ledger row reports a forward-pass count | not present |
| 114 | 120 of 120 shape correct at $\alpha = 0$ | ABSENT | none | no artifact carries a 120-item shape baseline | not present |
| 114 | 118 of 120 colour correct at $\alpha = 0$ | ABSENT | none | no artifact carries a 120-item colour baseline | not present |
| 114 | $60$ pairs (legend swap experiment) | VERIFIED | `experiment-index-binding/out/sets/distinct-60/split.json` | `n_items` | 60 |
| 114 | $448 \times 448$ images | VERIFIED | same | `canvas` | 448 |
| 114 | stimulus seed $20260816$ | VERIFIED | same | `seed` | 20260816 |
| 114 | $24$ fitting items | VERIFIED | same | `len(fit_ids)`, and `fit_ids` count field | 24 |
| 114 | $36$ evaluation items | VERIFIED | same | `len(test_ids)` | 36 |
| 114 | $72$ scored rows per condition | VERIFIED | `.../READ-G7.json` | `gates.expected_rows`, and `cond.n_rows` on every one of the 204 conditions | 72 |
| 126 | onset differs between the two signs by one to two rungs at every layer | CONTRADICTED | `.../READ-G7.json` | per-cell onsets (see lines 147-152) indexed into the collapse ladder [21,26,32,40,50,60,75,90] | gaps are 3, 2, 2, 3, 2, 1 rungs. Two cells (A_identity L27 and B1 L27, 40 to 75) differ by three rungs |
| 127 | 102 conditions | VERIFIED | same | count of `cond[variant=="real"]` | 102 |
| 127 | six cells at 17 doses | VERIFIED | same | `len(artifacts)` = 6; `len(artifacts[i].alphas)` = 17 | 6 and 17 |
| 128 | 43 of those conditions | VERIFIED | same | as line 31 | 43 |
| 128-129 | matched random at none of them | VERIFIED | same | as line 31-32 | 0 |
| 131 | mean on-label mass between 0.9961 and 0.9995 | VERIFIED | same | min and max of `cond[variant=="C4_random"].mean_on_label_mass_derived` | 0.996115 and 0.999527 |
| 131 | 96 of its conditions sit at non-zero dose | VERIFIED | same | count of `cond[variant=="C4_random" and alpha != 0]` | 96 |
| 135 | 36 items per condition | VERIFIED | same | `cond.n_items` on all 204 conditions | 36 |
| 136 | 72 rows | VERIFIED | same | `cond.n_rows` on all 204 conditions | 72 |
| 137 | letter share gate $0.85$ | VERIFIED | same | `gates.gate2_constant_answer_gate` | 0.85 |
| 139 | every cell has mean on-label mass at least $0.9960$ | VERIFIED | same | per cell, mean of `cond[variant=="real"].mean_on_label_mass_derived` | cell means 0.998836 to 0.999154. (The per-condition minimum is 0.995972 in B1-L27, which is marginally below 0.9960 but rounds to it; the claim is stated per cell and holds per cell.) |
| 139 | readability gate $0.90$ | VERIFIED | same | `gates.gate1_mass_gate` | 0.9 |
| 147 | Index L27, onset negative 40 | VERIFIED | `.../READ-G7.json`; cross-checked in `experiment-index-binding/out/provenance/summary.csv` | min `cond.realised_dose` over `cond[artifact=="..\g7\A_identity-L27\", variant=="real", alpha<0, letter_share>=0.85]`; CSV row `artifact_path=out/g7/A_identity-L27/contrastive.json, arm=A_identity, real_or_control=real, alpha_sign=negative`, column `collapse_onset_effective_dose_DERIVED` | 40 (40.00004597) |
| 147 | Index L27, onset positive 75 | VERIFIED | same | same, `alpha>0` / `alpha_sign=positive` | 75 (75.00002807) |
| 148 | Index L29, onset negative 40 | VERIFIED | same | `..\g7\A_identity-L29\`, negative | 40 (40.00005325) |
| 148 | Index L29, onset positive 60 | VERIFIED | same | same, positive | 60 (60.00004247) |
| 149 | Index L31, onset negative 50 | VERIFIED | same | `..\g7\A_identity-L31\`, negative | 50 (50.00007057) |
| 149 | Index L31, onset positive 75 | VERIFIED | same | same, positive | 75 (75.00000770) |
| 150 | Colour L27, onset negative 40 | VERIFIED | same | `..\g7\B1-L27\`, negative | 40 (39.99996024) |
| 150 | Colour L27, onset positive 75 | VERIFIED | same | same, positive | 75 (75.00027598) |
| 151 | Colour L29, onset negative 40 | VERIFIED | same | `..\g7\B1-L29\`, negative | 40 (39.99998294) |
| 151 | Colour L29, onset positive 60 | VERIFIED | same | same, positive | 60 (59.99997441) |
| 152 | Colour L31, onset negative 50 | VERIFIED | same | `..\g7\B1-L31\`, negative | 50 (49.99999083) |
| 152 | Colour L31, onset positive 60 | VERIFIED | same | same, positive | 60 (60.00000731) |
| 154 | Matched random, all six cells, none / none | VERIFIED | same | `summary.csv` `collapse_onset_effective_dose_DERIVED` on all `real_or_control=C4_random` g7 rows | "none" in all 12 sign-by-cell rows |
| 163 | 43 of 102 conditions, control at none | VERIFIED | `.../READ-G7.json` | as line 31 | 43 of 102, 0 of 102 |
| 167 | pre-registered gate of $0.85$ | VERIFIED | same | `gates.gate2_constant_answer_gate` | 0.85 |
| 175 | at and above onset, accuracy $0.5000$ and letter share $1.0000$ | CONTRADICTED | same | as line 74 | exact at 39 of the 43 gate-reaching conditions; the onset rung itself in four cells reads 0.9861/0.5139, 0.9444/0.5556, 0.9028/0.5972 and 0.8611/0.6389 |
| 178-179 | accuracy toward $0.0000$, not observed at any dose in any cell | VERIFIED | same | min `cond.accuracy` over all 204 conditions | 0.5000 |
| 184 | eleven cells | VERIFIED | `.../READ-G1.json` | `len(artifacts)` | 11 |
| 185 | effective doses from $1.5$ to $21$ | VERIFIED | same | `dose_ladder` | [1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0] |
| 185-186 | unsteered letter share of $0.5000$ | VERIFIED | same | `cond[variant=="real", alpha==0].letter_share` in all eleven cells | 0.5000 |
| 186 | 15 of 187 conditions | VERIFIED | same | count of `cond[variant=="real", letter_share != 0.5]`; denominator = count of `cond[variant=="real"]` | 15 of 187 |
| 186 | largest departure $0.5278$ | VERIFIED | same | max `cond[variant=="real"].letter_share` | 0.5278 |
| 186-187 | two items of 72 | VERIFIED | same | derived: 0.5278 x 72 = 38 rows on the modal letter, against 36 at a share of 0.5000 | 38 minus 36 = 2 |
| 187 | accuracy never falls below $0.9722$ | VERIFIED | same | min `cond[variant=="real"].accuracy` | 0.9722 |
| 188 | 0 of 187 for the matched random control | VERIFIED | same | count of `cond[variant=="C4_random", letter_share != 0.5]` | 0 of 187 |
| 189 | 0 of 51 for the off-target direction | VERIFIED | same | restricted to the three `..\g1\B2-*` cells: count of `cond[variant=="real", letter_share != 0.5]` out of `cond[variant=="real"]` | 0 of 51 |
| 195-196 | all $1{,}296$ measured cells, answer unchanged | VERIFIED | `experiment-readout/out/necessity-main/necessity.json` and `.../cells.jsonl` | `payload.n_rows`; and in `cells.jsonl`, count of rows with `clean_label != patched_label` out of 1296 lines | 1296 rows, 0 changed |
| 197 | mean intact margin $6.2257$ | VERIFIED | `.../necessity.json` | `payload.results["L10\|s1.0"].margins.intact.mean` (identical at L12 and L14) | 6.225694 |
| 198 | $0.1745$ logits at layer 10 | VERIFIED | same | `results["L10\|s1.0"].margins.intact.mean` minus `...remove_delta.mean` | 0.174479 |
| 198 | $0.7457$ at layer 12 | VERIFIED | same | same at `L12\|s1.0` | 0.745660 |
| 198 | $0.6094$ at layer 14 | VERIFIED | same | same at `L14\|s1.0` | 0.609375 |
| 199 | $0.1198$ of the margin | VERIFIED | same | derived: 0.745660 / 6.225694 | 0.119771 |
| 200 | $0.0043$ logits at layer 12 (matched random) | VERIFIED | same | `results["L12\|s1.0"].margins.intact.mean` minus `...remove_random.mean` | 0.004340 |
| 201-202 | no item begins closer than $4.0$ logits of margin | VERIFIED | `.../necessity-main/cells.jsonl` | min of `clean_margin` over all 1296 lines | 4.000000 |
| 202 | largest single-item removal cost $3.5$ logits | VERIFIED | same | max of `clean_margin - patched_margin` over all 1296 lines (and over the 432 `condition=="remove_delta"` lines) | 3.500000 |
| 209 | layers 10, 12 and 14 | VERIFIED | `experiment-index-binding/out/analysis/legend/legend.json` | cell keys of `runs["legend-dose-identity"].cells`, prefix before the first backtick pipe | L10, L12, L14 |
| 209 | $864$ scored rows per arm | VERIFIED | same | sum of `cells[*\|*\|<arm>].{cs0,cs1}.n` per arm, per run | 864 for index, random and sham, in both runs |
| 209-210 | sham changes the answer 203 times, identity legend | VERIFIED | same | sum of `cells[*\|*\|sham].{cs0,cs1}.letter_changes` in `runs["legend-dose-identity"]` | 203 |
| 210 | 49 under the swapped legend | VERIFIED | same | same in `runs["legend-dose-swapped"]` | 49 |
| 211 | rates of $1.0000$ and $0.8776$ | VERIFIED | same | changes grouped by landing letter (the letter that is not `cs*.clean_labels[0]`), modal share | identity 203/203 = 1.0000; swapped 43/49 = 0.8776 |
| 211 | $0.6847$ and $0.5198$ for the fitted direction | VERIFIED | same | same reduction on `cells[*\|*\|index]` | identity 417 of 609 = 0.6847; swapped 354 of 681 = 0.5198 |
| 212-213 | random changes no answer under identity, 5 under swapped, all on one letter | VERIFIED | same | same reduction on `cells[*\|*\|random]` | 0; and 5, all landing on B |
| 221-222 | 3B layer 29: the control departs at exactly the two doses at which the fitted direction departs | VERIFIED | `.../READ-G2.json` | in `..\g2\3B-L29-Aid\`, the set of `cond.alpha` with `letter_share != 0.5`, for `variant=="real"` and for `variant=="C6_cosmatched"` | both are {-0.28072 (dose 21), -0.20052 (dose 15)} |
| 222-223 | identical letter share and accuracy at both | VERIFIED | same | `letter_share` / `accuracy` of those four conditions | real 0.5278/0.9722 and 0.5278/0.9722; C6 0.5278/0.9722 and 0.5278/0.9722 |
| 223-224 | layer 31: control at two doses, fitted at one | VERIFIED | same | in `..\g2\3B-L31-Aid\`, departure counts by variant | C6 2 (0.5278 and 0.5139), real 1 (0.5278) |
| 224 | norm-matched arm stays at $0.5000$ and $1.0000$ at every dose in the same cells | VERIFIED | same | `cond[variant=="C4_random"]` in the two 3B cells: distinct `letter_share` and `accuracy` values | letter share 0.5000 and accuracy 1.0000 at all 34 conditions |
| 226 | letter share of $0.5278$ against a baseline of $0.5000$ | VERIFIED | same | max `letter_share` over all G2 conditions; `letter_share` at `alpha==0` | 0.5278 and 0.5000 |
| 226-227 | two items of 72 | VERIFIED | same | derived as at line 186-187 | 38 minus 36 = 2 |
| 227 | no cell in the battery reaches the constant-answer gate | VERIFIED | same | count of `cond[gate2_constant_answer]` over all 153 G2 conditions | 0 |
| 229 | 7B layer 17: all three arms flat at every dose | VERIFIED | same | in `..\g2\7B-L17-Aid\`, departures from `letter_share == 0.5` by variant | real 0, C4_random 0, C6_cosmatched 0 |
| 230 | cosine of $0.34$ with the answer-letter axis | VERIFIED | `experiment-index-binding/out/g2/7B-L17-Aid/contrastive.json` | `payload.geometry.cosines.armAletter_vs_armA["17"]` | 0.3414483070373535 |
| 230-231 | $0.94$ at the 3B layer 29 | VERIFIED | `experiment-index-binding/out/g1-norms/contrastive.json` | `payload.geometry.cosines.armAletter_vs_armA["29"]` | 0.9358416795730591 |
| 231 | $0.96$ at the 3B layer 31 | VERIFIED | same | `payload.geometry.cosines.armAletter_vs_armA["31"]` | 0.9597802162170410 |

### Numbers in range that are definitional, not empirical

These are excluded from the tally because they state a measurement convention or an arithmetic identity
rather than a loaded observation, and no artifact could confirm or refute them:

- line 61-62, "accuracy $0.5000$, which is what a fixed letter scores on a letter-balanced set" (the
  gloss, not the measured 0.5000, which is verified above).
- line 89, "$1.0000$ is intact behaviour, $0.0000$ is what an exchange of the two pictures would
  produce, and $0.5000$ is what a fixed answer letter scores by arithmetic".
- line 99, "flip accuracy from $1$ to $0$" and "$Acc(\alpha) = 0.5$".
- line 105, "$\mathbb{E}[r_k] = 0$".
- line 176-177, "a constant answer letter scores exactly one half by arithmetic".

## What is ABSENT or CONTRADICTED, and the check that would settle it

**ABSENT, all from the Experimental Setup paragraph at line 114, and all belonging to the attribute
counterbalance experiment.** The release bundle contains no artifact from that experiment at all. Every
stimulus set in `experiment-index-binding/out/sets/` is a 448-pixel canvas, there is no 60-pair colour
counterbalanced manifest, and the provenance ledger (`out/provenance/ledger.csv`, 3246 rows across
seventeen run families) has no family that could hold it. The specific missing numbers are: the 60 pairs
of that experiment, the $224 \times 224$ image size, the claim that each of the six colours is correct in
picture A exactly ten times and in picture B exactly ten times, the injection doses
$\alpha \in \{-2,-1,+1,+2\}$, the $1{,}800$ logged rows, the at most $1{,}560$ distinct forward passes,
and the matched baseline difficulty of 120 of 120 shape and 118 of 120 colour items correct at
$\alpha = 0$. What would settle them: the run directory and stimulus manifest for that experiment have to
be added to the bundle, or the sentences have to be sourced to whichever machine holds them. Note that a
related gap sits next to this one: the results the paper attributes to Qwen2.5-VL-3B (Table 1, Figure 1,
Section 4.2) were in fact produced on the 448-pixel `distinct-60` set with 36 test items and 72 rows, not
on a 224-pixel 60-pair set, so the setup paragraph and the results section do not currently describe the
same run.

**UNRESOLVED, line 72, the "second, disjoint 60-pair stimulus set".** The G4C results are present and the
onset agreement is verified, but `out/g4c/B1-L27/contrastive.json` `provenance.argv` names
`out/sets/collaborator-colour-60`, and that set directory is not in the bundle. Neither the pair count nor the
disjointness from `distinct-60` can be loaded. What would settle it: ship
`out/sets/collaborator-colour-60/split.json` and `manifest.jsonl`, then compare item seeds against
`distinct-60` the way `out/sets/SEED-OVERLAP-NOTICE.md` does, because that notice documents an earlier
case where two sets that looked disjoint by item id were near duplicates by seed.

**CONTRADICTED, line 114, "layers $27, 29, 31$, where $\lVert d\rVert$ is largest".**
`out/q25vl3b-normcheck/contrastive.json` `payload.directions_l2` gives, for `A_identity`, L27 77.50,
L29 74.81, L31 98.16, but L32 104.92 and L34 122.87; for `B1`, L31 91.56 against L32 96.21 and L34
112.41. The norm is still rising at the deepest layer measured, so 27, 29 and 31 are not where it is
largest. What would settle it: either restate the sentence as "at the three layers we sweep" or "in the
upper third of the stack", or, if the claim is meant about the 224-pixel counterbalance run rather than
this one, produce that run's norm table.

**CONTRADICTED, line 126, "onset differs between the two signs by one to two rungs of the ladder at every
layer we test".** Indexing the verified onsets into the collapse ladder [21, 26, 32, 40, 50, 60, 75, 90],
the six sign gaps are 3, 2, 2, 3, 2 and 1 rungs. Both L27 cells go from 40 on the negative sign to 75 on
the positive sign, which is three rungs (40 to 50 to 60 to 75). What would settle it: change the sentence
to "one to three rungs", which the table on the same page already shows.

**CONTRADICTED, lines 74 and 175, "at and above onset the model's accuracy is $0.5000$ and its letter
share is $1.0000$".** Of the 43 conditions that reach the 0.85 constant-answer gate, 39 read exactly
(1.0000, 0.5000). Four do not, and they are the onset rung itself in the cells where onset is marginal:
(0.9861, 0.5139), (0.9444, 0.5556), (0.9028, 0.5972) and (0.8611, 0.6389). The claim is true above onset
and not at it. What would settle it: change "at and above onset" to "above onset", or say "at 39 of the
43 gate-reaching conditions", and quote the four exceptions.

PART A: 90 VERIFIED / 1 UNRESOLVED / 8 ABSENT / 4 CONTRADICTED (103 total)


---

# Numeric-claim index, main.tex lines 234-560 (Part B)

Scope: `sec:results-c6` / `sec:results-controls-collapse`, `sec:results-generality` (incl. `tab:bridge`),
`sec:results-cosine`, `sec:analysis`, the Conclusion, `sec:limitations`, and the appendices that fall
inside line 560.

Every VERIFIED row below was loaded with `python` through
`idxbind.artifacts.load_artifact` (hash-verifying) or a direct `json.load`, by the script
`loads-partB.py` in this folder. Paths are relative to ``.
Short-hand used in the key-path column: `cond(v,a)` = an entry of
`payload.causal.conditions["<arm>|<variant>|L<layer>|a<alpha>"]`; `letter_share` and `accuracy` are
DERIVED per the rule banked in `out/banked-reads/READ-G7.json -> derivations`
(`letter_share = max(Counter(rows[].chosen))/n`, `accuracy = mean(rows[].chosen == rows[].gt_label)`).

| main.tex line | number as printed | status | file (bundle-relative) | key path or CSV column + row filter | loaded value |
|---|---|---|---|---|---|
| 240 | arms `A_identity` and `B1`, layers 27, 29, 31 | VERIFIED | `experiment-index-binding/out/g8-cosmatched-collapse/{A_identity,B1}-L{27,29,31}/contrastive.json` | `payload.layers`; `provenance.argv --inject` | 6 cells; layers [27],[29],[31]; injects A_identity, B1 |
| 241-242 | doses 21, 26, 32, 40, 50, 60, 75, 90, both signs | VERIFIED | same 6 artifacts | `abs(payload.alphas[i]) * payload.geometry.norms[arm][layer]` | [21.0, 26.0, 32.0, 40.0, 50.0, 60.0, 75.0, 90.0], 8 positive + 8 negative |
| 242 | 36 items | VERIFIED | `.../g8-cosmatched-collapse/A_identity-L29/contrastive.json` | `len(set(cond.rows[].item_id))` | 36 |
| 242 | "two label assignments" | CONTRADICTED | same | `set(cond.rows[].legend_id)`, `set(cond.rows[].labels)`, `Counter(cond.rows[].order)` | legend_ids = {identity} only; labels always ("A","B"); the two rows per item differ in `order` (36x (0,1) + 36x (1,0)), i.e. presentation order, not label assignment |
| 242 | 72 rows per cell | VERIFIED | same | `len(cond.rows)` | 72 |
| 243 | stimulus seed 20260819 | VERIFIED (mislabelled) | `.../g8-cosmatched-collapse/B1-L29/contrastive.json` | `provenance.config.seed` | 20260819. This is the RUN seed. The stimulus set's own seed is 20260816 (`out/sets/distinct-60/split.json -> seed`). |
| 243 | 16 non-zero doses, six cells, 96 conditions per arm | VERIFIED | 6 g8 artifacts | count of `payload.causal.conditions` with variant fixed and alpha != 0 | 96 for each of real, C4_random, C6_cosmatched |
| 244 | mean on-label mass at least 0.9934 | VERIFIED (to 4dp) | 6 g8 artifacts | min over conditions of `mean(rows[].on_label_mass)` | 0.9933853978501348 (rounds to 0.9934; strictly 1.5e-5 below the printed floor) |
| 245 | lowest single-row on-label mass 0.9824 | VERIFIED | 6 g8 artifacts | min over all rows of `rows[].on_label_mass` | 0.9824022650718689 |
| 246 | 0.90 readability gate | VERIFIED | `experiment-index-binding/out/banked-reads/READ-G7.json` | `gates.gate1_mass_gate` | 0.9 |
| 248 | 204 of 204 conditions reproduce bit for bit | VERIFIED | `out/g7/<cell>/contrastive.json` vs `out/g8-cosmatched-collapse/<cell>/contrastive.json` | byte-compare of `payload.causal.conditions[k].rows` for every k with variant in {real, C4_random} | 204 of 204 identical |
| 252 | norm-matched arm reaches gate in 0 of 96 | VERIFIED | 6 g8 artifacts | count of C4_random conditions with `letter_share >= gates.gate2_constant_answer_gate` (0.85) | 0 of 96 |
| 252-253 | letter share 0.5000, accuracy 1.0000 in every one of 96 | VERIFIED | 6 g8 artifacts | set of derived letter_share / accuracy over the 96 C4_random conditions | {0.5} and {1.0} |
| 256, 290 | doses up to 90 | VERIFIED | 6 g8 artifacts | max realised dose | 90.0 |
| 261 | cosine-matched reaches gate in 43 of 96 | VERIFIED | 6 g8 artifacts | count of C6_cosmatched conditions with letter_share >= 0.85 | 43 |
| 261 | fitted arm reaches gate in 43 of 96 | VERIFIED | 6 g8 artifacts | count of real conditions with letter_share >= 0.85 | 43 |
| 262 | per-cell counts within one in all six cells | VERIFIED | 6 g8 artifacts | per-cell gate counts real vs C6 | real {7,8,6,7,8,7}, C6 {7,8,7,7,8,6}; max abs difference 1 |
| 263 | onset identical in 10 of 12 sign-by-layer comparisons | VERIFIED | 6 g8 artifacts | lowest realised dose reaching the gate, per arm x layer x sign | 10 of 12 identical |
| 264-266 | C6 one rung earlier at `A_identity` L31 positive; one rung later at `B1` L31 positive | VERIFIED | `.../g8-cosmatched-collapse/{A_identity,B1}-L31/contrastive.json` | same onset derivation | A_identity L31 pos: real 75.0, C6 60.0 (earlier). B1 L31 pos: real 60.0, C6 75.0 (later). |
| 267 | 90 of 96 departures, fitted arm | VERIFIED | 6 g8 artifacts | count of real conditions with letter_share != 0.5000 | 90 |
| 267 | 88 of 96 departures, cosine-matched arm | VERIFIED | 6 g8 artifacts | count of C6_cosmatched conditions with letter_share != 0.5000 | 88 |
| 267-268 | 0 of 96 departures, norm-matched arm | VERIFIED | 6 g8 artifacts | count of C4_random conditions with letter_share != 0.5000 | 0 |
| 269-271 | norm ratio 1.000000 in all six cells, max realised-dose error 0.000% | UNRESOLVED | 6 g8 artifacts | no per-variant norm is stored; `payload.geometry.norms` holds one norm per arm and the C6/C4 draws are norm-matched by construction in `idxbind/hooks.py` | the ratio is true by construction, but no artifact stores a measured control-arm norm to compare, so the printed 1.000000 / 0.000% cannot be read off any key |
| 279 | cosine 0.8838 at layer 27 | CONTRADICTED | `experiment-index-binding/out/c6-cosine-bank/c6_cosines.json` | `layers.L27.mean` | 0.8820286914993192 (the file itself records `paper_value: 0.8838`, `reproduces_paper_to_4dp: false`) |
| 279 | cosine 0.8765 at layer 29 | CONTRADICTED | same | `layers.L29.mean` | 0.8750527360030371 (`paper_value: 0.8765`, `reproduces_paper_to_4dp: false`) |
| 279 | cosine 0.9213 at layer 31 | CONTRADICTED | same | `layers.L31.mean` | 0.920792000564186 (`paper_value: 0.9213`, `reproduces_paper_to_4dp: false`) |
| 278 | over 20 draws | VERIFIED | same | `n_draws` | 20 |
| 280 | matched cosine 0.9395, 0.9358, 0.9598 | VERIFIED | `.../g8-cosmatched-collapse/A_identity-L{27,29,31}/contrastive.json` | `payload.geometry.cosines.armAletter_vs_armA["<L>"]` | 0.9394928216934204, 0.9358416795730591, 0.959780216217041 |
| 281 | 2048 dimensions | VERIFIED | `out/c6-cosine-bank/c6_cosines.json` | `hidden_size` | 2048 |
| 282 | "between 0.88 and 0.92 of its alignment" | CONTRADICTED | `out/c6-cosine-bank/c6_cosines.json` | `layers.L*.mean` and `.min` | measured means 0.8751 to 0.9208; L29 min single draw 0.8709. The lower end of the stated range is above the measured L29 value. |
| 302 | two disjoint 60-pair stimulus sets | VERIFIED | `out/g4c/B1-L29/contrastive.json`, `out/g8-cosmatched-collapse/B1-L29/contrastive.json` | `payload.split.fit + payload.split.test`; `provenance.argv --set` | 60 items each (`collaborator-colour-60`, `distinct-60`); intersection = 0 |
| 303 | onset within one rung in all six comparisons; identical in three of six | VERIFIED | g4c B1-L{27,29,31} vs g8 B1-L{27,29,31} | onset derivation as above | see tab:bridge rows; 3 identical, 3 differ by exactly one rung |
| 305 | collaborator's set turns over lower in all three disagreements | VERIFIED | same | same | Set A lower at L27 pos (60 vs 75), L29 neg (32 vs 40), L29 pos (50 vs 60) |
| 306 | matched random departs in 0 of 51 conditions on each set | VERIFIED | g4c B1-L{27,29,31}; g8 B1-L{27,29,31} | count of C4_random conditions (17 alphas x 3 layers) with letter_share != 0.5000 | 0 of 51 on Set A; 0 of 51 on Set B |
| 308, 416 | 58 or 59 of 60 items shared (withdrawn replication) | ABSENT | - | - | no artifact in the bundle carries the withdrawn three-way replication or its overlap counts |
| 312 | Idefics3-8B-Llama3, layer 21 | VERIFIED | `out/g3b/idefics3-Aid/contrastive.json`, `out/g3b/idefics3-Asw/contrastive.json` | `payload.layers` | [21] in both |
| 313 | both arms reach a constant answer at the top of the ladder | VERIFIED | same two artifacts | max derived letter_share over real conditions | 1.0 in both arms |
| 314 | matched random never exceeds letter share 0.5278 | VERIFIED | same two artifacts | max derived letter_share over C4_random conditions | 0.5277777777777778 in both |
| 314-315 | only two of the eight arms | UNRESOLVED | whole `out/` tree | `provenance.argv --inject` across all `contrastive.json` | 12 distinct injected direction names; the 8 core arms are A_identity, A_swapped, A_letter, A_slot, B1, B2, C1_object, C2_object (plus A_identity_noimg, A_identity_shuffled, B1_grey, H2_imagetoken as auxiliary directions). No artifact declares an "arm count", so 8 is my reading, not a stored value. |
| 316, 414 | unsteered on-label mass 0.0253 | VERIFIED | `out/g3b/idefics3-Aid/contrastive.json` | `mean(cond(real, a0.0).rows[].on_label_mass)` | 0.025312352230759276 |
| 317, 414 | 0.90 readability threshold | VERIFIED | `out/banked-reads/READ-G3b.json` | `gates.gate1_mass_gate` | 0.9 |
| 325-326 | both sets contain 60 image pairs; rungs 21, 26, 32, 40, 50, 60, 75, 90 | VERIFIED | g4c and g8 B1 artifacts | split sizes; realised dose ladder | 60 and 60; [21, 26, 32, 40, 50, 60, 75, 90] on both |
| 332 | L27 negative: Set A 40, Set B 40 | VERIFIED | `out/g4c/B1-L27`, `out/g8-cosmatched-collapse/B1-L27` | onset derivation, negative sign | 40.0 and 40.0 |
| 333 | L27 positive: Set A 60, Set B 75 | VERIFIED | same | onset derivation, positive sign | 60.0 and 75.0 |
| 334 | L29 negative: Set A 32, Set B 40 | VERIFIED | `out/g4c/B1-L29`, `out/g8-cosmatched-collapse/B1-L29` | onset derivation | 32.0 and 40.0 |
| 335 | L29 positive: Set A 50, Set B 60 | VERIFIED | same | onset derivation | 50.0 and 60.0 |
| 336 | L31 negative: Set A 50, Set B 50 | VERIFIED | `out/g4c/B1-L31`, `out/g8-cosmatched-collapse/B1-L31` | onset derivation | 50.0 and 50.0 |
| 337 | L31 positive: Set A 60, Set B 60 | VERIFIED | same | onset derivation | 60.0 and 60.0 |
| 346, 365 | colour vs index cosine 0.9902 at layer 29 | VERIFIED | `.../g8-cosmatched-collapse/A_identity-L29/contrastive.json` | `payload.geometry.cosines.armA_vs_armB1["29"]` | 0.9902389645576477 |
| 346-347 | object-attribute at 0.9859 and 0.9882 | VERIFIED | `.../A_identity-L{29,27}/contrastive.json` | `payload.geometry.cosines.armA_vs_armC1["<L>"]` | L29 0.985868513584137, L27 0.9881807565689087. Note L31 is 0.9880048036575317 and is not among the two printed values. |
| 348 | off-target cosine below 0.49 | VERIFIED | `.../A_identity-L{27,29,31}/contrastive.json` | `payload.geometry.cosines.armA_vs_armB2["<L>"]` | -0.4734, -0.4326, -0.4346 (max abs 0.4734) |
| 348-349 | off-target norm roughly 35 times smaller | UNRESOLVED | `.../A_identity-L{27,29,31}/contrastive.json` | `payload.geometry.norms.A_identity["<L>"] / payload.geometry.norms.B2["<L>"]` | 43.58 (L27), 37.34 (L29), 38.67 (L31). No artifact carries 35; the derivation that yields 35 is not reproducible. |
| 354 | item-specific residual at 0.73, 0.74, 0.70 of the mean vector length | ABSENT | - | - | the bundle stores only the mean directions and their norms; no per-pair delta_k tensor or residual-length analysis exists |
| 355-357 | uncorrelated-residual model reproduces the measured pairwise cosines, sign change at early layers | ABSENT | - | - | no per-item pairwise-cosine artifact in the bundle |
| 363, 418 | 120 of 120 shape and 118 of 120 colour at alpha = 0 | ABSENT | - | - | the attribute-counterbalance (colour direction applied to a shape query) experiment is not in the bundle at all: 0 artifacts contain a colour or shape query string, no 224px stimulus set, no L4 rig record |
| 363, 439 | accuracy landmarks 1.0000 / 0.0000 / 0.5000 | VERIFIED (as landmarks) | 6 g8 artifacts | derived accuracy at alpha=0, and at gate-crossing conditions | alpha=0 accuracy 1.0 everywhere; at gate crossings accuracy is 0.5000 to 0.6389, never near 0.0000 |
| 370-372 | Conclusion: sham letter-lock ("lands on one letter harder than the arm it controls") | n/a, no printed number | `experiment-index-binding/out/analysis/legend/legend.json` | `runs.legend-dose-*.cells["L*|a*|sham"]` | the conclusion in lines 369-372 prints no numeric value; the sham cells exist in legend.json but no number in this line range needs checking |
| 383 | two of the NINE arms ran on Idefics3 | CONTRADICTED | whole `out/` tree | `provenance.argv --inject` inventory | the injected-arm inventory gives 8 core arms (12 direction names in all), and line 314 of the same paper says "eight arms". No reading of the bundle produces nine. |
| 383 | Qwen2.5-VL-3B-Instruct and Qwen2-VL-7B-Instruct carry every number | VERIFIED | whole `out/` tree | `provenance.argv --model` | Qwen2.5-VL-3B-Instruct, Qwen2-VL-7B-Instruct, Idefics3-8B-Llama3 (plus llava-onevision and SmolVLM2 in `partA` entry probes only) |
| 386-387 | Qwen2.5-VL-3B only, arms A_identity and B1, layers 27/29/31, seed 20260819 | VERIFIED | 6 g8 artifacts | `provenance.argv --model/--inject/--layers`, `provenance.config.seed` | as printed (seed is the run seed; see line 243 note) |
| 388 | Qwen2-VL-7B cell at layer 17 | VERIFIED | `out/g2/7B-L17-Aid/contrastive.json` (via `out/banked-reads/READ-G2.json`) | `artifacts[].model_id`, `artifacts[].layers` | Qwen/Qwen2-VL-7B-Instruct, [17] |
| 390 | 36 items scored under two label assignments for 72 rows | CONTRADICTED | `.../g8-cosmatched-collapse/B1-L29/contrastive.json` | `Counter(cond.rows[].order)`, `set(cond.rows[].legend_id)` | 72 rows = 36 items x 2 presentation orders under the single `identity` legend; there is no second label assignment in this run |
| 392 | counts of 43 of 96, 43 of 96 and 0 of 96 | VERIFIED | 6 g8 artifacts | as lines 252/261 | 43, 43, 0 |
| 400 | doses between 21 and 40 never sampled | CONTRADICTED | 6 g8 artifacts | realised dose ladder | rungs are 21, 26, 32, 40, ...; so 26 and 32 ARE sampled. The claim as read literally ("doses between 21 and 40 ... were never sampled") is false; the ladder has two rungs in that interval. |
| 410 | on-label mass staying above 0.99 | CONTRADICTED | 6 g8 artifacts | min over all rows of `rows[].on_label_mass` | 0.9824022650718689 at row level. True for per-condition means (min 0.99339), false for single rows, and line 245 of the same paper prints the 0.9824 row floor. |
| 412 | all 1,296 measured cells | VERIFIED | `experiment-readout/out/necessity-main/necessity.json` | `payload.n_rows` | 1296 |
| 412 | answer unchanged on all cells | VERIFIED | same | count of `payload.rows[]` with `clean_label != patched_label` | 0 |
| 412 | no item begins closer than 4.0 logits of margin | VERIFIED | same | `min(payload.rows[].clean_margin)` | 3.999999789521098 |
| 412 | largest single-item removal cost 3.5 logits | VERIFIED | same | `max(clean_margin - patched_margin)` over `condition == "remove_delta"` | 3.5000001166481525 (at layer 12) |
| 412 | 0.7457 of decision margin | VERIFIED | same | `mean(clean_margin - patched_margin)` over rows with `layer == 12 and condition == "remove_delta"` | 0.7456597154220314 |
| 412 | 0.0043 for a matched random direction | VERIFIED | same | `mean(clean_margin - patched_margin)` over rows with `layer == 12 and condition == "remove_random"` | 0.004340278903934329 |
| 418 | clean accuracy 1.0000 on the index task at zero dose | VERIFIED | 6 g8 artifacts | derived accuracy of every alpha=0 condition | {1.0} |
| 418 | 118 of 120 on the color task at zero dose | ABSENT | - | - | colour-task arm is not in the bundle (see line 363) |
| 418 | fitted arms depart from baseline in 15 of 187 conditions | VERIFIED | `out/g1/{Aid,Asw,B1,B2}-L{27,29,31}/contrastive.json` (11 cells) | count of `real` conditions with letter_share != 0.5000, over all 187 real conditions | 15 of 187 |
| 422 | read site one position before the answer letter (attribute counterbalance) | ABSENT | - | - | that experiment is not in the bundle |
| 439, 472 | 864 scored rows per arm under each legend | VERIFIED | `out/analysis/legend/legend.json` | sum of `runs["legend-dose-identity"].cells[k].n` grouped by arm; same for `legend-dose-swapped` | 864 for each of index, random, sham, under each legend |
| 472 | layers 10, 12, 14 of Qwen2-VL-7B-Instruct | VERIFIED | same, and `experiment-readout/out/necessity-main/necessity.json` | cell keys `L10|..`, `L12|..`, `L14|..`; `payload.model.model_id` | L10, L12, L14; Qwen/Qwen2-VL-7B-Instruct |
| 472 | abs(alpha) in {3.0, 3.5} | VERIFIED | `out/analysis/legend/legend.json` | second field of the cell keys | {a3.0, a3.5} |
| 472 | 6 cells (per arm) | VERIFIED | same | `runs[*].n_cells` = 18 over 3 arms | 6 per arm |
| 455, 526, 544 | 1,800 logged rows | ABSENT | - | - | attribute-counterbalance experiment not in the bundle |
| 455, 526 | at most 1,560 distinct forward passes | ABSENT | - | - | same |
| 490 | 224 x 224 RGB images | ABSENT | - | - | same; the only stimulus set in the bundle is 448px |
| 494 | 60-pair (120-query) subset, each colour correct in A ten times and in B ten times | ABSENT | - | - | same |
| 518-529 | model table: float16, hidden 2048, 36 decoder layers, layers 27/29/31, dose grid {-2,-1,+1,+2}, NVIDIA L4 22GB, transformers 4.57.6, torch 2.8.0 + CUDA 12.9, stimulus seed 42 | ABSENT | - | - | no artifact records an L4 device, torch 2.8.0, seed 42, or a {-2..+2} alpha grid. (Hidden dimension 2048 is independently confirmed by `out/c6-cosine-bank/c6_cosines.json -> hidden_size`.) |
| 535 | layers 26-32, colour decodability 0.950-0.967 against 1.000 at 19-24 and 32-35 | ABSENT | - | - | no decodability artifact in the bundle |
| 537 | forward hook on all 36 decoder layers, 120 prompts, 60 pairs, R^(36 x 2048) | ABSENT | - | - | same experiment, not in the bundle |
| 542 | norms 12.861, 15.940, 21.142 at layers 27, 29, 31 | ABSENT | - | - | the 3B index-task norms at those layers are 77.503, 74.807, 98.157 (`payload.geometry.norms.A_identity`); the printed triple belongs to the absent colour experiment and no artifact carries it |
| 546 | 120/120 shape and 118/120 colour at alpha = 0 | ABSENT | - | - | same |
| 552 | 448 x 448 RGB on grey (160,160,160) | VERIFIED | `out/sets/distinct-60/split.json` | `canvas`, `background` | 448; [160, 160, 160] |
| 552 | six shapes, six colours | VERIFIED | `out/sets/distinct-60/manifest.jsonl` | `set(scenes[].shape)`, `set(scenes[].colour)` | circle, diamond, hexagon, square, star, triangle; blue, green, orange, purple, red, yellow |
| 552 | within a pair the two images always differ in both colour and shape | VERIFIED | same | per-item comparison of the two scenes | 60 of 60 pairs |
| 552 | radius between 52 and 84 pixels, 14 pixel margin | VERIFIED | same | min/max `scenes[].radius`; min of (cx-r, cy-r, 448-cx-r, 448-cy-r) | radius 52 to 84; min margin 14 |
| 554 | 14 pixel patch, 2x2 merge, 16x16 grid, 256 image tokens | VERIFIED (token count only) | `out/sets/distinct-60/split.json` | `tokens_per_image_expected` | 256. The 14/2x2/16x16 arithmetic is a property of the Qwen2-VL processor, not an artifact value. |
| 556 | pool of 60 pairs at stimulus seed 20260816 | VERIFIED | `out/sets/distinct-60/split.json` | `n_items`, `seed` | 60; 20260816 |
| 556 | first 24 items fit, remaining 36 evaluate | VERIFIED | same | `len(fit_ids)`, `len(test_ids)` | 24; 36 |
| 558 | 36 evaluation items, two rows per condition, 72 rows | VERIFIED | `.../g8-cosmatched-collapse/B1-L29/contrastive.json` | `len(set(rows[].item_id))`, `Counter(rows[].order)`, `len(rows)` | 36 items, 36x(0,1) + 36x(1,0), 72 rows |

## ABSENT and CONTRADICTED, in plain sentences

**The whole attribute-counterbalance arm is absent.** Nothing in the release bundle contains the
colour-direction-applied-to-a-shape-query experiment. There are no 224-pixel stimuli, no artifact
whose text contains a colour or shape query string, no run recorded on an NVIDIA L4, no torch 2.8.0,
no stimulus seed 42, and no alpha grid of {-2, -1, 0, +1, +2}. Everything that experiment supports is
therefore unbacked here: the 1,800 logged rows and 1,560 distinct forward passes (lines 455, 526,
544), the direction norms 12.861 / 15.940 / 21.142 (line 542), the 120 of 120 shape and 118 of 120
colour baseline at alpha = 0 (lines 363, 418, 546), the colour decodability band 0.950 to 0.967
(line 535), the 36-layer hook over 120 prompts (line 537), the whole model table at lines 518 to 529,
and the read-site paragraph at line 422. Settling this needs the collaborator's own run directory; it
is not a search problem inside this bundle.

**The three C6 cosine values are contradicted by the bank that was built to check them.** The paper
prints 0.8838, 0.8765 and 0.9213 at layers 27, 29 and 31. `out/c6-cosine-bank/c6_cosines.json` gives
means over 20 draws of 0.8820, 0.8751 and 0.9208, and the file records its own verdict field
`reproduces_paper_to_4dp: false` at all three layers along with `paper_value` set to the paper's
digits. The bank's seed convention is DECLARED in that file, not recovered from the original
derivation, so the difference may be a different draw set rather than an error. What would settle it:
recover the seeds actually used when the paper's three numbers were produced, or restate the paper
with the banked means and their standard deviations (0.0024, 0.0026, 0.0016), which the analytic form
c^2 also supports (0.88266, 0.87572, 0.92122).

**The alignment range "between 0.88 and 0.92" is contradicted at the low end.** The measured mean at
layer 29 is 0.8751 and the lowest single draw there is 0.8709, both below 0.88. Writing "between 0.87
and 0.92" would be correct against the bank.

**The 0.99 mass floor in the limitations contradicts the 0.9824 floor in the results.** Line 410 says
on-label mass stays above 0.99. The lowest single row in the same run is 0.9824, which line 245 of
the paper itself prints. Only the per-condition means stay above 0.99 (minimum 0.99339). The fix is
to say which aggregation the 0.99 refers to.

**"Two label assignments" does not describe the run.** The 72 rows per cell come from 36 items under
two presentation orders, with `legend_id` equal to `identity` on every row and `labels` always
("A","B"). No swapped legend was run in the collapse-dose battery. Lines 242 and 390 both need
rewording to "two presentation orders", or the swapped-legend arm needs to be run.

**"Nine arms" at line 383 contradicts "eight arms" at line 314.** The injected-arm inventory over the
whole bundle gives eight core arms (A_identity, A_swapped, A_letter, A_slot, B1, B2, C1_object,
C2_object) plus four auxiliary directions used only in geometry or ablation probes. Pick one number
and use it in both places.

**"Doses between 21 and 40 were never sampled" is false as written** (line 400). The realised ladder
is 21, 26, 32, 40, so two rungs sit inside that interval. The intended claim is presumably that the
sub-saturation region *below* 21 was not sampled at these doses, or that no finer grid was run
between rungs.

**Two claims are unresolved rather than wrong.** The norm ratio of 1.000000 and the maximum realised
dose error of 0.000 percent (lines 269 to 271) are true by construction of
`idxbind.hooks.cosine_matched_random_direction`, but no artifact stores a measured control-arm norm,
so there is no key to read them from; adding the control-arm norm to the condition summary would fix
this permanently. And the off-target arm being "roughly 35 times smaller" (line 348) is not any value
the bundle produces: the stored ratios at the three layers the paper measures are 43.58, 37.34 and
38.67. Writing "roughly 37 to 44 times" would be exact.

**One number is right but mislabelled.** The seed 20260819 (lines 243, 387) is
`provenance.config.seed`, the run seed. The stimulus set's seed is 20260816. Calling it a stimulus
seed is wrong even though the digits are correct.

PART B: 68 VERIFIED / 3 UNRESOLVED / 15 ABSENT / 9 CONTRADICTED (96 total, plus 1 row with no printed number)

