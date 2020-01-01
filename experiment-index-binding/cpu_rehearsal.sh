#!/usr/bin/env bash
#
# The full run sequence, rehearsed on CPU against the stub backend.
#
# It runs the documented commands with --stub added and the item counts cut down, so a
# path error, a flag typo or a shape bug surfaces here rather than twenty minutes into a
# real run. NOTHING IT WRITES IS EVIDENCE: every artifact it produces is stamped
# model_id STUB-random-init.
#
# Usage, from this directory:
#   bash cpu_rehearsal.sh
#
# Environment overrides:
#   PY        interpreter to use (default: python on PATH). CPU only and stub backed,
#             so no GPU environment is needed.
#   OUT       output directory (default: out-cputest).
#   MANIFEST  stimulus manifest for the Part C step. When unset that step is skipped.
set -eu

PY="${PY:-python}"
OUT="${OUT:-out-cputest}"
MANIFEST="${MANIFEST:-}"

rm -rf "$OUT"

echo "== 0. unit tests, including the control-failure tests"
"$PY" -m pytest tests/ -q

echo "== 1. stimulus sets"
"$PY" -m idxbind.stimuli --out "$OUT/sets/distinct-24"  --n 24 --seed 20260816 --mode distinct           >/dev/null
"$PY" -m idxbind.stimuli --out "$OUT/sets/icb-16"       --n 16 --seed 20260817 --mode identical_byte     >/dev/null
"$PY" -m idxbind.stimuli --out "$OUT/sets/icn-16"       --n 16 --seed 20260818 --mode identical_nuisance >/dev/null
"$PY" -m idxbind.stimuli --out "$OUT/sets/three-12"     --n 12 --seed 20260819 --mode three_distinct     >/dev/null

echo "== 2. Part A, 12-item sample into its OWN directory"
"$PY" run_part_a.py --set "$OUT/sets/distinct-24" --outdir "$OUT/partA/sample12" --limit 12 --stub >/dev/null
echo "== 2b. Part A, full"
"$PY" run_part_a.py --set "$OUT/sets/distinct-24" --outdir "$OUT/partA/full" --stub >/dev/null

echo "== 3. Part B stage 1"
"$PY" run_part_b.py --set "$OUT/sets/distinct-24" --outdir "$OUT/partB/s1" \
    --stage 1 --layers 0,1,2,3 --alphas 0.5,1.0,2.0 --limit-test 6 --stub >/dev/null
"$PY" analyse.py "$OUT/partB/s1/part_b.json" --out "$OUT/partB/s1/stage1.json" --select-stage2 >/dev/null

echo "== 4. Part B stage 2, transferring the stage-1 delta"
"$PY" run_part_b.py --set "$OUT/sets/distinct-24" --outdir "$OUT/partB/s2" \
    --stage 2 --layers 0,2 --alphas 1.0,2.0 --limit-test 6 \
    --filler-k 0,8 --filler-pre-k 8 --delta-in "$OUT/partB/s1/delta.pt" --stub >/dev/null
"$PY" analyse.py "$OUT/partB/s1/part_b.json" --merge "$OUT/partB/s2/part_b.json" \
    --out "$OUT/partB/s1/analysis.json" --select-stage2 >/dev/null

echo "== 5. identical-content condition, byte identical and nuisance"
"$PY" run_part_b.py --set "$OUT/sets/icb-16" --outdir "$OUT/partB/icb" \
    --stage 1 --layers 0,2 --alphas 1.0,2.0 --question ambiguous --limit-test 4 --stub >/dev/null
"$PY" analyse.py "$OUT/partB/icb/part_b.json" >/dev/null
"$PY" run_part_b.py --set "$OUT/sets/icn-16" --outdir "$OUT/partB/icn" \
    --stage 1 --layers 0,2 --alphas 1.0,2.0 --question ambiguous --limit-test 4 --stub >/dev/null
"$PY" analyse.py "$OUT/partB/icn/part_b.json" >/dev/null

if [ -n "$MANIFEST" ]; then
    echo "== 6. Part C, the dissociation, on the stimulus manifest"
    "$PY" run_part_c.py --manifest "$MANIFEST" --delta "$OUT/partB/s1/delta.pt" \
        --outdir "$OUT/partC/sample6" --layers 0,2 --alphas 1.0 --limit 6 --stub >/dev/null
else
    echo "== 6. Part C skipped: set MANIFEST to a stimulus manifest to include it"
fi

echo "== 7. Part D, optional three-image arm"
"$PY" run_part_d.py --set "$OUT/sets/three-12" --outdir "$OUT/partD/t1" \
    --layers 0,2 --alphas 0.5,1.0 --limit-test 3 --limit-fit 3 --stub >/dev/null

echo "== 8. the overwrite guard must refuse"
if "$PY" run_part_a.py --set "$OUT/sets/distinct-24" --outdir "$OUT/partA/full" --stub >/dev/null 2>&1; then
    echo "FAIL: the overwrite guard did not refuse"; exit 1
else
    echo "ok, refused"
fi

echo "== 9. verify every number"
set -- \
    "$OUT/partA/sample12/part_a.json" \
    "$OUT/partA/full/part_a.json" \
    "$OUT/partB/s1/part_b.json" \
    "$OUT/partB/s1/analysis.json" \
    "$OUT/partB/s1/stage1.json" \
    "$OUT/partD/t1/part_d.json"
if [ -n "$MANIFEST" ]; then
    set -- "$@" "$OUT/partC/sample6/part_c.json"
fi
"$PY" verify_numbers.py "$@"

echo
echo "CPU rehearsal complete. Every artifact above is a STUB artifact and is evidence of nothing."
