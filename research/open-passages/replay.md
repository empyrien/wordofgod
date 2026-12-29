# Replaying the four reading tests

From the repository root with Python 3.12 and a clean working directory for local text. The scripts require no model or credentials to reproduce selections and total the saved grades. The [inventory pin](../partial-inventory/snapshot.json) is `c6ce6b98de1e26023a5470980303ed132289d5c9`. Set P to the corresponding PI_browser data/collection directory if already available. Otherwise download the required files using the repository checker.

```sh
set -eu
V=$(mktemp -d)
D=research/open-passages
P="$V/collection"
python3 -B scripts/check_research.py --collection "$P" --fetch
RAW="$V/indexed"
O="$V/output"
mkdir "$O"
python3 -B research/number-readings/prepare.py "$P" "$RAW"
python3 -B "$D/strips.py" "$RAW" "$O" "$V/cadence"
python3 -B "$D/persian.py" "$RAW" "$O" "$V/ra"
python3 -B "$D/actions.py" "$RAW" "$O" "$V/ar"
python3 -B "$D/contexts.py" "$V/ar" "$O"
python3 -B "$D/chains.py" "$RAW" "$O" "$V/ar"
python3 -B "$D/repeated.py" "$RAW" "$O" "$V/cross"
python3 -B "$D/spacing.py" "$RAW" "$O" "$V/space"
python3 -B "$D/overlaps.py" "$RAW" "$O"
python3 -B "$D/conjunction.py" "$RAW" "$O"
python3 -B "$D/continuity.py" "$RAW" "$O" "$V/prose"
cp "$D"/data/*-grades.csv "$O/"
python3 -B "$D/audit.py" "$O"
for f in "$O"/*.csv
do
  cmp "$f" "$D/data/$(basename "$f")"
done
```

To check totals and basic invariants alone, run `python3 -B research/open-passages/audit.py research/open-passages/data` and check for a clean diff. This regenerates the four summary files. All coordinates in CSV files start at one. Word numbers count the retained tokens of a record across paragraph breaks. A work's paragraph numbers refer to the pinned transcript. A record may include headings, more than one voice or more than one language. The inherited family grouping limits duplicates but cannot establish independent authorship.

## How to read the evidence

* Each `*-key.csv` identifies the exact ordered source positions, masked ID, review packet, condition and text digest. To read a whole result, look up its ID in the corresponding `*-all.csv` inside the **local** cadence, ra, cross, space or prose directory. Keep those directories and the original texts out of Git. The public files carry short illustrations and reconstruction instructions.
* `open → next` is five words in nineteen, `persian → extra` is the Persian clause exchange, `bridge → full` is jumping to a repeated word, and `spacing → extended` is the single spacing sensitivity check. Each longer item includes its opening. The separate `continuity` set is a follow-up to `extra`, with the same six-clause selections under new IDs beside continuous original prose. The two readings of a case use different sessions of the same model. `*-grades.csv` gives the scores and hashes of individual responses. `*-sessions.csv` gives the run number, model as reported, outcome and hashes of the prompt and stripped reply. Hashes are SHA-256 of UTF-8 strings. They identify the run, without making judgments reproducible by a new model.
* `action-project.csv` and `action-opus.csv` are frozen annotation inputs for [chains.py](chains.py). [contexts.py](contexts.py) reconstructs the shuffled sites. Project exclusions marked N, Neg, S, Q or U indicate nominal, negative, separate subject, recognized quotation or uncertain. [Tag instructions](tag.txt). The action proposal and Persian proposal are logged in [proposals.csv](data/proposals.csv) in that order. These annotations, grades, receipts and proposals are outside the machine-generated comparison.
* [grade-totals.csv](data/grade-totals.csv) gives both panels separately, both at 3, both at 2 or better, and any exact agreement. [continued.csv](data/continued.csv) checks all four grades. [compared.csv](data/compared.csv) compares the lower of the two grades within a group. Groups can denote the same positions, the same work, or just corresponding ranks in separate samples. In particular, positions 18, 19 and 20 often use **different works**. The rows do not establish exchangeability or a probability of discovery.
* [overlap.csv](data/overlap.csv) reports the longest contiguous normalized match anywhere in the three collections and the longest across a cut. [joins.csv](data/joins.csv) keeps an example per boundary. Counts represent tokens in this preparation. A match across a jump onto a repeated word is partly guaranteed. A missing match need not mean a new thought.

## Independent reading

Use fresh sessions or fluent human readers. Hide keys, work IDs, conditions, order in the source and these results. Send one shuffled packet per session with [opening instructions](reader.txt), [Persian instructions](persian-reader.txt) or [continuation instructions](continuation.txt). For the spacing check use the opening and continuation instructions. Keep the ratings before looking up any original. Two sessions of one model can share an error. A model can also recognize a text despite masking. A reviewer should translate disputed joins literally, including subject shifts. Do not fill a missing referent from the omitted text.

The CLI was asked for `claude-opus-5-6` at maximum effort. It warned that the model name was unrecognized locally. Calls are attributed according to the returned model usage field. Backend identity was not independently verified. One continuation call (1601) ended after two complete rows and part of a third. Those two decisions stand. Only the six outstanding rows went to 1610. Persian opening run 1590 reached the output limit without returning grades. The twelve rows went to 1633–1636 in four groups of three with the same instructions. The plan, actual blind material and retrospective source checks have different evidential status.
