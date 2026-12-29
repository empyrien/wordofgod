# Do the numbers pick out what reads well?

A reader could make quite a few good abridgments. The arithmetic was almost as likely to fit the comparison versions. The distinction became clearer when we let the next source words choose what to read.

[Sampling and editing](editor-plan.md) · [Comparison specified before lookup](comparison-plan.md) · [Positions](data/openinga-choices.csv) · [Second sample](data/openingb-choices.csv) · [All matches](data/matches.csv) · [Every address for the edited and fixed alternative orders](data/sources.csv)

## Work from language to numbers

Claude received the first 38 words in each of 32 paragraphs, half Arabic and half Persian. Each editor returned positions in the paragraph, leaving everything in its original order. Three spans had to remain. Before each, including the first, omit 1–9 words. Take 2–7 at a time, at least 12 in total, finishing at word 28 through 38. The editor could see the numerical bounds but had no measurements from the other text. No proposed index was repaired.

Each such reading gives us six numbers in order. For example, [BH00403 ¶14](https://portlandiator.github.io/PI_browser/?id=BH00403&paragraph=14&lang=original), edit T01-2, gives a greeting to be conveyed. The ranges are 10–15, 18–20, 29–32. What the editor chose requires the following instructions.

| Where to start counting | Skip | Take | One possible Arabic source | Sum | Small count |
|---|---:|---:|---|---:|---:|
| Beginning | 9 | 6 | مأموراً | 288 | 9 |
| After word 15 | 2 | 3 | یوم | 56 | 2 |
| After word 20 | 8 | 4 | ترجف | 683 | 8 |

These three source words occur consecutively in the [Qayyúmu’l-Asmá’, BB00002 ¶1327](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1327&lang=original), beginning at word 73. For each word, the sum of the letter values reduced to a single positive digit gives the skip. The number of normalized letters gives the take. For the first row 288 gives 18 and then 9. The Báb gives large, middle and small numbers for صمد in His [commentary on the Súrih of Unity](https://oceanoflights.org/bab-inba-014-209-221-ar/). Using the small count to omit words and the length to keep them is **our conjecture**.

Four places give exactly the instructions in this table. How selective is this? Put the three skips in any order. Independently put the three lengths in any order. **All 36 combinations have a source.** Both readers accepted the greeting. Its fixed alternative drew two grades of 2. The next three source words at the drawn place extended the greeting into something both graded 1.

## What happened across the sample

We looked at all 1,555,484 consecutive triples within paragraphs of 617 first-family BB records. A source need not have a particular subject, spelling beyond the fixed normalization, or relationship to the target. For this initial stage a match at the very end of a paragraph counted. Coverage is a yes or no per proposal.

One comparison order per edit was fixed before numerical lookup by a deterministic draw among the other orders. It preserves the list of skip sizes and the list of lengths, total retained, total omitted, and endpoint. The readings went into separate masked calls without numerical or source information. The rule requires the highest grade in both calls.

| Three spans | Number read | Two top grades | Exact numerical match |
|---|---:|---:|---:|
| Editorial choice | 191 | 88 | 129 |
| Other order | 191 | 19 | 128 |
| Uninterrupted text | 32 | 27 | — |
| Same words scrambled | 32 | 0 | — |

Those last two are checks on the language judgments. The same model edited and judged in separate sessions. Apparent fluency and errors can be shared. [Full grade counts](data/counts.csv)

### Isolate the readable choices

Of the **88** approved editorial choices, 63 matched. The corresponding fixed alternative orders matched 60 times, regardless of their own language grade. Eighteen pairs matched only the edit and fifteen only its comparison. There were 27 editorial choices with a unique location. **None of the 63 was the only arrangement of its amounts to have a location.** A unique place for one arrangement can coexist with many places for other arrangements. [Specificity](data/specificity.csv) · [Matched and unmatched](data/match-summary.csv)

For the main comparison, use all other orders, not just the one shown to readers. Take the difference in coverage between each approved choice and its other orders, averaging first within each paragraph and then equally across the 27 contributing paragraphs. This accounts for the difference between the simple fractions above and the rates below.

| Sample | Approved edits | Weighted coverage | Other orders | Observed difference | Mean difference in controls | One-sided p |
|---|---:|---:|---:|---:|---:|---:|
| A | 52 | 74.48% | 68.98% | +5.50 points | −0.46 | .044 |
| B | 36 | 72.27% | 68.54% | +3.74 points | +8.74 | .865 |
| **Combined, primary** | **88** | **73.58%** | **68.80%** | **+4.78 points** | **+3.29** | **.302** |

The two halves are samples from the same protocol and share the source collection. In the second, the controls typically did **better** than the real ordering. Arabic alone gave p = .353 and Persian p = .362. We cannot sustain an inference from the smaller number in A.

**How could controls have a positive difference?** Common adjacent words, and the lengths or skips an editor tends to choose, can make some combinations easier to find. For each work and each normalized middle word, exchange right neighbors among triples. This keeps both adjacent-pair frequency tables and the number of opportunities. It need not correspond to a possible complete book. Paragraph style or a recurrent longer formula can still matter. Of 999 rearrangements, 301 equalled or exceeded the observed combined difference. Including the observation gives 302/1,000. The result concerns this model of ordinary co-occurrence. It gives no probability that a further message exists. [Code](conditional.py) · [Tests](data/order-test.csv) · [All draws](data/order-draws.csv)

A [direct count of what the control leaves free](pair-audit.md) shows that 39 of 63 matches survive **every** permitted exchange. The expected count among the 88 is 61.75. The arithmetic is simple enough to check in three lines of the Báb’s text.

## Let the numbers choose the next words

In each of the 26 paragraphs with an approved match, take one edit and one location by the fixed draw. The source ran out twice, at T17 and T19. Keep both as stops. In each remaining case read the next three instructions, then three more without resetting. Every full route adds 13–39 selected words beyond the editor's view. No reader was asked to name an expected word.

| Method | Passed after three more | Passed after six more | Both lengths |
|---|---:|---:|---:|
| Source in order | 1/24 | 0/24 | 0/24 |
| Reorder each group of three instructions | 0/24 | 0/24 | 0/24 |
| Scramble the added words | 0/24 | 0/24 | 0/24 |
| Append the same number of consecutive words to the edit | 20/24 | 20/24 | 19/24 |
| Continuous prose from the first selected word | 23/24 | 22/24 | 21/24 |

The [one Persian reading](seven.md) deserves to be seen with its original. Two calls finding it readable at one length is weak evidence when other orders also work. The intact passages and simple continuations show that the test could accept longer sequences from these texts. [Draw](data/starts.csv) · [Continuation steps](data/next.csv) · [Paired grades](data/paired.csv)

## What if the draw missed the best source?

The [wider search](all-sites-plan.md) checked **all 230** exact places for approved edits. Of these, 215 had three further steps. At each of the three new joins, count one point for an attested adjacent pair and one for each of the two overlapping triples in the separate ‘Abdu’l-Bahá reference. Nine is the ceiling. This measure favors familiar wording. A passage can be excellent without scoring well.

The best was 6, a maximum reached in 3,060 of 9,999 control searches (p = .3061). Each repeated **the entire competition** with the next three instructions permuted at each source site. The mean best score per target was 2.31 against 2.41 in controls (p = .7939). The four leading passages, one per sample and language, earned no joint passes at either length. The rival search with the three steps reversed had one initial pass that failed to continue. The final stage in this trial added six more instructions after the three used for selection. [Every score](data/address-scan.csv) · [Reference distribution](data/address-test.csv) · [Winners](data/address-best.csv)

## Ask for a longer exact match

In the [five-part test](length-plan.md), 64 editorial choices from sixteen more paragraphs produced 33 joint passes. Their fixed alternatives produced 3. The matching window shrinks rapidly as more instructions are needed.

| Successive pairs required | Editorial choices covered | Alternatives covered | Different sequences present / possible |
|---:|---:|---:|---:|
| 1 | 64 | 64 | 54 / 54 |
| 2 | 64 | 64 | 2,915 / 2,916 |
| 3 | 52 | 47 | 126,277 / 157,464 |
| 4 | 1 | 3 | 608,998 / 8,503,056 |
| 5 | 0 | 0 | 723,049 / 459,165,024 |

[Five-length census](data/five-census.csv) · [Individual results](data/five-prefixes.csv) · [Stops](data/five-no-start.csv)

A complete miss at five is unsurprising. Of 205,936 alternative orders counted across these edits, 90 matched. Choosing one other order independently and uniformly per edit gives a **97.4%** chance of no complete matches. That is a description of this draw, not a test of the intent of the texts.

Two separate follow-ups keep the original failure visible. [Let the numbers supply the fifth step](prefix.md) at all the matched four-step prefixes. [Start from the 90 matching orders](rearranged.md) and ask whether their actual wording is better than that of equally close alternatives.

## A different numerical convention

A [second method](columns-plan.md) used the Báb’s example of a middle count of 17 and a small count of 8. Put the middle counts in rows of nine. The column gives the skip, the row the take. In reverse the required number is 9 × (take − 1) + skip. On the same editorial positions [no complete match](data/column-totals.csv) appeared among 191 triples or 64 five-part choices. One three-part comparison matched. The arrangement into rows is ours. This outcome concerns only that use of the middle count.
