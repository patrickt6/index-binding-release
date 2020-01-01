#!/usr/bin/env bash
# Price, and optionally copy, the artifacts this bundle's own provenance ledger names
# but does not contain.
#
#   bash stage_missing_artifacts.sh --dry-run <source-tree>
#   bash stage_missing_artifacts.sh           <source-tree>
#
# <source-tree> is the working tree the runs were produced in. It must contain
# experiment-index-binding/out/... at the paths summary.csv records.
#
# The path list is read out of experiment-index-binding/out/provenance/summary.csv, so
# this script and the ledger cannot drift: whatever the ledger claims is what gets
# priced. Nothing under out/provenance/ is ever written by this script.
#
# It reports four numbers: already in bundle, found at source, NOT FOUND, and bytes to
# add. --dry-run stops there. Without it, the files found at source are copied in.
#
# WARNING, and it is not hypothetical. Do NOT "fix" a missing artifact by running
# tools/provenance_ledger.py inside this bundle to make the ledger match what is here.
# A missing artifact is skipped rather than failing, both CSVs are rewritten from what
# remains, and the exit code stays 0. Tested: it turned a 1753-line ledger.csv and a
# 193-line summary.csv into two empty files and reported success. Regenerate in a copy
# and diff against the committed CSVs first.

set -euo pipefail

DRY=0
if [ "${1:-}" = "--dry-run" ]; then DRY=1; shift; fi
SRC="${1:-}"
if [ -z "$SRC" ] || [ ! -d "$SRC" ]; then
    echo "usage: bash stage_missing_artifacts.sh [--dry-run] <source-tree>" >&2
    exit 2
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
SUMMARY="$HERE/experiment-index-binding/out/provenance/summary.csv"
if [ ! -s "$SUMMARY" ]; then
    echo "no summary.csv at $SUMMARY, or it is empty; refusing to guess a path list" >&2
    exit 2
fi

col=$(head -1 "$SUMMARY" | tr ',' '\n' | grep -n '^artifact_path$' | cut -d: -f1)
if [ -z "$col" ]; then
    echo "summary.csv has no artifact_path column" >&2
    exit 2
fi

have=0; found=0; missing=0; bytes=0
declare -a TO_COPY=()

while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    dst="$HERE/experiment-index-binding/$rel"
    if [ -f "$dst" ]; then
        have=$((have + 1))
        continue
    fi
    srcf="$SRC/experiment-index-binding/$rel"
    if [ -f "$srcf" ]; then
        found=$((found + 1))
        bytes=$((bytes + $(wc -c < "$srcf")))
        TO_COPY+=("$rel")
    else
        missing=$((missing + 1))
        echo "  NOT FOUND: $rel"
    fi
done < <(tail -n +2 "$SUMMARY" | cut -d',' -f"$col" | sort -u)

echo "already in bundle : $have"
echo "found at source   : $found"
echo "NOT FOUND         : $missing"
echo "bytes to add      : $bytes"

if [ "$DRY" -eq 1 ]; then
    echo "(dry run, nothing copied)"
    exit 0
fi

for rel in "${TO_COPY[@]:-}"; do
    [ -n "$rel" ] || continue
    dst="$HERE/experiment-index-binding/$rel"
    mkdir -p "$(dirname "$dst")"
    cp "$SRC/experiment-index-binding/$rel" "$dst"
done
echo "copied ${#TO_COPY[@]} artifacts"
echo "NOTE: copied artifacts carry the source machine's provenance block. Redact"
echo "hardware.executable, hardware.device_name, hardware.platform, git.commit,"
echo "git.dirty and written_utc before this bundle is published anywhere."
