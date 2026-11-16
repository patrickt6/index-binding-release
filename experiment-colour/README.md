# Color steering and source-binding experiments

This component contains the original Qwen2.5-VL-3B color notebooks and the later
completed-answer experiment runners. The studies use synthetic shapes and one model
family. They do not establish a pure color vector, a unique source-binding variable,
or an improvement to the model.

## Readout correction

The original notebook results compared A/B logits at the final prompt token, where
the next generated token was usually `Option`. Uniform collapse of those scores was
not uniform collapse of completed answers. A check of six signed layer conditions
on the original 120 queries produced generated correct counts 118, 64, 118, 119, 119, 120,
while each first-step score diagnostic gave 60/120. All 840 baseline/steered answers
parsed. This check used a regenerated original-protocol vector, not an exact
recovered historical tensor.

Both notebooks now call `color_validation.score_generated_batch` and use completed
answers as the primary result. First-step A/B logits remain explicitly marked as
legacy diagnostics. The scorer requires a generated EOS token before accepting an
answer and records completion metadata; token-budget-truncated answers stay failures.
Corrected runs use separate `generated_readout_v2` directories;
old score-only results are not converted into new behavioral evidence. Saved notebook
outputs and execution counts are cleared for release.

The original 60-pair color manifest balances each color across answer letters for
evaluation. Within each fitted pair, changing the queried color still changes the
correct letter. Evaluation balance alone does not remove that fitting confound.

## Runners and scope

| Script | Purpose |
|---|---|
| `color_validation.py` | Completed A/B generation, strict parsing, letter-balanced queried-color fits and original-protocol transfer checks. |
| `color_swap.py` | Disjoint fit/test red-blue scenes, reversed legends, confounded prompt directions and color-conditioned image updates. |
| `color_followups.py` | Five fitting banks, 48 held-out scenes, shape selectivity, three random controls and independently fitted letter-component removal. |
| `color_followups_analysis.py` | CPU recomputation from complete follow-up run directories, including provenance, controls and physical-scene bootstrap intervals. |
| `color_identification.py` | Fixed signed image-color interventions, completed color/relation/shape answers, background checks and image-position transfer. |
| `color_identification_analysis.py` | CPU recomputation of fixed-sign color results and the prespecified selectivity gates. |
| `source_binding.py` | Source states at the queried noun before future answer mappings, source/attribute answers, position-ID controls and full-noun patches. |
| `source_binding_analysis.py` | Source decoding, validation-only site selection and conditional causal analysis. |

Each runner exposes its arguments with `--help`. Frozen experiment settings are in
`protocols/`. These JSON files preserve the hashes/settings of completed runs, not
a promise that the current source is byte-identical. In this PR, the shared scorer
received an additional EOS-completion guard after those runs; no GPU rerun is
claimed for that repair. A new fit/run must record its current source hashes.
The archived analysis scripts require a complete trusted run directory, including
the frozen source copies and fitted states named in its recorded config.
Model loading is pinned to Qwen/Qwen2.5-VL-3B-Instruct revision
`66285546d2b821cf421d4f5eb2576359d3770cd3`. New GPU runs used PyTorch 2.8.0+cu128,
Transformers 4.57.6 and CUDA 12.8. FP32 planned vector norms and realized FP16 updates
are distinct; inspect the metadata provided by each runner.

## Findings and limits

- Fresh confounded prompt directions force generated B at strength -1 and A at +1,
  at layers 27/29, across both legends for all five fitting banks. Three equal-norm
  random draws per bank/site retain all original answers on the same 48 test scenes.
- Removing a separately fitted letter component from a regenerated original-protocol
  vector leaves zero errors in 6,144 held-out transfer responses; the raw vector makes
 301 errors, and three matched random removals leave 179, 205, 209. A silent remainder
  does not show that it contains no color information.
- Letter-balanced fitting at late final-prompt sites does not yield a useful color
  intervention on its 24 held-out pairs. Separate early image interventions can match
  recolored-scene answers, but use color-conditioned routing and cause some shape
  errors. Their fit, site and operator all differ from the prompt intervention.
- Fixed-sign image-color candidates have strong first-image color/relation effects,
  but none of the 24 prespecified full selective-color patterns passes. Transfer and
  shape/background spillover limit interpretation.
- Source-image information is decodable at late noun states, but no site passes the
  source study's frozen native/full-noun-patch validation gates. The learned causal,
  head-tracing and repair branches were not run. This does not show binding is absent.
- The separate 7B legend-swap scores show mixed letter/slot behavior, not a pure-letter
  replication. Historical cosine controls reference missing source; the new
  `--cosine-ref` implementation in the index-binding runner is labeled reconstructed.

These bullets summarize completed studies. Their full new raw responses, fitted
states and verified archives are not bundled in this code-only PR. The historical
`results/` files do not substitute for those new records. Therefore not every new
number can be recomputed from this checkout alone, and no public artifact-release
completion is claimed here.

## Setup and CPU checks

From the repository root:

```bash
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
cd experiment-colour
../.venv/bin/python -m pytest test_color_validation.py test_color_swap.py test_color_followups.py test_color_identification.py test_source_binding.py -q
```

The test suites use CPU tensors and stub models; they do not download model weights
or establish a new model result. GPU phases require a compatible CUDA PyTorch build,
model weights and compute. Run `--help` before invoking a GPU phase.

## External inputs and analysis layout

The five-bank follow-up fit needs `--anchor-fit`, a separate earlier 12-scene
`color_swap.py fit` artifact, and mechanism/control phases need `--original-direction`
(the regenerated original-protocol tensor). The fixed-sign color fit needs
`--training-setdir`, its independent 48-scene image manifest/pixels, and
`--exported-vectors`, with `metadata.model`, `metadata.revision`,
`metadata.training_manifest` and `layers[6].first_image_red_minus_blue` matching that
training design. These tensors and the vector-export step are not bundled; an absent
input is a reproducibility limitation, not a reason to fit on test scenes.

CPU analysis consumes complete run directories, not only response files:

```text
run-root/
  design/manifest.json + generated PNGs
  fit/fit.pt
  original-direction.pt                 # five-bank follow-up
  generation-config.json                # fixed-sign color analysis
  <frozen sibling runner/helper sources>
  full-controls/{config.json,responses.jsonl,summary.json,runtime.json}
  full-image/, full-prompt/, full-mechanism/   # five-bank follow-up
  full-steer/                                # fixed-sign color
```

For a new fixed-sign run, export the pinned checkpoint generation configuration
before analysis (this retrieves configuration, not model weights):

```bash
python - <<'PYCONFIG'
from pathlib import Path
from transformers import GenerationConfig
from color_validation import MODEL, REVISION
run_root = Path("runs/color-identification")
run_root.mkdir(parents=True, exist_ok=True)
GenerationConfig.from_pretrained(MODEL, revision=REVISION).to_json_file(run_root / "generation-config.json")
PYCONFIG
python color_identification_analysis.py --results runs/color-identification --outdir runs/color-identification-analysis
python color_followups_analysis.py --results runs/color-followups --outdir runs/color-followups-analysis
```

Only load fitted PyTorch artifacts and frozen source copies from trusted runs.
Older shared-scorer records lack completion metadata; the follow-up analyzer retains
that historical format, and does not certify EOS completeness for such records.
New records carry EOS/completion fields and are checked against them.

## Example source-binding sequence

From `experiment-colour/`, choose a new writable run directory. `prepare` creates
444 PNGs and disjoint pilot 2 / fit 32 / validation 8 / test 32 scenes. Do not tune on test scenes.

```bash
python source_binding.py prepare --setdir runs/source-binding/design
python source_binding.py states --setdir runs/source-binding/design --outdir runs/source-binding/fit --split fit --protocol protocols/source-binding.json
python source_binding.py states --setdir runs/source-binding/design --outdir runs/source-binding/validation-states --split validation --protocol protocols/source-binding.json
python source_binding.py baseline --setdir runs/source-binding/design --outdir runs/source-binding/validation-baseline --split validation --protocol protocols/source-binding.json
python source_binding.py patch --setdir runs/source-binding/design --outdir runs/source-binding/validation-patch --split validation --fit-dir runs/source-binding/fit --protocol protocols/source-binding.json
python source_binding_analysis.py select --fit-dir runs/source-binding/fit --states-dir runs/source-binding/validation-states --baseline-dir runs/source-binding/validation-baseline --patch-dir runs/source-binding/validation-patch --out runs/source-binding/selection.json
```

Before these validation phases, run the excluded pilot and inspect generation,
actual noun hooks, identity/position-ID controls and full-noun-patch behavior as
specified by the protocol. The sequence above shows CLI wiring, not authorization to
skip those checks or evidence that the causal branch is eligible. Only run `causal`
with an eligible validation selection; otherwise stop that branch. Image count also
changes packing and token length and is not an isolated capacity manipulation.

## Historical assets

The original notebooks, dataset metadata, 60-pair manifest, activation summaries and
score-only result files remain in their existing directories. Heavy images, tensors
and archives are intentionally ignored by Git. Notebook `CONFIG` cells locate data
and results; keep `color_validation.py` importable when using a hosted notebook.
Historical probe disagreement and original fit/evaluation overlap remain limitations.
