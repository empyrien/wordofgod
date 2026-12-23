# Do successive pairs joined by و carry two readings?

**Inconclusive.** In 3,595 places where the order could change, the two pairs agreed with their neighbours 1,857 times. Ordinary usage and chance predicted about 1,836. That difference of 21 places lies comfortably within the range from shuffling. More importantly, the method struggled to find the effect even when we put one there. We have no evidence from this test for a second continuous reading. It leaves room for local literary pairings and for effects too small or too irregular for this method.

[Design](plan.md) · [Source checks](precedents.md) · [Decisions before opening the collection](decisions.md) · [Results at a glance](trial/11-report/report.md) · [Replay](commands.md)

## The idea

Imagine a text speaking of **night and day**, **sleep and work**, **a lamp and the sun**. Keeping the first member each time gives night, sleep, lamp. Keeping the second gives day, work, sun. Their order matters. Exchanging *sleep* and *work* breaks both chains. The difficulty is that night often comes before day in any context. We have to preserve that preference when comparing orders.

The [illustration in Bahá’u’lláh](https://portlandiator.github.io/PI_browser/?id=BH00642&paragraph=5&lang=original) was known before testing and set aside. The [historical background](precedents.md) includes a caution about Qur’án 2:274. A choice of two pairings may miss a statement embracing all four combinations.

For each two neighbouring pairs, count which members tend to occur close together in **other** works. Omit the family under examination and copies. Exclude a vote if changing the order makes a difference to the sound comparison. Look for agreement between the first members and between the second members. When both orders of a pair occur in at least three families each, redistribute its observed orders among eligible places 9,999 times, keeping author and language groups. The design counts combinations. The same pair can take part in different combinations.

## What happened

The [searched portion](trial/census/census.json) comprised 8,201 records in 7,987 families and 3,728,446 words of original script. Of 5,208 scored combinations, 3,595 could change in the comparison. The figures below apply to those movable combinations.

| Comparison | Can change | In step | Shuffled mean | Difference in percentage points | One-sided p |
|---|---:|---:|---:|---:|---:|
| [Primary](trial/06-score/result.json) | 3,595 | 1,857 | 1,835.893 | +0.59 | .1885 |
| Báb within the primary result | 360 | 196 | 190.464 | +1.54 | .2538 |
| Bahá’u’lláh within the primary result | 3,235 | 1,661 | 1,645.429 | +0.48 | .2450 |
| [Original proposal before amendments](trial/plan-06-score/result.json) | 3,272 | 1,610 | 1,613.025 | −0.09 | .5646 |
| [Flag copies after five shared words instead of eight](trial/short-06-score/result.json) | 2,407 | 1,226 | 1,217.349 | +0.36 | .3424 |
| [‘Abdu’l-Bahá as a comparison](trial/07-author/result.json) | 337 | 171 | 170.487 | +0.15 | .5007 |

Only the first row decides. Its 95% interval is **−0.46 to +1.64 percentage points**. Removing the twenty commonest pairs left +0.36 points, p = .3639. The near versus distant comparison alone passed its safeguard. The differences under ordinary usage, spelling and conflicting copies did not. The comparison runs show how the estimate depends on the rules. None constitutes a fresh replication.

## Why this is a weak test of absence

* **Parsing.** Two [masked judgments](trial/cuts/cuts.json) accepted 79 and 79 of 100 proposed Arabic joins, below 85. The Persian numbers were 86 and 85. Two sessions of the same model can share the same mistake. Neither session provides a scholar’s adjudication.
* **Sensitivity.** The [pre-score controls](limits.md) reached 59.35% on artificial pairs with known answers. The check for sound gave p = .079 against .01. In 100 simulations with an effect planted in a quarter of combinations under the design assumptions, 85 crossed the p threshold, 54 passed all three main conditions and **none** passed all safeguards. A safeguard that removes true and false positives alike can make a negative finding uninformative.
* **Independent sorting.** On artificial passages the two sorters scored 57% and 52%, each below the 65% requirement. Their [combined 548 judgments](trial/10-sorted/result.json) agreed with the observed order 263 times against 273.416 expected. These come from **274** comparisons scored twice. On a separate check of memory the readers got 268/330 against 257.09 expected, p = .1256. This does not prove an absence of familiarity.

The test stopped at its specified point. The **reserved records remain unopened in this study**. There was no second-stage claim of intelligibility, no continuation test, no selection of the best-looking mixtures and no repair of an individual manuscript to change a score. The primary shortfall is spread over many examples. The [position files](trial/06-score/positions.csv.gz) and regenerated disagreement table allow future examination of particular witnesses.

## Record and checks

Claude Code Opus 5.6 proposed, implemented and tested the design with maximum effort requested. The supervisor checked sources, risk of overlap, examples, software, comparison runs and first replies. The [first proposal](plan.md) is preserved at 6da4e3b. The [specific corrections](decisions.md) came before [the freeze](freeze.md). The plant digest in [limits.md](limits.md) was committed at 6b34ab5 before the score. The separate assignments and responses are documented for [cutting](trial/cuts/README.md) and [sorting](trial/sort/README.md). One coordinator’s final acknowledgment failed **after** the replies had arrived. The original replies were all available and no replacements were sought. The two stages used 20 and 36 fresh tool-free sessions respectively. Their independence is procedural. All used the same model.

A second run from a clean Git archive reproduced all stage directories, including both comparisons and the final report, byte for byte. This tests **reproducibility of the computation with stored answers**. New readers could give different answers. The independent [software probes](probes.py) check, among other things, exact ties and 54 weighted contrasts.

The quickest checks run from the repository root.

```sh
python3 -B research/opus-fourth/validate.py
python3 -B research/opus-fourth/probes.py
```

For a full replay follow [commands.md](commands.md) with the [pinned collection](../../START_HERE.md). Before scoring the cutting and sorting stages, copy `trial/cuts/answers` and `trial/sort/answers` from this folder to `.work/opus-fourth/02-cut-answers` and `.work/opus-fourth/09-sort-answers` respectively. Skip the reserve. Run both comparisons and the report. Then check all 19 stage records, inputs, 56 response hashes and 13,224 rows of positions with

```sh
python3 -B research/opus-fourth/validate.py .work/opus-fourth
```

The [indexer](index_rows.py) retains positions, counts and comparisons without redistributing full source texts. The four tables overlap. The total counts records in those tables.

**Remaining question.** Can readers follow two threads when the text itself identifies which terms belong together? Establish reliable parsing and test retrieval of planted continuous readings against mixtures before trying it on new passages. Simply loosening the requirements after seeing this result would be uninformative.
