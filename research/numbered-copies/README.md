# How many different texts are in INBA 84?

The most puzzling of 117 entries turned out to have an explanation in its own heading. **Number 679 brings together three passages that the catalogue lists separately.** A Persian note says they were on one yellow leaf. [Read the note and compare the three copies](three.md).

The [original question](plan.md) was whether this collection could supply 100 independent pieces for another test of [names at paragraph endings](../names-in-speech/closing-plan.md). Only nine entries even reached review. Eight closely resemble individual catalogue records and the ninth is 679. We stopped before testing the endings. This result says nothing about how often the proposed pattern occurs in unseen material.

[Compare the 73 shared passages and the margin numbers](part-one.md) · [Check where the testimony stops](third-context.md)

## Counting entries and copies

The [page inventory](boundaries.csv) covers pp. 119–237 of [INBA 84](https://afnanlibrary.org/inba-volume-84/). It separates 114 positions in the sequence 615–728 and three extra blocks labelled 681a, 728a and 728b. A position can contain a seal, a repeated text or several passages. Even the numerals can repeat. The margin at position 706 appears to read 705 again. The notes distinguish photographic checks from readings of the typed companion.

The 117 body extracts have 19,151 transcription words after removing headings where possible. The [comparison table](data/inventory.csv) counts an entry once per search even if two matches qualify.

| Where the script looked | Entries with a substantial match |
|---|---:|
| Partial Inventory (PI), all three series | 103 |
| Other 52 typed volumes | 13 |
| INBA 84, pp. 1–57 | 69 |
| INBA 84, pp. 58–117 | 78 |
| Another entry on pp. 119–237 | 2 |

The last two entries are **634 and 646**, which match each other and BH03647. Conversely, positions 672 and 688 each have two substantial PI matches. Counting catalogue identifiers or numbered positions alone can miscount the material in either direction.

For the first and second stretches, respectively, 68 and 75 entries have just one substantial match among the retained candidates. Sixty-three do so in both. For each stretch, take consecutive rows in the page inventory with one such match apiece. The matched words fall in ascending order for **54 of 54** pairs in the first stretch and **68 of 68** in the second. These counts measure relative order. An intervening insertion would still pass. Gaps in detection give no proof of omission, and the three stretches may descend from the same exemplar.

## Checking what looked new

[The letter search](census.py) ignores spaces and counts each covered letter once. A substantial match needs at least 80 letters covered by exact runs of 25 or more letters, plus either 80% coverage at that length or 60% by runs of at least 40. The script looks within a window up to twice the query length, keeps up to two candidates per source class and [reports longer runs and edit distances](data/alignments.csv). Similarity is one minus the fewest edits needed to match a substring, divided by query length. It measures a different property from exact coverage.

Of 105 bodies with at least 60 words, nine lacked a substantial PI match or had a gap of at least 60 whole words outside all PI matches of 25 letters. Eight score 93.64–97.02% by letter similarity to their best PI candidate. Across all nine, the longest uncovered PI gap is 18 words. The [word search](data/word-checks.csv) found an exact 21-word PI run only for 728b. Only 712 and 728b had a 30-word window within four edits of a PI passage. Word splitting varies enough to make an exact word search alone misleading.

## Reproduce the tables

Follow the [53-volume replay](../witness-additions/README.md#replay) from the repository root. Set `SCAN` to the private comparison directory it prints. Run the following in Bash with Python 3.10 or later. The first check regenerates the word offsets from the recorded paragraph choices. It cannot verify the readings of the handwriting.

```bash
set -eu
D=research/numbered-copies
P="$SCAN/prep"
OUT=$(mktemp -d)
DOC=$(awk -F '\t' '$1 == "84" {print $2}' "$SCAN/manifest.tsv")
python3 -B "$D/boundaries84.py" --docx "$DOC" --coordinates "$P/coordinates.tsv" --output "$OUT/boundaries.csv"
cmp "$OUT/boundaries.csv" "$D/boundaries.csv"
python3 -B "$D/census.py" "$P" "$OUT"
python3 -B "$D/wordcheck.py" "$P" "$OUT"
for f in inventory alignments word-checks three
do
    cmp "$OUT/$f.csv" "$D/data/$f.csv"
done
```

Offsets start at zero and exclude the end position. In the inventory, `*_strong` counts qualifying retained candidates. For the pair counts above, read successive rows with both values equal to 1 and compare the two `*_anchor` offsets. The `pi_coverage` and `all_coverage` columns combine all 25-letter matches from PI alone and from PI plus the other volumes, respectively. Neither includes earlier copies in volume 84.
