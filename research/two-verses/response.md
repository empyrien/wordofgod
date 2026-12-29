# What changed on review

The [external-to-the-test review](independent/review.md) was written by a separate Claude Code session with the plans, two search scripts and score tables, without access to the archive, photographs or this reply. The [second check](independent/check.py) and [broader replay](limits.py) have now run. The earlier figures remain available.

## Keep three questions distinct

| Question for line B | First | Second | Third |
|---|---:|---:|---:|
| Unambiguous best place by the original separation rule? | yes | yes | yes |
| All ten words at no more than 25% edits? | **no**, 13/41 | yes, 9/41 | yes, 9/41 |
| Best whole-word span in the inventory | 1–9, 9/36 | 1–10, 9/41 | 1–9, 8/40 |

The cropped windows omit **انجلت**, one of the anchors of the initial prediction. The first version only reaches the retrieval threshold with that omission. The omission is free in an inventory window search, just as a quotation in the middle of a paragraph need not include the rest of the paragraph. The fixed-line comparison still measures the full wording. Passing one test cannot replace failing another.

The first verse also has an important spelling issue. BB00675's short incipit in the pinned inventory CSV ends العلت, but the word in the prepared full text is والغلت. The first and third rough Princeton transcriptions have والعلت. The scores use the full text throughout. No spelling was changed after the result.

## Where did the extra half-line go?

Examine [f. 6a](https://iiif-cloud.princeton.edu/iiif/2/6e%2F2c%2F20%2F6e2c209281fc4140bd0488902eacd420%2Fintermediate_file/full/1000,/0/default.jpg) below the heading, then [f. 6b](https://iiif-cloud.princeton.edu/iiif/2/fe%2F81%2Ff3%2Ffe81f3dd1efd48759706662bb14f639e%2Fintermediate_file/full/1000,/0/default.jpg). Two [new](independent/line-one.md) [readers](independent/line-two.md) saw just these pictures. The earlier rhyme is at the **right** of a row, with the first part of its verse at the **left** of the preceding row. By f. 6b, row 4, the rhyme falls on the **left**. The change is visible in the layout. One cannot infer an omitted half-verse from an odd count of cells.

There is a useful comparison with [another printed ordering, p. 4](https://katrefm.com/wp-content/uploads/2022/07/Celcelutiye.pdf#page=4). Its line about surrounding lights groups the word وهيبة with what follows. In the manuscript this word appears to end the last left cell on f. 6a. A further unit beginning with فسبحانك appears to begin at the end of the top right cell on f. 6b, continuing with اللهم on the left. The word groups run across cells. The exact position of each metrical break is uncertain. Keep **27 as a physical offset only**, alongside 52 and 68. The figures do not supply a counting rule.

## Could the original search have overlooked other passages?

1. The separate [check](independent/results/report.txt) searched for both inventory lines without requiring whole-word ends or paragraph limits. The closest other record was 24 edits away for A, 23 for B. Both are outside even one third of the corresponding line length. The script's first screen returned [60 warnings](independent/results/completeness.csv) on paragraph boundaries.
2. We replayed the archive against the full word forms, normalized vocabulary IDs and cumulative ends of **each** paragraph. Of 148,700 paragraph slots, 146 in 33 records contain no words. They explain all 33 paragraph-count discrepancies and all 27 reports of a first apparent numbering gap after the empty rows were skipped. Nine of the 23,220 records contain no tokens. All 8,260,110 tokens, including the order of the marked forms, matched. This verifies consistency with the pinned files, not their accuracy as transcriptions.
3. Counting the previously excluded short cell at image 19, row 1, left, adds two poem pairs and two controls. With **494 pairs plus 494 displaced controls**, and every start and end across whole records allowed, [31 windows](expanded/windows.csv) qualify, all nested around the two known places in BB00675. Twelve cross its paragraph boundary. No displaced alternative passes. Direct enumeration and the accelerated calculation agree for every one of 228,228 query/window combinations in the control record. [Recorded counts](expanded/counts.json).

### Reproduce the follow-up

Use the same prepared corpus, the pinned PI collection and an empty output directory. The first command generates a local table containing short source extracts in addition to the four diagnostic files archived here.

```sh
P=research/two-verses
python3 -B "$P/independent/check.py" "$RAW" "$OUT/referee"
c++ -std=c++17 -O3 "$P/scan.cpp" -o "$OUT/scan"
python3 -B "$P/limits.py" "$OUT/scan" "$COLLECTION" "$RAW" "$OUT/replay"
diff -r "$P/expanded" "$OUT/replay"
```

## What can resolve the historical question?

The [collation sheet](collation/collation.tsv) and [inspection plan](collation/dossier.md) are working aids. The pinned metadata places **both** Cambridge shelfmarks under **BB00461**. Its first seven paragraphs contain 206 prepared tokens, the full entry 276. The placement of the instruction relative to the end of this entry is the issue. We have not seen either leaf. A line count is only a locating aid. The confidence labels in the inspection plan are provisional, including its proposals for telling versions apart. A similar manuscript reading might be inherited, and the inventory's historical attributions are separate from identifying the poem.
