# Trying more than one way to read

**The best opening came largely from a familiar invocation. The words after it broke down.** We tried eight ways for the numbers to select language, then gave literal cumulative values much longer texts. This page records the language checks, including failures. [How the 50 edited readings fared](literal.md) · [Shorter openings](twelve.md) · [Reproduce](reproduce.md)

## When a word value picks another word

In the [first scan](opening-plan.md), 617 main records catalogued under the Báb plus a separate list of 361 names supplied instructions. All 11,417 main BH records supplied words. Keep the writing in its original order. For a reduced class from 1 through 19 take the remainder modulo 19, using 19 for zero on a positive input.

| Rule | How to read |
|---|---|
| Address | Read word number *v* from the beginning each time. |
| Sum | Walk forward *v* words each time. |
| Sum in nineteen | Walk forward by the class of *v*. |
| Paragraph | In the next paragraph count *v* from its beginning, cycling through its length. |
| Exact | Read the first later word of value *v*. |
| Class | Read the first later word in the same class. |
| Choice | Use one value to choose a class and the next to choose a member in text order, cycling through the list. |
| Parallel | Compare corresponding positions. Keep a word when both classes agree. |

Of 56,445,648 attempts, 10,232,621 met the 24-word and position conditions. The [opening checkpoint](opening.md) fixed the choices before checking the next twelve, using a word-transition score learned from ‘Abdu’l-Bahá. Each of 199 comparison searches ran the whole competition with the instructions reordered. Low rank favors the original. Ranks here are specific comparisons under particular rearrangements.

**One unrestricted winner beat all 199 comparisons.** In the exact-value search, [BB00537](https://portlandiator.github.io/PI_browser/?id=BB00537&lang=original) supplied the first twelve instructions for [BH00046](https://portlandiator.github.io/PI_browser/?id=BH00046&lang=original). Eleven of the twelve words are already the same after normalization. Word seven changes from حول to الأحد. Both have value 44. Amid a repeated invocation the change disrupts the familiar wording. [Positions](forward-review/spans.csv) · [All opening ranks](opening/opening-ranks.csv)

For each of 31 filled slots we then compared the continuation with both reordered words and reordered remaining instructions. Three had too few eligible instruction comparisons, including that exact opening with 996 against a minimum of 999. Among the other 28, the best worse-of-two rank was **59/4,096** for BB00600 to BH02096 using cumulative classes. None reached the planned 0.05/32 cutoff. The readers agreed on at most five consecutive words for this example. Across the [following steps](opening-more.csv), 249 further positions were available, 66 in the eight cases marked for review. No sustained reading emerged. [Both continuation tests](opening/tails.csv)

### Could the procedure find real language?

A placement test changed temporary copies only. We inserted 2,206 different 24-word excerpts one at a time at a fixed set of positions per rule and reran the competition. A win required the designated source and destination, with the entire excerpt verifiable. The number of wins was 862 for addresses, 1,240 for cumulative values, 784 for cumulative classes, and 1,060 for the paragraph rule. This measures an imperfect screen at the specified locations. [Plan](sensitivity-plan.md) · [All insertions](sensitivity/placed.csv)

## Thirty-eight consecutive instructions

There are 10,307 words in the 190 numbered Arabic sections of the Aqdas in this inventory, leaving out the invocation. This time any eligible starting word in another text could begin the 38 instructions. No reset at paragraph breaks. We assessed all 37 word transitions together. For each search, the same permutation applied at every eligible site. The first comparison reorders individual steps, the second moves pairs together, and the third, where specified, keeps every unit step fixed. The ranks are out of 200, with ties against the original. Separate insertions test whether a genuine passage can win the competition.

| Destination and count | Eligible starts with destination | Individual | Pairs | Keep units | Planted prose recovered |
|---|---:|---:|---:|---:|---:|
| [Aqdas, full](whole/leaders.csv) | 2,990,560 | 192 | 193 | — | [19/20](whole/sensitivity.csv) |
| [Other main BH, full](transfer/ranks.csv) | 62,677,502 | 80 | 86 | — | [391/416](transfer/sensitivity.csv) |
| [Aqdas, middle](reduced/ranks.csv) | 5,691,651 | 173 | 178 | 177 | [18/20](reduced/middle/sensitivity.csv) |
| [Aqdas, small](reduced/ranks.csv) | 5,691,651 | 30 | 38 | 21 | [17/20](reduced/small/sensitivity.csv) |

For the first row, 2,110 of 2,160 held-out intact examples scored higher than the best extracted result. For the second, just 416 of the other 11,416 main works were long enough to support a single run. The eligible count includes 22,192,230 BB and 40,485,272 BH starts with a destination, excluding its own family. Repeated starts in different works are counted. For the final two, the middle count sums digit sums of individual letter values. The small count takes the digital root of the whole value. These are reconstructions prompted by [the Báb’s examples](../machine/switches.md). Their use as distances is our proposal.

[Whole-book plan](whole-plan.md) · [Whole-book positions](whole/fixed.csv) · [Transfer plan](transfer-plan.md) · [All viable targets](transfer/extent.csv) · [Two shorter counts](reduced-plan.md) · [Their positions](reduced/fixed.csv)

## When a step of one depends on a space

Two leading full-value results for other works and the leading middle-count result for the Aqdas all used overlapping portions of BB00005 ¶1024. The inventory separates many final hamzas, each worth one. This can keep real neighbors together. Compare the running text on [PDF page 242](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=242). [What changed](hamza-plan.md)

| Start in BB00005 | Destination | Unit steps in the original joins | Positions unchanged out of 38 under the print check |
|---|---|---:|---:|
| 65,667 | BH03636 | 8 | 8 |
| 65,698 | BH00025 | 10 | 0 |
| 65,688 | BH00001, middle | 11 | 0 |

No unit steps remain in these three print-based versions. A very small difference in an instruction can move everything that follows it. The [exact spellings and starts](divisions/routes.csv) retain both a joining-only run and the print comparison. The separate [systematic change](divisions/changed.csv) joined 1,215 cases across 26 records. The search then had 62,623,767 eligible full-value routes and ranked [200 and 199 of 200](divisions/transfer/ranks.csv). The [insertion check](divisions/transfer/sensitivity.csv) still recovered 399 of 416. The shortened counts each had 5,690,449 starts, with [ranks](divisions/reduced/ranks.csv) of 178, 182, 182 for the middle count and 31, 35, 19 for the small one.

## Nineteen expressions with a common ending

The printed passage offered a more defensible unit. It contains nineteen occurrences of کلّ شیء with varying accompanying expressions. We counted each variable expression by itself, then together with the constant words. Full, middle and small counts gave [six lists](phrases/terms.csv). [Plan](phrases-plan.md)

The 24,643 complete applications included BH07324, the highest-scoring result. Across all six procedures the [ranks out of 1,000](phrases/totals.csv) were 195, 229 and 204. Its [further instructions](phrases/fixed.csv) allowed five more words. Each procedure recovered 13 of the same 20 [inserted examples](phrases/insertions.csv). Of the six selected readings the longest shared interpretation covered eight words.

## What did the readers return?

Two tool-free Claude Code Opus 5.6 assignments were made per item. Readers saw samples without sources, numerical scores or the favored label. They could credit part of a sentence. Some assignments supplied no usable answer. All resulting gaps remain visible. Columns count judgments except for paired items and span lengths. A paired span is the intersection of the two readers’ proposed ranges, which may still differ in meaning.

| Panel | Usable, all arms | Actual assessments | Complete pairs on actual | Longest shared span on actual | Intact prose judged whole |
|---|---:|---:|---:|---:|---:|
| [Eight opening rules](forward-review/spans.csv) | 211/248 | 49 partial | 18/31 | 8 | 59/59 |
| [Whole Aqdas](whole-review/spans.csv) | 40/64 | 10 partial | 4/8 | 10 | 12/13 |
| [Other destinations](transfer-review/spans.csv) | 48/64 | 14 partial | 6/8 | 6 | 15/15 |
| [Shorter counts](reduced-review/spans.csv) | 16/32 | 2 partial | 1/4 | 9 | 7/7 |
| [Nineteen expressions](phrase-review/spans.csv) | 42/48 | 9 partial | 4/6 | 8 | 8/12 |

The first panel’s competing instruction order reached ten shared words and its rearranged word blocks reached seven. Shorter-count coverage is especially limited. These are repeated judgments by one model family. The [rehearsal](rehearsal.md) illustrates how even a shared parse can give the wrong sense. The [separate paragraph tests](twelve.md) allowed much shorter passages to compete.
