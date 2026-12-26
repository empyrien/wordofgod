# Do families and panel labels keep the text apart?

Status: `membership.py` is written but has not been run. Every number below comes from `groups.csv`, `seams.csv`, `summary.csv` or the scripts in this folder.

## Findings

1. **BB00060 is a mixed family, and its BH label in `groups.csv` is an artifact.** The label is only cosmetic for the split.
2. **The split keeps catalogue families together. It does not keep repeated wording together.** This is the larger problem, and it occurs within a panel as well as across panels.
3. **The 23 links answer a narrow question.** They cannot be used as an estimate of how much text is repeated.

## The BB00060 label

- `seams.csv` shows both BB00575 (panel BB) and BH00004 (panel BH) in family BB00060.
- `check.py:700` gives a family the panel of whichever record it meets first in `forms.tsv`. That is file order, not a judgment of authorship.
- The panel itself is only the first two letters of the record number (`prepare.py:90`).
- BH00004 has 75,212 of the family's 158,056 joined tokens. Another 82,750 are in records not listed here, so I cannot say which panel is larger.
- Whether the catalogue was right to group these records cannot be decided from this folder.

The label also misleads in a second way. The group BB00060, BB00506, BH10130 looks like a BH–BB–BH connection. By record, its two links are BB>BB and BH>BH. Neither crosses panels. Three other links do: BH04458–BB00381, BB00554–BH00011 and BH11123–BB00659.

**How many families could be mixed?** There are 23,212 records with text in 22,934 families, a difference of 278. So at most 278 families have more than one record with text, and no more than that can be mixed. The number of words affected could still be large, since BB00060 alone holds 2.1% of the joined tokens.

A mixed family does not leak across splits, because the split is a hash of the family (`prepare.py:88`). Its costs are different:

- `check.py:303` drops pairs within a family, so repetition between its BB and BH members is not reported.
- `audit.py` counts the whole family once, which can understate support.

## What check.py does

It takes whole BB or BH records of 20–250 tokens and asks whether at least 80% of one stands in a BB or BH record of another family. It does this carefully, but several things fall outside it:

- **Passages shared by two longer works.** These appear only by accident, in the controls. Middle fragments of longer works gave 18 classified hits in 7,095 trials, against 17 in 8,427 for whole short works. Twelve of the 18 were part of a still longer shared passage. Repetition is therefore not confined to short works. The coordinates of those hits are not saved.
- **‘Abdu’l-Bahá.** AB records are never searched as short works or hosts. Each is also its own family by construction (`prepare.py:68`), so AB duplicates are not grouped at all.
- **`COMMON` links.** Seven of the 23 rows are left out of `groups.csv`, although they match 44–64 tokens. "Common" here means that few of the shared four-word runs are rare. It does not mean the passage is short.

## The splits

| Links in `seams.csv` | Number |
|---|---:|
| Specific family pairs | 16 |
| … in different splits | 14 |
| … one test family (1, 3) and one reference family (0, 2, 4) | 9 |
| … two reference families in different splits | 5 |
| `COMMON` rows in different splits | 4 of 7 |

A random five-way split would separate about 12.8 of 16 pairs. The hash is behaving normally. It simply has no knowledge of the wording. This shows the direction of the bias, not its size.

**I would not adopt `suggested_split`.** If the `COMMON` links are added, eight families join into one chain that covers all five splits and at least 6% of the joined tokens, all through short passages. Moving families after seeing results also changes what was held out. It is better to keep the splits and mask the repeated coordinates.

## Phrase-joins

These points follow from the code. Their effect on the results is not yet known.

- **Support can be counted twice.** A phrase needs two reference families (`audit.py:33`). Each of the five reference pairs above can supply both from one passage.
- **The copied-join check is partial.** It looks for exact six-word windows in the reference only (`audit.py:209`). Within a paragraph, an exact copy of 20 words or more can still cover up to six words at either edge of a kept window, which affects joins 1 and 5. Copies with small variants can pass anywhere.
- **Copies in the test splits are barely checked.** Two sampled windows count as sharing text only if a four-word piece is identical, so the same passage drawn one word later can escape. `verify.py` counts such cases and repeats its forced-choice test without them, but the main comparison keeps them.

## Rating sets

`five.py:57` requires seven different records per pair. Audit works are all main records, so catalogue families are properly separated. Shared text between those works is not tested. The panel shown is that of the record itself, so the BB00060 error cannot enter the cards. The matching of cards does depend on the two-family count, and so inherits the double counting.

## What membership.py measures

`python3 -B membership.py RAW OUT` writes eight text-free files to `OUT/public`.

| Question | File |
|---|---|
| Mixed families; main, first-record and largest-panel labels | `families.csv` |
| Passages of 20 words or more, with both locations | `passages.csv` |
| Words repeated in another split, in the same or another panel, or in the reference | `coverage.csv`, `splits.csv` |
| Families connected by passages | `textgroups.csv` |
| Join support under four ways of counting | `joins.csv` |
| Overlap of each excerpt in the rebuilt rating pairs | `rating.csv` |
| Input checks, totals and the 23 known links | `summary.csv` |

**Exact passages** are 20 identical normalized words in a row, with no limit on how common they are. Every copy is counted, but each is listed only against the first copy. This avoids comparing all pairs. The family pairs listed are therefore fewer than all pairs.

**Near passages** allow up to three unmatched words between identical runs of five or more. They use only runs found in 2–8 families, and a fixed cap limits the comparisons. The cap used is reported.

**The four ways of counting support** are by catalogue family, by family and panel, by connected text group, and only outside repeated passages. The last two are deliberately strict. A very large text group would make the third too strict to be useful.

## Reading the output

1. Differences, missing IDs and mismatches under `check` should all be 0. Resolve any others first.
2. Look at `known_link`. Links that are not found show what this method misses.
3. Compare the cards in `rating.csv` with your `pairs.csv`. If they differ, my rebuilding is wrong and the rating results should be ignored.
4. If the written-minus-exchanged difference holds under all four counts, repetition is an unlikely explanation for it. If it shrinks under `outside_repeats`, report that figure beside the original.
5. If any rated works share a passage, report the ratings with and without those pairs.

Until then I would call the test works "held out by catalogue family", not "unseen text".

## Limits

- Repeated wording is evidence of shared text. It does not show who wrote it, which copy came first, or whether both quote an older source. No Qur’an, hadith or poetry is available here for comparison.
- Counts are minimums. Passages with frequent small changes, or common passages with variants, will be missed.
- Copying between manuscripts is a familiar explanation by analogy. Nothing here tests it.
- Memory and CPU use have not been measured. The script prints both. Its largest fixed table is about 134 MB.
