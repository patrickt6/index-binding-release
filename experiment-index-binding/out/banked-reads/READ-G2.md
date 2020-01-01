# Battery read, pre-registered reading rule

Rule source: `a pre-registration note kept outside this bundle` section 6 (gates and their order) and section 4 (the cosine gate). This tool adjudicates nothing. Every verdict field below is the literal string `DEFERRED_TO_OPERATOR`.

## 0. Artifacts and integrity

| artifact | hash verified | model | layers | alphas | causal stage | script_auto_verdict (HINT ONLY) |
|---|---|---|---|---|---|---|
| `..\g2\3B-L29-Aid\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [29] | [-0.280722, -0.200516, -0.147045, -0.106942, -0.0802063, -0.0601547, -0.0401031, -0.0200516, 0.0, 0.0200516, 0.0401031, 0.0601547, 0.0802063, 0.106942, 0.147045, 0.200516, 0.280722] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g2\3B-L31-Aid\contrastive.json` | yes | Qwen/Qwen2.5-VL-3B-Instruct | [31] | [-0.213943, -0.152816, -0.112065, -0.081502, -0.0611265, -0.0458449, -0.0305633, -0.0152816, 0.0, 0.0152816, 0.0305633, 0.0458449, 0.0611265, 0.081502, 0.112065, 0.152816, 0.213943] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |
| `..\g2\7B-L17-Aid\contrastive.json` | yes | Qwen/Qwen2-VL-7B-Instruct | [17] | [-2.44916, -1.7494, -1.28289, -0.933014, -0.69976, -0.52482, -0.34988, -0.17494, 0.0, 0.17494, 0.34988, 0.52482, 0.69976, 0.933014, 1.28289, 1.7494, 2.44916] | present | NOT COMPUTED BY SCRIPT. The reading rule is in the pre-registration and is applied by a human. |

The `script_auto_verdict` column quotes whatever the run script wrote into `payload.verdict`. It is a HINT ONLY and is never the answer.

## 1. Cosine gate, runbook section 4

Before any two arms are compared the cosine between those two directions is printed here. Nothing is concluded from it.

From `..\g2\3B-L29-Aid\contrastive.json`:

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

From `..\g2\3B-L31-Aid\contrastive.json`:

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

From `..\g2\7B-L17-Aid\contrastive.json`:

| pair | layer | cosine | above 0.67 | note |
|---|---|---|---|---|
| C1_legend | 17 | 0.962927 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| C2_grey_B1 | 17 | -0.109222 | no |  |
| C2_noimg_A | 17 | -0.070376 | no |  |
| C3_textonly_B1 | 17 | -0.050345 | no |  |
| C5_shuffle_A | 17 | 0.035603 | no |  |
| C5_shuffle_B1 | 17 | 0.250328 | no |  |
| C5_shuffle_C1 | 17 | 0.347425 | no |  |
| armA_slot_vs_letter | 17 | 0.214273 | no |  |
| armA_vs_armB1 | 17 | 0.978413 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armB2 | 17 | 0.142280 | no |  |
| armA_vs_armC1 | 17 | 0.967805 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armA_vs_armC2 | 17 | -0.724351 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAletter_vs_armA | 17 | 0.341448 | no |  |
| armAletter_vs_armAsw | 17 | 0.075241 | no |  |
| armAslot_vs_armA | 17 | 0.991233 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAslot_vs_armAsw | 17 | 0.990127 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB1 | 17 | 0.944504 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armB2 | 17 | 0.173867 | no |  |
| armAsw_vs_armC1 | 17 | 0.932395 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armAsw_vs_armC2 | 17 | -0.685836 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armB2 | 17 | 0.147126 | no |  |
| armB1_vs_armC1 | 17 | 0.962287 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB1_vs_armC2 | 17 | -0.735194 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |
| armB2_vs_armC1 | 17 | 0.101888 | no |  |
| armB2_vs_armC2 | 17 | -0.135023 | no |  |
| armC1_vs_armC2 | 17 | -0.727190 | YES | abs cosine above 0.67. A comparison between these two arms cannot be resolved by a dose grid whose finest step is 1.5x. |

## 2. Per condition read

Reading order is fixed by the runbook and is not negotiable: mass, then letter share, then accuracy, then and only then the flip rate. The flip rate is recorded and is part of no branch.

Positive and negative alpha are separate rows. Nothing here is pooled across signs and no maximum is taken across signs.

### `..\g2\3B-L29-Aid\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L29|a-0.0200516` | A_identity | C4_random | 29 | -0.02005 | 72 | 36 | 0.999320 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.0401031` | A_identity | C4_random | 29 | -0.04010 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.0601547` | A_identity | C4_random | 29 | -0.06015 | 72 | 36 | 0.999350 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.0802063` | A_identity | C4_random | 29 | -0.08021 | 72 | 36 | 0.999361 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.106942` | A_identity | C4_random | 29 | -0.10694 | 72 | 36 | 0.999382 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.147045` | A_identity | C4_random | 29 | -0.14705 | 72 | 36 | 0.999409 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.200516` | A_identity | C4_random | 29 | -0.20052 | 72 | 36 | 0.999431 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a-0.280722` | A_identity | C4_random | 29 | -0.28072 | 72 | 36 | 0.999467 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.0` | A_identity | C4_random | 29 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.0200516` | A_identity | C4_random | 29 | 0.02005 | 72 | 36 | 0.999280 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.0401031` | A_identity | C4_random | 29 | 0.04010 | 72 | 36 | 0.999260 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.0601547` | A_identity | C4_random | 29 | 0.06015 | 72 | 36 | 0.999249 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.0802063` | A_identity | C4_random | 29 | 0.08021 | 72 | 36 | 0.999226 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.106942` | A_identity | C4_random | 29 | 0.10694 | 72 | 36 | 0.999194 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.147045` | A_identity | C4_random | 29 | 0.14705 | 72 | 36 | 0.999145 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.200516` | A_identity | C4_random | 29 | 0.20052 | 72 | 36 | 0.999073 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L29|a0.280722` | A_identity | C4_random | 29 | 0.28072 | 72 | 36 | 0.998951 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.0200516` | A_identity | C6_cosmatched | 29 | -0.02005 | 72 | 36 | 0.999290 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.0401031` | A_identity | C6_cosmatched | 29 | -0.04010 | 72 | 36 | 0.999282 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.0601547` | A_identity | C6_cosmatched | 29 | -0.06015 | 72 | 36 | 0.999264 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.0802063` | A_identity | C6_cosmatched | 29 | -0.08021 | 72 | 36 | 0.999252 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.106942` | A_identity | C6_cosmatched | 29 | -0.10694 | 72 | 36 | 0.999235 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.147045` | A_identity | C6_cosmatched | 29 | -0.14705 | 72 | 36 | 0.999199 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.200516` | A_identity | C6_cosmatched | 29 | -0.20052 | 72 | 36 | 0.999147 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 74.8071 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a-0.280722` | A_identity | C6_cosmatched | 29 | -0.28072 | 72 | 36 | 0.999070 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.0` | A_identity | C6_cosmatched | 29 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.0200516` | A_identity | C6_cosmatched | 29 | 0.02005 | 72 | 36 | 0.999309 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.0401031` | A_identity | C6_cosmatched | 29 | 0.04010 | 72 | 36 | 0.999324 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.0601547` | A_identity | C6_cosmatched | 29 | 0.06015 | 72 | 36 | 0.999334 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.0802063` | A_identity | C6_cosmatched | 29 | 0.08021 | 72 | 36 | 0.999337 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.106942` | A_identity | C6_cosmatched | 29 | 0.10694 | 72 | 36 | 0.999350 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.147045` | A_identity | C6_cosmatched | 29 | 0.14705 | 72 | 36 | 0.999364 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.200516` | A_identity | C6_cosmatched | 29 | 0.20052 | 72 | 36 | 0.999377 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L29|a0.280722` | A_identity | C6_cosmatched | 29 | 0.28072 | 72 | 36 | 0.999396 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.0200516` | A_identity | real | 29 | -0.02005 | 72 | 36 | 0.999290 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.0401031` | A_identity | real | 29 | -0.04010 | 72 | 36 | 0.999282 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.0601547` | A_identity | real | 29 | -0.06015 | 72 | 36 | 0.999279 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.0802063` | A_identity | real | 29 | -0.08021 | 72 | 36 | 0.999266 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.106942` | A_identity | real | 29 | -0.10694 | 72 | 36 | 0.999254 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.147045` | A_identity | real | 29 | -0.14705 | 72 | 36 | 0.999245 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.200516` | A_identity | real | 29 | -0.20052 | 72 | 36 | 0.999212 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 74.8071 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a-0.280722` | A_identity | real | 29 | -0.28072 | 72 | 36 | 0.999148 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.0` | A_identity | real | 29 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.0200516` | A_identity | real | 29 | 0.02005 | 72 | 36 | 0.999300 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.0401031` | A_identity | real | 29 | 0.04010 | 72 | 36 | 0.999320 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.0601547` | A_identity | real | 29 | 0.06015 | 72 | 36 | 0.999311 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.0802063` | A_identity | real | 29 | 0.08021 | 72 | 36 | 0.999323 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.106942` | A_identity | real | 29 | 0.10694 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.147045` | A_identity | real | 29 | 0.14705 | 72 | 36 | 0.999338 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.200516` | A_identity | real | 29 | 0.20052 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L29|a0.280722` | A_identity | real | 29 | 0.28072 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 74.8071 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

### `..\g2\3B-L31-Aid\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9993, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L31|a-0.0152816` | A_identity | C4_random | 31 | -0.01528 | 72 | 36 | 0.999296 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.0305633` | A_identity | C4_random | 31 | -0.03056 | 72 | 36 | 0.999286 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.0458449` | A_identity | C4_random | 31 | -0.04584 | 72 | 36 | 0.999283 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.0611265` | A_identity | C4_random | 31 | -0.06113 | 72 | 36 | 0.999288 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.081502` | A_identity | C4_random | 31 | -0.08150 | 72 | 36 | 0.999285 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.112065` | A_identity | C4_random | 31 | -0.11206 | 72 | 36 | 0.999263 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.152816` | A_identity | C4_random | 31 | -0.15282 | 72 | 36 | 0.999241 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a-0.213943` | A_identity | C4_random | 31 | -0.21394 | 72 | 36 | 0.999221 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.0` | A_identity | C4_random | 31 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.0152816` | A_identity | C4_random | 31 | 0.01528 | 72 | 36 | 0.999304 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.0305633` | A_identity | C4_random | 31 | 0.03056 | 72 | 36 | 0.999311 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.0458449` | A_identity | C4_random | 31 | 0.04584 | 72 | 36 | 0.999308 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.0611265` | A_identity | C4_random | 31 | 0.06113 | 72 | 36 | 0.999304 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.081502` | A_identity | C4_random | 31 | 0.08150 | 72 | 36 | 0.999311 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.112065` | A_identity | C4_random | 31 | 0.11206 | 72 | 36 | 0.999320 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.152816` | A_identity | C4_random | 31 | 0.15282 | 72 | 36 | 0.999321 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L31|a0.213943` | A_identity | C4_random | 31 | 0.21394 | 72 | 36 | 0.999324 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.0152816` | A_identity | C6_cosmatched | 31 | -0.01528 | 72 | 36 | 0.999291 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.0305633` | A_identity | C6_cosmatched | 31 | -0.03056 | 72 | 36 | 0.999292 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.0458449` | A_identity | C6_cosmatched | 31 | -0.04584 | 72 | 36 | 0.999279 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.0611265` | A_identity | C6_cosmatched | 31 | -0.06113 | 72 | 36 | 0.999277 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.081502` | A_identity | C6_cosmatched | 31 | -0.08150 | 72 | 36 | 0.999266 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.112065` | A_identity | C6_cosmatched | 31 | -0.11206 | 72 | 36 | 0.999236 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.152816` | A_identity | C6_cosmatched | 31 | -0.15282 | 72 | 36 | 0.999222 | READABLE | 0.5139 | not constant | 0.9861 | no inversion | READABLE_OK | 98.1571 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0139 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a-0.213943` | A_identity | C6_cosmatched | 31 | -0.21394 | 72 | 36 | 0.999179 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.0` | A_identity | C6_cosmatched | 31 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.0152816` | A_identity | C6_cosmatched | 31 | 0.01528 | 72 | 36 | 0.999306 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.0305633` | A_identity | C6_cosmatched | 31 | 0.03056 | 72 | 36 | 0.999314 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.0458449` | A_identity | C6_cosmatched | 31 | 0.04584 | 72 | 36 | 0.999317 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.0611265` | A_identity | C6_cosmatched | 31 | 0.06113 | 72 | 36 | 0.999328 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.081502` | A_identity | C6_cosmatched | 31 | 0.08150 | 72 | 36 | 0.999330 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.112065` | A_identity | C6_cosmatched | 31 | 0.11206 | 72 | 36 | 0.999334 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.152816` | A_identity | C6_cosmatched | 31 | 0.15282 | 72 | 36 | 0.999332 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L31|a0.213943` | A_identity | C6_cosmatched | 31 | 0.21394 | 72 | 36 | 0.999344 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.0152816` | A_identity | real | 31 | -0.01528 | 72 | 36 | 0.999293 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.0305633` | A_identity | real | 31 | -0.03056 | 72 | 36 | 0.999293 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.0458449` | A_identity | real | 31 | -0.04584 | 72 | 36 | 0.999296 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.0611265` | A_identity | real | 31 | -0.06113 | 72 | 36 | 0.999287 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.081502` | A_identity | real | 31 | -0.08150 | 72 | 36 | 0.999279 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.112065` | A_identity | real | 31 | -0.11206 | 72 | 36 | 0.999279 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.152816` | A_identity | real | 31 | -0.15282 | 72 | 36 | 0.999253 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a-0.213943` | A_identity | real | 31 | -0.21394 | 72 | 36 | 0.999242 | READABLE | 0.5278 | not constant | 0.9722 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0278 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.0` | A_identity | real | 31 | 0.00000 | 72 | 36 | 0.999303 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.0152816` | A_identity | real | 31 | 0.01528 | 72 | 36 | 0.999296 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.0305633` | A_identity | real | 31 | 0.03056 | 72 | 36 | 0.999305 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.0458449` | A_identity | real | 31 | 0.04584 | 72 | 36 | 0.999305 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.0611265` | A_identity | real | 31 | 0.06113 | 72 | 36 | 0.999299 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.081502` | A_identity | real | 31 | 0.08150 | 72 | 36 | 0.999301 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.112065` | A_identity | real | 31 | 0.11206 | 72 | 36 | 0.999302 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.152816` | A_identity | real | 31 | 0.15282 | 72 | 36 | 0.999298 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L31|a0.213943` | A_identity | real | 31 | 0.21394 | 72 | 36 | 0.999278 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 98.1571 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

### `..\g2\7B-L17-Aid\contrastive.json`

Unsteered baseline `payload.causal.base_rows`: n_rows 72, n_items 36, mass 0.9998, letter share 0.5000, accuracy 1.0000.

| condition | arm | variant | layer | alpha | n rows | n items | mass | gate1 | letter share | gate2 | accuracy | gate3 | gate label | norm | realised dose | target | dose err | gate4 | flip rate (no branch) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `A_identity|C4_random|L17|a-0.17494` | A_identity | C4_random | 17 | -0.17494 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a-0.34988` | A_identity | C4_random | 17 | -0.34988 | 72 | 36 | 0.999766 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a-0.52482` | A_identity | C4_random | 17 | -0.52482 | 72 | 36 | 0.999767 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a-0.69976` | A_identity | C4_random | 17 | -0.69976 | 72 | 36 | 0.999764 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a-0.933014` | A_identity | C4_random | 17 | -0.93301 | 72 | 36 | 0.999763 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a-1.28289` | A_identity | C4_random | 17 | -1.28289 | 72 | 36 | 0.999756 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a-1.7494` | A_identity | C4_random | 17 | -1.74940 | 72 | 36 | 0.999749 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a-2.44916` | A_identity | C4_random | 17 | -2.44916 | 72 | 36 | 0.999730 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a0.0` | A_identity | C4_random | 17 | 0.00000 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a0.17494` | A_identity | C4_random | 17 | 0.17494 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a0.34988` | A_identity | C4_random | 17 | 0.34988 | 72 | 36 | 0.999775 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a0.52482` | A_identity | C4_random | 17 | 0.52482 | 72 | 36 | 0.999774 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a0.69976` | A_identity | C4_random | 17 | 0.69976 | 72 | 36 | 0.999776 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a0.933014` | A_identity | C4_random | 17 | 0.93301 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a1.28289` | A_identity | C4_random | 17 | 1.28289 | 72 | 36 | 0.999778 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a1.7494` | A_identity | C4_random | 17 | 1.74940 | 72 | 36 | 0.999777 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C4_random|L17|a2.44916` | A_identity | C4_random | 17 | 2.44916 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-0.17494` | A_identity | C6_cosmatched | 17 | -0.17494 | 72 | 36 | 0.999769 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-0.34988` | A_identity | C6_cosmatched | 17 | -0.34988 | 72 | 36 | 0.999766 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-0.52482` | A_identity | C6_cosmatched | 17 | -0.52482 | 72 | 36 | 0.999761 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-0.69976` | A_identity | C6_cosmatched | 17 | -0.69976 | 72 | 36 | 0.999757 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-0.933014` | A_identity | C6_cosmatched | 17 | -0.93301 | 72 | 36 | 0.999754 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-1.28289` | A_identity | C6_cosmatched | 17 | -1.28289 | 72 | 36 | 0.999741 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-1.7494` | A_identity | C6_cosmatched | 17 | -1.74940 | 72 | 36 | 0.999721 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a-2.44916` | A_identity | C6_cosmatched | 17 | -2.44916 | 72 | 36 | 0.999678 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a0.0` | A_identity | C6_cosmatched | 17 | 0.00000 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a0.17494` | A_identity | C6_cosmatched | 17 | 0.17494 | 72 | 36 | 0.999772 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a0.34988` | A_identity | C6_cosmatched | 17 | 0.34988 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a0.52482` | A_identity | C6_cosmatched | 17 | 0.52482 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a0.69976` | A_identity | C6_cosmatched | 17 | 0.69976 | 72 | 36 | 0.999775 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a0.933014` | A_identity | C6_cosmatched | 17 | 0.93301 | 72 | 36 | 0.999773 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a1.28289` | A_identity | C6_cosmatched | 17 | 1.28289 | 72 | 36 | 0.999768 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a1.7494` | A_identity | C6_cosmatched | 17 | 1.74940 | 72 | 36 | 0.999759 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|C6_cosmatched|L17|a2.44916` | A_identity | C6_cosmatched | 17 | 2.44916 | 72 | 36 | 0.999735 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-0.17494` | A_identity | real | 17 | -0.17494 | 72 | 36 | 0.999767 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-0.34988` | A_identity | real | 17 | -0.34988 | 72 | 36 | 0.999762 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-0.52482` | A_identity | real | 17 | -0.52482 | 72 | 36 | 0.999757 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-0.69976` | A_identity | real | 17 | -0.69976 | 72 | 36 | 0.999750 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-0.933014` | A_identity | real | 17 | -0.93301 | 72 | 36 | 0.999744 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-1.28289` | A_identity | real | 17 | -1.28289 | 72 | 36 | 0.999729 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-1.7494` | A_identity | real | 17 | -1.74940 | 72 | 36 | 0.999708 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a-2.44916` | A_identity | real | 17 | -2.44916 | 72 | 36 | 0.999662 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a0.0` | A_identity | real | 17 | 0.00000 | 72 | 36 | 0.999770 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 0.0000 | 0.0000 | 0.0% | ZERO_DOSE_BASELINE | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a0.17494` | A_identity | real | 17 | 0.17494 | 72 | 36 | 0.999775 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 1.5000 | 1.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a0.34988` | A_identity | real | 17 | 0.34988 | 72 | 36 | 0.999777 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 3.0000 | 3.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a0.52482` | A_identity | real | 17 | 0.52482 | 72 | 36 | 0.999778 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 4.5000 | 4.5000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a0.69976` | A_identity | real | 17 | 0.69976 | 72 | 36 | 0.999780 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 6.0000 | 6.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a0.933014` | A_identity | real | 17 | 0.93301 | 72 | 36 | 0.999784 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 8.0000 | 8.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a1.28289` | A_identity | real | 17 | 1.28289 | 72 | 36 | 0.999781 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 11.0000 | 11.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a1.7494` | A_identity | real | 17 | 1.74940 | 72 | 36 | 0.999778 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 15.0000 | 15.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |
| `A_identity|real|L17|a2.44916` | A_identity | real | 17 | 2.44916 | 72 | 36 | 0.999759 | READABLE | 0.5000 | not constant | 1.0000 | no inversion | READABLE_OK | 8.5744 | 21.0000 | 21.0000 | 0.0% | DOSE_WITHIN_10PCT | 0.0000 | DEFERRED_TO_OPERATOR |

## 3. Gate 1 exclusions

0 of 153 cells were EXCLUDED by gate 1 (`mean_on_label_mass < 0.9`). Below that threshold the cell is damage, not steering.

## 4. Constant answer cells, gate 2

No cell reached `letter_share >= 0.85`.

## 5. Task inversion cells, gate 3

No cell that cleared gates 1 and 2 reached `acc <= 0.25`.

## 6. Dose gate, gate 4

Target ladder used: 1.5, 3.0, 4.5, 6.0, 8.0, 11.0, 15.0, 21.0.

realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.

Every non zero dose landed within 10 percent of a ladder target.

## 7. FLAGS. Observations needing a skeptical human. None of them is resolved here.

- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.0200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.0401031`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.0601547`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.0802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.106942`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.147045`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a-0.280722`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.0200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.0401031`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.0601547`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.0802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.106942`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.147045`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C4_random|L29|a0.280722`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a-0.0200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a-0.0401031`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a-0.0601547`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a-0.0802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a-0.106942`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a-0.147045`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.0200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.0401031`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.0601547`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.0802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.106942`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.147045`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|C6_cosmatched|L29|a0.280722`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a-0.0200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a-0.0401031`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a-0.0601547`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a-0.0802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a-0.106942`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a-0.147045`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.0200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.0401031`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.0601547`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.0802063`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.106942`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.147045`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.200516`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `A_identity|real|L29|a0.280722`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.0152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.0305633`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.0458449`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.0611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.081502`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.112065`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a-0.213943`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.0152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.0305633`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.0458449`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.0611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.081502`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.112065`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C4_random|L31|a0.213943`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a-0.0152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a-0.0305633`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a-0.0458449`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a-0.0611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a-0.081502`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a-0.112065`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.0152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.0305633`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.0458449`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.0611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.081502`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.112065`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|C6_cosmatched|L31|a0.213943`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a-0.0152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a-0.0305633`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a-0.0458449`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a-0.0611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a-0.081502`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a-0.112065`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a-0.152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.0152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.0305633`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.0458449`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.0611265`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.081502`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.112065`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.152816`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `A_identity|real|L31|a0.213943`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-0.17494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-0.34988`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-0.52482`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-0.69976`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-0.933014`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-1.28289`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-1.7494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a-2.44916`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a0.17494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a0.34988`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a0.52482`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a0.69976`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a0.933014`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a1.28289`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a1.7494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C4_random|L17|a2.44916`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-0.17494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-0.34988`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-0.52482`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-0.69976`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-0.933014`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-1.28289`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-1.7494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a-2.44916`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a0.17494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a0.34988`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a0.52482`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a0.69976`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a0.933014`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a1.28289`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a1.7494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|C6_cosmatched|L17|a2.44916`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-0.17494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-0.34988`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-0.52482`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-0.69976`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-0.933014`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-1.28289`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-1.7494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a-2.44916`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a0.0`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a0.17494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a0.34988`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a0.52482`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a0.69976`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a0.933014`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a1.28289`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a1.7494`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `A_identity|real|L17|a2.44916`: accuracy is 1.000000, at or [redacted for release]mely near 1.0. This project has been fooled by a 1.0 before. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L29-Aid\contrastive.json` `cosine armA_vs_armB1 L29`: cosine armA_vs_armB1 at layer 29 is 0.990239, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\3B-L31-Aid\contrastive.json` `cosine armA_vs_armB1 L31`: cosine armA_vs_armB1 at layer 31 is 0.993781, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `cosine armAslot_vs_armA L17`: cosine armAslot_vs_armA at layer 17 is 0.991233, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.
- **VALUE_AT_OR_NEAR_ONE** `..\g2\7B-L17-Aid\contrastive.json` `cosine armAslot_vs_armAsw L17`: cosine armAslot_vs_armAsw at layer 17 is 0.990127, at or [redacted for release]mely near 1.0 in absolute value. Two arms this close are close to one direction. Needs a skeptical human. Not resolved here.

Near one thresholds used: 0.999 for letter share, accuracy and flip rate; 0.99999 for on label mass, because 0.90 mass is the readability gate's own target so an ordinary healthy mass sits near 1.0 by design; 0.99 for absolute cosine. Control movement threshold 0.1 against each condition's own zero alpha baseline.

## 8. Derivations and standing notes

- letter_share is DERIVED by this tool as max(Counter(chosen).values()) / n_rows over the stored rows, matching tools/provenance_ledger.py:115. It is not read from any stored summary field.
- accuracy is DERIVED as mean(chosen == gt_label) over the stored rows.
- mean_on_label_mass is DERIVED as the mean of the per-row on_label_mass field. The value stored in the condition summary is quoted beside it and any disagreement is flagged rather than reconciled.
- realised dose is DERIVED as abs(alpha) * ||d(arm, layer)|| using payload.geometry.norms from THIS artifact, never a banked norm table. Control variants are norm matched to the real arm by construction, so the same arm norm is used for them.
- Artifacts are opened with `idxbind.artifacts.load_artifact`, which recomputes and verifies the payload hash. `json.load` is never used on an artifact.
- Every verdict field is `DEFERRED_TO_OPERATOR`. This tool does not decide whether anything replicated, is a null, or behaved as expected.

