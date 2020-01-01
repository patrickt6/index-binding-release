# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\g1-norms\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [27, 29, 31] | [-3.0, -2.0, -1.0, 1.0, 2.0, 3.0] | ABSENT, geometry only | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\g1-norms\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 27 | -0.769844 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C1_legend | 29 | -0.751428 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C1_legend | 31 | -0.830507 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 27 | -0.119160 | no |  |
| C2_grey_B1 | 29 | -0.105889 | no |  |
| C2_grey_B1 | 31 | -0.082794 | no |  |
| C2_noimg_A | 27 | -0.000540 | no |  |
| C2_noimg_A | 29 | 0.043961 | no |  |
| C2_noimg_A | 31 | -0.097204 | no |  |
| C3_textonly_B1 | 27 | -0.135227 | no |  |
| C3_textonly_B1 | 29 | -0.106380 | no |  |
| C3_textonly_B1 | 31 | -0.153370 | no |  |
| C5_shuffle_A | 27 | 0.328191 | no |  |
| C5_shuffle_A | 29 | 0.265979 | no |  |
| C5_shuffle_A | 31 | 0.367932 | no |  |
| C5_shuffle_B1 | 27 | 0.170750 | no |  |
| C5_shuffle_B1 | 29 | 0.125600 | no |  |
| C5_shuffle_B1 | 31 | 0.227582 | no |  |
| C5_shuffle_C1 | 27 | 0.451959 | no |  |
| C5_shuffle_C1 | 29 | 0.361952 | no |  |
| C5_shuffle_C1 | 31 | 0.515363 | no |  |
| armA_slot_vs_letter | 27 | -0.030833 | no |  |
| armA_slot_vs_letter | 29 | 0.001043 | no |  |
| armA_slot_vs_letter | 31 | 0.126714 | no |  |
| armA_vs_armB1 | 27 | 0.991785 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB1 | 29 | 0.990239 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB1 | 31 | 0.993781 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 27 | -0.473441 | no |  |
| armA_vs_armB2 | 29 | -0.432590 | no |  |
| armA_vs_armB2 | 31 | -0.434599 | no |  |
| armA_vs_armC1 | 27 | 0.988181 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC1 | 29 | 0.985869 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC1 | 31 | 0.988005 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 27 | 0.653371 | no |  |
| armA_vs_armC2 | 29 | 0.573580 | no |  |
| armA_vs_armC2 | 31 | 0.542723 | no |  |
| armAletter_vs_armA | 27 | 0.939493 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armA | 29 | 0.935842 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armA | 31 | 0.959780 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 27 | -0.941901 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 29 | -0.935750 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 31 | -0.953486 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 27 | 0.313438 | no |  |
| armAslot_vs_armA | 29 | 0.353397 | no |  |
| armAslot_vs_armA | 31 | 0.400107 | no |  |
| armAslot_vs_armAsw | 27 | 0.364773 | no |  |
| armAslot_vs_armAsw | 29 | 0.351687 | no |  |
| armAslot_vs_armAsw | 31 | 0.178189 | no |  |
| armAsw_vs_armB1 | 27 | -0.775593 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB1 | 29 | -0.751618 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB1 | 31 | -0.829341 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 27 | 0.427620 | no |  |
| armAsw_vs_armB2 | 29 | 0.346001 | no |  |
| armAsw_vs_armB2 | 31 | 0.354871 | no |  |
| armAsw_vs_armC1 | 27 | -0.744914 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC1 | 29 | -0.715842 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC1 | 31 | -0.789359 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 27 | -0.532054 | no |  |
| armAsw_vs_armC2 | 29 | -0.423318 | no |  |
| armAsw_vs_armC2 | 31 | -0.405246 | no |  |
| armB1_vs_armB2 | 27 | -0.488889 | no |  |
| armB1_vs_armB2 | 29 | -0.442477 | no |  |
| armB1_vs_armB2 | 31 | -0.442233 | no |  |
| armB1_vs_armC1 | 27 | 0.979954 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC1 | 29 | 0.975342 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC1 | 31 | 0.980821 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 27 | 0.657226 | no |  |
| armB1_vs_armC2 | 29 | 0.570426 | no |  |
| armB1_vs_armC2 | 31 | 0.536209 | no |  |
| armB2_vs_armC1 | 27 | -0.459081 | no |  |
| armB2_vs_armC1 | 29 | -0.423999 | no |  |
| armB2_vs_armC1 | 31 | -0.440683 | no |  |
| armB2_vs_armC2 | 27 | -0.217322 | no |  |
| armB2_vs_armC2 | 29 | -0.135471 | no |  |
| armB2_vs_armC2 | 31 | -0.091295 | no |  |
| armC1_vs_armC2 | 27 | 0.696235 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armC1_vs_armC2 | 29 | 0.620504 | no |  |
| armC1_vs_armC2 | 31 | 0.579324 | no |  |

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\g1-norms\contrastive.json`

No causal stage in this artifact (`payload.causal` is null or carries no conditions). This is a geometry only pass. There are no cells to gate, so there is no per condition table, and that is not a failure of the tool.

## 3. Gate 1 exclusions

0 of 0 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

## 4. Constant answer cells, gate 2

No cells were read, so gate 2 was not applied to anything.

## 5. Task inversion cells, gate 3

No cells were read, so gate 3 was not applied to anything.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

No cells were read, so gate 4 was not applied to anything.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\g1-norms\contrastive.json` `cosine armA_vs_armB1 L27`: cosine armA_vs_armB1 at layer 27 is 0.991785, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g1-norms\contrastive.json` `cosine armA_vs_armB1 L29`: cosine armA_vs_armB1 at layer 29 is 0.990239, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g1-norms\contrastive.json` `cosine armA_vs_armB1 L31`: cosine armA_vs_armB1 at layer 31 is 0.993781, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

