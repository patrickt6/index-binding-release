# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\g6b\7B-L18-Aid\contrastive.json` | yes | Qwen/Qwen2-VL-7B-Instruct | [18] | [-1.15397, -0.824263, -0.60446, -0.439607, -0.329705, -0.247279, -0.164853, -0.0824263, 0.0, 0.0824263, 0.164853, 0.247279, 0.329705, 0.439607, 0.60446, 0.824263, 1.15397] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g6b\7B-L19-Aid\contrastive.json` | yes | Qwen/Qwen2-VL-7B-Instruct | [19] | [-0.669593, -0.478281, -0.350739, -0.255083, -0.191312, -0.143484, -0.0956561, -0.0478281, 0.0, 0.0478281, 0.0956561, 0.143484, 0.191312, 0.255083, 0.350739, 0.478281, 0.669593] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\g6b\7B-L18-Aid\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 18 | 0.940769 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 18 | -0.137902 | no |  |
| C2_noimg_A | 18 | -0.021978 | no |  |
| C3_textonly_B1 | 18 | -0.103030 | no |  |
| C5_shuffle_A | 18 | 0.197484 | no |  |
| C5_shuffle_B1 | 18 | -0.008985 | no |  |
| C5_shuffle_C1 | 18 | 0.016316 | no |  |
| armA_slot_vs_letter | 18 | 0.087814 | no |  |
| armA_vs_armB1 | 18 | 0.981356 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 18 | 0.044177 | no |  |
| armA_vs_armC1 | 18 | 0.973304 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 18 | -0.481267 | no |  |
| armAletter_vs_armA | 18 | 0.255408 | no |  |
| armAletter_vs_armAsw | 18 | -0.087523 | no |  |
| armAslot_vs_armA | 18 | 0.985527 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armAsw | 18 | 0.984628 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB1 | 18 | 0.930176 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 18 | 0.042528 | no |  |
| armAsw_vs_armC1 | 18 | 0.917429 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 18 | -0.499330 | no |  |
| armB1_vs_armB2 | 18 | 0.076449 | no |  |
| armB1_vs_armC1 | 18 | 0.967189 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 18 | -0.486028 | no |  |
| armB2_vs_armC1 | 18 | 0.037591 | no |  |
| armB2_vs_armC2 | 18 | -0.110655 | no |  |
| armC1_vs_armC2 | 18 | -0.453373 | no |  |

From `..\g6b\7B-L19-Aid\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 19 | 0.353196 | no |  |
| C2_grey_B1 | 19 | -0.157658 | no |  |
| C2_noimg_A | 19 | 0.001275 | no |  |
| C3_textonly_B1 | 19 | -0.081182 | no |  |
| C5_shuffle_A | 19 | 0.147896 | no |  |
| C5_shuffle_B1 | 19 | 0.138178 | no |  |
| C5_shuffle_C1 | 19 | 0.011491 | no |  |
| armA_slot_vs_letter | 19 | 0.033730 | no |  |
| armA_vs_armB1 | 19 | 0.984143 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 19 | 0.114496 | no |  |
| armA_vs_armC1 | 19 | 0.981681 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 19 | -0.555608 | no |  |
| armAletter_vs_armA | 19 | 0.587310 | no |  |
| armAletter_vs_armAsw | 19 | -0.549763 | no |  |
| armAslot_vs_armA | 19 | 0.828712 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armAsw | 19 | 0.816302 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB1 | 19 | 0.392724 | no |  |
| armAsw_vs_armB2 | 19 | 0.039183 | no |  |
| armAsw_vs_armC1 | 19 | 0.337845 | no |  |
| armAsw_vs_armC2 | 19 | -0.222680 | no |  |
| armB1_vs_armB2 | 19 | 0.146162 | no |  |
| armB1_vs_armC1 | 19 | 0.975899 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 19 | -0.559061 | no |  |
| armB2_vs_armC1 | 19 | 0.101895 | no |  |
| armB2_vs_armC2 | 19 | -0.187463 | no |  |
| armC1_vs_armC2 | 19 | -0.531494 | no |  |

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\g6b\7B-L18-Aid\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9998, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L18|a-0.0824263` | A_identity | C4_random | 18 | -0.08243 | 72 | 36 | 0.999766 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a-0.164853` | A_identity | C4_random | 18 | -0.16485 | 72 | 36 | 0.999767 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a-0.247279` | A_identity | C4_random | 18 | -0.24728 | 72 | 36 | 0.999762 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a-0.329705` | A_identity | C4_random | 18 | -0.32971 | 72 | 36 | 0.999761 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a-0.439607` | A_identity | C4_random | 18 | -0.43961 | 72 | 36 | 0.999754 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a-0.60446` | A_identity | C4_random | 18 | -0.60446 | 72 | 36 | 0.999747 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a-0.824263` | A_identity | C4_random | 18 | -0.82426 | 72 | 36 | 0.999726 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a-1.15397` | A_identity | C4_random | 18 | -1.15397 | 72 | 36 | 0.999691 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.0` | A_identity | C4_random | 18 | 0.00000 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.0824263` | A_identity | C4_random | 18 | 0.08243 | 72 | 36 | 0.999772 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.164853` | A_identity | C4_random | 18 | 0.16485 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.247279` | A_identity | C4_random | 18 | 0.24728 | 72 | 36 | 0.999776 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.329705` | A_identity | C4_random | 18 | 0.32971 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.439607` | A_identity | C4_random | 18 | 0.43961 | 72 | 36 | 0.999774 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.60446` | A_identity | C4_random | 18 | 0.60446 | 72 | 36 | 0.999771 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a0.824263` | A_identity | C4_random | 18 | 0.82426 | 72 | 36 | 0.999762 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L18|a1.15397` | A_identity | C4_random | 18 | 1.15397 | 72 | 36 | 0.999748 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-0.0824263` | A_identity | real | 18 | -0.08243 | 72 | 36 | 0.999767 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-0.164853` | A_identity | real | 18 | -0.16485 | 72 | 36 | 0.999760 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-0.247279` | A_identity | real | 18 | -0.24728 | 72 | 36 | 0.999752 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-0.329705` | A_identity | real | 18 | -0.32971 | 72 | 36 | 0.999743 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-0.439607` | A_identity | real | 18 | -0.43961 | 72 | 36 | 0.999727 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-0.60446` | A_identity | real | 18 | -0.60446 | 72 | 36 | 0.999695 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-0.824263` | A_identity | real | 18 | -0.82426 | 72 | 36 | 0.999628 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a-1.15397` | A_identity | real | 18 | -1.15397 | 72 | 36 | 0.999422 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.0` | A_identity | real | 18 | 0.00000 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.0824263` | A_identity | real | 18 | 0.08243 | 72 | 36 | 0.999772 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.164853` | A_identity | real | 18 | 0.16485 | 72 | 36 | 0.999777 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.247279` | A_identity | real | 18 | 0.24728 | 72 | 36 | 0.999782 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.329705` | A_identity | real | 18 | 0.32971 | 72 | 36 | 0.999780 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.439607` | A_identity | real | 18 | 0.43961 | 72 | 36 | 0.999778 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.60446` | A_identity | real | 18 | 0.60446 | 72 | 36 | 0.999775 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a0.824263` | A_identity | real | 18 | 0.82426 | 72 | 36 | 0.999762 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 18.1981 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L18|a1.15397` | A_identity | real | 18 | 1.15397 | 72 | 36 | 0.999708 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 18.1981 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0139 | DEFERRED_TO_OPERATOR |

### `..\g6b\7B-L19-Aid\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9998, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L19|a-0.0478281` | A_identity | C4_random | 19 | -0.04783 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a-0.0956561` | A_identity | C4_random | 19 | -0.09566 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a-0.143484` | A_identity | C4_random | 19 | -0.14348 | 72 | 36 | 0.999771 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a-0.191312` | A_identity | C4_random | 19 | -0.19131 | 72 | 36 | 0.999771 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a-0.255083` | A_identity | C4_random | 19 | -0.25508 | 72 | 36 | 0.999767 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a-0.350739` | A_identity | C4_random | 19 | -0.35074 | 72 | 36 | 0.999765 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a-0.478281` | A_identity | C4_random | 19 | -0.47828 | 72 | 36 | 0.999762 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a-0.669593` | A_identity | C4_random | 19 | -0.66959 | 72 | 36 | 0.999750 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.0` | A_identity | C4_random | 19 | 0.00000 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.0478281` | A_identity | C4_random | 19 | 0.04783 | 72 | 36 | 0.999771 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.0956561` | A_identity | C4_random | 19 | 0.09566 | 72 | 36 | 0.999769 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.143484` | A_identity | C4_random | 19 | 0.14348 | 72 | 36 | 0.999767 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.191312` | A_identity | C4_random | 19 | 0.19131 | 72 | 36 | 0.999767 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.255083` | A_identity | C4_random | 19 | 0.25508 | 72 | 36 | 0.999763 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.350739` | A_identity | C4_random | 19 | 0.35074 | 72 | 36 | 0.999759 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.478281` | A_identity | C4_random | 19 | 0.47828 | 72 | 36 | 0.999748 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L19|a0.669593` | A_identity | C4_random | 19 | 0.66959 | 72 | 36 | 0.999733 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.0478281` | A_identity | real | 19 | -0.04783 | 72 | 36 | 0.999766 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.0956561` | A_identity | real | 19 | -0.09566 | 72 | 36 | 0.999763 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.143484` | A_identity | real | 19 | -0.14348 | 72 | 36 | 0.999751 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.191312` | A_identity | real | 19 | -0.19131 | 72 | 36 | 0.999751 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.255083` | A_identity | real | 19 | -0.25508 | 72 | 36 | 0.999743 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.350739` | A_identity | real | 19 | -0.35074 | 72 | 36 | 0.999731 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.478281` | A_identity | real | 19 | -0.47828 | 72 | 36 | 0.999704 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a-0.669593` | A_identity | real | 19 | -0.66959 | 72 | 36 | 0.999650 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.0` | A_identity | real | 19 | 0.00000 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.0478281` | A_identity | real | 19 | 0.04783 | 72 | 36 | 0.999775 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.0956561` | A_identity | real | 19 | 0.09566 | 72 | 36 | 0.999776 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.143484` | A_identity | real | 19 | 0.14348 | 72 | 36 | 0.999779 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.191312` | A_identity | real | 19 | 0.19131 | 72 | 36 | 0.999781 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.255083` | A_identity | real | 19 | 0.25508 | 72 | 36 | 0.999784 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.350739` | A_identity | real | 19 | 0.35074 | 72 | 36 | 0.999787 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.478281` | A_identity | real | 19 | 0.47828 | 72 | 36 | 0.999789 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L19|a0.669593` | A_identity | real | 19 | 0.66959 | 72 | 36 | 0.999790 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 31.3623 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

## 3. Gate 1 exclusions

0 of 68 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

## 4. Constant answer cells, gate 2

No cell reached `letter_share >= 0.85`.

## 5. Task inversion cells, gate 3

No cell that cleared gates 1 and 2 reached `acc <= 0.25`.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

Every non zero dose landed within 10 percent of a ladder target.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-0.0824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-0.164853`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-0.247279`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-0.329705`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-0.439607`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-0.60446`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-0.824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a-1.15397`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.0824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.164853`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.247279`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.329705`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.439607`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.60446`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a0.824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|C4_random|L18|a1.15397`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-0.0824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-0.164853`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-0.247279`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-0.329705`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-0.439607`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-0.60446`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-0.824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a-1.15397`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.0824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.164853`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.247279`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.329705`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.439607`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.60446`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L18-Aid\contrastive.json` `A_identity|real|L18|a0.824263`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.0478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.0956561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.143484`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.191312`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.255083`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.350739`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a-0.669593`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.0478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.0956561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.143484`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.191312`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.255083`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.350739`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|C4_random|L19|a0.669593`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.0478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.0956561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.143484`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.191312`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.255083`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.350739`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a-0.669593`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.0478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.0956561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.143484`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.191312`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.255083`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.350739`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.478281`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g6b\7B-L19-Aid\contrastive.json` `A_identity|real|L19|a0.669593`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

