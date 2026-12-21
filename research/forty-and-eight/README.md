# Why does 320 occur three times?

[Arithmetic plan](https://github.com/empyrien/wordofgod/blob/b53cecfe627fdd1779c1fef38525cef6630bc488/research/forty-and-eight/plan.md) · [Historical instructions](sources.md) · [Other texts](operands.md) · [A different list of forty](../alifs-in-eight/README.md) · [Independent arithmetic check](independent.md)

In the Báb’s table, three rows carry the number **320** in succession. Two occurrences follow the rule for constructing the figures. The one between them needs an explanation.

| Figure | Place in row | Ordinary product | Written number | Name |
|---:|---:|---|---:|---|
| 8 | 4 | 8 × 40 | 320 | مرعي |
| 9 | 5 | 9 × 36 | **320 instead of 324** | قيدور |
| 10 | 3 | 10 × 32 | 320 | قيدور |

The letter values of the three names also give 320. [Compare the witnesses](../seven-meets-eight/witnesses.md). The word in the middle is the same as the one below it. There is no evidence here of a second sentence.

## What the two letters explain

On **line six** of the first figure the Báb specifies the number of mīm and ḥāʾ. Those two letters give **40 + 8 = 48**. The earlier three runs all use that line in the middle. Their starts are 1, 2 and 4. At the next doubling, 8, the product **40 × 8** gives precisely 320. This observation came after seeing the totals.

Of the [406 unordered pairs of Eastern abjad values](letter-pairs.csv), only 8 and 40 sum to 48. But **4 and 80** give the same product and sum to **84**, another opening value. The coincidence is partly mechanical. For any two nonzero decimal digits *a* and *b*, the products of the two place values in *ab* and its reversal *ba* both equal 10 × *a* × *b*. The sixth line has independent textual support for the two letters. The ninth line is an arithmetic comparison only.

The [search across 23,519 records](operands.md) found no independent instruction to multiply these two letter values. A close earlier account explicitly repeats ḥāʾ **five** times to produce mīm. In the [Báb’s account of eight worlds](eight-worlds.md), the meaning of an alif varies with its station. The [new comparison of four handwritten copies](../alifs-in-eight/README.md) shows why the total one might infer there depends on the reading.

## What fixing the location contributes

* If we cover the fifth entry of figure nine and require **any shared total across figures 8–10**, the only common number in the two outer rows of the published table is 320. The same holds for their word sums. That requirement would recover the covered number even without the two letters.
* The products alone allow **320 or 480** in the outer rows. Substituting the printed 33 for the first name’s 32 leaves only 480. The [other copies and construction](sources.md) help choose the base.
* Knowing the product 320 alone leaves **eleven** candidate places in row nine. Requiring the smallest change to an ordinary product picks line five. The usual rule there gives 324. The most frequent adjustment in that column across the other eighteen rows is −4. Using only earlier printed rows gives a tie between 0 and −4. The earlier name sums favor 0. The later evidence matters. [Placements](placements.csv) · [Counts](pairs.json)

## A check on all four totals

An [exploratory extension](https://github.com/empyrien/wordofgod/blob/6486372b0d3f3025bf02b5aaa3d8046a75d0f73a/research/forty-and-eight/four-sums-plan.md) allowed arbitrary positive-integer factors. Write **96 = 4 × 24**, **144 = 4 × 36**, **240 = 12 × 20** and **320 = 16 × 20**. Their sums are 28, 40, 32 and 36. Sorted, they are four consecutive multiples of four. These are all four bases divisible by four in the five outer lines.

Only three of 330 subsets of the opening values fit all four supplied totals. The set above is the only arithmetic progression among those three. None works if every factor must be a single abjad letter. Dropping the requirement of three consecutive rows leaves several replacements for each total, even with the other three supplied. The progression requires 16 × 20 for 320, a different factorization from the one using the named letters. The subset counts are descriptive and conditional on the totals already observed. [All partitions](partitions.csv) · [Assignments](solutions.csv) · [Checks and counterexamples](independent.md)

These observations explain why one tempting product recurs and how to check a questionable numeral. We still lack a passage telling a reader to switch operations at this position. The [commentary](../constraints/commentary.md) explicitly discusses discrepancies in some of the names and cautions against attributing other purposes to these figures.

## Reproduction

Run from this folder in the full checkout. The first two scripts independently check the historical arithmetic against the stored table. The last command needs the pinned PI collection and the earlier-edition text directory described in [the search notes](operands.md).

```sh
python3 -B factor_sums.py
python3 -B independent.py
python3 -B verify_operands.py /path/to/PI_browser/data/collection /path/to/school/docx
```
