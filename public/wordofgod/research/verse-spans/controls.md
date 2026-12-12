# Testing whether the order is unusual

The first comparison asked whether one passage continues in the words of another. After those [predictions](results.md) failed, the all-pairs table suggested a more complicated relationship. Everything involving the selection of chapters 17, 96 and 101 is exploratory. Neither the number of switches nor the choice of those chapters is an independent prediction.

## Is it just a very long quotation?

Of 6,105 chapter pairs, 164 share a run of ten or more normalized words. Chapters 50 and 53 have the longest single run, 69 words. Chapters 108 and 111 share 28, then 96 and 101 share 24. The last pair has **eleven separate runs of ten or more**, covering 157 words in each. Chapters 50 and 53 have 114 such words in each. For the doubled ending [a single missing letter matters](../text-families/endings.md). Both methods find a long agreement there.

| Pair | Same verses in qualifying traces | Longest letter match | Longest word match | Aligned words in blocks of at least five |
|---|---|---:|---:|---:|
| 37 and 73 | Q 18.9 | 28 | 7 | 13 |
| 50 and 53 | None, earlier benchmark | 326 | 69 | 131 |
| 93 and 94 | Q 16.90 | 28 | 9 | 32 |
| 96 and 101 | Q 8.45, 47, 64, 65 and 72 | 103 | 24 | 291 |

The longest matches are exact after normalization. The last column uses a greedy alignment and excludes its shorter matches. In a separate screen excluding five-word strings found in the Qurʾān or in a third QA chapter, 96 and 101 still share 281 and 274 covered words respectively. The next pair has 84 each. The totals allow the same wording more than once in a chapter. See [all pairs with positive coverage and the five forecasts](pairs.json).

## Can two other chapters be followed in order?

The [fixed six-word test](alternation.md) retains a phrase only if it occurs exactly twice in the population and in two different units. It joins neighbouring hits with the same relative positions. A candidate requires at least two resulting spans with each of two other units. A run means one or more successive spans matching the same other unit. A flag needs eight or more runs and at least 40 covered words from each, without overlaps in the receiving text or overlaps or reversals in either counterpart. For authors BB and BH, the across-work tests require three [distinct families](../text-families/README.md). The test inside a single work counts occurrences in that work. All comparison units outside QA are blocks of 900 words, including final partial blocks. The populations differ substantially in subject, length and structure.

| Population | Candidate triples | Disjoint and ordered | Most runs ignoring order | Most after requiring order | Flags |
|---|---:|---:|---:|---:|---:|
| QA | 126 | 21 | 10 | 3 | 0 |
| Other BB, within 99 works | 1,870 | 288 | 11 | 6 | 0 |
| Other BB, across 1,964 units | 443 | 143 | 26 | 7 | 0 |
| BH, within 342 works | 93 | 27 | 5 | 4 | 0 |
| BH, across 13,510 units | 167 | 94 | 8 | 4 | 0 |

In QA the next highest raw count is five. The ten runs in 101 remain at five and seven words but fail the disjoint order check both times. With six words, 101 words 312–317 return to 96 words 40–45. The expression **وقد كان الأمر في** occurs in 21 QA chapters. Five words give another inversion and an overlap. All conflicts are retained in the [rankings and diagnostics](alternations.json). The thresholds were chosen after seeing the example. Triples reuse many of the same passages. No independent sampling probability follows from the ranks.

## Spacing and familiar language

- A separate implementation given only the chapter and Qurʾān loaders replicated the 32 merged spans and the six-word exception. Both implementations found ten runs with 30 or 35 consecutive letters after removing spaces. Starts increase in both sources, with one letter shared at a boundary in chapter 101 and one shared in 17. With 40 letters only five runs survive. [Positions and checks](sensitivity.json).
- Excluding all six-word matches containing even a four-word sequence in the reference Qurʾān retains 303 words and all ten runs. The inversion remains. Requiring every four-word part to be absent outside the pair across the collection retains 245 and removes the inversion. These filters were added after seeing the exception. They cannot rescue the first prediction.
- In a [further comparison](rarity.md), every four-word part must occur exactly twice across both authors and the 111 chapters together. Each occurrence must be in a different unit. Six words remain the minimum span. Only eight QA triples are eligible. Three are disjoint and ordered. The sole flag is 101 with 17 and 96, with 28 spans covering 53 and 192 words. Of the other candidates, 5 of 9 in single BB works, 40 of 51 across BB and 50 of 55 across BH are ordered, with maxima of three, five and six runs. There are no eligible triples in single BH works. None of these outside comparisons meets the flag. [Results](rarity.json).

## How apparent alternation can arise

Before applying order, the BB example with 26 runs compares the prayers of affirmation, negation and affirmation of affirmation (BB00127, BB00178, BB00192). The invocations repeatedly return to the same construction around letter names. In the stricter comparison the top across-work BB example concerns red, green and white light. Allow all shared strings of six words back in. Of 437 words in the red prayer covered by either parallel, **289** are covered by both.

In the strongest stricter BH example, [the Epistle to the Son of the Wolf](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/epistle-son-wolf/3) openly quotes the Tablet to the Czar. A second inventory record, [BH08663](https://portlandiator.github.io/PI_browser/?id=BH08663&lang=original), shares part of the same passage. In the long tablet, [BH01042](https://portlandiator.github.io/PI_browser/?id=BH01042&lang=original), the renewed address includes **مرّة أخرى**. The short record jumps straight into the words concerning the prison. Small differences between overlapping versions make the closest match change sides. In the matched blocks, 44 of 311 covered words belong to both.

For 101, only **6 of 372** covered words belong to both at six words. At four words the proportion rises to 85 of 477. [Overlap counts](overlap.json). The two parallels are more distinct at the longer length. This benchmark cannot distinguish all possible sources. In particular, [Q 8.53–54](https://quran.com/8/53), [8.61–63](https://quran.com/8/61) and [8.74–75](https://quran.com/8/74) provide an ordinary reason to move through related subjects in that order. Some common wording is paraphrase of the same source even when every exact four-word match to the source is removed.

## Evidence and reproduction

Use the [pinned collection](../partial-inventory/snapshot.json), the unchanged text-family assignments and [Qurʾān 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json). The scripts check the archive and source hashes. Run from the repository root with Python 3.9 or later. The following commands compare outputs with the stored data. Add --write to an individual command only to regenerate its files.

```
for program in forecast check double interleave audit rarity overlap
do
  python3 research/verse-spans/$program.py ../PI_browser/data/collection quran.json || break
done
```

The pre-score choices are saved separately from the observed words. [The initial plan](split.md), [masking rules](rules.md), [paired forecast](double.md), [manuscript checks](copies.md), [two-source test](alternation.md) and [rarity test](rarity.md) distinguish advance choices from follow-up work. Source letters for the verse map are folded more aggressively than words for the comparisons. Matching positions for the latter use the normalized tokens of the [quotation study](../quotation-windows/windows.py), including its treatment of separated conjunctions.

The literature search included the chapter numbers and titles, Q 8 and al-Anfāl, the Arabic counsel about the deniers, and Persian searches for repetition in the Sūrat al-Bāb, Sūrat al-Qitāl and Sūrat al-ʿIbāda. See the [chapter studies](witnesses.md) and [known examples](results.md). The searches recovered source text and general discussions of exegetical rewriting. I did not locate an analysis of these exact alternating passages. Unindexed scholarship and other recensions remain open questions.
