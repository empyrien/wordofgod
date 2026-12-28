# Reproduce the manuscript checks and the new searches

From the repository root, with Python 3.12 and the standard library. Use a **fresh output directory**. This does not call a model or need credentials. The [preparation](../number-readings/prepare.py) preserves source spellings and makes the numerical index. The inventory revision is `c6ce6b98de1e26023a5470980303ed132289d5c9`. The first two steps below download and verify the corresponding public files. To work offline with the same collection, point P at it and omit `--fetch`.

```sh
set -eu
D=research/two-openings
OUT=$(mktemp -d)
P="$OUT/collection"
python3 -B scripts/check_research.py --collection "$P" --fetch
CACHE="$OUT/indexed"
python3 -B research/number-readings/prepare.py "$P" "$CACHE"
mkdir "$OUT/data" "$OUT/decks"
for step in across motion copies exchange scales blocks links available echo handoff
do
  python3 -B "$D/$step.py" "$CACHE" "$OUT/data" "$OUT/decks"
done
for step in exact context
do
  python3 -B "$D/$step.py" "$CACHE" "$OUT/data"
done
cp "$D"/data/*-grades.csv "$D"/data/*-sessions.csv "$OUT/data/"
python3 -B "$D/audit.py" "$CACHE" "$OUT/data" "$OUT/decks"
diff -rq "$D/data" "$OUT/data"
python3 -B "$D/test_study.py"
```

Expect 112 tables, 546 displayed items and 1,092 saved ratings in 168 masked sessions. A clean run gives no differences. The eight small tests include an independent traversal of the eight relevant works from the exported part coordinates. To check positions without the ratings, run the audit with `--positions` before copying the grade files. To display an example locally, search for its ID in the generated files, e.g. `grep '^a57be98b,' "$OUT"/decks/*-all.csv`. Look at `cycles.csv` and `hand-additions.csv` for further steps, `local-readings.csv` for the Book of Names comparison and `local-compare.csv` for the five local selections and their continuous comparison. Keep the prepared corpus and decks local.

## Inputs and judgments

* The **source observations** in [the two openings](witnesses.md) and [the four-work comparison](arabic.md) have scan citations and uncertain readings. The local replay tests a projected word count. It cannot recover handwriting from a database. No manuscripts were silently substituted for the inventory.
* **Grade inputs** are the 22 files ending in `-grades.csv`. A line gives the masked row ID, panel, review session number, grade and SHA-256 of the response line. `*-sessions.csv` records the model label and the SHA-256 of the prompt and trimmed response. The CLI was asked for Opus 5.6 at maximum effort. It warned that the name was unrecognized. The completed responses report `claude-opus-5-6`. Service metadata alone cannot independently identify the serving model.
* The [rubric](../open-passages/continuation.txt) preceded each packet. Both readers had to give a 3 for a row to count as a joint clear reading. They saw the original script, a row identifier and other mixed examples. They saw no method names or English glosses. Openings and longer versions went to separate sessions. Different packet orders within one model do not guarantee independent errors. A reader could recognize a source or notice shared language. The rubric measures intelligibility. It cannot identify a divine source, recover a missing subject or determine the intended interpretation.
* The audit rebuilds each masked packet, checks its hash, IDs, two grades, session coverage, displayed wording and indexed positions, then recomputes overlaps and summary tables. A saved grade remains an observation. Reply hashes require the corresponding private transcript for verification. A fresh panel may disagree. For replication keep the numbered source packets and the [rubric](../open-passages/continuation.txt), hide the key and existing scores, and preserve all incomplete answers, including blanks.
* **Other sessions** are listed in [expert-sessions.csv](data/expert-sessions.csv). Reviews 1649–1650 covered the two openings. 1651–1652 and 1718–1719 suggested designs. 1653–1655, 1698 and 1713–1715 read further copies. 1716–1717 checked the Persian context. 1770–1772 concerned the printed pages (1771 received no usable images). 1829–1833 checked the five passages. These are source notes and proposals, separate from the numerical grades.

## What the files mean

* `*-key.csv` contains the mask assignment. Work word numbers start at one, including headings and detached conjunctions. Lists of positions are inclusive. The local variant entries without indices reproduce from the projected counts in [copies.py](copies.py). Paragraph numbers refer to the pinned transcription. Individual plans record exclusions and which results were already exposed.
* In the Arabic `part1` through `part4` decks, the label `rule` means “assigned numerical path”. The suffix of the group indicates exact (`rule`) or one higher (`match`). [Totals](data/totals.csv) separate them. `order` removes the numeric requirement while retaining the fixed part types and the first later eligible work. The group names uniquely identify starts.
* The [overlap check](../open-passages/overlaps.py) uses the normalized inventory. `longest` includes source reuse, `across` requires spanning a new join, and `unseen` counts adjacent pairs absent from the comparison. An unmatched sequence by itself is weak evidence. [Join table](data/joins.csv) · [Lengths and anchors](data/overlap.csv)
* Computational tests were staged. The first three methods, the two Persian methods and the initial weights were fixed before their output. The crossed Persian tests, full-block ranking, unpaired Arabic study, repeated-answer enumeration and author change came later. Each [plan](echo-plan.md) states what was known for that step. Multiple explorations and overlapping sources rule out a single confirmatory significance claim for this collection.
