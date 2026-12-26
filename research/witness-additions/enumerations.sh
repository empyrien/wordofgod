#!/usr/bin/env bash
# Verification after the main scan. From the repository root, run with
# RAW, the output directory printed by replay.sh, and EXTRA containing typed60.doc{x}.
set -euo pipefail
umask 077
DIR=research/witness-additions
SCRATCH=$(mktemp -d)
REPORT=$SCRATCH/numbered
python3 -B "$DIR/ordinals.py" "$1" "$SCRATCH/scope" "$REPORT"
python3 -B "$DIR/read_lists.py" "$2" "$1" "$3" "$REPORT"
python3 -B "$DIR/river_words.py" "$1" "$REPORT" "$SCRATCH/private"
python3 -B "$DIR/reads_check.py" "$REPORT"
python3 -B - "$DIR/numbered" "$REPORT" <<'PY'
import gzip, sys
from pathlib import Path
expected, actual = map(Path, sys.argv[1:])
files = lambda root: {p.name for p in root.glob('*') if p.is_file()}
if files(expected) != files(actual):
    raise SystemExit(f'Output file list differs: {files(expected) ^ files(actual)}')
for name in sorted(files(actual)):
    read = (lambda f: gzip.decompress(f.read_bytes())) if name.endswith('.gz') else Path.read_bytes
    if read(expected/name) != read(actual/name):
        raise SystemExit(f'Output file differs: {name}')
PY
echo "Number and river outputs match. Review the private notes in $SCRATCH/private."
