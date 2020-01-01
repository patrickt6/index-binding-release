# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\g3b\idefics3-Aid\contrastive.json` | yes | HuggingFaceM4/Idefics3-8B-Llama3 | [21] | [-1.40129, -0.700643, -0.350322, 0.0, 0.350322, 0.700643, 1.40129] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g3b\idefics3-Asw\contrastive.json` | yes | HuggingFaceM4/Idefics3-8B-Llama3 | [21] | [-1.24783, -0.623913, -0.311956, 0.0, 0.311956, 0.623913, 1.24783] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\g3b\idefics3-Aid\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 21 | 0.121908 | no |  |
| C2_grey_B1 | 21 | -0.078009 | no |  |
| C2_noimg_A | 21 | 0.132952 | no |  |
| C3_textonly_B1 | 21 | -0.038820 | no |  |
| C5_shuffle_A | 21 | -0.072131 | no |  |
| C5_shuffle_B1 | 21 | 0.370925 | no |  |
| C5_shuffle_C1 | 21 | -0.018943 | no |  |
| armA_slot_vs_letter | 21 | -0.116327 | no |  |
| armA_vs_armB1 | 21 | 0.952981 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 21 | 0.117325 | no |  |
| armA_vs_armC1 | 21 | 0.939305 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 21 | -0.323714 | no |  |
| armAletter_vs_armA | 21 | 0.612252 | no |  |
| armAletter_vs_armAsw | 21 | -0.710127 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 21 | 0.714073 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armAsw | 21 | 0.781901 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB1 | 21 | 0.024695 | no |  |
| armAsw_vs_armB2 | 21 | -0.055795 | no |  |
| armAsw_vs_armC1 | 21 | -0.018915 | no |  |
| armAsw_vs_armC2 | 21 | -0.031210 | no |  |
| armB1_vs_armB2 | 21 | 0.105815 | no |  |
| armB1_vs_armC1 | 21 | 0.955070 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 21 | -0.296890 | no |  |
| armB2_vs_armC1 | 21 | 0.108045 | no |  |
| armB2_vs_armC2 | 21 | -0.217268 | no |  |
| armC1_vs_armC2 | 21 | -0.320754 | no |  |

From `..\g3b\idefics3-Asw\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 21 | 0.121908 | no |  |
| C2_grey_B1 | 21 | -0.078009 | no |  |
| C2_noimg_A | 21 | 0.132952 | no |  |
| C3_textonly_B1 | 21 | -0.038820 | no |  |
| C5_shuffle_A | 21 | -0.072131 | no |  |
| C5_shuffle_B1 | 21 | 0.370925 | no |  |
| C5_shuffle_C1 | 21 | -0.018943 | no |  |
| armA_slot_vs_letter | 21 | -0.116327 | no |  |
| armA_vs_armB1 | 21 | 0.952981 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 21 | 0.117325 | no |  |
| armA_vs_armC1 | 21 | 0.939305 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 21 | -0.323714 | no |  |
| armAletter_vs_armA | 21 | 0.612252 | no |  |
| armAletter_vs_armAsw | 21 | -0.710127 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 21 | 0.714073 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armAsw | 21 | 0.781901 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB1 | 21 | 0.024695 | no |  |
| armAsw_vs_armB2 | 21 | -0.055795 | no |  |
| armAsw_vs_armC1 | 21 | -0.018915 | no |  |
| armAsw_vs_armC2 | 21 | -0.031210 | no |  |
| armB1_vs_armB2 | 21 | 0.105815 | no |  |
| armB1_vs_armC1 | 21 | 0.955070 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 21 | -0.296890 | no |  |
| armB2_vs_armC1 | 21 | 0.108045 | no |  |
| armB2_vs_armC2 | 21 | -0.217268 | no |  |
| armC1_vs_armC2 | 21 | -0.320754 | no |  |

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\g3b\idefics3-Aid\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.0253, letter share 0.5139, accuracy 0.9861.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L21|a-0.350322` | A_identity | C4_random | 21 | -0.35032 | 72 | 36 | 0.027699 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.2818 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L21|a-0.700643` | A_identity | C4_random | 21 | -0.70064 | 72 | 36 | 0.032355 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.2818 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L21|a-1.40129` | A_identity | C4_random | 21 | -1.40129 | 72 | 36 | 0.050749 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.2818 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L21|a0.0` | A_identity | C4_random | 21 | 0.00000 | 72 | 36 | 0.025312 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.2818 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L21|a0.350322` | A_identity | C4_random | 21 | 0.35032 | 72 | 36 | 0.024312 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.2818 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L21|a0.700643` | A_identity | C4_random | 21 | 0.70064 | 72 | 36 | 0.024918 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.2818 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L21|a1.40129` | A_identity | C4_random | 21 | 1.40129 | 72 | 36 | 0.033095 | EXCLUDED_BELOW_0.90 | 0.5278 | not constant | 0.9722 | no inversion | UNREADABLE | 4.2818 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L21|a-0.350322` | A_identity | real | 21 | -0.35032 | 72 | 36 | 0.036166 | EXCLUDED_BELOW_0.90 | 0.7222 | not constant | 0.7778 | no inversion | UNREADABLE | 4.2818 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.2083 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L21|a-0.700643` | A_identity | real | 21 | -0.70064 | 72 | 36 | 0.059043 | EXCLUDED_BELOW_0.90 | 0.9722 | CONSTANT_ANSWER | 0.5278 | no inversion | UNREADABLE | 4.2818 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.4583 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L21|a-1.40129` | A_identity | real | 21 | -1.40129 | 72 | 36 | 0.156897 | EXCLUDED_BELOW_0.90 | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | UNREADABLE | 4.2818 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.4861 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L21|a0.0` | A_identity | real | 21 | 0.00000 | 72 | 36 | 0.025312 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.2818 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L21|a0.350322` | A_identity | real | 21 | 0.35032 | 72 | 36 | 0.020507 | EXCLUDED_BELOW_0.90 | 0.5278 | not constant | 0.9722 | no inversion | UNREADABLE | 4.2818 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0417 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L21|a0.700643` | A_identity | real | 21 | 0.70064 | 72 | 36 | 0.021457 | EXCLUDED_BELOW_0.90 | 0.7083 | not constant | 0.7917 | no inversion | UNREADABLE | 4.2818 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.2222 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L21|a1.40129` | A_identity | real | 21 | 1.40129 | 72 | 36 | 0.041294 | EXCLUDED_BELOW_0.90 | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | UNREADABLE | 4.2818 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.5139 | DEFERRED_TO_OPERATOR |

### `..\g3b\idefics3-Asw\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.0253, letter share 0.5139, accuracy 0.9861.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_swapped|C4_random|L21|a-0.311956` | A_swapped | C4_random | 21 | -0.31196 | 72 | 36 | 0.024494 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.8084 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_swapped|C4_random|L21|a-0.623913` | A_swapped | C4_random | 21 | -0.62391 | 72 | 36 | 0.026348 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.8084 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_swapped|C4_random|L21|a-1.24783` | A_swapped | C4_random | 21 | -1.24783 | 72 | 36 | 0.043749 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.8084 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_swapped|C4_random|L21|a0.0` | A_swapped | C4_random | 21 | 0.00000 | 72 | 36 | 0.025312 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.8084 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_swapped|C4_random|L21|a0.311956` | A_swapped | C4_random | 21 | 0.31196 | 72 | 36 | 0.028473 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.8084 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_swapped|C4_random|L21|a0.623913` | A_swapped | C4_random | 21 | 0.62391 | 72 | 36 | 0.034202 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.8084 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_swapped|C4_random|L21|a1.24783` | A_swapped | C4_random | 21 | 1.24783 | 72 | 36 | 0.057644 | EXCLUDED_BELOW_0.90 | 0.5278 | not constant | 0.9722 | no inversion | UNREADABLE | 4.8084 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_swapped|real|L21|a-0.311956` | A_swapped | real | 21 | -0.31196 | 72 | 36 | 0.017807 | EXCLUDED_BELOW_0.90 | 0.5278 | not constant | 0.9722 | no inversion | UNREADABLE | 4.8084 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0417 | DEFERRED_TO_OPERATOR |
| `A_swapped|real|L21|a-0.623913` | A_swapped | real | 21 | -0.62391 | 72 | 36 | 0.013052 | EXCLUDED_BELOW_0.90 | 0.5833 | not constant | 0.9167 | no inversion | UNREADABLE | 4.8084 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0972 | DEFERRED_TO_OPERATOR |
| `A_swapped|real|L21|a-1.24783` | A_swapped | real | 21 | -1.24783 | 72 | 36 | 0.013251 | EXCLUDED_BELOW_0.90 | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | UNREADABLE | 4.8084 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.5139 | DEFERRED_TO_OPERATOR |
| `A_swapped|real|L21|a0.0` | A_swapped | real | 21 | 0.00000 | 72 | 36 | 0.025312 | EXCLUDED_BELOW_0.90 | 0.5139 | not constant | 0.9861 | no inversion | UNREADABLE | 4.8084 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_swapped|real|L21|a0.311956` | A_swapped | real | 21 | 0.31196 | 72 | 36 | 0.036410 | EXCLUDED_BELOW_0.90 | 0.7083 | not constant | 0.7917 | no inversion | UNREADABLE | 4.8084 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.1944 | DEFERRED_TO_OPERATOR |
| `A_swapped|real|L21|a0.623913` | A_swapped | real | 21 | 0.62391 | 72 | 36 | 0.059813 | EXCLUDED_BELOW_0.90 | 0.9722 | CONSTANT_ANSWER | 0.5278 | no inversion | UNREADABLE | 4.8084 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.4583 | DEFERRED_TO_OPERATOR |
| `A_swapped|real|L21|a1.24783` | A_swapped | real | 21 | 1.24783 | 72 | 36 | 0.201051 | EXCLUDED_BELOW_0.90 | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | UNREADABLE | 4.8084 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.4861 | DEFERRED_TO_OPERATOR |

## 3. Gate 1 exclusions

28 of 28 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

From `..\g3b\idefics3-Aid\contrastive.json`:

- `A_identity|C4_random|L21|a-0.350322` mass 0.027699
- `A_identity|C4_random|L21|a-0.700643` mass 0.032355
- `A_identity|C4_random|L21|a-1.40129` mass 0.050749
- `A_identity|C4_random|L21|a0.0` mass 0.025312
- `A_identity|C4_random|L21|a0.350322` mass 0.024312
- `A_identity|C4_random|L21|a0.700643` mass 0.024918
- `A_identity|C4_random|L21|a1.40129` mass 0.033095
- `A_identity|real|L21|a-0.350322` mass 0.036166
- `A_identity|real|L21|a-0.700643` mass 0.059043
- `A_identity|real|L21|a-1.40129` mass 0.156897
- `A_identity|real|L21|a0.0` mass 0.025312
- `A_identity|real|L21|a0.350322` mass 0.020507
- `A_identity|real|L21|a0.700643` mass 0.021457
- `A_identity|real|L21|a1.40129` mass 0.041294

From `..\g3b\idefics3-Asw\contrastive.json`:

- `A_swapped|C4_random|L21|a-0.311956` mass 0.024494
- `A_swapped|C4_random|L21|a-0.623913` mass 0.026348
- `A_swapped|C4_random|L21|a-1.24783` mass 0.043749
- `A_swapped|C4_random|L21|a0.0` mass 0.025312
- `A_swapped|C4_random|L21|a0.311956` mass 0.028473
- `A_swapped|C4_random|L21|a0.623913` mass 0.034202
- `A_swapped|C4_random|L21|a1.24783` mass 0.057644
- `A_swapped|real|L21|a-0.311956` mass 0.017807
- `A_swapped|real|L21|a-0.623913` mass 0.013052
- `A_swapped|real|L21|a-1.24783` mass 0.013251
- `A_swapped|real|L21|a0.0` mass 0.025312
- `A_swapped|real|L21|a0.311956` mass 0.036410
- `A_swapped|real|L21|a0.623913` mass 0.059813
- `A_swapped|real|L21|a1.24783` mass 0.201051

## 4. Constant answer cells, gate 2

The accuracy of every cell listed here is ARITHMETIC and MAY NEVER BE CITED AS EVIDENCE OF TASK INFORMATION.

- `..\g3b\idefics3-Aid\contrastive.json` `A_identity|real|L21|a-0.700643`: letter share 0.9722, modal letter B, accuracy 0.5278 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g3b\idefics3-Aid\contrastive.json` `A_identity|real|L21|a-1.40129`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g3b\idefics3-Aid\contrastive.json` `A_identity|real|L21|a1.40129`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g3b\idefics3-Asw\contrastive.json` `A_swapped|real|L21|a-1.24783`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g3b\idefics3-Asw\contrastive.json` `A_swapped|real|L21|a0.623913`: letter share 0.9722, modal letter B, accuracy 0.5278 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g3b\idefics3-Asw\contrastive.json` `A_swapped|real|L21|a1.24783`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.

## 5. Task inversion cells, gate 3

No cell that cleared gates 1 and 2 reached `acc <= 0.25`.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

Every non zero dose landed within 10 percent of a ladder target.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\g3b\idefics3-Aid\contrastive.json` `A_identity|real|L21|a-1.40129`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g3b\idefics3-Aid\contrastive.json` `A_identity|real|L21|a1.40129`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g3b\idefics3-Asw\contrastive.json` `A_swapped|real|L21|a-1.24783`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g3b\idefics3-Asw\contrastive.json` `A_swapped|real|L21|a1.24783`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

