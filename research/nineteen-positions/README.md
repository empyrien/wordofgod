# What the nineteen numbers predict about the ink

[Forecast made before comparing these pages](https://github.com/empyrien/wordofgod/blob/4953f63603826e8d61df19dd11339c0418cfd3d5/research/nineteen-positions/plan.md) · [See the pages and line numbers](pages.md) · [Check every position](readings.csv) · [Other numbered lists](lists.md)

In the [Báb’s *Panj Sha’n*, ¶1422](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1422&lang=original), the first figure is assigned alif, worth 1. The second is assigned bāʾ, worth 2. After the tenth, each figure takes **two** letters, units first and ten second. For instance, jīm followed by yāʾ gives 3 + 10 = 13. Use the value of the letter named. Adding up the letters of the word *jīm* would answer a different question.

The inventory follows this pattern in 16 of 19 places. The other three can each be reconciled with it by changing the pointing on the first letter. We wrote down the three readings before comparing this sequence in the photographs. The numerical pattern and the surrounding work were already familiar.

| Figure | Starting inventory | Forecast | Princeton 2, first | Princeton 3, first |
|---:|---|---|---|---|
| 12 | ي + ي = 20 | ب + ي = 12 | ب | ب |
| 17 | ر + ي = 210 | ز + ي = 17 | ز | ز |
| 18 | خ + ي = 610 | ح + ي = 18 | ح | ح |

**The first letters all appear as expected in both Princeton copies.** The complete pairs are a harder test. One copy has a single point where we expected yāʾ in every second position. The mark could reflect the hand’s convention. In a third manuscript the list skips straight from 17 to 19. The typesetting of that manuscript gives all nineteen assignments.

| Source | First letters at 12, 17, 18 | Whole targets | Whole other 16 |
|---|---|---|---|
| Inventory | 0/3 | 0/3 | 16 |
| Printed p. 408 | 2, one unclear | 2, one unclear | 16 |
| JAPA, BKW 12 and BKW 19, each | 1/3 | 1/3 | 16 |
| INBA 64, typeset | 3/3 | 3/3 | 16 |
| INBA 64, photograph | 2, one absent | 2, one absent | 15, one unclear |
| Princeton 2 | 3/3 | 3/3 | 10, four different and two unclear |
| Princeton 3 | 3/3 | 0/3 under strict pointing | 9, seven different |

These are counts under a stated reading of the marks. They give no meaningful probability of authorial intention. A regular series was already in print, and copies and editions can depend on one another. An absent assignment stays outside the denominator for scorable readings.

## Does this tell us which figures to read?

The [four runs](../seven-meets-eight/README.md) start at 1, 2, 4 and 8. In this list those positions bear the very letters **ا ب د ح** that recur in [the Báb’s description of doubling](../from-alif-to-ha/README.md). All four positions were already unambiguous in the inventory. Correcting the other three positions cannot strengthen the evidence for selecting the four. The paragraph supplies a label for **every** position.

A search over 12,312 available originals found a complete numbered series in the Báb’s commentary on *al-ʿAṣr*. There the numbers select successive letters of an explicitly identified passage. Another passage assigns the values 3 through 9 to the same letters as the table. [Neither supplies a second full set of instructions for these nineteen figures](lists.md). We have a useful way to check readings within this work. We still lack an instruction that selects and orders words from another text.

## Reproduction

Use Python 3.12 with the [pinned inventory](../partial-inventory/README.md). The first command derives the inventory readings and checks all 171 entries and [totals](totals.csv) against the editorial readings in [collate.py](collate.py). Manual interpretation of the photographs remains open to independent review. The second reproduces the comparative search.

```sh
python3 -B collate.py /path/to/PI_browser/data/collection
python3 -B verify_lists.py /path/to/PI_browser/data/collection
```
