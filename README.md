# Index binding harness and verifiers

This repository holds the harness, controls, and verifiers for an interpretability
experiment on a 7B vision language model. The model sees two images and a question that
names an object, and must answer about one image rather than the other. The code fits a
rank one direction from contrastive activation means, injects or removes it, and runs a
battery of controls and attribution tests on the result. Historical shipped numbers can be re-derived from the bundled artifacts on a CPU,
with no model weights and no network. The newer color/source-binding runners are
code releases; their full raw run archives are not included in this checkout.
`NUMBERS-INDEX.md` maps each reported numeric claim to the artifact and key path that
produces it.

## Readout correction and new runners

The original color notebooks compared first-step A/B scores before the model
completed its answer. Those scores do not establish uniform generated-answer
collapse or absence of color information. The notebooks now use completed answers
as their primary readout and write into separate `generated_readout_v2` directories.
See [the color component](experiment-colour/README.md) for the correction, CPU tests,
new disjoint-fit experiment runners, analysis scripts and frozen protocols.
The historical artifacts and their verification path below are unchanged.

## For reviewers: start here

You do not need a GPU, model weights, or a network connection to check this work. The
two historical fitted direction vectors ship with the repository, and their reported numbers are
re-derived from the raw per-cell rows by scripts in this repo. Budget about five minutes
for the verification path below.

### What is in the box

| component | what it is | needs a GPU? |
|---|---|---|
| `experiment-index-binding/` | The main harness. Renders stimuli, fits the rank-one "which picture is which" direction, exchanges it between the two image spans, and runs every control. Contains the `idxbind` package, the Part A–D drivers, three more control batteries, and the shipped artifacts under `out/`. | only to re-run the experiments |
| `experiment-readout/` | Asks whether that direction is a variable the model *reads* or a perturbation that merely moves the answer. Gradient (`v_grad`), read-aligned/orthogonal decomposition, whitening, necessity and rank-k removal arms. Reuses `idxbind` rather than copying it. | only to re-run the experiments |
| `experiment-colour/` | Color notebooks plus generated-answer, color-intervention and source-binding runners, tests and protocols. Historical artifacts remain separate from new run outputs. | only to re-run the experiments |
| `figures/` | Figure generators. `make_figure.py` holds its values as transcribed constants and reads no artifacts, so it renders a figure but verifies nothing. | no |
| `KNOWN-ISSUES.md` | Declared defects and gaps, written by us. Read this before drawing conclusions. | — |
| `NUMBERS-INDEX.md` | Every reported numeric claim mapped to the artifact and key path that produces it. | — |

**Do not rename `experiment-index-binding/` or `experiment-readout/`.** The readout
component locates its sibling by a literal path in `readout/_paths.py`; renaming either
directory breaks every readout command with a missing-sibling error.

### Setup

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

A **CPU-only build of torch is sufficient** for everything in "Verify the numbers" and
"Run the tests" below. A CUDA build is needed only to re-run the experiments themselves;
the capability check in `idxbind/model.py` deliberately refuses to load a model without a
visible CUDA device, so a CPU install failing that check is expected, not a bug.

`transformers` major version 4 is mandatory and enforced at runtime. On 5.x the hooks
silently attach to the wrong modules and return a plausible wrong number instead of
raising, which is why the pin exists.

### Verify the numbers (CPU, no weights, no network)

Each command must be run **from the component directory it names**. Every one of these
re-derives its numbers from the raw `cells.jsonl` rows and the shipped `.pt` vectors
rather than reading back a stored summary, and exits non-zero on any mismatch.

```
cd experiment-index-binding
python verify_numbers.py out/partA/main/part_a.json \
    out/partB/main/part_b.json out/partB/main-stage2/part_b.json \
    out/partB/main/analysis.json out/partB/main/stage1.json \
    out/partC/main/part_c.json
```
Expect `checks passed: 2026` and `checks failed: 0`.

```
cd experiment-index-binding
python verify_batteries.py
```
Expect `8605 checks run, 8605 passed, 0 failed`.

```
cd experiment-readout
python verify.py --grad out/gradient --decompose out/decomposition --whiten out/whitening
```
Expect `checks passed: 262` and `ALL CHECKS PASSED`.

Two more CPU-only checks: `python verify_tonight.py` from `experiment-index-binding/`
checks every number reported in prose against the raw artifacts, and
`python numbers_index_loads.py` from anywhere re-runs every load behind
`NUMBERS-INDEX.md`, printing each value beside its label.

**Three things that will trip you up:**

- `verify_numbers.py` takes artifact **files**; `verify.py` takes output **directories**.
- **Check counts are per argument list.** A shorter list is not a failure, it is a
  smaller number. `2026` belongs to exactly the six files above. Passing
  `stage1.json` where `part_b.json` belongs returns `1953`, a plausible number for the
  wrong input, so copy the paths rather than retyping them. The full table of expected
  counts per invocation is in "Verifying the shipped artifacts" below.
- `verify_numbers.py` does **not** fail when run from the wrong working directory once
  `idxbind` is importable — it resolves paths anyway and prints a correct-looking count.
  Set the directory yourself.

### Run the tests

All three suites are CPU-only and run against a stub model, so none needs a GPU or any
weights. Each must be invoked from its component directory, because each suite's
`conftest.py` is what puts the component root on `sys.path`.

```
cd experiment-index-binding && python -m pytest tests -q             # 3 failed, 229 passed, 1 skipped
cd experiment-index-binding && python -m pytest cputests-family -q   # 231 passed, after the prerequisites below
cd experiment-readout       && python -m pytest cputests -q          # 1 failed, 89 passed
```

**The four failures are expected and must not be "fixed".**

```
tests/test_positions.py::test_gate_pinned_sources_are_byte_identical
tests/test_positions.py::test_gate_patch_directional_source_is_unchanged
tests/test_sublayer.py::test_layer_level_function_source_is_byte_identical
cputests/test_necessity.py::test_additive_path_source_is_unchanged[patch_directional]
```

Each pins a SHA-256 of source *text* against a digest recorded on the build machine.
Preparing this release rewrote comments and docstrings, so the digests differ while the
executable code is unchanged. **Do not repin the digests.** A failure in any *other* test
is a real regression.

`cputests-family` has two prerequisites, and without them a large part of it skips or
errors rather than passing:

1. **The stimulus images must be rendered first.** Only `manifest.jsonl` and `split.json`
   ship per set; no PNGs do. Render them with `python -m idxbind.stimuli` as described in
   "Step 1" below. On a fresh clone, before that step, this suite reports 4 failures and
   17 errors — including a payload-hash test that fails on a subprocess return code
   before any hash is compared. That is a missing prerequisite, not a corrupted artifact.
2. **Four non-Qwen processors must be cached locally** — `llava-hf/llava-1.5-7b-hf`,
   `llava-hf/llava-onevision-qwen2-7b-ov-hf`, `HuggingFaceTB/SmolVLM2-2.2B-Instruct`,
   and `HuggingFaceM4/Idefics3-8B-Llama3`. Only the config, tokeniser and processor JSON
   are loaded; **no model weights are downloaded**. Without them those tests skip
   cleanly and `231 passed` is unreachable.

There is also an end-to-end rehearsal, `bash cpu_rehearsal.sh` from
`experiment-index-binding/`, which runs the whole documented sequence against a stub
backend at tiny item counts. Everything it writes is stamped `model_id STUB-random-init`
and is evidence of nothing; it exists to catch path and flag errors in seconds.

### What you cannot run from this repository alone

- **Anything that loads a model.** Weights are not included; download
  `Qwen/Qwen2-VL-7B-Instruct` with standard Hugging Face tooling first.
- **The cross-image transfer step** (`run_part_c.py`). Its stimulus set comes from a
  separate generator that is not part of this bundle, and its manifest path reads
  `[redacted for release]` in the shipped artifact. Its measured rows and verdicts are
  all present and all verify; what is absent is the pointer to the source images.
- **The stimulus images**, until you render them. They are reproducible from the shipped
  manifests, which is why the pixels are not tracked.

### Before you re-run anything

- **`--seed` is effectively mandatory** for `idxbind.stimuli`. Three of the four shipped
  sets were not built with the default seed. Omitting it overwrites a shipped manifest
  with a different item sample that no artifact describes, and the verifiers then
  re-derive against inputs no run ever used. Read each set's seed from its own
  `out/sets/<name>/split.json` and pass it back, or render into a scratch directory.
- **Eight-digit integers in configs and manifests are seeds, not dates.** Long digit runs
  inside `cells.jsonl` are usually the middle of a float. Never renumber or bulk-rewrite
  them; changing a seed silently changes which items are sampled and which land in the
  fit half.
- **Three scripts are not read-only.** `summarize_energy_matched.py` and
  `summarize_matched_energy.py` write into `out/`, and `mutation_test_sublayer.py` edits
  production source in place while it runs. `restamp.py` is a one-off migration for
  artifacts hashed under a superseded rule; a reviewer should never need it.

### How to read a result

Read the verdict block first, to see what the run itself claims. Then read the
per-condition table cell by cell, to see whether the controls are silent where they
should be silent — **a rate is only interpretable next to its own controls at the same
layer and magnitude**, so never read the effect column alone. Then, for anything load
bearing, read the raw rows.

Every automated verdict is written into a field named `auto_verdict_hint` and is a hint,
never the answer. Rates are computed per item and aggregated with bias-corrected and
accelerated bootstrap intervals over **items**, not over cells, and a cell only enters a
flip denominator if its unperturbed run was correct.

## Repository layout

| path | contents |
|---|---|
| `experiment-index-binding/` | the main harness: stimulus generator, drivers, controls, tests, shipped artifacts under `out/` |
| `experiment-readout/` | the read alignment component: gradient, decomposition, whitening, removal arms, its own tests and `out/` |
| `experiment-colour/` | the colour-steering experiment: notebooks, dataset, results and controls |
| `figures/` | the summary figure script |
| `NUMBERS-INDEX.md` | every reported numeric claim mapped to the artifact and key path that produces it |
| `KNOWN-ISSUES.md` | declared defects and gaps |
| `numbers_index_loads.py` | re-runs every load in `NUMBERS-INDEX.md` |

Do not rename `experiment-index-binding/` or `experiment-readout/`. The readout
component finds its sibling by a literal path in `readout/_paths.py`. Renaming either
directory breaks every readout command.

## Requirements

| | |
|---|---|
| Python | 3.9 or newer. Exercised on 3.11 |
| PyTorch | 2.1 or newer, built with CUDA |
| transformers | 4.x only, and 4.56 or newer within 4.x. See the note below |
| GPU | one CUDA device with at least 24 GB of memory for the 7B model in bfloat16 |
| OS | platform independent Python. One optional rehearsal script needs a POSIX shell |

```
pip install -r requirements.txt
```

The transformers major version is enforced. The patching code resolves the decoder
stack by a module path that belongs to the 4.x layout. On a 5.x install nothing raises:
the hooks attach to the wrong modules and return a plausible wrong number. A capability
check called `preflight` refuses any major version other than 4, a 4.x release too old
for the model classes, and a missing CUDA device. No environment variable is required;
`IDXBIND_EXPECT_PYTHON` may pin the interpreter, and `preflight` warns about two
Hugging Face Hub variables listed in `experiment-index-binding/idxbind/model.py`.

You must obtain yourself:

* **Model weights.** The anchor is `Qwen/Qwen2-VL-7B-Instruct`. Also registered:
  `llava-hf/llava-1.5-7b-hf`, `llava-hf/llava-onevision-qwen2-7b-ov-hf`,
  `HuggingFaceTB/SmolVLM2-2.2B-Instruct`, `HuggingFaceM4/Idefics3-8B-Llama3`.
* **Stimulus images.** Only manifests ship; step 1 regenerates the PNGs.
* **The external manifest for the cross image transfer step.** Without it that one step
  cannot run; everything else can.

You do not need to refit anything. The fitted directions ship:
`experiment-index-binding/out/partB/main/delta.pt` and
`experiment-readout/out/gradient/vgrad.pt`, plus four more named in the artifacts. Both
verifiers read the shipped files, so start with the verification section below.

## Reproducing the numbers

All commands are relative to the directory containing this file. `cd` into the
component directory as indicated.

### Step 0. Everything that does not need a GPU

```
cd experiment-index-binding
python -m pytest tests -q
bash cpu_rehearsal.sh
```

`cpu_rehearsal.sh` runs the whole sequence against a stub model at tiny item counts.
Without a POSIX shell, every driver accepts `--stub` for the same purpose.

```
cd ../experiment-readout
python -m pytest cputests -q
```

A third suite, `experiment-index-binding/cputests-family`, needs the stimulus sets from
step 1. See the Tests section for expected counts.

### Step 1. Build the stimulus sets. CPU only

From `experiment-index-binding`. **`--seed` is required, not optional.** Three of the
four shipped sets were not built with the default seed. Omitting `--seed` overwrites a
shipped manifest with data no artifact describes, and the only way back is a fresh
clone. Read each set's seed first:

```
python -c "import json;print(json.load(open('out/sets/distinct-60/split.json'))['seed'])"
```

Then, with `<seed>` replaced by the value that set's `split.json` reports:

```
python -m idxbind.stimuli --out out/sets/distinct-60 --n 60 --mode distinct            --seed <seed>
python -m idxbind.stimuli --out out/sets/icb-40      --n 40 --mode identical_byte      --seed <seed>
python -m idxbind.stimuli --out out/sets/icn-40      --n 40 --mode identical_nuisance  --seed <seed>
python -m idxbind.stimuli --out out/sets/three-40    --n 40 --mode three_distinct      --seed <seed>
```

The four seeds are four different values. The generator is deterministic: the correct
seed reproduces the same manifest, split, and images. This step is not needed to check
the numbers; verification runs on the shipped artifacts alone.

### Step 2. The positive control. GPU

```
python run_part_a.py --set out/sets/distinct-60 --outdir out/partA/check --limit 12
```

Inspect `out/partA/check/cells.jsonl` by hand, then run the full set into a different
directory (the drivers refuse to overwrite without `--force`):

```
python run_part_a.py --set out/sets/distinct-60 --outdir out/partA/full
```

If the verdict block does not pass, nothing downstream is interpretable.

### Step 3. The direction and the two null controls, over the whole layer grid. GPU

```
python run_part_b.py --set out/sets/distinct-60 --outdir out/partB/s1 --stage 1 \
    --layers 0,2,4,6,8,10,12,14,16,18,20,22,24,26 --alphas 0.5,1.0,2.0 --limit-test 16
python analyse.py out/partB/s1/part_b.json --out out/partB/s1/stage1.json --select-stage2
```

`stage1.json` carries the layer selection rule. Use the layers it prints.

### Step 4. The expensive controls, at the selected cells. GPU

```
python run_part_b.py --set out/sets/distinct-60 --outdir out/partB/s2 --stage 2 \
    --layers <from stage1.json> --alphas 1.0,2.0 --limit-test 16 \
    --delta-in out/partB/s1/delta.pt
python analyse.py out/partB/s1/part_b.json --merge out/partB/s2/part_b.json \
    --out out/partB/s1/analysis.json --select-stage2
```

`--limit-test` must match stage 1 or the merge refuses.

### Step 5. The identical twin pictures. GPU

```
python run_part_b.py --set out/sets/icb-40 --outdir out/partB/icb --stage 1 \
    --layers <selected> --alphas 1.0,2.0 --question ambiguous --limit-test 16
python run_part_b.py --set out/sets/icn-40 --outdir out/partB/icn --stage 1 \
    --layers <selected> --alphas 1.0,2.0 --question ambiguous --limit-test 16
python analyse.py out/partB/icb/part_b.json
python analyse.py out/partB/icn/part_b.json
```

Add `--delta-in out/partB/s1/delta.pt` for the transferred version. Run both the
transferred and within condition fits and report both.

### Step 6. Cross image transfer, and the optional three picture variant. GPU

```
python run_part_c.py --manifest <external manifest, see above> \
    --delta out/partB/s1/delta.pt --outdir out/partC/full --layers <selected> --alphas 1.0,2.0
python run_part_d.py --set out/sets/three-40 --outdir out/partD/full \
    --layers <selected> --alphas 0.5,1.0,2.0 --limit-test 12
```

### Step 7. The read alignment test and the magnitude calibration. GPU

```
cd ../experiment-readout
python run_grad.py --set ../experiment-index-binding/out/sets/distinct-60 \
    --delta-in ../experiment-index-binding/out/partB/s1/delta.pt \
    --partb ../experiment-index-binding/out/partB/s1/part_b.json \
    --outdir out/grad/a --layers 8,10,12,14 --null-alpha 2.0
python run_decompose.py --set ../experiment-index-binding/out/sets/distinct-60 \
    --delta-in ../experiment-index-binding/out/partB/s1/delta.pt \
    --vgrad-in out/grad/a/vgrad.pt --outdir out/decompose/a \
    --layers 8,10,12,14 --alphas 2.0
python run_whiten.py --set ../experiment-index-binding/out/sets/distinct-60 \
    --delta-in ../experiment-index-binding/out/partB/s1/delta.pt \
    --outdir out/whiten/a --layers 8,10,12,14 --alphas 1.0,2.0 \
    --gammas 0.01,0.05,0.20 --primary-gamma 0.05
```

Check the printed per layer lines after the first command: an exact 0.0 in cosine or
sensitivity means the autograd tape never reached the injection point, which is a bug.
Add `--readout attn_mass` to the decomposition for the secondary read out. Trim to
`--layers 10,12,14 --gammas 0.05` if GPU time is short.

### Step 8. Verify every number before writing a sentence about it

Substitute your own output directories in the commands above. Both verifiers re-derive
every quantity from the raw per cell rows and the saved vectors, and exit non zero on
any mismatch. Report no number they do not re-derive.

## Verifying the shipped artifacts

Both commands are CPU only, take seconds, and need no model weights and no download.
Run each with the working directory set to the component directory it names. The
readout verifier stops with an error when run from the wrong directory; the numbers
verifier does not stop, so set the working directory yourself.

```
cd experiment-readout
python verify.py --grad out/gradient --decompose out/decomposition --whiten out/whitening
```

Expect exactly:

```
checks passed: 262
ALL CHECKS PASSED
```

```
cd experiment-index-binding
python verify_numbers.py out/partA/main/part_a.json ^
                         out/partB/main/part_b.json ^
                         out/partB/main-stage2/part_b.json ^
                         out/partB/main/analysis.json ^
                         out/partB/main/stage1.json ^
                         out/partC/main/part_c.json
```

Expect exactly:

```
checks passed: 2026
checks failed: 0
```

The `^` is one shell family's line continuation character; use `\` or one line if
yours differs. Every expected count belongs to the exact command it sits beside; a
shorter argument list gives a smaller count, not a failure.

| what you pass | expect |
|---|---|
| three files: `out/partB/main/part_b.json`, `out/partB/main-stage2/part_b.json`, `out/partB/main/analysis.json` | `1021 passed, 0 failed` |
| the six files in the command above | `2026 passed, 0 failed` |
| the ten first round summary artifacts, spelled out below | `2156 passed, 0 failed` |
| the seven second round summary artifacts, spelled out below | `444 passed, 0 failed` |
| the four cross architecture summary artifacts | `44 passed, 0 failed` |
| all twenty one together | `2644 passed, 0 failed` |

In the first row, the stage 1 artifact is `out/partB/main/part_b.json`, not
`out/partB/main/stage1.json`; substituting it returns `1953 passed`, a plausible number
for the wrong input, so copy the path rather than recalling it. Pass both halves of the
merged run together (`partB/main` and `partB/main-stage2` are two halves of one run).

The ten artifact invocation in full (argument order does not matter):

```
cd experiment-index-binding
python verify_numbers.py out/partA/main/part_a.json out/partB/main/part_b.json \
    out/partB/main-stage2/part_b.json out/partB/main/analysis.json \
    out/partB/main/stage1.json out/partC/main/part_c.json \
    out/partB/icb-40/part_b.json out/partB/icb-40/analysis.json \
    out/partB/icn-40/part_b.json out/partB/icn-40/analysis.json
```

The seven, from the same directory:

```
python verify_numbers.py out/partB/fresh-refit/part_b.json     out/partB/l12-prereg/part_b.json out/partB/l12-prereg/analysis.json     out/partB/dose-sweep/part_b.json out/partB/dose-sweep/analysis.json     out/partB/content-ceiling/part_b.json out/partA/smolvlm2-entry/part_a.json
```

Expect `checks passed: 444`, `checks failed: 0`. The four cross architecture artifacts:

```
python verify_numbers.py out/partA/idefics3-entry/part_a.json     out/partA/llava-onevision-entry/part_a.json     out/partB/idefics3-main/part_b.json out/partB/idefics3-dose/part_b.json
```

Expect `checks passed: 44`. Passing all twenty one in one invocation gives `2644`. If a
count differs, or either verifier reports one failed check, stop and treat the bundle
as unverified.

### The numbers index

`NUMBERS-INDEX.md` at this root indexes every reported numeric claim against the file
and the exact JSON key path, or CSV column plus row filter, that produces it. It stands
at 158 VERIFIED, 4 UNRESOLVED, 23 ABSENT and 13 CONTRADICTED over 199 claims. Re-run
every load with:

```
python numbers_index_loads.py
```

CPU only, no model, no network. Read the ABSENT and CONTRADICTED sections of the index
before citing a number. The largest block of ABSENT rows belongs to one
collaborator-run arm whose artifacts are not in this bundle.

### The battery verifier

The collapse-ladder, transfer and cosine-matched batteries have their own verifier:

```
cd experiment-index-binding
python verify_batteries.py
```

It opens every artifact named by a banked read under `out/banked-reads/`, hash-checks
it on load, and recomputes each read's per-condition numbers from the raw per-item
rows. Expect `8605 checks run, 8605 passed, 0 failed`. It reports two known
mismatches rather than hiding them: the banked cosine means do not reproduce the
originally printed fourth decimal (the seed range was declared at banking time, not
recovered from the original derivation), and the mass floors it prints are minima, not
means.

### Verifier coverage gaps

`verify.py` has no flag for the removal artifacts, so `necessity.json`, `rankk.json`,
`subspace.json`, `basis.json`, `positions.json` and `label_shuffle.json` are covered
only by the loader's content hash gate, which every one passes, and by their own per
cell rows.

### The provenance ledger exits 1, by design

`tools/provenance_ledger.py` exits 1. That exit code reports an unmapped grid label,
not a data failure. Ten artifact families carry no declared alpha target grid, so 1494
of 3246 ledger rows read `GRID_UNMAPPED`; the dose itself is recorded and re-derivable
by `verify_batteries.py`. See `KNOWN-ISSUES.md`.

### The summary figure

```
cd figures
python make_figure.py --outdir .
```

CPU only. Needs `matplotlib`, pinned in the requirements file. The artifact path
backing each block is named in a comment above it. No rendered image ships; run the
command to get the pages.

## Outputs, and how to read them

Every run writes into its own `--outdir` and never overwrites one without `--force`.
Each run directory holds `cells.jsonl` (one line per measured cell, the raw evidence),
a summary artifact (`part_a.json`, `part_b.json`, `part_c.json`, `grad.json`,
`necessity.json`, and so on) with a provenance envelope, seeds, split id lists, per
condition tables and a verdict block, and where relevant the fitted vectors
(`delta.pt`, `vgrad.pt`) and `analysis.json` from `analyse.py`. `removal_landed.json`
beside a removal artifact records how much activation energy the projection deleted;
read it before any removal comparison.

Read an artifact in this order: the verdict block, then the per condition table cell by
cell against its own controls at the same layer and magnitude, then the raw rows for
anything load bearing. Rates are computed per item with bias corrected and accelerated
bootstrap intervals over items, not cells. A cell only enters a flip denominator if its
unperturbed run was correct.

Directories of note under `experiment-index-binding/out/`: `partA/main` (positive
control), `partB/main` plus `partB/main-stage2` (the merged main run),
`partB/icb-40` and `partB/icn-40` (twin pictures), `partC/main` (cross image
transfer), `partB/fresh-refit` and `partB/l12-prereg` (the disjoint set replication),
`partA/smolvlm2-entry` (a FAILED entry check, shipped because the failure is the reason
there is no SmolVLM2 result), `partB/idefics3-main` and `partB/idefics3-dose` (the
second architecture), `contrastive/` (the answer position batteries; `full`,
`armc-full` and `layer-sweep` are SUMMARY ONLY, see below), `sublayer/L12` (attention
and MLP site decomposition, with a superseded first analysis kept beside the current
one), `analysis/` (the continuous, legend and directional tables), and
`out/sets/SEED-OVERLAP-NOTICE.md` (two extra sets are near duplicates of the primary
set and are not independent samples). Under `experiment-readout/out/`: the gradient,
decomposition, whitening, necessity and rank k removal arms, the activation principal
component arms, and the two energy summary roll ups.

Recorded command lines in each artifact's `argv` field are packaged, not transcribed:
run directories were renamed on the way into this release and the recorded paths were
repointed to match, with each payload hash recomputed. Numeric values are unchanged.
The cross image transfer run's manifest path reads `[redacted for release]` because its
stimulus set is not part of this bundle.

## Tests

Three suites, all CPU only against a stub model.

```
cd experiment-index-binding && python -m pytest tests -q
cd experiment-index-binding && python -m pytest cputests-family -q
cd ../experiment-readout && python -m pytest cputests -q
```

| suite | expect |
|---|---|
| `experiment-index-binding/tests` | `3 failed, 221 passed, 1 skipped`. The three failures are the same known defect, explained below |
| `experiment-index-binding/cputests-family` | `231 passed`, once step 1 has been run |
| `experiment-readout/cputests` | `1 failed, 89 passed`. The one failure is the same known defect |

Four tests fail on purpose, and no number depends on them:
`tests/test_positions.py::test_gate_pinned_sources_are_byte_identical`,
`tests/test_positions.py::test_gate_patch_directional_source_is_unchanged`,
`tests/test_sublayer.py::test_layer_level_function_source_is_byte_identical` and
`cputests/test_necessity.py::test_additive_path_source_is_unchanged[patch_directional]`.
Each pins a SHA-256 of source text against a digest recorded on the build machine.
Release preparation rewrote comments and docstrings to remove private paths, so the
digests differ while the executable code is unchanged. Do not repin the digests; a
failing gate with a stated cause is the honest state.

Run step 1 before `cputests-family`: on a fresh clone it reports 4 failures and 17
errors, every one caused by a stimulus image that has not been rendered yet.

Two suites each contain a file whose purpose is to show every control is capable of
failing: each test shows the control passing, then constructs the input its own
documentation names as the breaking case, and asserts the control fails on it. Treat a
change that makes one of them pass more easily as a regression. One such test is itself
defective; see `KNOWN-ISSUES.md`.

## Reproducibility seeds are not dates

Some seed integers in the defaults, manifests and artifacts are eight digit numbers
that look like calendar dates. They are arbitrary integers. Do not "correct" or
renumber them; changing a seed silently changes which numbers a run produces. The raw
rows are also full of date-shaped digit runs inside floating point values; any sweep
that rewrites them corrupts the evidence the verifiers re-derive from.

## Scope and limitations

* **One model family carries every positive result.** The anchor is a single 7B vision
  language model, and numbers from different models must never be pooled into one rate.
* **One synthetic stimulus generator.** Simple rendered shapes on a plain canvas;
  nothing here has been tested on natural images.
* **Sampling is uneven across the claims.** The exchange effect rests on several
  disjoint item samples; most of the attribution tests rest on one. The artifacts
  record the item id lists so anyone can check it.
* **The cross image transfer step cannot be run from this repository alone.**
* **Two layer positions produced no usable reading**; recorded as unresolved.
* **The layer sweep cannot support a depth claim.** Its direction is not normalised and
  its length varies more than tenfold across the sweep, so depth and dose are
  confounded. A normalised repeat sweep is outstanding.
* **The sham arm is an active perturbation, not a null.** It drives the answer to one
  letter; every earlier reading that treated it as inert is superseded, and the norm
  matched random arm cannot detect the failure.
* **The off target arm is weaker than the arm it controls**, at 0.075 to 0.20 of the
  fitted length.
* **The damage rule is applied by hand.** No run enforces a floor on option letter mass
  and no artifact records a gate decision.
* **The answer position result is a bias result.** Accuracy under injection lands on
  0.5000, what a fixed answer scores on a balanced set; even "sets the answer letter"
  is withdrawn, since an answer-neutral direction also produces the collapse.
* **Three raw contrastive batteries are not in this repository**, so
  `analyse_contrastive.py` cannot be re-run on them from this bundle.
* **This is a study of one task in one model.**

## What is not here

Three raw contrastive batteries (`contrastive/full`, `contrastive/armc-full`,
`contrastive/layer-sweep`) ship their `directional.json` summary only; the raw files
run to 63.8 MB, 39.0 MB and 108.1 MB, and the largest exceeds the 100 MB git limit.
Saved tensors from the answer position and legend runs are absent because a torch
pickle stores the path it was written from; the nine shipped tensors were each
inspected string by string. Where a run's `cells.jsonl` was proved byte for byte
identical to the `rows` array inside its summary artifact, only the artifact ships; the
two random sham runs keep their `cells.jsonl` because `verify_tonight.py` opens that
file by name. The excluded material will live in a single versioned deposit with a DOI,
linked from this section once it exists.

Declared defects in the shipped code, superseded readings, and corrections to earlier
numbers are in `KNOWN-ISSUES.md`. Read it before relying on the label mass columns for
any Llama-tokenized family or on the sham arm.
