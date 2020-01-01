# G1 norm refit and the cosine matrix, 3B L27 L29 L31, night of [redacted for release]

Every number on this page comes from `experiment-index-binding/out/g1-norms/contrastive.json`.
Model Qwen2.5-VL-3B-Instruct, canvas 448, set distinct-60, sanity pass so no injection was done.
Verdict: DEFERRED_TO_OPERATOR. Nothing here is adjudicated.

## 1. The refit reproduces the banked norms

Every one of the twelve banked norms reproduced to better than 0.003 percent, so the pre-solved alpha ladders in the runbook stand and were used unchanged.

| arm | L27 | L29 | L31 |
|---|---|---|---|
| `A_identity` | 77.5035 | 74.8071 | 98.1571 |
| `A_swapped` | 79.0445 | 74.7557 | 91.4210 |
| `A_letter` | 73.6330 | 69.9801 | 90.6889 |
| `A_slot` | 26.5629 | 26.3636 | 27.7818 |
| `B1` | 70.1075 | 68.6636 | 91.5602 |
| `B2` | 1.7785 | 2.0032 | 2.5380 |
| `C1_object` | 77.1444 | 74.2726 | 96.3305 |
| `C2_object` | 5.7890 | 6.1537 | 7.5912 |

## 2. The cosine matrix, 26 pairs, 13 of them recorded for the first time tonight

The standing gate says: before any number from any arm is compared with any other arm, print the cosine between those two directions, and any comparison whose arms sit above cosine 0.67 in absolute value cannot be resolved by a dose grid whose finest step is 1.5x.

| pair | L27 | L29 | L31 | above 0.67 in absolute value |
|---|---|---|---|---|
| `C1_legend` | -0.7698 | -0.7514 | -0.8305 | YES, not resolvable by this dose grid |
| `C2_grey_B1` | -0.1192 | -0.1059 | -0.0828 | no |
| `C2_noimg_A` | -0.0005 | +0.0440 | -0.0972 | no |
| `C3_textonly_B1` | -0.1352 | -0.1064 | -0.1534 | no |
| `C5_shuffle_A` | +0.3282 | +0.2660 | +0.3679 | no |
| `C5_shuffle_B1` | +0.1707 | +0.1256 | +0.2276 | no |
| `C5_shuffle_C1` | +0.4520 | +0.3620 | +0.5154 | no |
| `armA_slot_vs_letter` | -0.0308 | +0.0010 | +0.1267 | no |
| `armA_vs_armB1` | +0.9918 | +0.9902 | +0.9938 | YES, not resolvable by this dose grid |
| `armA_vs_armB2` | -0.4734 | -0.4326 | -0.4346 | no |
| `armA_vs_armC1` | +0.9882 | +0.9859 | +0.9880 | YES, not resolvable by this dose grid |
| `armA_vs_armC2` | +0.6534 | +0.5736 | +0.5427 | no |
| `armAletter_vs_armA` | +0.9395 | +0.9358 | +0.9598 | YES, not resolvable by this dose grid |
| `armAletter_vs_armAsw` | -0.9419 | -0.9358 | -0.9535 | YES, not resolvable by this dose grid |
| `armAslot_vs_armA` | +0.3134 | +0.3534 | +0.4001 | no |
| `armAslot_vs_armAsw` | +0.3648 | +0.3517 | +0.1782 | no |
| `armAsw_vs_armB1` | -0.7756 | -0.7516 | -0.8293 | YES, not resolvable by this dose grid |
| `armAsw_vs_armB2` | +0.4276 | +0.3460 | +0.3549 | no |
| `armAsw_vs_armC1` | -0.7449 | -0.7158 | -0.7894 | YES, not resolvable by this dose grid |
| `armAsw_vs_armC2` | -0.5321 | -0.4233 | -0.4052 | no |
| `armB1_vs_armB2` | -0.4889 | -0.4425 | -0.4422 | no |
| `armB1_vs_armC1` | +0.9800 | +0.9753 | +0.9808 | YES, not resolvable by this dose grid |
| `armB1_vs_armC2` | +0.6572 | +0.5704 | +0.5362 | no |
| `armB2_vs_armC1` | -0.4591 | -0.4240 | -0.4407 | no |
| `armB2_vs_armC2` | -0.2173 | -0.1355 | -0.0913 | no |
| `armC1_vs_armC2` | +0.6962 | +0.6205 | +0.5793 | YES, not resolvable by this dose grid |

## 3. What the operator has to decide

Stated as measurements, not as conclusions.

- The colour arm `B1` sits at cosine +0.9918, +0.9902 and +0.9938 with the index arm `A_identity` at L27, L29 and L31. In plain terms, the direction fitted from the colour question and the direction fitted from the index question are the same direction to within measurement error at these three layers.
- `B1` against `C1_object` reads +0.9800, +0.9753 and +0.9808, and `A_identity` against `C1_object` reads +0.9882, +0.9859 and +0.9880. Three arms, one direction.
- `A_letter` against `A_identity` reads +0.9395, +0.9358 and +0.9598, and `A_letter` against `A_swapped` reads -0.9419, -0.9358 and -0.9535, so the legend swapped arm is the letter arm negated, which is what the algebra `A_swapped = A_slot - A_letter` predicts.
- The off target arm `B2` is the one arm that is genuinely different: against `A_identity` it reads -0.4734, -0.4326 and -0.4346, and against `B1` it reads -0.4889, -0.4425 and -0.4422. All below the 0.67 gate in absolute value.
- CONSEQUENCE FOR TONIGHT'S G1 BATTERY, stated as a fact and not as a verdict: the G1 comparison is `B1` real colour against `B2` off target, and those two arms are below the gate, so that particular comparison is not defeated by this table.
- CONSEQUENCE FOR ANY SENTENCE CONTRASTING THE COLOUR ARM WITH THE INDEX ARM: those two arms are above the gate at every layer measured, so a dose grid cannot separate them and the difference between them must not be read as a difference of construct.

Read it out loud like this: the three steering directions we treated as asking three different questions turn out to point almost exactly the same way, so any experiment that compares them is comparing a thing with itself.
