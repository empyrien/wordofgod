# The same passage can have three different nineteenth words

In INBA 84 we can check a selection rule **three times on the same text**. For 66 passages all three copies supply both a nineteenth written word and a word after من or في. The nineteenth words agree three times. The words following the first of those prepositions agree 37 times. Ordinary nearby words work just as well as the prepositions. What survives copying here is usually a piece of wording.

[Plan](copies-plan.md) · [Paired result](data/copies-paired.csv) · [All rules](data/copies-summary.csv) · [Follow-up controls](bases-plan.md) · [Do two copies carry more weight?](branches.md)

## See what moves

Compare the opening of 615 on [p. 1](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=4), [p. 58](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=61) and [p. 119](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=122). These are the first pages of stretches I, II and III. The first bold column shows the first word after من in the [typed companion](https://www.datocms-assets.com/74307/1662999641-inba_typed-bwc-084.doc). The rest of the table counts typed tokens from the beginning of the body. Arabic strings here retain the comparison spellings, even mistakes.

| Copy | Word 3 | Near the beginning | Word 17 | Word 18 | Word 19 |
|---|---|---|---|---|---|
| I | **افق** | يا اله | امرك | قد | **اجابت** |
| II | **افق** | يااله | قد | اجابت | **اذارتفع** |
| III | **افق** | يااله | قداجابت | اذارتفغ | **ندايك** |

Read the words in ordinary grammatical units, counting هو and الناطق separately, also يا and إله, and keeping the attached و. We reach أمرك at 18, قد at 19, أجابت at 20, إذ at 21 and ارتفع at 22. The apparent change between the three nineteenth words does not require an extra phrase. Claude Code's separate reading of the photographs also found the essential wording shared here. There are differences of spelling and a bad transcription of السجن earlier in I. No reading was substituted into the test.

The first secure case in the other direction is 663. The typed word at 19 is علي in each copy. The word after من reads لدن, لدن, لذن. The mark above the middle letter of that last reading is doubtful in the image. The following case 664 shows the reverse danger. All three give بيت at position 19, even though III has **كتاب** near the start. Later بما زرت is typed in one piece there, cancelling the extra position. The first two copies have a different verb. [Compare p. 31](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=34), [p. 91](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=94) and [p. 160](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=163). The [number in the margin](../numbered-copies/part-one.md) on p. 91 also disagrees.

## What repeats across the whole set?

The [alignment](../numbered-copies/part-one.md) gives 73 shared blocks in a single volume. Of 72 joins, 62 are adjacent in all three stretches. The entire experiment measures repeatability in these related copies. Separate work identifiers, independent scribes and complete text are not assumptions here.

| Using the same cases on both sides | Agree on both | Following word only | Position 19 only | Neither |
|---|---:|---:|---:|---:|
| All 66 | 2 | 35 | 1 | 28 |
| 48 with stricter boundaries | 2 | 23 | 1 | 22 |
| Split leading و | 4 | 33 | 2 | 27 |
| Join separate و | 2 | 35 | 2 | 27 |

The [specified comparison](copies-plan.md) passes with a difference of 51.5 percentage points. The nominal one-sided sign probability for 35 of 36 discordant pairs is 5.38 × 10⁻¹⁰. Shared formulas, handwriting and transcription conventions make this descriptive. The 66 rows are related. The spelling changes in the last two rows are separate sensitivity checks. Splitting even breaks some simple roots.

* Compare the first marker with **any** spelling worth 90 and the count is 37 of 68. Counting after value 19 gives five agreements in just **six** eligible triples. Only one adjacent pair supplies both such selections in all three copies. Values 5, 9, 95 and 361 supply 4, 1, 20 and 3 eligible triples respectively.
* Of the 72 triplicates with at least 19 words, **three** match from the beginning and **four** from the end. Across the 40 long enough for 19, 38, 57, 76 and 95, none matches all five from either direction. No passage matches more than two of the five. The 19th **letter** matches 45 of 73 from the start and 56 of 73 from the end. A letter has many fewer possible values than a word.
* The earliest written words are quite stable. Positions 1, 2 and 3 gave 50, 46 and 40 agreements in 73. Position 10 gave ten. How early we read matters.

## Is there anything special about 90?

Use copy I as the guide. Its follower after the preposition fixes a position. Transferring that **word number** to the other copies succeeds 10 times in 66. Transferring the **letter number** and reading the word containing that letter succeeds 20 times. Finding the preposition separately in each copy succeeds 37 times.

| Same passages | After من or في | After the alternative |
|---|---:|---:|
| Nearest first occurrence of a different word, value other than 90 | 37 / 66 | 41 / 66 |
| Require the same length as the preposition | 19 / 31 | 22 / 31 |
| First على or إلى, with spellings folded | 30 / 52 | 31 / 52 |
| Same من or في rule starting at word 19 | 33 / 61 | 44 / 61 |

In the first row the comparison word is exactly one position away, usually before the preposition. The procedure can end up selecting the same common preposition many times. With equal length required the mean distance is 2.55 positions. The nearest and equal-length rows count a missing alternative as a failure. Changing which copy gives the marker gives similar [paired counts](data/bases-paired.csv). The later preposition comparison has less coverage. The observations offer no reason to privilege the number 90.

One more check tells us **what to preserve** in a new study. Starting at word 19 in I, take that word and the next two. Join their letters without spaces. Among 71 cases supplying three words, just ten reproduce this string at its original letter offset in both other copies. **56 of 71** have the string exactly once in each of the three texts when we allow it to move. This last comparison uses the spelling of the desired answer to locate it. It demonstrates survival of language. It cannot tell a new reader where to start.

## Replay

Set `SCAN` as in the [census](../numbered-copies/README.md#reproduce-the-tables). Run from the repository root. The programs take the existing body and heading cuts. [Word positions](data/copies-outcomes.csv) and [guide positions](data/bases-by-guide.csv) count from one. The [step table](data/copies-steps.csv) uses `first_miss` for the number of the first failed step.

```bash
D=research/ordered-followers
OUT=$(mktemp -d)
python3 -B "$D/copies.py" "$SCAN/prep" "$OUT"
python3 -B "$D/bases.py" "$SCAN/prep" "$OUT"
for x in "$OUT"/*.csv
do
    cmp "$x" "$D/data/$(basename "$x")"
done
```
