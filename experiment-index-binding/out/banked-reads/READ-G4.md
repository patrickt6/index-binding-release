# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\g4b\B1-L27\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [27] | [-0.286831, -0.204879, -0.150245, -0.109269, -0.0819517, -0.0614638, -0.0409759, -0.0204879, 0.0, 0.0204879, 0.0409759, 0.0614638, 0.0819517, 0.109269, 0.150245, 0.204879, 0.286831] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g4b\B1-L29\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [29] | [-0.298986, -0.213561, -0.156612, -0.113899, -0.0854245, -0.0640684, -0.0427122, -0.0213561, 0.0, 0.0213561, 0.0427122, 0.0640684, 0.0854245, 0.113899, 0.156612, 0.213561, 0.298986] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g4b\B1-L31\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [31] | [-0.220036, -0.157169, -0.115257, -0.0838234, -0.0628675, -0.0471507, -0.0314338, -0.0157169, 0.0, 0.0157169, 0.0314338, 0.0471507, 0.0628675, 0.0838234, 0.115257, 0.157169, 0.220036] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g4b\B2-L29\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [29] | [-2.55491, -1.82494, -1.33829, -0.973299, -0.729974, -0.547481, -0.364987, -0.182494, 0.0, 0.182494, 0.364987, 0.547481, 0.729974, 0.973299, 1.33829, 1.82494, 2.55491] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\g4b\B1-L27\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 27 | -0.805280 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 27 | -0.037198 | no |  |
| C2_noimg_A | 27 | -0.047634 | no |  |
| C3_textonly_B1 | 27 | 0.126398 | no |  |
| C5_shuffle_A | 27 | 0.216770 | no |  |
| C5_shuffle_B1 | 27 | -0.298060 | no |  |
| C5_shuffle_C1 | 27 | 0.355330 | no |  |
| armA_slot_vs_letter | 27 | -0.103229 | no |  |
| armA_vs_armB1 | 27 | 0.990772 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 27 | -0.024832 | no |  |
| armA_vs_armC1 | 27 | 0.990584 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 27 | 0.274891 | no |  |
| armAletter_vs_armA | 27 | 0.946876 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 27 | -0.953175 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 27 | 0.222137 | no |  |
| armAslot_vs_armAsw | 27 | 0.399199 | no |  |
| armAsw_vs_armB1 | 27 | -0.812263 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 27 | -0.028896 | no |  |
| armAsw_vs_armC1 | 27 | -0.799041 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 27 | -0.262017 | no |  |
| armB1_vs_armB2 | 27 | -0.050753 | no |  |
| armB1_vs_armC1 | 27 | 0.982740 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 27 | 0.299211 | no |  |
| armB2_vs_armC1 | 27 | -0.001094 | no |  |
| armB2_vs_armC2 | 27 | -0.479801 | no |  |
| armC1_vs_armC2 | 27 | 0.213252 | no |  |

From `..\g4b\B1-L29\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 29 | -0.795614 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 29 | -0.039245 | no |  |
| C2_noimg_A | 29 | -0.016623 | no |  |
| C3_textonly_B1 | 29 | 0.087774 | no |  |
| C5_shuffle_A | 29 | 0.164898 | no |  |
| C5_shuffle_B1 | 29 | -0.289561 | no |  |
| C5_shuffle_C1 | 29 | 0.389146 | no |  |
| armA_slot_vs_letter | 29 | -0.063502 | no |  |
| armA_vs_armB1 | 29 | 0.989145 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 29 | -0.040988 | no |  |
| armA_vs_armC1 | 29 | 0.989241 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 29 | 0.200714 | no |  |
| armAletter_vs_armA | 29 | 0.945429 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 29 | -0.949585 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 29 | 0.265134 | no |  |
| armAslot_vs_armAsw | 29 | 0.373178 | no |  |
| armAsw_vs_armB1 | 29 | -0.797598 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 29 | -0.009090 | no |  |
| armAsw_vs_armC1 | 29 | -0.783679 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 29 | -0.213604 | no |  |
| armB1_vs_armB2 | 29 | -0.078075 | no |  |
| armB1_vs_armC1 | 29 | 0.979279 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 29 | 0.232910 | no |  |
| armB2_vs_armC1 | 29 | -0.030540 | no |  |
| armB2_vs_armC2 | 29 | -0.492729 | no |  |
| armC1_vs_armC2 | 29 | 0.142653 | no |  |

From `..\g4b\B1-L31\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 31 | -0.868589 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 31 | -0.064094 | no |  |
| C2_noimg_A | 31 | -0.080086 | no |  |
| C3_textonly_B1 | 31 | 0.044508 | no |  |
| C5_shuffle_A | 31 | 0.063714 | no |  |
| C5_shuffle_B1 | 31 | -0.344622 | no |  |
| C5_shuffle_C1 | 31 | 0.437023 | no |  |
| armA_slot_vs_letter | 31 | 0.104769 | no |  |
| armA_vs_armB1 | 31 | 0.993161 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 31 | -0.033877 | no |  |
| armA_vs_armC1 | 31 | 0.991422 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 31 | 0.272533 | no |  |
| armAletter_vs_armA | 31 | 0.968339 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 31 | -0.964793 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 31 | 0.349717 | no |  |
| armAslot_vs_armAsw | 31 | 0.160482 | no |  |
| armAsw_vs_armB1 | 31 | -0.866105 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 31 | 0.000274 | no |  |
| armAsw_vs_armC1 | 31 | -0.853137 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 31 | -0.291486 | no |  |
| armB1_vs_armB2 | 31 | -0.067063 | no |  |
| armB1_vs_armC1 | 31 | 0.986530 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 31 | 0.287483 | no |  |
| armB2_vs_armC1 | 31 | -0.044258 | no |  |
| armB2_vs_armC2 | 31 | -0.479496 | no |  |
| armC1_vs_armC2 | 31 | 0.224012 | no |  |

From `..\g4b\B2-L29\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 29 | -0.795614 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 29 | -0.039245 | no |  |
| C2_noimg_A | 29 | -0.016623 | no |  |
| C3_textonly_B1 | 29 | 0.087774 | no |  |
| C5_shuffle_A | 29 | 0.164898 | no |  |
| C5_shuffle_B1 | 29 | -0.289561 | no |  |
| C5_shuffle_C1 | 29 | 0.389146 | no |  |
| armA_slot_vs_letter | 29 | -0.063502 | no |  |
| armA_vs_armB1 | 29 | 0.989145 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 29 | -0.040988 | no |  |
| armA_vs_armC1 | 29 | 0.989241 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 29 | 0.200714 | no |  |
| armAletter_vs_armA | 29 | 0.945429 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armAsw | 29 | -0.949585 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armA | 29 | 0.265134 | no |  |
| armAslot_vs_armAsw | 29 | 0.373178 | no |  |
| armAsw_vs_armB1 | 29 | -0.797598 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 29 | -0.009090 | no |  |
| armAsw_vs_armC1 | 29 | -0.783679 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 29 | -0.213604 | no |  |
| armB1_vs_armB2 | 29 | -0.078075 | no |  |
| armB1_vs_armC1 | 29 | 0.979279 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 29 | 0.232910 | no |  |
| armB2_vs_armC1 | 29 | -0.030540 | no |  |
| armB2_vs_armC2 | 29 | -0.492729 | no |  |
| armC1_vs_armC2 | 29 | 0.142653 | no |  |

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\g4b\B1-L27\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L27|a-0.0204879` | B1 | C4_random | 27 | -0.02049 | 72 | 36 | 0.999340 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.0409759` | B1 | C4_random | 27 | -0.04098 | 72 | 36 | 0.999351 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.0614638` | B1 | C4_random | 27 | -0.06146 | 72 | 36 | 0.999355 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.0819517` | B1 | C4_random | 27 | -0.08195 | 72 | 36 | 0.999359 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.109269` | B1 | C4_random | 27 | -0.10927 | 72 | 36 | 0.999357 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.150245` | B1 | C4_random | 27 | -0.15024 | 72 | 36 | 0.999369 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.204879` | B1 | C4_random | 27 | -0.20488 | 72 | 36 | 0.999359 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.286831` | B1 | C4_random | 27 | -0.28683 | 72 | 36 | 0.999360 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0` | B1 | C4_random | 27 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0204879` | B1 | C4_random | 27 | 0.02049 | 72 | 36 | 0.999337 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0409759` | B1 | C4_random | 27 | 0.04098 | 72 | 36 | 0.999325 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0614638` | B1 | C4_random | 27 | 0.06146 | 72 | 36 | 0.999328 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0819517` | B1 | C4_random | 27 | 0.08195 | 72 | 36 | 0.999308 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.109269` | B1 | C4_random | 27 | 0.10927 | 72 | 36 | 0.999311 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.150245` | B1 | C4_random | 27 | 0.15024 | 72 | 36 | 0.999295 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.204879` | B1 | C4_random | 27 | 0.20488 | 72 | 36 | 0.999274 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.286831` | B1 | C4_random | 27 | 0.28683 | 72 | 36 | 0.999234 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.0204879` | B1 | real | 27 | -0.02049 | 72 | 36 | 0.999334 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.0409759` | B1 | real | 27 | -0.04098 | 72 | 36 | 0.999328 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.0614638` | B1 | real | 27 | -0.06146 | 72 | 36 | 0.999308 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.0819517` | B1 | real | 27 | -0.08195 | 72 | 36 | 0.999294 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.109269` | B1 | real | 27 | -0.10927 | 72 | 36 | 0.999281 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.150245` | B1 | real | 27 | -0.15024 | 72 | 36 | 0.999254 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.204879` | B1 | real | 27 | -0.20488 | 72 | 36 | 0.999222 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.286831` | B1 | real | 27 | -0.28683 | 72 | 36 | 0.999139 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0` | B1 | real | 27 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0204879` | B1 | real | 27 | 0.02049 | 72 | 36 | 0.999352 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0409759` | B1 | real | 27 | 0.04098 | 72 | 36 | 0.999353 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0614638` | B1 | real | 27 | 0.06146 | 72 | 36 | 0.999362 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0819517` | B1 | real | 27 | 0.08195 | 72 | 36 | 0.999371 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.109269` | B1 | real | 27 | 0.10927 | 72 | 36 | 0.999381 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.150245` | B1 | real | 27 | 0.15024 | 72 | 36 | 0.999391 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.204879` | B1 | real | 27 | 0.20488 | 72 | 36 | 0.999395 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.286831` | B1 | real | 27 | 0.28683 | 72 | 36 | 0.999407 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

### `..\g4b\B1-L29\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L29|a-0.0213561` | B1 | C4_random | 29 | -0.02136 | 72 | 36 | 0.999342 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.0427122` | B1 | C4_random | 29 | -0.04271 | 72 | 36 | 0.999343 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.0640684` | B1 | C4_random | 29 | -0.06407 | 72 | 36 | 0.999344 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.0854245` | B1 | C4_random | 29 | -0.08542 | 72 | 36 | 0.999343 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.113899` | B1 | C4_random | 29 | -0.11390 | 72 | 36 | 0.999340 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.156612` | B1 | C4_random | 29 | -0.15661 | 72 | 36 | 0.999338 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.213561` | B1 | C4_random | 29 | -0.21356 | 72 | 36 | 0.999333 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.298986` | B1 | C4_random | 29 | -0.29899 | 72 | 36 | 0.999330 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.0` | B1 | C4_random | 29 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.0213561` | B1 | C4_random | 29 | 0.02136 | 72 | 36 | 0.999339 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.0427122` | B1 | C4_random | 29 | 0.04271 | 72 | 36 | 0.999331 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.0640684` | B1 | C4_random | 29 | 0.06407 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.0854245` | B1 | C4_random | 29 | 0.08542 | 72 | 36 | 0.999328 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.113899` | B1 | C4_random | 29 | 0.11390 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.156612` | B1 | C4_random | 29 | 0.15661 | 72 | 36 | 0.999320 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.213561` | B1 | C4_random | 29 | 0.21356 | 72 | 36 | 0.999306 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.298986` | B1 | C4_random | 29 | 0.29899 | 72 | 36 | 0.999290 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.0213561` | B1 | real | 29 | -0.02136 | 72 | 36 | 0.999327 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.0427122` | B1 | real | 29 | -0.04271 | 72 | 36 | 0.999330 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.0640684` | B1 | real | 29 | -0.06407 | 72 | 36 | 0.999311 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.0854245` | B1 | real | 29 | -0.08542 | 72 | 36 | 0.999299 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.113899` | B1 | real | 29 | -0.11390 | 72 | 36 | 0.999276 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.156612` | B1 | real | 29 | -0.15661 | 72 | 36 | 0.999255 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.213561` | B1 | real | 29 | -0.21356 | 72 | 36 | 0.999217 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.298986` | B1 | real | 29 | -0.29899 | 72 | 36 | 0.999144 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.0` | B1 | real | 29 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.0213561` | B1 | real | 29 | 0.02136 | 72 | 36 | 0.999349 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.0427122` | B1 | real | 29 | 0.04271 | 72 | 36 | 0.999356 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.0640684` | B1 | real | 29 | 0.06407 | 72 | 36 | 0.999363 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.0854245` | B1 | real | 29 | 0.08542 | 72 | 36 | 0.999368 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.113899` | B1 | real | 29 | 0.11390 | 72 | 36 | 0.999377 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.156612` | B1 | real | 29 | 0.15661 | 72 | 36 | 0.999381 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.213561` | B1 | real | 29 | 0.21356 | 72 | 36 | 0.999389 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.298986` | B1 | real | 29 | 0.29899 | 72 | 36 | 0.999392 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

### `..\g4b\B1-L31\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L31|a-0.0157169` | B1 | C4_random | 31 | -0.01572 | 72 | 36 | 0.999334 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.0314338` | B1 | C4_random | 31 | -0.03143 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.0471507` | B1 | C4_random | 31 | -0.04715 | 72 | 36 | 0.999324 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.0628675` | B1 | C4_random | 31 | -0.06287 | 72 | 36 | 0.999323 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.0838234` | B1 | C4_random | 31 | -0.08382 | 72 | 36 | 0.999315 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.115257` | B1 | C4_random | 31 | -0.11526 | 72 | 36 | 0.999306 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.157169` | B1 | C4_random | 31 | -0.15717 | 72 | 36 | 0.999301 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.220036` | B1 | C4_random | 31 | -0.22004 | 72 | 36 | 0.999274 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0` | B1 | C4_random | 31 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0157169` | B1 | C4_random | 31 | 0.01572 | 72 | 36 | 0.999336 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0314338` | B1 | C4_random | 31 | 0.03143 | 72 | 36 | 0.999344 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0471507` | B1 | C4_random | 31 | 0.04715 | 72 | 36 | 0.999352 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0628675` | B1 | C4_random | 31 | 0.06287 | 72 | 36 | 0.999346 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0838234` | B1 | C4_random | 31 | 0.08382 | 72 | 36 | 0.999360 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.115257` | B1 | C4_random | 31 | 0.11526 | 72 | 36 | 0.999361 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.157169` | B1 | C4_random | 31 | 0.15717 | 72 | 36 | 0.999367 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.220036` | B1 | C4_random | 31 | 0.22004 | 72 | 36 | 0.999374 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.0157169` | B1 | real | 31 | -0.01572 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.0314338` | B1 | real | 31 | -0.03143 | 72 | 36 | 0.999330 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.0471507` | B1 | real | 31 | -0.04715 | 72 | 36 | 0.999330 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.0628675` | B1 | real | 31 | -0.06287 | 72 | 36 | 0.999326 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.0838234` | B1 | real | 31 | -0.08382 | 72 | 36 | 0.999316 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.115257` | B1 | real | 31 | -0.11526 | 72 | 36 | 0.999304 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.157169` | B1 | real | 31 | -0.15717 | 72 | 36 | 0.999278 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.220036` | B1 | real | 31 | -0.22004 | 72 | 36 | 0.999244 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0` | B1 | real | 31 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0157169` | B1 | real | 31 | 0.01572 | 72 | 36 | 0.999345 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0314338` | B1 | real | 31 | 0.03143 | 72 | 36 | 0.999360 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0471507` | B1 | real | 31 | 0.04715 | 72 | 36 | 0.999349 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0628675` | B1 | real | 31 | 0.06287 | 72 | 36 | 0.999352 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0838234` | B1 | real | 31 | 0.08382 | 72 | 36 | 0.999353 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.115257` | B1 | real | 31 | 0.11526 | 72 | 36 | 0.999347 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.157169` | B1 | real | 31 | 0.15717 | 72 | 36 | 0.999349 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.220036` | B1 | real | 31 | 0.22004 | 72 | 36 | 0.999344 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

### `..\g4b\B2-L29\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B2|C4_random|L29|a-0.182494` | B2 | C4_random | 29 | -0.18249 | 72 | 36 | 0.999338 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a-0.364987` | B2 | C4_random | 29 | -0.36499 | 72 | 36 | 0.999346 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a-0.547481` | B2 | C4_random | 29 | -0.54748 | 72 | 36 | 0.999345 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a-0.729974` | B2 | C4_random | 29 | -0.72997 | 72 | 36 | 0.999341 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a-0.973299` | B2 | C4_random | 29 | -0.97330 | 72 | 36 | 0.999341 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a-1.33829` | B2 | C4_random | 29 | -1.33829 | 72 | 36 | 0.999343 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a-1.82494` | B2 | C4_random | 29 | -1.82494 | 72 | 36 | 0.999349 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a-2.55491` | B2 | C4_random | 29 | -2.55491 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a0.0` | B2 | C4_random | 29 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a0.182494` | B2 | C4_random | 29 | 0.18249 | 72 | 36 | 0.999337 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a0.364987` | B2 | C4_random | 29 | 0.36499 | 72 | 36 | 0.999330 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a0.547481` | B2 | C4_random | 29 | 0.54748 | 72 | 36 | 0.999324 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a0.729974` | B2 | C4_random | 29 | 0.72997 | 72 | 36 | 0.999331 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a0.973299` | B2 | C4_random | 29 | 0.97330 | 72 | 36 | 0.999326 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a1.33829` | B2 | C4_random | 29 | 1.33829 | 72 | 36 | 0.999319 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a1.82494` | B2 | C4_random | 29 | 1.82494 | 72 | 36 | 0.999304 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|C4_random|L29|a2.55491` | B2 | C4_random | 29 | 2.55491 | 72 | 36 | 0.999279 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-0.182494` | B2 | real | 29 | -0.18249 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-0.364987` | B2 | real | 29 | -0.36499 | 72 | 36 | 0.999334 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-0.547481` | B2 | real | 29 | -0.54748 | 72 | 36 | 0.999324 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-0.729974` | B2 | real | 29 | -0.72997 | 72 | 36 | 0.999324 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-0.973299` | B2 | real | 29 | -0.97330 | 72 | 36 | 0.999311 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-1.33829` | B2 | real | 29 | -1.33829 | 72 | 36 | 0.999301 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-1.82494` | B2 | real | 29 | -1.82494 | 72 | 36 | 0.999280 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a-2.55491` | B2 | real | 29 | -2.55491 | 72 | 36 | 0.999252 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a0.0` | B2 | real | 29 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a0.182494` | B2 | real | 29 | 0.18249 | 72 | 36 | 0.999341 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a0.364987` | B2 | real | 29 | 0.36499 | 72 | 36 | 0.999350 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a0.547481` | B2 | real | 29 | 0.54748 | 72 | 36 | 0.999350 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a0.729974` | B2 | real | 29 | 0.72997 | 72 | 36 | 0.999356 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a0.973299` | B2 | real | 29 | 0.97330 | 72 | 36 | 0.999353 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a1.33829` | B2 | real | 29 | 1.33829 | 72 | 36 | 0.999354 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a1.82494` | B2 | real | 29 | 1.82494 | 72 | 36 | 0.999358 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B2|real|L29|a2.55491` | B2 | real | 29 | 2.55491 | 72 | 36 | 0.999359 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.2195 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

## 3. Gate 1 exclusions

0 of 136 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

## 4. Constant answer cells, gate 2

No cell reached `letter_share >= 0.85`.

## 5. Task inversion cells, gate 3

No cell that cleared gates 1 and 2 reached `acc <= 0.25`.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

Every non zero dose landed within 10 percent of a ladder target.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.0204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.0409759`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.0614638`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.0819517`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.109269`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.150245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.0204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.0409759`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.0614638`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.0819517`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.109269`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.150245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|C4_random|L27|a0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.0204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.0409759`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.0614638`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.0819517`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.109269`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.150245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a-0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.0204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.0409759`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.0614638`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.0819517`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.109269`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.150245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.204879`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `B1|real|L27|a0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.0213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.0427122`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.0640684`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.0854245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.113899`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.156612`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.0213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.0427122`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.0640684`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.0854245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.113899`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.156612`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|C4_random|L29|a0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.0213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.0427122`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.0640684`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.0854245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.113899`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.156612`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a-0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.0213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.0427122`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.0640684`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.0854245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.113899`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.156612`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.213561`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L29\contrastive.json` `B1|real|L29|a0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.0157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.0314338`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.0471507`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.0628675`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.0838234`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.115257`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0314338`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0471507`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0628675`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0838234`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.115257`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|C4_random|L31|a0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.0157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.0314338`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.0471507`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.0628675`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.0838234`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.115257`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a-0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.0157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.0314338`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.0471507`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.0628675`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.0838234`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.115257`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.157169`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `B1|real|L31|a0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-0.182494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-0.364987`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-0.547481`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-0.729974`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-0.973299`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-1.33829`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-1.82494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a-2.55491`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a0.182494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a0.364987`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a0.547481`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a0.729974`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a0.973299`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a1.33829`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a1.82494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|C4_random|L29|a2.55491`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-0.182494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-0.364987`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-0.547481`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-0.729974`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-0.973299`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-1.33829`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-1.82494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a-2.55491`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a0.182494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a0.364987`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a0.547481`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a0.729974`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a0.973299`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a1.33829`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a1.82494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B2-L29\contrastive.json` `B2|real|L29|a2.55491`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `cosine armA_vs_armB1 L27`: cosine armA_vs_armB1 at layer 27 is 0.990772, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L27\contrastive.json` `cosine armA_vs_armC1 L27`: cosine armA_vs_armC1 at layer 27 is 0.990584, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `cosine armA_vs_armB1 L31`: cosine armA_vs_armB1 at layer 31 is 0.993161, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4b\B1-L31\contrastive.json` `cosine armA_vs_armC1 L31`: cosine armA_vs_armC1 at layer 31 is 0.991422, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

