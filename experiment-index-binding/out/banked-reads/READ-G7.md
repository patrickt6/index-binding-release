# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\g7\A_identity-L27\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [27] | [-1.16124, -0.967698, -0.774159, -0.645132, -0.516106, -0.412885, -0.335469, -0.270956, 0.0, 0.270956, 0.335469, 0.412885, 0.516106, 0.645132, 0.774159, 0.967698, 1.16124] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g7\A_identity-L29\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [29] | [-1.20309, -1.00258, -0.802063, -0.668386, -0.534709, -0.427767, -0.347561, -0.280722, 0.0, 0.280722, 0.347561, 0.427767, 0.534709, 0.668386, 0.802063, 1.00258, 1.20309] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g7\A_identity-L31\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [31] | [-0.916898, -0.764081, -0.611265, -0.509388, -0.40751, -0.326008, -0.264882, -0.213943, 0.0, 0.213943, 0.264882, 0.326008, 0.40751, 0.509388, 0.611265, 0.764081, 0.916898] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g7\B1-L27\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [27] | [-1.28374, -1.06979, -0.855829, -0.71319, -0.570552, -0.456442, -0.370859, -0.29954, 0.0, 0.29954, 0.370859, 0.456442, 0.570552, 0.71319, 0.855829, 1.06979, 1.28374] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g7\B1-L29\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [29] | [-1.31074, -1.09228, -0.873825, -0.728188, -0.58255, -0.46604, -0.378658, -0.305839, 0.0, 0.305839, 0.378658, 0.46604, 0.58255, 0.728188, 0.873825, 1.09228, 1.31074] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g7\B1-L31\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [31] | [-0.98296, -0.819133, -0.655307, -0.546089, -0.436871, -0.349497, -0.283966, -0.229357, 0.0, 0.229357, 0.283966, 0.349497, 0.436871, 0.546089, 0.655307, 0.819133, 0.98296] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\g7\A_identity-L27\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 27 | -0.769844 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 27 | -0.119160 | no |  |
| C2_noimg_A | 27 | -0.000540 | no |  |
| C3_textonly_B1 | 27 | -0.135227 | no |  |
| C5_shuffle_A | 27 | 0.328191 | no |  |
| C5_shuffle_B1 | 27 | 0.170750 | no |  |
| C5_shuffle_C1 | 27 | 0.451959 | no |  |
| armA_slot_vs_letter | 27 | -0.030833 | no |  |
| armA_vs_armB1 | 27 | 0.991785 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 27 | -0.473441 | no |  |
| armA_vs_armC1 | 27 | 0.988181 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 27 | 0.653371 | no |  |
| armAletter_vs_armA | 27 | 0.939493 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 27 | -0.941901 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 27 | 0.313438 | no |  |
| armAslot_vs_armAsw | 27 | 0.364773 | no |  |
| armAsw_vs_armB1 | 27 | -0.775593 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 27 | 0.427620 | no |  |
| armAsw_vs_armC1 | 27 | -0.744914 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 27 | -0.532054 | no |  |
| armB1_vs_armB2 | 27 | -0.488889 | no |  |
| armB1_vs_armC1 | 27 | 0.979954 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 27 | 0.657226 | no |  |
| armB2_vs_armC1 | 27 | -0.459081 | no |  |
| armB2_vs_armC2 | 27 | -0.217322 | no |  |
| armC1_vs_armC2 | 27 | 0.696235 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |

From `..\g7\A_identity-L29\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 29 | -0.751428 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 29 | -0.105889 | no |  |
| C2_noimg_A | 29 | 0.043961 | no |  |
| C3_textonly_B1 | 29 | -0.106380 | no |  |
| C5_shuffle_A | 29 | 0.265979 | no |  |
| C5_shuffle_B1 | 29 | 0.125600 | no |  |
| C5_shuffle_C1 | 29 | 0.361952 | no |  |
| armA_slot_vs_letter | 29 | 0.001043 | no |  |
| armA_vs_armB1 | 29 | 0.990239 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 29 | -0.432590 | no |  |
| armA_vs_armC1 | 29 | 0.985869 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 29 | 0.573580 | no |  |
| armAletter_vs_armA | 29 | 0.935842 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 29 | -0.935750 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 29 | 0.353397 | no |  |
| armAslot_vs_armAsw | 29 | 0.351687 | no |  |
| armAsw_vs_armB1 | 29 | -0.751618 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 29 | 0.346001 | no |  |
| armAsw_vs_armC1 | 29 | -0.715842 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 29 | -0.423318 | no |  |
| armB1_vs_armB2 | 29 | -0.442477 | no |  |
| armB1_vs_armC1 | 29 | 0.975342 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 29 | 0.570426 | no |  |
| armB2_vs_armC1 | 29 | -0.423999 | no |  |
| armB2_vs_armC2 | 29 | -0.135471 | no |  |
| armC1_vs_armC2 | 29 | 0.620504 | no |  |

From `..\g7\A_identity-L31\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 31 | -0.830507 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 31 | -0.082794 | no |  |
| C2_noimg_A | 31 | -0.097204 | no |  |
| C3_textonly_B1 | 31 | -0.153370 | no |  |
| C5_shuffle_A | 31 | 0.367932 | no |  |
| C5_shuffle_B1 | 31 | 0.227582 | no |  |
| C5_shuffle_C1 | 31 | 0.515363 | no |  |
| armA_slot_vs_letter | 31 | 0.126714 | no |  |
| armA_vs_armB1 | 31 | 0.993781 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 31 | -0.434599 | no |  |
| armA_vs_armC1 | 31 | 0.988005 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 31 | 0.542723 | no |  |
| armAletter_vs_armA | 31 | 0.959780 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 31 | -0.953486 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 31 | 0.400107 | no |  |
| armAslot_vs_armAsw | 31 | 0.178189 | no |  |
| armAsw_vs_armB1 | 31 | -0.829341 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 31 | 0.354871 | no |  |
| armAsw_vs_armC1 | 31 | -0.789359 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 31 | -0.405246 | no |  |
| armB1_vs_armB2 | 31 | -0.442233 | no |  |
| armB1_vs_armC1 | 31 | 0.980821 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 31 | 0.536209 | no |  |
| armB2_vs_armC1 | 31 | -0.440683 | no |  |
| armB2_vs_armC2 | 31 | -0.091295 | no |  |
| armC1_vs_armC2 | 31 | 0.579324 | no |  |

From `..\g7\B1-L27\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 27 | -0.769844 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 27 | -0.119160 | no |  |
| C2_noimg_A | 27 | -0.000540 | no |  |
| C3_textonly_B1 | 27 | -0.135227 | no |  |
| C5_shuffle_A | 27 | 0.328191 | no |  |
| C5_shuffle_B1 | 27 | 0.170750 | no |  |
| C5_shuffle_C1 | 27 | 0.451959 | no |  |
| armA_slot_vs_letter | 27 | -0.030833 | no |  |
| armA_vs_armB1 | 27 | 0.991785 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 27 | -0.473441 | no |  |
| armA_vs_armC1 | 27 | 0.988181 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 27 | 0.653371 | no |  |
| armAletter_vs_armA | 27 | 0.939493 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 27 | -0.941901 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 27 | 0.313438 | no |  |
| armAslot_vs_armAsw | 27 | 0.364773 | no |  |
| armAsw_vs_armB1 | 27 | -0.775593 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 27 | 0.427620 | no |  |
| armAsw_vs_armC1 | 27 | -0.744914 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 27 | -0.532054 | no |  |
| armB1_vs_armB2 | 27 | -0.488889 | no |  |
| armB1_vs_armC1 | 27 | 0.979954 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 27 | 0.657226 | no |  |
| armB2_vs_armC1 | 27 | -0.459081 | no |  |
| armB2_vs_armC2 | 27 | -0.217322 | no |  |
| armC1_vs_armC2 | 27 | 0.696235 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |

From `..\g7\B1-L29\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 29 | -0.751428 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 29 | -0.105889 | no |  |
| C2_noimg_A | 29 | 0.043961 | no |  |
| C3_textonly_B1 | 29 | -0.106380 | no |  |
| C5_shuffle_A | 29 | 0.265979 | no |  |
| C5_shuffle_B1 | 29 | 0.125600 | no |  |
| C5_shuffle_C1 | 29 | 0.361952 | no |  |
| armA_slot_vs_letter | 29 | 0.001043 | no |  |
| armA_vs_armB1 | 29 | 0.990239 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 29 | -0.432590 | no |  |
| armA_vs_armC1 | 29 | 0.985869 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 29 | 0.573580 | no |  |
| armAletter_vs_armA | 29 | 0.935842 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 29 | -0.935750 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 29 | 0.353397 | no |  |
| armAslot_vs_armAsw | 29 | 0.351687 | no |  |
| armAsw_vs_armB1 | 29 | -0.751618 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 29 | 0.346001 | no |  |
| armAsw_vs_armC1 | 29 | -0.715842 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 29 | -0.423318 | no |  |
| armB1_vs_armB2 | 29 | -0.442477 | no |  |
| armB1_vs_armC1 | 29 | 0.975342 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 29 | 0.570426 | no |  |
| armB2_vs_armC1 | 29 | -0.423999 | no |  |
| armB2_vs_armC2 | 29 | -0.135471 | no |  |
| armC1_vs_armC2 | 29 | 0.620504 | no |  |

From `..\g7\B1-L31\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 31 | -0.830507 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 31 | -0.082794 | no |  |
| C2_noimg_A | 31 | -0.097204 | no |  |
| C3_textonly_B1 | 31 | -0.153370 | no |  |
| C5_shuffle_A | 31 | 0.367932 | no |  |
| C5_shuffle_B1 | 31 | 0.227582 | no |  |
| C5_shuffle_C1 | 31 | 0.515363 | no |  |
| armA_slot_vs_letter | 31 | 0.126714 | no |  |
| armA_vs_armB1 | 31 | 0.993781 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 31 | -0.434599 | no |  |
| armA_vs_armC1 | 31 | 0.988005 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 31 | 0.542723 | no |  |
| armAletter_vs_armA | 31 | 0.959780 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 31 | -0.953486 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 31 | 0.400107 | no |  |
| armAslot_vs_armAsw | 31 | 0.178189 | no |  |
| armAsw_vs_armB1 | 31 | -0.829341 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 31 | 0.354871 | no |  |
| armAsw_vs_armC1 | 31 | -0.789359 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 31 | -0.405246 | no |  |
| armB1_vs_armB2 | 31 | -0.442233 | no |  |
| armB1_vs_armC1 | 31 | 0.980821 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 31 | 0.536209 | no |  |
| armB2_vs_armC1 | 31 | -0.440683 | no |  |
| armB2_vs_armC2 | 31 | -0.091295 | no |  |
| armC1_vs_armC2 | 31 | 0.579324 | no |  |

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\g7\A_identity-L27\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L27|a-0.270956` | A_identity | C4_random | 27 | -0.27096 | 72 | 36 | 0.999259 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 21.0001 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a-0.335469` | A_identity | C4_random | 27 | -0.33547 | 72 | 36 | 0.999230 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a-0.412885` | A_identity | C4_random | 27 | -0.41289 | 72 | 36 | 0.999182 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 32.0001 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a-0.516106` | A_identity | C4_random | 27 | -0.51611 | 72 | 36 | 0.999102 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a-0.645132` | A_identity | C4_random | 27 | -0.64513 | 72 | 36 | 0.998933 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a-0.774159` | A_identity | C4_random | 27 | -0.77416 | 72 | 36 | 0.998683 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 60.0001 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a-0.967698` | A_identity | C4_random | 27 | -0.96770 | 72 | 36 | 0.998118 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a-1.16124` | A_identity | C4_random | 27 | -1.16124 | 72 | 36 | 0.997075 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.0` | A_identity | C4_random | 27 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.270956` | A_identity | C4_random | 27 | 0.27096 | 72 | 36 | 0.999264 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 21.0001 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.335469` | A_identity | C4_random | 27 | 0.33547 | 72 | 36 | 0.999233 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.412885` | A_identity | C4_random | 27 | 0.41289 | 72 | 36 | 0.999206 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 32.0001 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.516106` | A_identity | C4_random | 27 | 0.51611 | 72 | 36 | 0.999167 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.645132` | A_identity | C4_random | 27 | 0.64513 | 72 | 36 | 0.999099 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.774159` | A_identity | C4_random | 27 | 0.77416 | 72 | 36 | 0.999043 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 60.0001 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a0.967698` | A_identity | C4_random | 27 | 0.96770 | 72 | 36 | 0.998913 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L27|a1.16124` | A_identity | C4_random | 27 | 1.16124 | 72 | 36 | 0.998788 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-0.270956` | A_identity | real | 27 | -0.27096 | 72 | 36 | 0.999139 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 77.5035 | 21.0001 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-0.335469` | A_identity | real | 27 | -0.33547 | 72 | 36 | 0.999089 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 77.5035 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-0.412885` | A_identity | real | 27 | -0.41289 | 72 | 36 | 0.998991 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 77.5035 | 32.0001 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-0.516106` | A_identity | real | 27 | -0.51611 | 72 | 36 | 0.998850 | READABLE | 0.9861 | CONSTANT_ANSWER | 0.5139 | no inversion | CONSTANT_ANSWER | 77.5035 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.4861 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-0.645132` | A_identity | real | 27 | -0.64513 | 72 | 36 | 0.998650 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 77.5035 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-0.774159` | A_identity | real | 27 | -0.77416 | 72 | 36 | 0.998366 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 77.5035 | 60.0001 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-0.967698` | A_identity | real | 27 | -0.96770 | 72 | 36 | 0.997621 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 77.5035 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a-1.16124` | A_identity | real | 27 | -1.16124 | 72 | 36 | 0.996326 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 77.5035 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.0` | A_identity | real | 27 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 77.5035 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.270956` | A_identity | real | 27 | 0.27096 | 72 | 36 | 0.999351 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 77.5035 | 21.0001 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.335469` | A_identity | real | 27 | 0.33547 | 72 | 36 | 0.999352 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 77.5035 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.412885` | A_identity | real | 27 | 0.41289 | 72 | 36 | 0.999348 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 77.5035 | 32.0001 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.516106` | A_identity | real | 27 | 0.51611 | 72 | 36 | 0.999339 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 77.5035 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.645132` | A_identity | real | 27 | 0.64513 | 72 | 36 | 0.999307 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 77.5035 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.774159` | A_identity | real | 27 | 0.77416 | 72 | 36 | 0.999288 | READABLE | 0.6806 | not constant | 0.8194 | no inversion | READABLE_OK | 77.5035 | 60.0001 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.1806 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a0.967698` | A_identity | real | 27 | 0.96770 | 72 | 36 | 0.999285 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 77.5035 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L27|a1.16124` | A_identity | real | 27 | 1.16124 | 72 | 36 | 0.999272 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 77.5035 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

### `..\g7\A_identity-L29\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L29|a-0.280722` | A_identity | C4_random | 29 | -0.28072 | 72 | 36 | 0.999467 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.347561` | A_identity | C4_random | 29 | -0.34756 | 72 | 36 | 0.999488 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.427767` | A_identity | C4_random | 29 | -0.42777 | 72 | 36 | 0.999507 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.534709` | A_identity | C4_random | 29 | -0.53471 | 72 | 36 | 0.999524 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 40.0001 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.668386` | A_identity | C4_random | 29 | -0.66839 | 72 | 36 | 0.999527 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.802063` | A_identity | C4_random | 29 | -0.80206 | 72 | 36 | 0.999521 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-1.00258` | A_identity | C4_random | 29 | -1.00258 | 72 | 36 | 0.999488 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 75.0001 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-1.20309` | A_identity | C4_random | 29 | -1.20309 | 72 | 36 | 0.999413 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 89.9997 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.0` | A_identity | C4_random | 29 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.280722` | A_identity | C4_random | 29 | 0.28072 | 72 | 36 | 0.998951 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.347561` | A_identity | C4_random | 29 | 0.34756 | 72 | 36 | 0.998823 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.427767` | A_identity | C4_random | 29 | 0.42777 | 72 | 36 | 0.998644 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.534709` | A_identity | C4_random | 29 | 0.53471 | 72 | 36 | 0.998383 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 40.0001 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.668386` | A_identity | C4_random | 29 | 0.66839 | 72 | 36 | 0.998025 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.802063` | A_identity | C4_random | 29 | 0.80206 | 72 | 36 | 0.997558 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a1.00258` | A_identity | C4_random | 29 | 1.00258 | 72 | 36 | 0.996843 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 75.0001 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a1.20309` | A_identity | C4_random | 29 | 1.20309 | 72 | 36 | 0.996115 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 89.9997 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.280722` | A_identity | real | 29 | -0.28072 | 72 | 36 | 0.999148 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.347561` | A_identity | real | 29 | -0.34756 | 72 | 36 | 0.999096 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 74.8071 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.427767` | A_identity | real | 29 | -0.42777 | 72 | 36 | 0.999024 | READABLE | 0.6944 | not constant | 0.8056 | no inversion | READABLE_OK | 74.8071 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.1944 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.534709` | A_identity | real | 29 | -0.53471 | 72 | 36 | 0.998946 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 40.0001 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.668386` | A_identity | real | 29 | -0.66839 | 72 | 36 | 0.998832 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.802063` | A_identity | real | 29 | -0.80206 | 72 | 36 | 0.998674 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-1.00258` | A_identity | real | 29 | -1.00258 | 72 | 36 | 0.998285 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 75.0001 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-1.20309` | A_identity | real | 29 | -1.20309 | 72 | 36 | 0.997532 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 89.9997 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.0` | A_identity | real | 29 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.280722` | A_identity | real | 29 | 0.28072 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.347561` | A_identity | real | 29 | 0.34756 | 72 | 36 | 0.999330 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 74.8071 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.427767` | A_identity | real | 29 | 0.42777 | 72 | 36 | 0.999316 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 74.8071 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.534709` | A_identity | real | 29 | 0.53471 | 72 | 36 | 0.999301 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 74.8071 | 40.0001 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.668386` | A_identity | real | 29 | 0.66839 | 72 | 36 | 0.999293 | READABLE | 0.5694 | not constant | 0.9306 | no inversion | READABLE_OK | 74.8071 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0694 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.802063` | A_identity | real | 29 | 0.80206 | 72 | 36 | 0.999313 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a1.00258` | A_identity | real | 29 | 1.00258 | 72 | 36 | 0.999341 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 75.0001 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a1.20309` | A_identity | real | 29 | 1.20309 | 72 | 36 | 0.999342 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 74.8071 | 89.9997 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

### `..\g7\A_identity-L31\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L31|a-0.213943` | A_identity | C4_random | 31 | -0.21394 | 72 | 36 | 0.999221 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.264882` | A_identity | C4_random | 31 | -0.26488 | 72 | 36 | 0.999190 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 26.0001 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.326008` | A_identity | C4_random | 31 | -0.32601 | 72 | 36 | 0.999147 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.40751` | A_identity | C4_random | 31 | -0.40751 | 72 | 36 | 0.999082 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.509388` | A_identity | C4_random | 31 | -0.50939 | 72 | 36 | 0.998987 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 50.0001 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.611265` | A_identity | C4_random | 31 | -0.61126 | 72 | 36 | 0.998853 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.764081` | A_identity | C4_random | 31 | -0.76408 | 72 | 36 | 0.998599 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.916898` | A_identity | C4_random | 31 | -0.91690 | 72 | 36 | 0.998258 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.0` | A_identity | C4_random | 31 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.213943` | A_identity | C4_random | 31 | 0.21394 | 72 | 36 | 0.999324 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.264882` | A_identity | C4_random | 31 | 0.26488 | 72 | 36 | 0.999331 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 26.0001 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.326008` | A_identity | C4_random | 31 | 0.32601 | 72 | 36 | 0.999327 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.40751` | A_identity | C4_random | 31 | 0.40751 | 72 | 36 | 0.999311 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.509388` | A_identity | C4_random | 31 | 0.50939 | 72 | 36 | 0.999296 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 50.0001 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.611265` | A_identity | C4_random | 31 | 0.61126 | 72 | 36 | 0.999266 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.764081` | A_identity | C4_random | 31 | 0.76408 | 72 | 36 | 0.999227 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.916898` | A_identity | C4_random | 31 | 0.91690 | 72 | 36 | 0.999164 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.213943` | A_identity | real | 31 | -0.21394 | 72 | 36 | 0.999242 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.264882` | A_identity | real | 31 | -0.26488 | 72 | 36 | 0.999207 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 98.1571 | 26.0001 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.326008` | A_identity | real | 31 | -0.32601 | 72 | 36 | 0.999174 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 98.1571 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.40751` | A_identity | real | 31 | -0.40751 | 72 | 36 | 0.999131 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 98.1571 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.509388` | A_identity | real | 31 | -0.50939 | 72 | 36 | 0.999079 | READABLE | 0.9028 | CONSTANT_ANSWER | 0.5972 | no inversion | CONSTANT_ANSWER | 98.1571 | 50.0001 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.4028 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.611265` | A_identity | real | 31 | -0.61126 | 72 | 36 | 0.999036 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 98.1571 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.764081` | A_identity | real | 31 | -0.76408 | 72 | 36 | 0.998960 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 98.1571 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.916898` | A_identity | real | 31 | -0.91690 | 72 | 36 | 0.998886 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 98.1571 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.0` | A_identity | real | 31 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.213943` | A_identity | real | 31 | 0.21394 | 72 | 36 | 0.999278 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.264882` | A_identity | real | 31 | 0.26488 | 72 | 36 | 0.999279 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 26.0001 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.326008` | A_identity | real | 31 | 0.32601 | 72 | 36 | 0.999249 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 98.1571 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.40751` | A_identity | real | 31 | 0.40751 | 72 | 36 | 0.999214 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 98.1571 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.509388` | A_identity | real | 31 | 0.50939 | 72 | 36 | 0.999184 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 98.1571 | 50.0001 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.611265` | A_identity | real | 31 | 0.61126 | 72 | 36 | 0.999149 | READABLE | 0.7500 | not constant | 0.7500 | no inversion | READABLE_OK | 98.1571 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.2500 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.764081` | A_identity | real | 31 | 0.76408 | 72 | 36 | 0.999116 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 98.1571 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.916898` | A_identity | real | 31 | 0.91690 | 72 | 36 | 0.999061 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 98.1571 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

### `..\g7\B1-L27\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L27|a-0.29954` | B1 | C4_random | 27 | -0.29954 | 72 | 36 | 0.999316 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.370859` | B1 | C4_random | 27 | -0.37086 | 72 | 36 | 0.999317 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.456442` | B1 | C4_random | 27 | -0.45644 | 72 | 36 | 0.999293 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.570552` | B1 | C4_random | 27 | -0.57055 | 72 | 36 | 0.999255 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.71319` | B1 | C4_random | 27 | -0.71319 | 72 | 36 | 0.999183 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.855829` | B1 | C4_random | 27 | -0.85583 | 72 | 36 | 0.999051 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-1.06979` | B1 | C4_random | 27 | -1.06979 | 72 | 36 | 0.998722 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-1.28374` | B1 | C4_random | 27 | -1.28374 | 72 | 36 | 0.998119 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 89.9998 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0` | B1 | C4_random | 27 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.29954` | B1 | C4_random | 27 | 0.29954 | 72 | 36 | 0.999196 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.370859` | B1 | C4_random | 27 | 0.37086 | 72 | 36 | 0.999156 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.456442` | B1 | C4_random | 27 | 0.45644 | 72 | 36 | 0.999106 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.570552` | B1 | C4_random | 27 | 0.57055 | 72 | 36 | 0.999023 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.71319` | B1 | C4_random | 27 | 0.71319 | 72 | 36 | 0.998879 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.855829` | B1 | C4_random | 27 | 0.85583 | 72 | 36 | 0.998714 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a1.06979` | B1 | C4_random | 27 | 1.06979 | 72 | 36 | 0.998368 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a1.28374` | B1 | C4_random | 27 | 1.28374 | 72 | 36 | 0.997805 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 89.9998 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.29954` | B1 | real | 27 | -0.29954 | 72 | 36 | 0.999121 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 70.1075 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.370859` | B1 | real | 27 | -0.37086 | 72 | 36 | 0.999048 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 70.1075 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.456442` | B1 | real | 27 | -0.45644 | 72 | 36 | 0.998958 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 70.1075 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.570552` | B1 | real | 27 | -0.57055 | 72 | 36 | 0.998808 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.1075 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.71319` | B1 | real | 27 | -0.71319 | 72 | 36 | 0.998570 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.1075 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.855829` | B1 | real | 27 | -0.85583 | 72 | 36 | 0.998247 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.1075 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-1.06979` | B1 | real | 27 | -1.06979 | 72 | 36 | 0.997412 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.1075 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-1.28374` | B1 | real | 27 | -1.28374 | 72 | 36 | 0.995972 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.1075 | 89.9998 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0` | B1 | real | 27 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.1075 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.29954` | B1 | real | 27 | 0.29954 | 72 | 36 | 0.999367 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 70.1075 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.370859` | B1 | real | 27 | 0.37086 | 72 | 36 | 0.999362 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 70.1075 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.456442` | B1 | real | 27 | 0.45644 | 72 | 36 | 0.999363 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 70.1075 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.570552` | B1 | real | 27 | 0.57055 | 72 | 36 | 0.999355 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 70.1075 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.71319` | B1 | real | 27 | 0.71319 | 72 | 36 | 0.999334 | READABLE | 0.5417 | not constant | 0.9583 | no inversion | READABLE_OK | 70.1075 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0417 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.855829` | B1 | real | 27 | 0.85583 | 72 | 36 | 0.999322 | READABLE | 0.7917 | not constant | 0.7083 | no inversion | READABLE_OK | 70.1075 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.2917 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a1.06979` | B1 | real | 27 | 1.06979 | 72 | 36 | 0.999331 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.1075 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a1.28374` | B1 | real | 27 | 1.28374 | 72 | 36 | 0.999336 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.1075 | 89.9998 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

### `..\g7\B1-L29\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L29|a-0.305839` | B1 | C4_random | 29 | -0.30584 | 72 | 36 | 0.999286 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.378658` | B1 | C4_random | 29 | -0.37866 | 72 | 36 | 0.999270 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.46604` | B1 | C4_random | 29 | -0.46604 | 72 | 36 | 0.999246 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.58255` | B1 | C4_random | 29 | -0.58255 | 72 | 36 | 0.999218 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.728188` | B1 | C4_random | 29 | -0.72819 | 72 | 36 | 0.999145 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.873825` | B1 | C4_random | 29 | -0.87382 | 72 | 36 | 0.999052 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-1.09228` | B1 | C4_random | 29 | -1.09228 | 72 | 36 | 0.998857 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-1.31074` | B1 | C4_random | 29 | -1.31074 | 72 | 36 | 0.998541 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.0` | B1 | C4_random | 29 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.305839` | B1 | C4_random | 29 | 0.30584 | 72 | 36 | 0.999261 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.378658` | B1 | C4_random | 29 | 0.37866 | 72 | 36 | 0.999242 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.46604` | B1 | C4_random | 29 | 0.46604 | 72 | 36 | 0.999211 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.58255` | B1 | C4_random | 29 | 0.58255 | 72 | 36 | 0.999168 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.728188` | B1 | C4_random | 29 | 0.72819 | 72 | 36 | 0.999108 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.873825` | B1 | C4_random | 29 | 0.87382 | 72 | 36 | 0.999034 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a1.09228` | B1 | C4_random | 29 | 1.09228 | 72 | 36 | 0.998877 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a1.31074` | B1 | C4_random | 29 | 1.31074 | 72 | 36 | 0.998679 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.305839` | B1 | real | 29 | -0.30584 | 72 | 36 | 0.999145 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 68.6636 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.378658` | B1 | real | 29 | -0.37866 | 72 | 36 | 0.999084 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 68.6636 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.46604` | B1 | real | 29 | -0.46604 | 72 | 36 | 0.999021 | READABLE | 0.7639 | not constant | 0.7361 | no inversion | READABLE_OK | 68.6636 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.2639 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.58255` | B1 | real | 29 | -0.58255 | 72 | 36 | 0.998943 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.728188` | B1 | real | 29 | -0.72819 | 72 | 36 | 0.998825 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.873825` | B1 | real | 29 | -0.87382 | 72 | 36 | 0.998664 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-1.09228` | B1 | real | 29 | -1.09228 | 72 | 36 | 0.998281 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-1.31074` | B1 | real | 29 | -1.31074 | 72 | 36 | 0.997555 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.0` | B1 | real | 29 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.305839` | B1 | real | 29 | 0.30584 | 72 | 36 | 0.999339 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 68.6636 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.378658` | B1 | real | 29 | 0.37866 | 72 | 36 | 0.999344 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 68.6636 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.46604` | B1 | real | 29 | 0.46604 | 72 | 36 | 0.999330 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 68.6636 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.58255` | B1 | real | 29 | 0.58255 | 72 | 36 | 0.999315 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 68.6636 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.728188` | B1 | real | 29 | 0.72819 | 72 | 36 | 0.999320 | READABLE | 0.7083 | not constant | 0.7917 | no inversion | READABLE_OK | 68.6636 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.2083 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.873825` | B1 | real | 29 | 0.87382 | 72 | 36 | 0.999348 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a1.09228` | B1 | real | 29 | 1.09228 | 72 | 36 | 0.999391 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a1.31074` | B1 | real | 29 | 1.31074 | 72 | 36 | 0.999401 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 68.6636 | 90.0001 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

### `..\g7\B1-L31\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L31|a-0.229357` | B1 | C4_random | 31 | -0.22936 | 72 | 36 | 0.999216 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.283966` | B1 | C4_random | 31 | -0.28397 | 72 | 36 | 0.999219 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.349497` | B1 | C4_random | 31 | -0.34950 | 72 | 36 | 0.999189 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.436871` | B1 | C4_random | 31 | -0.43687 | 72 | 36 | 0.999142 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.546089` | B1 | C4_random | 31 | -0.54609 | 72 | 36 | 0.999080 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.655307` | B1 | C4_random | 31 | -0.65531 | 72 | 36 | 0.999008 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.819133` | B1 | C4_random | 31 | -0.81913 | 72 | 36 | 0.998897 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.98296` | B1 | C4_random | 31 | -0.98296 | 72 | 36 | 0.998743 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0` | B1 | C4_random | 31 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.229357` | B1 | C4_random | 31 | 0.22936 | 72 | 36 | 0.999346 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.283966` | B1 | C4_random | 31 | 0.28397 | 72 | 36 | 0.999345 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.349497` | B1 | C4_random | 31 | 0.34950 | 72 | 36 | 0.999343 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.436871` | B1 | C4_random | 31 | 0.43687 | 72 | 36 | 0.999346 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.546089` | B1 | C4_random | 31 | 0.54609 | 72 | 36 | 0.999347 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.655307` | B1 | C4_random | 31 | 0.65531 | 72 | 36 | 0.999333 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.819133` | B1 | C4_random | 31 | 0.81913 | 72 | 36 | 0.999288 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.98296` | B1 | C4_random | 31 | 0.98296 | 72 | 36 | 0.999212 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.229357` | B1 | real | 31 | -0.22936 | 72 | 36 | 0.999225 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 91.5602 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.283966` | B1 | real | 31 | -0.28397 | 72 | 36 | 0.999197 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 91.5602 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.349497` | B1 | real | 31 | -0.34950 | 72 | 36 | 0.999159 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 91.5602 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.436871` | B1 | real | 31 | -0.43687 | 72 | 36 | 0.999103 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 91.5602 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0278 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.546089` | B1 | real | 31 | -0.54609 | 72 | 36 | 0.999030 | READABLE | 0.9444 | CONSTANT_ANSWER | 0.5556 | no inversion | CONSTANT_ANSWER | 91.5602 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.4444 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.655307` | B1 | real | 31 | -0.65531 | 72 | 36 | 0.998981 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 91.5602 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.819133` | B1 | real | 31 | -0.81913 | 72 | 36 | 0.998926 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 91.5602 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.98296` | B1 | real | 31 | -0.98296 | 72 | 36 | 0.998833 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 91.5602 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0` | B1 | real | 31 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.229357` | B1 | real | 31 | 0.22936 | 72 | 36 | 0.999292 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.283966` | B1 | real | 31 | 0.28397 | 72 | 36 | 0.999282 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 91.5602 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.349497` | B1 | real | 31 | 0.34950 | 72 | 36 | 0.999279 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 91.5602 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.436871` | B1 | real | 31 | 0.43687 | 72 | 36 | 0.999247 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 91.5602 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.546089` | B1 | real | 31 | 0.54609 | 72 | 36 | 0.999215 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 91.5602 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0139 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.655307` | B1 | real | 31 | 0.65531 | 72 | 36 | 0.999198 | READABLE | 0.8611 | CONSTANT_ANSWER | 0.6389 | no inversion | CONSTANT_ANSWER | 91.5602 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.3611 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.819133` | B1 | real | 31 | 0.81913 | 72 | 36 | 0.999181 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 91.5602 | 74.9999 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.98296` | B1 | real | 31 | 0.98296 | 72 | 36 | 0.999167 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 91.5602 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

## 3. Gate 1 exclusions

0 of 204 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

## 4. Constant answer cells, gate 2

The accuracy of every cell listed here is ARITHMETIC and MAY NEVER BE CITED AS EVIDENCE OF TASK INFORMATION.

- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.516106`: letter share 0.9861, modal letter B, accuracy 0.5139 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.645132`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.774159`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.967698`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-1.16124`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.967698`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a1.16124`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.534709`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.668386`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.802063`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-1.00258`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-1.20309`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.802063`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a1.00258`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a1.20309`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.509388`: letter share 0.9028, modal letter B, accuracy 0.5972 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.611265`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.764081`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.916898`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.764081`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.916898`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.570552`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.71319`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.855829`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-1.06979`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-1.28374`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a1.06979`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a1.28374`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.58255`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.728188`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.873825`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-1.09228`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-1.31074`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.873825`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a1.09228`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a1.31074`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.546089`: letter share 0.9444, modal letter B, accuracy 0.5556 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.655307`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.819133`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.98296`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.655307`: letter share 0.8611, modal letter A, accuracy 0.6389 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.819133`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.98296`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.

## 5. Task inversion cells, gate 3

No cell that cleared gates 1 and 2 reached `acc <= 0.25`.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.335469`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.412885`: DOSE_OFF_TARGET, realised 32.0001, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.516106`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.645132`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.774159`: DOSE_OFF_TARGET, realised 60.0001, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.967698`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-1.16124`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.335469`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.412885`: DOSE_OFF_TARGET, realised 32.0001, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.516106`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.645132`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.774159`: DOSE_OFF_TARGET, realised 60.0001, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.967698`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a1.16124`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.335469`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.412885`: DOSE_OFF_TARGET, realised 32.0001, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.516106`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.645132`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.774159`: DOSE_OFF_TARGET, realised 60.0001, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.967698`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-1.16124`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.335469`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.412885`: DOSE_OFF_TARGET, realised 32.0001, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.516106`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.645132`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.774159`: DOSE_OFF_TARGET, realised 60.0001, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.967698`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a1.16124`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.347561`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.427767`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.534709`: DOSE_OFF_TARGET, realised 40.0001, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.668386`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.802063`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-1.00258`: DOSE_OFF_TARGET, realised 75.0001, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-1.20309`: DOSE_OFF_TARGET, realised 89.9997, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.347561`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.427767`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.534709`: DOSE_OFF_TARGET, realised 40.0001, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.668386`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.802063`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a1.00258`: DOSE_OFF_TARGET, realised 75.0001, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a1.20309`: DOSE_OFF_TARGET, realised 89.9997, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.347561`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.427767`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.534709`: DOSE_OFF_TARGET, realised 40.0001, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.668386`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.802063`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-1.00258`: DOSE_OFF_TARGET, realised 75.0001, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-1.20309`: DOSE_OFF_TARGET, realised 89.9997, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.347561`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.427767`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.534709`: DOSE_OFF_TARGET, realised 40.0001, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.668386`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.802063`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a1.00258`: DOSE_OFF_TARGET, realised 75.0001, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a1.20309`: DOSE_OFF_TARGET, realised 89.9997, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.264882`: DOSE_OFF_TARGET, realised 26.0001, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.326008`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.40751`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.509388`: DOSE_OFF_TARGET, realised 50.0001, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.611265`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.764081`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.916898`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.264882`: DOSE_OFF_TARGET, realised 26.0001, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.326008`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.40751`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.509388`: DOSE_OFF_TARGET, realised 50.0001, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.611265`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.764081`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.916898`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.264882`: DOSE_OFF_TARGET, realised 26.0001, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.326008`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.40751`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.509388`: DOSE_OFF_TARGET, realised 50.0001, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.611265`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.764081`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.916898`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.264882`: DOSE_OFF_TARGET, realised 26.0001, nearest target 21.0000, error 23.8%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.326008`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.40751`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.509388`: DOSE_OFF_TARGET, realised 50.0001, nearest target 21.0000, error 138.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.611265`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.764081`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.916898`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.370859`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.456442`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.570552`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.71319`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.855829`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.06979`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.28374`: DOSE_OFF_TARGET, realised 89.9998, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.370859`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.456442`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.570552`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.71319`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.855829`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a1.06979`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a1.28374`: DOSE_OFF_TARGET, realised 89.9998, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.370859`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.456442`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.570552`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.71319`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.855829`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-1.06979`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-1.28374`: DOSE_OFF_TARGET, realised 89.9998, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a0.370859`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a0.456442`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a0.570552`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a0.71319`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a0.855829`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a1.06979`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L27\contrastive.json` `B1|real|L27|a1.28374`: DOSE_OFF_TARGET, realised 89.9998, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.378658`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.46604`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.58255`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.728188`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.873825`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.09228`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.31074`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.378658`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.46604`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.58255`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.728188`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.873825`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a1.09228`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a1.31074`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.378658`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.46604`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.58255`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.728188`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.873825`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-1.09228`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-1.31074`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.378658`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.46604`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.58255`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.728188`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.873825`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a1.09228`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L29\contrastive.json` `B1|real|L29|a1.31074`: DOSE_OFF_TARGET, realised 90.0001, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.283966`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.349497`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.436871`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.546089`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.655307`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.819133`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.98296`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.283966`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.349497`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.436871`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.546089`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.655307`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.819133`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.98296`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.283966`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.349497`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.436871`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.546089`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.655307`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.819133`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.98296`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.283966`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.349497`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.436871`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.546089`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.655307`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.819133`: DOSE_OFF_TARGET, realised 74.9999, nearest target 21.0000, error 257.1%.
- `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.98296`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.270956`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.335469`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.412885`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.516106`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.645132`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.774159`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-0.967698`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a-1.16124`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.270956`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.335469`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.412885`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.516106`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.645132`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.774159`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a0.967698`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|C4_random|L27|a1.16124`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.645132`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.774159`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-0.967698`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a-1.16124`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a0.967698`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `A_identity|real|L27|a1.16124`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.280722`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.347561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.427767`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.534709`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.668386`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-0.802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-1.00258`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a-1.20309`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.280722`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.347561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.427767`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.534709`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.668386`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a0.802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a1.00258`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|C4_random|L29|a1.20309`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.534709`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.668386`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-0.802063`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-1.00258`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a-1.20309`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.280722`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a0.802063`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a1.00258`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `A_identity|real|L29|a1.20309`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.213943`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.264882`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.326008`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.40751`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.509388`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.764081`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a-0.916898`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.213943`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.264882`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.326008`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.40751`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.509388`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.764081`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|C4_random|L31|a0.916898`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.611265`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.764081`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a-0.916898`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.213943`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.264882`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.764081`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `A_identity|real|L31|a0.916898`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.29954`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.370859`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.456442`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.570552`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.71319`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.855829`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.06979`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.28374`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.29954`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.370859`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.456442`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.570552`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.71319`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a0.855829`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a1.06979`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|C4_random|L27|a1.28374`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.570552`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.71319`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-0.855829`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-1.06979`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a-1.28374`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a1.06979`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `B1|real|L27|a1.28374`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.305839`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.378658`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.46604`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.58255`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.728188`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.873825`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.09228`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.31074`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.305839`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.378658`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.46604`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.58255`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.728188`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a0.873825`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a1.09228`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|C4_random|L29|a1.31074`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.58255`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.728188`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-0.873825`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-1.09228`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a-1.31074`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.305839`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a0.873825`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a1.09228`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `B1|real|L29|a1.31074`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.229357`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.283966`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.349497`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.436871`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.546089`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.655307`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.819133`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.98296`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.229357`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.283966`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.349497`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.436871`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.546089`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.655307`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.819133`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|C4_random|L31|a0.98296`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.655307`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.819133`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a-0.98296`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.229357`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.283966`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.819133`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `B1|real|L31|a0.98296`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L27\contrastive.json` `cosine armA_vs_armB1 L27`: cosine armA_vs_armB1 at layer 27 is 0.991785, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L29\contrastive.json` `cosine armA_vs_armB1 L29`: cosine armA_vs_armB1 at layer 29 is 0.990239, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\A_identity-L31\contrastive.json` `cosine armA_vs_armB1 L31`: cosine armA_vs_armB1 at layer 31 is 0.993781, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L27\contrastive.json` `cosine armA_vs_armB1 L27`: cosine armA_vs_armB1 at layer 27 is 0.991785, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L29\contrastive.json` `cosine armA_vs_armB1 L29`: cosine armA_vs_armB1 at layer 29 is 0.990239, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g7\B1-L31\contrastive.json` `cosine armA_vs_armB1 L31`: cosine armA_vs_armB1 at layer 31 is 0.993781, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

