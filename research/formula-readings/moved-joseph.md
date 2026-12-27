# Which words move with the question about gates?

**In chapters 40 and 70, six groups of words change position together. All five connections inside each passage already occur in both texts.** Across the 111 chapters of the Báb’s *Qayyúmu’l-Asmá’*, the [fixed rule](moved-joseph-plan.md) found no new join in either reading order. Five consecutive new joins were required before testing for sustained sense.

## What the rule can recognize

In [BB00002 ¶928](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=928&lang=original), the question about separate gates precedes the warning about fire. In INBA 3 the warning comes in typed segment 36 of chapter 40 and the question in segment 40, the last. See the [earlier comparison of the photographs](gates.md).

The [marker check](data/moved-joseph-marker.csv) shows where exact matching fails. The whole 76-word paragraph has no match. The five words starting at word 21 also fail. The inventory separates the questioning hamza, giving **ء ابواب**, where the typed text gives **أأبواب**. The next group, words 26–30, **باب الله الواحد القهار الذي**, survives. It begins a stretch of 30 words, through word 55, which retains its internal order. The six groups in chapter 70 make up one entire 31-word paragraph, [¶1681](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1681&lang=original).

## How much could be tested?

We compared the [Partial Inventory](../partial-inventory/README.md) with the [typed INBA 3](../switches/README.md) chapter by chapter. Only unchanged units unique on both sides were eligible. A unit counted as displaced if no shared sequence retaining the greatest possible number of inventory words kept it. The five-word division attaches any remainder to the last group in its paragraph.

| INBA 3 | Inventory unit | Accepted / offered | Inventory words covered out of 103,013 | Displaced | Longest run | New joins |
|---|---|---:|---:|---:|---:|---:|
| As typed | Paragraph | 1,220 / 2,793 | 34,155 | 1 | 1 | 0 |
| As typed | Group | 16,311 / 19,546 | 85,745 | 22 | 6 | 0 |
| Twelve prior corrections | Paragraph | 1,224 / 2,793 | 34,274 | 2 | 1 | 0 |
| Twelve prior corrections | Group | 16,320 / 19,546 | 85,791 | 23 | 6 | 0 |

Six selections with a retained unit between each pair need at least eleven uninterrupted eligible units. **No chapter offered that much at paragraph scale.** The longest uninterrupted stretch as typed was nine. At group scale every chapter cleared that necessary minimum. Nevertheless, only chapters 40 and 70 had even six displaced groups as typed. The [twelve earlier corrections](../disputed-runs/README.md) completed a third intact block in chapter 30, ¶702. Agreement by normalized letter edits was at least 87.3% per chapter. Even so, 1,570 whole paragraphs and 2,532 groups failed exact matching as typed. The [chapter table](data/moved-joseph.csv) separates short, repeated and overlapping units from these misses. No unit had an ambiguous placement under the optimum rule.

The [group results](data/moved-joseph-shifts.csv) include all five chapters flagged by the [earlier word comparison](../changed-word-reading/second-text.json), chapters 30, 39, 40, 63 and 70. A sixth, chapter 61, illustrates a risk. Compare [¶1380](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1380&lang=original) and [¶1387](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1387&lang=original) with typed segments 20 and 29. The phrase **من بعد ما قد جاءهم** in simplified spelling occurs in full at the earlier site in INBA and at the later site in the inventory. The inventory lacks **قد** at the earlier site and INBA lacks **من** at the later one. Two small local differences can look like a move.

These are transcripts. The [source of BB00002](../changed-word-reading/README.md#a-second-text-of-the-commentary) is uncertain and the two may share ancestry. Neither a direction of change nor authorial intent follows from the alignments. The [empty list of new joins](data/moved-joseph-joins.csv) concerns exact blocks within a chapter. Reworded passages and changes across chapters remain outside the test.

## Repeat

Run [the script](moved_joseph.py) with Python and NumPy from the repository root. Supply the [prepared inventory directory](README.md#replay), the [verified UTF-8 export](../switches/README.md) and an existing output directory. The [tie tests](moved.py), [planted sequence, missing unit and identical copies](moved_check.py) passed before measurement. The INBA parser retains the copyist’s closing note and drops the Word footer. The [prior corrections](../loose-paraphrase/loose.py) were applied only at their matching sites in the second pass.

```sh
python3 -B research/formula-readings/moved_joseph.py "$RAW" "$INBA3_TXT" "$OUT"
```
