# Color reasoning in Qwen2.5-VL — findings

Mechanistic interpretability study of color reasoning in **Qwen2.5-VL-3B-Instruct**.
Last updated 2026-08-20.

## Headline

The contrastive "color direction" we extracted (`d_color`) is **not a color direction**.
It is an **answer-letter direction**. It steers the model's A/B choice with complete
authority while carrying no information about the queried color, and it steers a
*shape* task just as hard as a color task.

Two independent controls establish this, and they agree.

---

## What we ran

**Task.** Two 224×224 images, each holding one colored shape. Prompt:
`"Which picture has the {color} shape? Option A or B."` Each pair is queried twice,
once per color, so the two queries have opposite correct answers.

**Direction.** `d_color[layer] = mean over 60 pairs of (h_A-answer − h_B-answer)`,
captured at the final prompt position, shape `[36, 2048]`.
Norms: 12.861 (L27), 15.940 (L29), 21.141 (L31).

**Intervention.** `hidden[0, decision_position, :] += α · d_color[layer]`,
layers 27/29/31, α ∈ {−2, −1, 0, +1, +2}, 60 pairs × 2 queries = 1,800 forward passes.

---

## Control 1 — counterbalance color against answer letter

`balanced_120_manifest.json` places each color as the correct answer in picture A ten
times and picture B ten times, so color and answer letter are independent.

| α | predicts A | predicts B | correct | accuracy |
|---|---|---|---|---|
| −2.0 | 0 | 120 | 60 | 50.00% |
| −1.0 | 0 | 120 | 60 | 50.00% |
| **0.0** | 58 | 62 | 118 | **98.33%** |
| +1.0 | 120 | 0 | 60 | 50.00% |
| +2.0 | 120 | 0 | 60 | 50.00% |

Layer 29; layers 27 and 31 are identical to within one trial (L31 at α=+1 gives 119/1, 50.83%).
Broken out by queried color at α=+2, **all six colors return 20/20 for A** and 50.0% accuracy.

**Why 0.5000 is the diagnostic.** A direction that reversed the model's *picture* selection
would drive accuracy toward 0.0000. A direction that fixes the *answer letter* scores exactly
chance on a counterbalanced set. We observe the second, in both signs, at all three layers.

## Control 2 — same direction, different task

Kept `d_color` fixed and asked which picture holds a named *shape* instead of a named color.
Identical images, identical steering.

Baseline accuracy: **shape 120/120**, color 118/120 — no difficulty confound.

Change in logit gap from the α=0 baseline (mean over 60 pairs):

| layer | α | color ΔA | color ΔB | shape ΔA | shape ΔB | ratio A | ratio B |
|---|---|---|---|---|---|---|---|
| 27 | −2 | −4.422 | −3.842 | −4.164 | −3.461 | 0.94 | 0.90 |
| 27 | +2 | +2.964 | +4.359 | +2.667 | +3.838 | 0.90 | 0.88 |
| 29 | −2 | −4.858 | −4.517 | −4.631 | −4.229 | 0.95 | 0.94 |
| 29 | +2 | +3.270 | +4.731 | +3.025 | +4.205 | 0.93 | 0.89 |
| 31 | −2 | −4.629 | −4.604 | −4.619 | −4.643 | 1.00 | 1.01 |
| 31 | +2 | +4.094 | +4.611 | +4.024 | +4.463 | 0.98 | 0.97 |

Across all 15 matched layer × α conditions: *r* = 0.9999 on prediction rate, *r* = 0.982 on
target margin, mean absolute difference 0.083 logits. The shape task reproduces the color
task's prediction pattern exactly.

The residual 7–13% deficit at L27/L29 is a magnitude difference, not a content difference —
the push direction is identical, the gap vanishes at L31, and the two prompt types tokenize
to different lengths.

---

## Why the earlier evidence didn't discriminate

Every property previously reported as support reproduces, and each is a property of a
constant push:

- **100% flip rate** — flip direction is set by the sign of α, never by trial content.
- **Dose-response ρ ≈ 0.98–1.00** — adding α·v is linear in α to first order for any v
  with a component on the decision axis.
- **Leave-one-pair-out cosine ≈ 0.9999** — means each pair's deviation is tiny relative to
  the mean, i.e. all 60 contrasts are nearly the same vector. Since they involve different
  color pairs, the shared component cannot be color-specific.
  *(This figure comes from a pasted summary; the source file is not in this repo.)*
- **Uniformity across colors** — at L29, α=+1, between-color spread is 0.056 logits against
  a within-color spread of 0.063. This is evidence *against* the color reading, not for it.
- **Both queries of a pair move the same way** — at L29, α=+1: ΔA = +1.96 and ΔB = +2.65,
  both toward A, even though their target colors sit in different pictures.

**The structural argument.** Write each pair's contrast as `δᵢ = m + rᵢ`. `d_color` *is* `m`.
A constant added to every sample cannot contribute to linear discrimination — it is absorbed
into the intercept. So all the color information the probe recovered lives in the residuals
`rᵢ`, and none of it is in the steered vector. **The probe and the steering were never
measuring the same quantity.** This needs no experiment.

**Root cause.** The protocol paired Color 1 → Token_A and Color 2 → Token_B, making color and
answer perfectly correlated. Averaging heterogeneous contrasts — (red−blue), (green−yellow),
(purple−orange) — cancels the color parts and keeps the answer part.

---

## Known faults (fix before publication)

1. **The metric reads the wrong token.** The model generates `"Option A"`, but we score
   `logit("A") − logit("B")` at the position that emits "Option". The ~1-logit baseline
   margin is a consequence, and it is why a 2-logit push saturates. Both controls used the
   same metric and all comparisons are relative, so the conclusions hold — the absolute
   numbers should not be published as-is.
2. **The layer claim is withdrawn.** Layers 26–32 were chosen because `‖d_color‖` is largest
   there, but the direction is never normalized, so injected magnitude grows with depth.
   Layer and dose are confounded. Separately, 26–31 is a *trough* in decodability
   (0.950–0.967) against 1.000 at layers 19–24 and 32–35 — not the peak we described.
3. **No norm-matched random control has been run.** Expected to pass (a random vector in
   2048-d aligns ~1/√2048 with any fixed direction), so it establishes a floor rather than
   settling anything, but it is standard and reviewers will ask.
4. **No held-out split** — `d_color` was fitted on all 60 pairs and evaluated on the same 60.
5. **Two probe files disagree.** `color_probe_results.json` reports 1.000 at every layer
   including layer 0 with zero fold variance; `fast_probe_validation.json` reports 0.183 at
   layer 0 rising to 0.95 by layer 7. Same activations, same labels. Cite neither until resolved.
6. **The permutation p-value is floored.** 5 permutations cannot go below 1/6 = 0.167.
7. **`GroupKFold` was a no-op** — one row per pair means it reduces to plain `KFold`.
8. **α grid missed the informative range.** With a ~1-logit margin and a 2.2 logit/unit slope,
   the decision flips near α ≈ 0.45; every non-zero setting tested was past saturation.
9. **Shape control is not balanced per-shape** — triangle appears 5× as A-target and 14× as
   B-target. Aggregate is a clean 60/60, so the pooled comparison holds, but no per-shape
   breakdown should be reported.

---

## Independent replication

A partner team reached the same conclusion separately on **Qwen2-VL-7B-Instruct** using a
different decoupling design (running every item twice under swapped A/B legends). They also
observe accuracy at **exactly 0.5000**, saturation, sign reversal, and independence from the
queried attribute. They additionally ran norm-matched random and shuffled-label controls,
held-out fitting, and pre-registered predictions — and independently hit the same
unnormalized-direction-norm confound in their layer sweep, which they withdrew.

Note both models are Qwen-family: this is replication across scale and version, not across
architectures.

---

## Reproducing this

Both notebooks run top to bottom and take their paths from a single `CONFIG` cell at the top — set
`PROJECT_ROOT` (pipeline) or `WORK_DIR` / `RESULTS_ROOT` (steering) and nothing else needs editing.

1. **`notebooks/pipeline.ipynb`, PART 0–5** — generates the dataset (seed 42), builds and audits the
   counterbalanced manifest, extracts activations at the decision token, derives `d_color`, runs the
   probes. Colab with Drive mounted; PART 3 needs a GPU.
2. **`notebooks/steering.ipynb`** — unzip `activations/balanced_activations.zip` and
   `dataset/images.zip` into the working directory, then run §1–§8. Each control is ~10 minutes on an
   L4 and checkpoints after every pair, so it resumes if the box dies.
3. **`notebooks/pipeline.ipynb`, PART 7** — the analysis, CPU only. Every number in this README is
   produced there; each section header names the result it generates.

Two known snags, both flagged in place: `pipeline.ipynb` PART 6 asserts against `MODEL_HIDDEN_SIZE`,
which only exists in `steering.ipynb` §3.5 (run the controls from the steering notebook, or define it
first), and PART 7's paths assume the Drive layout rather than the `results/` layout in this repo.

## Files

```
notebooks/                              both live notebooks carry numbered markdown sections;
                                        pipeline.ipynb's top cell has the real run order
  pipeline.ipynb                        canonical: dataset gen → extraction → probing →
                                        difference-of-means → both controls → all analysis (Colab/Drive)
  steering.ipynb                        steering runner as executed: v1 + shape + counterbalance,
                                        + output validation and export cells (SageMaker L4, CWD-relative)

dataset/
  config.json                   seed 42, 1000 pairs, 6 colors × 5 shapes, 224px
  balanced_120_manifest.json    120 queries / 60 pairs, color × answer balanced 10/10
  metadata/{all,train,test}.jsonl   2000 records, 80/20 split
  images/                       2000 PNGs
  images.zip                    upload bundle — expands to images/ at CWD

activations/
  balanced_activations/         60 × {h_a, h_b, delta_h} at [36, 2048], summary.json,
                                color_direction_analysis.pt (d_color)
  balanced_activations.zip      upload bundle — expands to balanced_activations/ at CWD
  archive_unbalanced_run/       earlier 100-pair run, color confounded with answer — do not use

results/
  probes/
    color_probe_results.json        ⚠ 1.000 at every layer incl. layer 0 — unbalanced-run artifact
    fast_probe_validation.json      ⚠ disagrees with the above on the same activations; p floored at 1/6
  steering_v1_color/
    steering_results.txt            v1 log, 900 conditions — the only surviving per-condition data
    steering_results.json           ⚠ "layers": {} — serialization bug, fixed in the control runs
    steering_checkpoint.json        ⚠ same
  counterbalance_control/
    counterbalance_results.json     1,800 rows — Control 1
    counterbalance_checkpoint.json
  shape_control/
    shape_control_results.json      1,800 rows — Control 2
    shape_control_checkpoint.json
```

The two zips reproduce the runtime layout the GPU notebooks expect, so `balanced_activations/`
and `images/` keep those exact names — re-zip from inside their parent, and keep
`color_direction_analysis.pt` inside `balanced_activations/`.

The two control result files have **different row schemas**: counterbalance stores
`layers[layer][alpha]` as a *list* of per-query dicts, shape stores it as a *dict* with
`query_a`/`query_b`. Flattening code must branch.

`h_a` is always the query whose correct answer is A. `delta_h = h_a − h_b`.

## Environment

Qwen2.5-VL-3B-Instruct, float16, `device_map="auto"`, transformers 4.57.6,
torch 2.8.0 + CUDA 12.9, NVIDIA L4 (22 GB). Stimulus seed 42. 1,800 forward passes
run in 10.22 minutes (~0.34 s/pass).

## Where this goes

The publishable result is methodological: **contrastive difference-of-means recovers the
model's decision direction whenever the contrast also flips the correct answer**, and it
produces exactly the evidence a real feature direction would — large causal effect, monotone
dose-response, saturation, sign reversal, extreme resampling stability. None of it discriminates.

The diagnostic is one line: counterbalance the feature against the answer and check where
accuracy lands. Chance means you have the letter. Near zero means you have the feature.
