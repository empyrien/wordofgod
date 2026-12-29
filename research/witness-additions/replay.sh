#!/usr/bin/env bash
# From repository root. No network or edits to source data.
set -euo pipefail
umask 077
if [ "$#" -ne 6 ]; then
    echo 'Usage: bash research/witness-additions/replay.sh BASE NEW RAW DOCS MORE EXTRA' >&2
    exit 2
fi
BASE=$1
NEW=$2
RAW=$3
DOCS=$4
MORE=$5
EXTRA=$6
XHTML="$EXTRA/abjad-hw-ar.xhtml"
D=research/witness-additions
O=$(mktemp -d)
echo "Writing private comparisons to $O"
python3 -B - "$D" "$XHTML" <<'PY'
import csv, hashlib, sys
from pathlib import Path
base, src = map(Path, sys.argv[1:])
row = next(csv.DictReader((base/'frames.csv').open()))
assert row['source']=='Standard' and row['sha256']==hashlib.sha256(src.read_bytes()).hexdigest()
PY

c++ -O3 -std=c++17 "$D/bridge.cpp" -o "$O/bridge"
python3 -B "$D/fixture.py" "$O/bridge"
python3 -B "$D/inputs.py" "$DOCS" "$MORE" "$EXTRA" "$O/manifest.tsv"
python3 -B "$D/prepare.py" research "$RAW" "$O/manifest.tsv" "$O/prep"
"$O/bridge" "$O/prep/records.tsv" "$O/prep/witnesses.tsv" "$O/leads.tsv"
python3 -B "$D/reject.py" "$O/prep" "$O/leads.tsv" "$O/reductions"
python3 -B "$D/novelty.py" "$O/prep/records.tsv" "$O/prep/witnesses.tsv" "$O/reductions/eligible.tsv" "$O/review.tsv"
python3 -B "$D/gather_sites.py" "$O" "$O/audit" "$O/sites.txt"
python3 -B "$D/editions.py" "$BASE" "$NEW" "$RAW" "$O" "$O/audit" "$O/checks.txt"
python3 -B "$D/alif.py" "$RAW" "$O/number" "$O/numbers.txt"
python3 -B "$D/hamd.py" "$O" "$RAW" "$O/number/seams.csv"
python3 -B "$D/packet.py" "$RAW" "$O" "$O/packet"
python3 -B "$D/covenant.py" "$RAW" "$O" "$O/packet/covenant.csv"
python3 -B "$D/cuts.py" "$O" "$RAW" "$O/number/cuts.csv"
python3 -B "$D/limits.py" "$O" "$RAW" "$O/number/limits.csv"
python3 -B "$D/endings.py" "$O" "$BASE" "$NEW" "$RAW" "$O/endings" "$O/endings.txt"
python3 -B "$D/neighborhoods.py" "$O/endings"
python3 -B "$D/hidden.py" "$O" "$RAW" "$O/hidden" "$O/hidden.txt"
python3 -B "$D/concordance.py" "$O/hidden"
python3 -B "$D/parts.py" "$O" "$RAW" "$O/hidden"
python3 -B "$D/titles.py" "$RAW" "$XHTML" "$O/hidden" "$O/titles.txt"
python3 -B "$D/weights.py" "$XHTML" "$O/hidden"
python3 -B "$D/neighbors.py" "$XHTML" "$O/hidden"
python3 -B "$D/strands.py" "$RAW" "$XHTML" "$O/hidden" "$O/strands.txt"
python3 -B "$D/fluency.py" "$RAW" "$XHTML" "$O/hidden" "$O/fluent.txt"
python3 -B "$D/twice.py" "$O" "$RAW" "$DOCS" "$O/single" "$O/recheck"
python3 -B "$D/persian.py" "$O/hidden" "$O/single"
python3 -B "$D/four.py" "$RAW" "$XHTML" "$O/hidden"
python3 -B "$D/boundaries.py" "$O/recheck" "$RAW" "$XHTML" "$O/hidden" "$O/edge-notes.txt"

python3 -B "$D/counsel.py" "$RAW" "$O" "$O/counsel"
python3 -B "$D/retained.py" "$RAW" "$O" "$XHTML" "$O/hidden" "$O/packet" "$O/counsel"

python3 -B "$D/poems.py" "$RAW" "$O" "$EXTRA" "$O/poems"
python3 -B "$D/twins.py" "$O" "$BASE" "$NEW" "$O/twins"
c++ -O3 -std=c++17 "$D/within.cpp" -o "$O/within"
python3 -B "$D/refrains.py" "$O" "$O/refrains" "$O/interval-notes.txt" "$O/within"
python3 -B "$D/short_refrains.py" "$O/prep" "$O/shorter" "$O/shorter.txt" "$O/within"
python3 -B "$D/gapcheck.py" "$O/interval-notes.txt" "$DOCS" "$EXTRA" "$O/refrains"
python3 -B "$D/copyweights.py" "$O" "$O/refrains" "$O/copyweights"
python3 -B "$D/variants.py" "$O" "$O/copyweights" "$O/variants"
python3 -B "$D/dervish.py" "$RAW" "$O" "$O/daystar"
python3 -B "$D/daycheck.py" "$RAW" "$O/daystar"
for part in number packet endings hidden single counsel poems twins refrains shorter variants daystar; do
    diff -rq "$D/$part" "$O/$part"
done
for part in audit copyweights; do
python3 -B - "$D/$part" "$O/$part" <<'PY'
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
done
echo 'All generated directories match. Image judgments are inputs.'
