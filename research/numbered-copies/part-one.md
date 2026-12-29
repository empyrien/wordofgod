# Do the margin numbers point to the same passages?

Look for **647** on [p. 19](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=22) and [p. 78](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=81) of INBA 84. It sits at the right edge beside an address to Abu’l-Qásim. The same passage opens near the foot of [p. 143](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=146) under 647. The text comparison identifies the passage in all three places without using the margin numbers.

**The order holds more consistently than the numbers.** All 73 blocks matched across three stretches occur in the same relative order. Of 21 clear marginal labels with a qualifying text match, 20 agree with the later numbering. The one discrepancy defeats the [prediction of complete agreement](part-one-plan.md). Only one of the 21 tests comes from pp. 1–57, the 647 just illustrated. The other twenty come from pp. 58–117.

## Where the margin skips a number

On [p. 91](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=94) the upper left label reads 663 and the lower one reads 665. Compare the texts on [pp. 160–161](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=163).

| Opening in the earlier copy | Margin | Number by the matching text | Letter similarity |
|---|---:|---:|---:|
| p. 91, top | 663 | 663 | 95.5% |
| p. 91, lower down | 665 | 664 | 96.5% |
| [p. 92](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=95), after the continuation | No number recorded | [665](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=164) | 98.4% |

The lower passage on p. 91 is in Arabic. The next is a Persian address. Both are present, in sequence. The margin appears one place ahead here. The photographs leave open who added the label and when.

[All the numeral readings](data/part-one-numbers.csv) include four uncertain ones. On p. 7 the survey read 628? beside the text matching 628. On [p. 80](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=83) the apparent 641? stands beside the text matching 649. Two partial readings of 65? on [p. 82](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=85) match texts 652 and 653. We leave the digits as read. None of seven numbers **inside headings or separators** equals the matched later number. For instance, both copies have 669 at an opening matching 619. We cannot assign every numeral the same function.

## Two clear labels without qualifying matches

These [additional checks](data/part-one-cuts.csv) explore how the typed boundaries affect the result. Neither changes the score.

* **685.** On [p. 107](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=110) the survey separated a seal inscription from the short passage immediately after it. The later inventory groups the corresponding material on [p. 179](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=182). Comparing the first block alone gives 58.1% similarity. Taking both together gives 93.5%.
* **696.** A numbered marginal addition on [p. 115](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=118) appears in the following block in the transcription. The first comparison omits it. Placing its 21 typed words at the reference mark before word 20728 raises agreement with [p. 187](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=190) from 82.4% to 86.6%. The reference mark fixes the insertion point used for this check.

## Comparing order without using the numbers

The [earlier census](README.md) had already shown that many matches occurred in order. A separate reader surveyed every page of Part I for cuts and numbers without consulting those matches. This study uses that reader’s [observations](data/part-one-readings.csv) and adapts their [boundary script](part_one_boundaries.py). The new test concerned the labels. The order counts describe material already examined.

| Stretch | Pages | Blocks | What counts as a block |
|---|---|---:|---|
| 1 | 1–57 | 87 | 78 possible Tablets, six seal blocks and three [associated passages](three.md) |
| 2 | 58–117 | 90 | 79 possible Tablets, seven seal blocks, the three associated passages and a final fragment |
| 3 | 119–237 | 117 | 114 numbered positions and three extra blocks in the [earlier inventory](boundaries.csv) |

The [comparison](part_one.py) uses whole bodies with spaces removed. Each side needs 80 letters. Similarity is one minus the minimum number of letter edits divided by the longer length. Each insertion, deletion or substitution costs one edit. Each body must be the other’s best match with at least 85% similarity and a lead of at least five percentage points over every rival on each side. The [candidate table](data/part-one-links.csv) shows up to two scores at or above 80% for each body. Scores below that cannot change a decision. Similar copies of 634 and 646 compete too closely to assign by this rule. The [three passages under 679](three.md) also fall outside the three-way comparison because the later inventory groups them.

| Stretches | Shared blocks | Joins in the same direction after restricting to shared blocks | Adjacent in both full lists |
|---|---:|---:|---:|
| 1 and 2 | 78 | 77 of 77 | 70 |
| 1 and 3 | 75 | 74 of 74 | 64 |
| 2 and 3 | 78 | 77 of 77 | 71 |
| All three, requiring all three pairwise matches | 73 | 72 of 72 | 62 |

The [three-way table](data/part-one-triples.csv) records the distance in positions from the previous match in each stretch. At ten joins at least one intervening block falls outside the comparison. [Restricting the matches](data/part-one-order.csv) to possible Tablets with two secure boundaries in Part I leaves 51 three-way matches, still with no inversion. The later inventory uses a different grading system and receives no further filter.

The labels can often serve as cross-references. The sequence alone cannot tell us which copy came first, whether someone added the labels after comparing copies, or what order the author intended. A common exemplar could account for the agreement.

## Reading and reproducing the tables

In the [boundary table](data/part-one-boundaries.csv), A marks a clear cut, B an uncertain division or typed location, and C a tentative division. Both C openings, on pp. 22 and 51, may continue the previous text. Physical pages correct the transcription’s missing page prefixes on 61, 67, 79 and 111 without moving any words. Body offsets count from zero and exclude the end. Two embedded notes at offsets 1161–1162 and 20833–20853 are excluded. Other uncertain cuts and discrepancies remain visible in the notes. Pages in the number table locate the heading start, so the 654 on p. 84 belongs to an entry beginning on p. 83. The repeated 678 at the page turn counts once.

Use the [Afnan Library photographs](https://afnanlibrary.org/inba-volume-84/) and [typed companion](https://www.datocms-assets.com/74307/1662999641-inba_typed-bwc-084.doc) to check the readings. To reproduce the numerical results, set `SCAN` as in the [census instructions](README.md#reproduce-the-tables) and run from the repository root.

```bash
set -eu
D=research/numbered-copies
P="$SCAN/prep"
OUT=$(mktemp -d)
DOC=$(awk -F '\t' '$1 == "84" {print $2}' "$SCAN/manifest.tsv")
python3 -B "$D/part_one_boundaries.py" --docx "$DOC" --coordinates "$P/coordinates.tsv" --output "$OUT/part-one-boundaries.csv"
python3 -B "$D/part_one.py" "$P" "$OUT"
for f in boundaries links numbers order triples cuts
do
    cmp "$OUT/part-one-$f.csv" "$D/data/part-one-$f.csv"
done
```
