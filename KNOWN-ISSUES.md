# Known issues

A defects list for anyone using this code. Each item states severity, what it does and
does not invalidate, and what a fix requires.

---

## 1. Label token identification does not match every tokenizer

**Severity: high, but scoped.**

`experiment-index-binding/idxbind/scoring.py` defines `label_token_ids` starting at line
85. It encodes the bare label strings, "A" and "B", with no leading space, and raises if
the result is not exactly one token. For a tokenizer whose actual generated answer token
is " A" with a leading space rather than "A", this function looks up the wrong token id.
The Llama 3 tokenizer family behaves this way. `HuggingFaceM4/Idefics3-8B-Llama3`, one of
the five model families this codebase registers, is built on a Llama 3 decoder and is
affected.

What this invalidates for an affected family: on-label mass, logprobs, and the margin
between the two label logits. These are read from the wrong token ids and are not
meaningful there.

What this does not invalidate, for any family, including the affected one: the chosen
answer, accuracy, and the answer-letter share. Those three come from the actual top
token the model generated, not from the fixed "A"/"B" ids, so they are correct
regardless of which token the tokenizer treats as the label.

The anchor model and the primary battery in this release, `Qwen/Qwen2-VL-7B-Instruct`
and the Qwen2.5-VL family used in the layer-depth and direction-type results, are not
Llama-tokenized and are not affected.

Fix required: `label_token_ids` needs a per-tokenizer label string, not one global
constant "A" / "B". The right label string (with or without a leading space) has to be
determined per tokenizer family and passed in, rather than assumed.

Why this has not simply been patched: `idxbind/scoring.py` is one of the files
byte-pinned by a sha256 recorded in the test suite (`tests/pinned_sources.json`).
Changing the file fails a test until the pin is deliberately updated. That is by design:
the pin makes any change to this file a visible, reviewed event rather than a silent
edit, which is why the defect is disclosed here instead of quietly fixed.

---

## 2. A control test that cannot fail

**Severity: medium. Coverage gap, not a wrong result.**

`experiment-index-binding/tests/test_contrastive_controls_can_fail.py`, the test at line
236 (`test_C4_fires_when_the_random_draw_is_secretly_the_real_direction`), was intended
to prove that the matched-random control fires when the random draw is secretly the real
fitted direction. As written, it calls the same function twice with identical arguments,
`causal_flip(runner, items, images, real, -1.0)`, computed twice, and asserts that the
two results agree. That is true by construction for any deterministic function. No code
change to the control could make this test fail, so it provides no coverage of the
property it claims to check.

This does not invalidate any reported result. It means one intended mutation check in
this file is not exercising anything.

The sound version of the same idea is in
`experiment-index-binding/tests/test_controls_can_fail.py`, around line 61
(`test_random_control_fails_when_fed_the_real_direction`). That test genuinely
constructs the failing input, hands the control the real fitted direction in place of a
random draw, and asserts the control then flips, which it must not do if it is a sane
null.

Fix required: rewrite the line-236 test so the second call actually receives the mutated
input (the real direction standing in for the random draw), following the pattern in
`test_controls_can_fail.py`.

---

## 3. A referenced test that does not exist

**Severity: low.**

The module docstring of `experiment-index-binding/idxbind/scoring.py` cites a test file
said to assert an arithmetic identity: that scoring every option in one forward pass is
identical to scoring each option in a separate teacher-forced pass. No such file exists
anywhere in the repository.

This does not affect the byte pin, which still catches any edit to `scoring.py`. It
means the arithmetic-identity claim in the docstring is unverified by any test in the
repository, not that it is wrong.

Fix required: write the missing test, or correct the docstring.

---

## 4. `provenance_ledger.py` exits 1: ten families carry no declared alpha target grid

**Severity: low. Declared limitation, not a failure.**

`tools/provenance_ledger.py` exits **1**, and the exit code is deliberately left
non-zero rather than masked. The same run reports zero row-count or integrity failures
and zero hash mismatches. The non-zero exit comes only from an unmapped grid label: ten
artifact families have no declared alpha target grid in `FAMILY_REGISTRY`, so their
`on_target_grid_DERIVED` and `grid_target_hit_DERIVED` columns read `GRID_UNMAPPED`.

The ten families:

`contrastive`, `g1`, `g2`, `g3b`, `g4b`, `g4c`, `g6b`, `g7`, `g8-cosmatched-collapse`,
`s0-sanity`.

Measured in `experiment-index-binding/out/provenance/ledger.csv`: 3246 rows, of which
1494 are `GRID_UNMAPPED`, 1096 `True` and 656 `False`.

`GRID_UNMAPPED` means the tool declines to assert that a measured dose sits on a
declared grid. It does not mean the dose is in doubt: the dose is recorded and
re-derivable from the raw per-item rows by `verify_batteries.py`.

Declaring a grid is a claim about what each battery was calibrated against. No grid was
invented or reconstructed for these ten families, because a reconstructed grid
presented as a recorded one would be a provenance defect worse than a non-zero exit
code. Resolving this requires an operator who knows the calibration of each battery to
declare the grids explicitly.

---

## 5. Controls with no test behind them

**Severity: medium. Coverage gap, not a wrong result.**

Nothing in either test suite exercises the matched random subspace used by the removal
arms. A broken version of it would pass every check. The stored run does not look
broken: its random arm costs 0.0017 to 0.024 nats against 0.75 to 2.26 for the read
subspace, so it is not silently returning the real directions. That is an inspection of
one run, not a guarantee. It is the weakest control here.

Four other controls are unguarded in the same sense, and none is load-bearing in any
current claim: the anchored-subspace rank refusal, the removed-energy accounting, the
read-alignment verdict thresholds, and the filler exact token count.

Related, now fixed: the stub model used by the CPU tests at one point lacked a `decode`
method, so a check that reads the top tokens reported every token as an opaque id and
could not fail, in the file whose purpose is proving that controls can fail. The method
is present in this release.

---

## 6. Corrections to numbers stated in earlier write-ups

Every number in the write-ups was re-derived from the raw per-item rows. The following
were wrong and are corrected here. Cite the "Is" column.

| Claim | Was | Is |
|---|---|---|
| Comparison of direction sets | matched on energy removed | not matched. A single activation PC removes 37 percent of the energy, the 48-direction read set removes 8. In absolute margin the PC wins, 4.11 nats against 2.26. Per unit removed the read set wins, by 1.26 times at one direction and 3.7 times at 48. A modest factor, not a privileged set. |
| Items per cell | 72 items | 72 rows from 36 items |
| Fits sharing no pictures | one pair | 8 pairs of 15 |
| Corpus rows | 56,148 | 56,148 after dropping 2,448 of 58,596 that carry no preference |
| Position schemes at 64 or fewer | all exactly 0.0000 with two exceptions | random-64 gives 0.0278, and a boundary scheme spends 64 positions at each end, so it is not a 64 scheme |
| On-label mass floor | 0.9999 | 0.999 |
| Prediction scorecard | 3 held, 4 failed | 3 held, 3 failed, 1 pre-registered as carrying no prediction |
| Models screened | six, five able | five screened, three able |

Two off-target-arm magnitude ranges appear in the documentation history: 0.075 to 0.20
of the fitted length (the range in this README's limitations) and 0.076 to 0.32 over
layers 10 to 27 (a wider measurement over more layers, which also found that at layer
18 the off-target arm delivers the push the real arm delivers at layer 16, where the
real arm does nothing). Under either range the arm is weaker than the arm it controls
and its inertness is uninformative. The random control's damage at depth is measured
as: 36, 45 and 36 rows of 72 off the label set at layer 27, and 25 to 32 rows at layer
24.

---

## 7. Withdrawn readings

These readings appeared in earlier write-ups and are withdrawn. The evidence for each
withdrawal is in the README's "What the attribution tests show" section and in the
shipped artifacts.

* **The layer 18 depth onset.** The 28-layer sweep injects an unnormalised direction
  whose length varies more than tenfold with depth, so the sweep is a dose curve. A
  normalised repeat sweep is outstanding.
* **The sham arm as an inert null.** The sham drives the model to the letter B at 0.981
  and 0.945 under the two legends. Any earlier reading that treats it as inert is
  superseded.
* **"The answer position direction sets the answer letter."** The collapse to a
  constant answer is not specific to that direction: directions from structurally
  different contrasts, including an answer-neutral one at about 2.5 times the strength,
  produce the same collapse, and at one layer of the larger model an off-target control
  collapses the model while the on-target direction does not. The direction reliably
  collapses the answer to a constant choice; it is not evidence that any one direction
  encodes or sets the answer letter.

---

## 9. One stimulus set directory was renamed for anonymity

One 60-pair colour stimulus set is now recorded as `out/sets/collaborator-colour-60`. Its
earlier directory name contained a contributor's personal name, which is not compatible
with anonymous review, so the earlier name is not repeated here.

This is a NAMING CHANGE ONLY. No measurement, result, statistic or other provenance
field was altered. The rename touches four references in `NUMBERS-INDEX.md`, one printed
heading in `tools/_numbers_index_part_b.py`, and the `provenance.argv` and
`provenance.config.setdir` fields of seven `contrastive.json` artifacts under `out/g4b/`
and `out/g4c/`.

The artifact `payload_hash` is computed over the payload alone, not over the provenance
envelope, so every one of the seven artifacts still verifies against its stored hash.
`verify_numbers.py`, `verify_batteries.py` and `tools/provenance_ledger.py` produce the
same output as before the rename, apart from the set name itself where they echo it.

The set directory itself is not shipped in this bundle, so no directory on disk had to be
moved. Section 3 of this file already records that the set contents cannot be checked
from the bundle. That limitation is unchanged by the rename.
