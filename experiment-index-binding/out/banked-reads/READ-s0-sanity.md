# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\s0-sanity\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [27] | [-0.11411, 0.0, 0.11411] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\s0-sanity\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 27 | -0.771038 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 27 | -0.008316 | no |  |
| C2_noimg_A | 27 | 0.070310 | no |  |
| C3_textonly_B1 | 27 | 0.163884 | no |  |
| C5_shuffle_A | 27 | 0.275327 | no |  |
| C5_shuffle_B1 | 27 | -0.337220 | no |  |
| C5_shuffle_C1 | 27 | -0.793942 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_slot_vs_letter | 27 | -0.046352 | no |  |
| armA_vs_armB1 | 27 | 0.990953 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 27 | -0.594094 | no |  |
| armA_vs_armC1 | 27 | 0.971286 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 27 | -0.154376 | no |  |
| armAletter_vs_armA | 27 | 0.939210 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 27 | -0.942804 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 27 | 0.299440 | no |  |
| armAslot_vs_armAsw | 27 | 0.376691 | no |  |
| armAsw_vs_armB1 | 27 | -0.785398 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 27 | 0.579894 | no |  |
| armAsw_vs_armC1 | 27 | -0.723150 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 27 | 0.077344 | no |  |
| armB1_vs_armB2 | 27 | -0.617385 | no |  |
| armB1_vs_armC1 | 27 | 0.968672 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 27 | -0.124635 | no |  |
| armB2_vs_armC1 | 27 | -0.558074 | no |  |
| armB2_vs_armC2 | 27 | 0.156618 | no |  |
| armC1_vs_armC2 | 27 | -0.148694 | no |  |

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\s0-sanity\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 12, n_items 6, mass 0.9994, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L27|a-0.11411` | B1 | C4_random | 27 | -0.11411 | 12 | 6 | 0.999385 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 76.1627 | 8.6909 | 8.0000 | 8.6% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0` | B1 | C4_random | 27 | 0.00000 | 12 | 6 | 0.999370 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 76.1627 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.11411` | B1 | C4_random | 27 | 0.11411 | 12 | 6 | 0.999333 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 76.1627 | 8.6909 | 8.0000 | 8.6% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.11411` | B1 | real | 27 | -0.11411 | 12 | 6 | 0.999312 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 76.1627 | 8.6909 | 8.0000 | 8.6% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0` | B1 | real | 27 | 0.00000 | 12 | 6 | 0.999370 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 76.1627 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.11411` | B1 | real | 27 | 0.11411 | 12 | 6 | 0.999403 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 76.1627 | 8.6909 | 8.0000 | 8.6% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

Row shape notes (not the 144 signature):

- `B1|C4_random|L27|a-0.11411`: row count 12 over 6 items, not the expected 72 over 36. Not the 144 pooling signature. Recorded as is.
- `B1|C4_random|L27|a0.0`: row count 12 over 6 items, not the expected 72 over 36. Not the 144 pooling signature. Recorded as is.
- `B1|C4_random|L27|a0.11411`: row count 12 over 6 items, not the expected 72 over 36. Not the 144 pooling signature. Recorded as is.
- `B1|real|L27|a-0.11411`: row count 12 over 6 items, not the expected 72 over 36. Not the 144 pooling signature. Recorded as is.
- `B1|real|L27|a0.0`: row count 12 over 6 items, not the expected 72 over 36. Not the 144 pooling signature. Recorded as is.
- `B1|real|L27|a0.11411`: row count 12 over 6 items, not the expected 72 over 36. Not the 144 pooling signature. Recorded as is.

## 3. Gate 1 exclusions

0 of 6 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

## 4. Constant answer cells, gate 2

No cell reached `letter_share >= 0.85`.

## 5. Task inversion cells, gate 3

No cell that cleared gates 1 and 2 reached `acc <= 0.25`.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

Every non zero dose landed within 10 percent of a ladder target.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\s0-sanity\contrastive.json` `B1|C4_random|L27|a-0.11411`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\s0-sanity\contrastive.json` `B1|C4_random|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\s0-sanity\contrastive.json` `B1|C4_random|L27|a0.11411`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\s0-sanity\contrastive.json` `B1|real|L27|a-0.11411`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\s0-sanity\contrastive.json` `B1|real|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\s0-sanity\contrastive.json` `B1|real|L27|a0.11411`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\s0-sanity\contrastive.json` `cosine armA_vs_armB1 L27`: cosine armA_vs_armB1 at layer 27 is 0.990953, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

