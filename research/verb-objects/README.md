# Could one number pick the object that a verb needs?

Two commands, “drink” and “open,” can be completed with “water” and “a door.” They can also be completed the wrong way around. A test that detects only nouns would miss the difference. Claude Code suggested [exchanging the two objects](design.md) to see if a numerical rule selects the one each verb actually needs.

**We could not run a reliable version of that test on successive paragraphs.** The best-supported number in the final third of the material supplied 44 usable comparisons. We had set a minimum of 144. The largest number of works furnishing a four-pair reading for any one number was five. We needed sixty. We stopped before the first semantic score. No inference about intelligibility is possible from these counts.

## Why so few examples?

For each number, find the first listed verb in a work. Search the following paragraphs of the same language for the first eligible word that comes just after this number. Start again beyond that paragraph. Put the assignments in pairs, without using any assignment twice. The two verbs must belong to different classes and the two candidate words must differ. If any of the four possible verb–object combinations occurs within five positions anywhere in a paragraph of the collection, leave the exchange out. Otherwise an existing expression might do the work.

| Confirm sample | Candidate exchanges | Same verb class | Then same object | Familiar pairing | Left | Separate works contributing | Works with two consecutive usable exchanges |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6, most usable exchanges | 384 | 87 | 3 | 250 | **44** | 27 | 3 |
| 90, most before exclusions | 460 | 94 | 6 | 337 | 23 | 11 | 4 |
| 37, most works for a longer reading | 115 | 26 | 6 | 62 | 21 | 11 | **5** |

The first two rows show why simply increasing the number of possible pairings is insufficient. The exclusion also removes many perfectly good ordinary combinations. Even dispensing with **all** these exclusions, no single number would have furnished four consecutive assignments in sixty works. The maximum was 47. Separately, no number in Bahá’u’lláh's works alone supplied more than 15 usable exchanges in Confirm. Its maximum for four-pair readings after exclusions was one work.

| Number | Usable exchanges, Choose | Usable exchanges, Confirm | Four-pair readings in separate works, Confirm |
|---|---:|---:|---:|
| 5 | 3 | 1 | 0 |
| 9 | 5 | 0 | 0 |
| 19 | 5 | 1 | 0 |
| 95 | 9 | 12 | 0 |
| 361 | 1 | 1 | 0 |

These are counts across the Báb, Bahá’u’lláh and ‘Abdu’l-Bahá together. An exchange is always within a work and a language. The numbers are exploratory descriptions of opportunity. The traditional assignment supplied 1,753 different positive values with at least one link in Choose and 1,744 in Confirm. Of the latter, 653 had even one qualifying exchange. [All values](data/availability.csv) · [Upper bounds by author and language](data/bounds.csv)

## What went into this test

* Four independent Claude Code sessions supplied [the verb candidates](data/verbs.csv), grouped into 41 Arabic roots and 34 Persian infinitives. Of the forms, [126 Arabic and 91 Persian](data/forms.csv) appeared in the spelling index. Spelling does not uniquely determine grammatical sense. Four fresh sessions independently supplied [two lists of ten possible objects per class](data/nouns.csv). Those 1,500 entries include repetitions and are reserved for evaluating sensitivity. No object list was used in selecting a position.
* Families are kept together across the three partitions. A paragraph is removed if it shares any eight-word string across partitions, including a quotation or formula. There were 62,033 such strings and 41,418 paragraphs removed. The [coverage table](data/retained.csv) reports the cost for every group. Paragraphs without a language classification were also ineligible. Repetition within a partition remains possible.
* A second program rebuilt the exclusion list using exact tuples of word identifiers, then re-read the selections one marker at a time for the eight numbers in the tables. All exclusions and exchange counts agreed. This uses the same input files, normalizations and verb classes. The background writing and language of the inventory have been studied before.

## Reproduce

From the repository root, prepare `RAW` using [the original word index](../number-readings/prepare.py) and the [pinned inventory](../partial-inventory/snapshot.json). Use Python 3.12 with NumPy. Keep the cache and the output directory private. The committed inputs are the two word lists. All five generated tables are compared below.

```bash
set -eu
D=research/verb-objects
P=$(mktemp -d)
python3 -B "$D/base.py" "$RAW" "$P" "$P"
python3 -B "$D/quartets.py" "$RAW" "$P" "$P"
for name in classes forms retained availability bounds
do
    cmp "$P/$name.csv" "$D/data/$name.csv"
done
python3 -B "$D/audit.py" "$RAW" "$P" "$P"
```
