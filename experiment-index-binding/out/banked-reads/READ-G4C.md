# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\g4c\B1-L27\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [27] | [-1.22928, -1.0244, -0.819517, -0.682931, -0.546345, -0.437076, -0.355124, -0.286831, 0.0, 0.286831, 0.355124, 0.437076, 0.546345, 0.682931, 0.819517, 1.0244, 1.22928] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g4c\B1-L29\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [29] | [-1.28137, -1.06781, -0.854245, -0.711871, -0.569497, -0.455597, -0.370173, -0.298986, 0.0, 0.298986, 0.370173, 0.455597, 0.569497, 0.711871, 0.854245, 1.06781, 1.28137] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g4c\B1-L31\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [31] | [-0.943013, -0.785844, -0.628675, -0.523896, -0.419117, -0.335294, -0.272426, -0.220036, 0.0, 0.220036, 0.272426, 0.335294, 0.419117, 0.523896, 0.628675, 0.785844, 0.943013] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\g4c\B1-L27\contrastive.json`:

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

From `..\g4c\B1-L29\contrastive.json`:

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

From `..\g4c\B1-L31\contrastive.json`:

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

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\g4c\B1-L27\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L27|a-0.286831` | B1 | C4_random | 27 | -0.28683 | 72 | 36 | 0.999360 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.355124` | B1 | C4_random | 27 | -0.35512 | 72 | 36 | 0.999348 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.437076` | B1 | C4_random | 27 | -0.43708 | 72 | 36 | 0.999333 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.546345` | B1 | C4_random | 27 | -0.54634 | 72 | 36 | 0.999301 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.682931` | B1 | C4_random | 27 | -0.68293 | 72 | 36 | 0.999211 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-0.819517` | B1 | C4_random | 27 | -0.81952 | 72 | 36 | 0.999092 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-1.0244` | B1 | C4_random | 27 | -1.02440 | 72 | 36 | 0.998747 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 75.0002 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a-1.22928` | B1 | C4_random | 27 | -1.22928 | 72 | 36 | 0.998118 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 90.0003 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.0` | B1 | C4_random | 27 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.286831` | B1 | C4_random | 27 | 0.28683 | 72 | 36 | 0.999234 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.355124` | B1 | C4_random | 27 | 0.35512 | 72 | 36 | 0.999193 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.437076` | B1 | C4_random | 27 | 0.43708 | 72 | 36 | 0.999148 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.546345` | B1 | C4_random | 27 | 0.54634 | 72 | 36 | 0.999066 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.682931` | B1 | C4_random | 27 | 0.68293 | 72 | 36 | 0.998952 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a0.819517` | B1 | C4_random | 27 | 0.81952 | 72 | 36 | 0.998789 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a1.0244` | B1 | C4_random | 27 | 1.02440 | 72 | 36 | 0.998455 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 75.0002 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L27|a1.22928` | B1 | C4_random | 27 | 1.22928 | 72 | 36 | 0.997905 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 90.0003 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.286831` | B1 | real | 27 | -0.28683 | 72 | 36 | 0.999139 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.355124` | B1 | real | 27 | -0.35512 | 72 | 36 | 0.999053 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.437076` | B1 | real | 27 | -0.43708 | 72 | 36 | 0.998945 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.546345` | B1 | real | 27 | -0.54634 | 72 | 36 | 0.998770 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 73.2138 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.682931` | B1 | real | 27 | -0.68293 | 72 | 36 | 0.998496 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 73.2138 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-0.819517` | B1 | real | 27 | -0.81952 | 72 | 36 | 0.998101 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 73.2138 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-1.0244` | B1 | real | 27 | -1.02440 | 72 | 36 | 0.997095 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 73.2138 | 75.0002 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a-1.22928` | B1 | real | 27 | -1.22928 | 72 | 36 | 0.995126 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 73.2138 | 90.0003 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.0` | B1 | real | 27 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.286831` | B1 | real | 27 | 0.28683 | 72 | 36 | 0.999407 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.355124` | B1 | real | 27 | 0.35512 | 72 | 36 | 0.999418 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.437076` | B1 | real | 27 | 0.43708 | 72 | 36 | 0.999407 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.546345` | B1 | real | 27 | 0.54634 | 72 | 36 | 0.999381 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.682931` | B1 | real | 27 | 0.68293 | 72 | 36 | 0.999357 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 73.2138 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a0.819517` | B1 | real | 27 | 0.81952 | 72 | 36 | 0.999342 | READABLE | 0.9583 | CONSTANT_ANSWER | 0.5417 | no inversion | CONSTANT_ANSWER | 73.2138 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.4583 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a1.0244` | B1 | real | 27 | 1.02440 | 72 | 36 | 0.999347 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 73.2138 | 75.0002 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L27|a1.22928` | B1 | real | 27 | 1.22928 | 72 | 36 | 0.999340 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 73.2138 | 90.0003 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

### `..\g4c\B1-L29\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L29|a-0.298986` | B1 | C4_random | 29 | -0.29899 | 72 | 36 | 0.999330 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.370173` | B1 | C4_random | 29 | -0.37017 | 72 | 36 | 0.999316 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.455597` | B1 | C4_random | 29 | -0.45560 | 72 | 36 | 0.999301 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.569497` | B1 | C4_random | 29 | -0.56950 | 72 | 36 | 0.999269 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.711871` | B1 | C4_random | 29 | -0.71187 | 72 | 36 | 0.999200 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-0.854245` | B1 | C4_random | 29 | -0.85425 | 72 | 36 | 0.999122 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-1.06781` | B1 | C4_random | 29 | -1.06781 | 72 | 36 | 0.998931 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a-1.28137` | B1 | C4_random | 29 | -1.28137 | 72 | 36 | 0.998655 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.0` | B1 | C4_random | 29 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.298986` | B1 | C4_random | 29 | 0.29899 | 72 | 36 | 0.999290 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.370173` | B1 | C4_random | 29 | 0.37017 | 72 | 36 | 0.999261 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.455597` | B1 | C4_random | 29 | 0.45560 | 72 | 36 | 0.999249 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.569497` | B1 | C4_random | 29 | 0.56950 | 72 | 36 | 0.999197 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.711871` | B1 | C4_random | 29 | 0.71187 | 72 | 36 | 0.999137 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a0.854245` | B1 | C4_random | 29 | 0.85425 | 72 | 36 | 0.999051 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a1.06781` | B1 | C4_random | 29 | 1.06781 | 72 | 36 | 0.998896 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L29|a1.28137` | B1 | C4_random | 29 | 1.28137 | 72 | 36 | 0.998696 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.298986` | B1 | real | 29 | -0.29899 | 72 | 36 | 0.999144 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.370173` | B1 | real | 29 | -0.37017 | 72 | 36 | 0.999067 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.455597` | B1 | real | 29 | -0.45560 | 72 | 36 | 0.998991 | READABLE | 0.8889 | CONSTANT_ANSWER | 0.6111 | no inversion | CONSTANT_ANSWER | 70.2375 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.3889 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.569497` | B1 | real | 29 | -0.56950 | 72 | 36 | 0.998890 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.711871` | B1 | real | 29 | -0.71187 | 72 | 36 | 0.998761 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-0.854245` | B1 | real | 29 | -0.85425 | 72 | 36 | 0.998567 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-1.06781` | B1 | real | 29 | -1.06781 | 72 | 36 | 0.998069 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a-1.28137` | B1 | real | 29 | -1.28137 | 72 | 36 | 0.997026 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.0` | B1 | real | 29 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.298986` | B1 | real | 29 | 0.29899 | 72 | 36 | 0.999392 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.370173` | B1 | real | 29 | 0.37017 | 72 | 36 | 0.999393 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.455597` | B1 | real | 29 | 0.45560 | 72 | 36 | 0.999392 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.569497` | B1 | real | 29 | 0.56950 | 72 | 36 | 0.999377 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 70.2375 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.711871` | B1 | real | 29 | 0.71187 | 72 | 36 | 0.999392 | READABLE | 0.9306 | CONSTANT_ANSWER | 0.5694 | no inversion | CONSTANT_ANSWER | 70.2375 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.4306 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a0.854245` | B1 | real | 29 | 0.85425 | 72 | 36 | 0.999429 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a1.06781` | B1 | real | 29 | 1.06781 | 72 | 36 | 0.999481 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 75.0003 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L29|a1.28137` | B1 | real | 29 | 1.28137 | 72 | 36 | 0.999500 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 70.2375 | 90.0002 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

### `..\g4c\B1-L31\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `B1|C4_random|L31|a-0.220036` | B1 | C4_random | 31 | -0.22004 | 72 | 36 | 0.999274 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.272426` | B1 | C4_random | 31 | -0.27243 | 72 | 36 | 0.999257 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.335294` | B1 | C4_random | 31 | -0.33529 | 72 | 36 | 0.999230 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.419117` | B1 | C4_random | 31 | -0.41912 | 72 | 36 | 0.999183 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.523896` | B1 | C4_random | 31 | -0.52390 | 72 | 36 | 0.999131 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.628675` | B1 | C4_random | 31 | -0.62867 | 72 | 36 | 0.999062 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.785844` | B1 | C4_random | 31 | -0.78584 | 72 | 36 | 0.998954 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a-0.943013` | B1 | C4_random | 31 | -0.94301 | 72 | 36 | 0.998784 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.0` | B1 | C4_random | 31 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.220036` | B1 | C4_random | 31 | 0.22004 | 72 | 36 | 0.999374 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.272426` | B1 | C4_random | 31 | 0.27243 | 72 | 36 | 0.999383 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.335294` | B1 | C4_random | 31 | 0.33529 | 72 | 36 | 0.999382 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.419117` | B1 | C4_random | 31 | 0.41912 | 72 | 36 | 0.999392 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.523896` | B1 | C4_random | 31 | 0.52390 | 72 | 36 | 0.999381 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.628675` | B1 | C4_random | 31 | 0.62867 | 72 | 36 | 0.999372 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.785844` | B1 | C4_random | 31 | 0.78584 | 72 | 36 | 0.999326 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|C4_random|L31|a0.943013` | B1 | C4_random | 31 | 0.94301 | 72 | 36 | 0.999255 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.220036` | B1 | real | 31 | -0.22004 | 72 | 36 | 0.999244 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.272426` | B1 | real | 31 | -0.27243 | 72 | 36 | 0.999209 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.335294` | B1 | real | 31 | -0.33529 | 72 | 36 | 0.999160 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.419117` | B1 | real | 31 | -0.41912 | 72 | 36 | 0.999093 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.523896` | B1 | real | 31 | -0.52390 | 72 | 36 | 0.999022 | READABLE | 0.9444 | CONSTANT_ANSWER | 0.5556 | no inversion | CONSTANT_ANSWER | 95.4388 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.4444 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.628675` | B1 | real | 31 | -0.62867 | 72 | 36 | 0.998958 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 95.4388 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.785844` | B1 | real | 31 | -0.78584 | 72 | 36 | 0.998877 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 95.4388 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a-0.943013` | B1 | real | 31 | -0.94301 | 72 | 36 | 0.998780 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 95.4388 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.0` | B1 | real | 31 | 0.00000 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.220036` | B1 | real | 31 | 0.22004 | 72 | 36 | 0.999344 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.272426` | B1 | real | 31 | 0.27243 | 72 | 36 | 0.999335 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 26.0000 | 21.0000 | 23.8% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.335294` | B1 | real | 31 | 0.33529 | 72 | 36 | 0.999331 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 32.0000 | 21.0000 | 52.4% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.419117` | B1 | real | 31 | 0.41912 | 72 | 36 | 0.999315 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 40.0000 | 21.0000 | 90.5% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.523896` | B1 | real | 31 | 0.52390 | 72 | 36 | 0.999290 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 95.4388 | 50.0000 | 21.0000 | 138.1% | DOSE_OFF_TARGET | 0.0000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.628675` | B1 | real | 31 | 0.62867 | 72 | 36 | 0.999294 | READABLE | 0.9861 | CONSTANT_ANSWER | 0.5139 | no inversion | CONSTANT_ANSWER | 95.4388 | 60.0000 | 21.0000 | 185.7% | DOSE_OFF_TARGET | 0.4861 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.785844` | B1 | real | 31 | 0.78584 | 72 | 36 | 0.999302 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 95.4388 | 75.0000 | 21.0000 | 257.1% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |
| `B1|real|L31|a0.943013` | B1 | real | 31 | 0.94301 | 72 | 36 | 0.999296 | READABLE | 1.0000 | CONSTANT_ANSWER | 0.5000 | no inversion | CONSTANT_ANSWER | 95.4388 | 90.0000 | 21.0000 | 328.6% | DOSE_OFF_TARGET | 0.5000 | DEFERRED_TO_OPERATOR |

## 3. Gate 1 exclusions

0 of 102 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

## 4. Constant answer cells, gate 2

The accuracy of every cell listed here is ARITHMETIC and MAY NEVER BE CITED AS EVIDENCE OF TASK INFORMATION.

- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.546345`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.682931`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.819517`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-1.0244`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-1.22928`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.819517`: letter share 0.9583, modal letter A, accuracy 0.5417 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a1.0244`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a1.22928`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.455597`: letter share 0.8889, modal letter B, accuracy 0.6111 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.569497`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.711871`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.854245`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-1.06781`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-1.28137`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.711871`: letter share 0.9306, modal letter A, accuracy 0.5694 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.854245`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a1.06781`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a1.28137`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.523896`: letter share 0.9444, modal letter B, accuracy 0.5556 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.628675`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.785844`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.943013`: letter share 1.0000, modal letter B, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.628675`: letter share 0.9861, modal letter A, accuracy 0.5139 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.785844`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.943013`: letter share 1.0000, modal letter A, accuracy 0.5000 is ARITHMETIC, NOT TASK INFORMATION.

## 5. Task inversion cells, gate 3

No cell that cleared gates 1 and 2 reached `acc <= 0.25`.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.355124`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.437076`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.546345`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.682931`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.819517`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.0244`: DOSE_OFF_TARGET, realised 75.0002, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.22928`: DOSE_OFF_TARGET, realised 90.0003, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.355124`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.437076`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.546345`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.682931`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.819517`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a1.0244`: DOSE_OFF_TARGET, realised 75.0002, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a1.22928`: DOSE_OFF_TARGET, realised 90.0003, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.355124`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.437076`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.546345`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.682931`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.819517`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-1.0244`: DOSE_OFF_TARGET, realised 75.0002, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-1.22928`: DOSE_OFF_TARGET, realised 90.0003, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.355124`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.437076`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.546345`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.682931`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.819517`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a1.0244`: DOSE_OFF_TARGET, realised 75.0002, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a1.22928`: DOSE_OFF_TARGET, realised 90.0003, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.370173`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.455597`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.569497`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.711871`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.854245`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.06781`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.28137`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.370173`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.455597`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.569497`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.711871`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.854245`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a1.06781`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a1.28137`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.370173`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.455597`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.569497`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.711871`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.854245`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-1.06781`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-1.28137`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.370173`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.455597`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.569497`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.711871`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.854245`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a1.06781`: DOSE_OFF_TARGET, realised 75.0003, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a1.28137`: DOSE_OFF_TARGET, realised 90.0002, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.272426`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.335294`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.419117`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.523896`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.628675`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.785844`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.943013`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.272426`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.335294`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.419117`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.523896`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.628675`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.785844`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.943013`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.272426`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.335294`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.419117`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.523896`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.628675`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.785844`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.943013`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.272426`: DOSE_OFF_TARGET, realised 26.0000, nearest target 21.0000, error 23.8%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.335294`: DOSE_OFF_TARGET, realised 32.0000, nearest target 21.0000, error 52.4%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.419117`: DOSE_OFF_TARGET, realised 40.0000, nearest target 21.0000, error 90.5%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.523896`: DOSE_OFF_TARGET, realised 50.0000, nearest target 21.0000, error 138.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.628675`: DOSE_OFF_TARGET, realised 60.0000, nearest target 21.0000, error 185.7%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.785844`: DOSE_OFF_TARGET, realised 75.0000, nearest target 21.0000, error 257.1%.
- `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.943013`: DOSE_OFF_TARGET, realised 90.0000, nearest target 21.0000, error 328.6%.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.355124`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.437076`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.546345`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.682931`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-0.819517`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.0244`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a-1.22928`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.355124`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.437076`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.546345`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.682931`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a0.819517`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a1.0244`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|C4_random|L27|a1.22928`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.355124`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.437076`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.546345`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.682931`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-0.819517`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-1.0244`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a-1.22928`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.286831`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.355124`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.437076`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.546345`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a0.682931`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a1.0244`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `B1|real|L27|a1.22928`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.370173`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.455597`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.569497`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.711871`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-0.854245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.06781`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a-1.28137`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.370173`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.455597`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.569497`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.711871`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a0.854245`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a1.06781`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|C4_random|L29|a1.28137`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.370173`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.569497`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.711871`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-0.854245`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-1.06781`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a-1.28137`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.298986`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.370173`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.455597`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.569497`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a0.854245`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a1.06781`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L29\contrastive.json` `B1|real|L29|a1.28137`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.272426`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.335294`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.419117`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.523896`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.628675`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.785844`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a-0.943013`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.272426`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.335294`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.419117`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.523896`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.628675`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.785844`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|C4_random|L31|a0.943013`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.272426`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.335294`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.419117`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.628675`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.785844`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a-0.943013`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.220036`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.272426`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.335294`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.419117`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.523896`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.785844`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `B1|real|L31|a0.943013`: letter_share is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `cosine armA_vs_armB1 L27`: cosine armA_vs_armB1 at layer 27 is 0.990772, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L27\contrastive.json` `cosine armA_vs_armC1 L27`: cosine armA_vs_armC1 at layer 27 is 0.990584, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `cosine armA_vs_armB1 L31`: cosine armA_vs_armB1 at layer 31 is 0.993161, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g4c\B1-L31\contrastive.json` `cosine armA_vs_armC1 L31`: cosine armA_vs_armC1 at layer 31 is 0.991422, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

