# Why some matches cannot disappear in this comparison

**39 of the 63 numerically matched, readable edits were already guaranteed a match** once the neighboring word pairs were held fixed. All 63 had at least two *other* orders guaranteed to occur as well. This says something precise about the amount of additional evidence supplied by the order of **three** words. It leaves open whether the pairs themselves are interesting.

[Retrospective design](pair-audit-plan.md) · [All 382 displayed orders](data/pair-audit.csv) · [Calculation](pair_audit.py) · [Original comparison](openings.md#isolate-the-readable-choices)

## Three places in the Báb’s text

In the *Book of Thirty Prayers*, the normalized word المتکبّر occurs in the middle of three eligible windows. The first two use the same neighboring words. A group is defined within one inventory work. We never join words across paragraph boundaries in the original observations.

| Three-word window | Before | Middle | After |
|---|---|---|---|
| [¶158, word 2](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=158&lang=original) | الله | المتکبّر | المتعظّم |
| [¶290, word 2](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=290&lang=original) | الله | المتکبّر | المتعظّم |
| [¶321, word 203](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=321&lang=original) | وانت | المتکبّر | وحدک |

Take the last column and exchange those three entries in any order. Two rows still start with الله. Two entries in the last column still say المتعظّم. **There is only one row where the latter could avoid the former.** At least one row must give the whole combination. It supplies exactly the skip/take instructions 3/4, 9/7, 5/7 for T17-3. This is a property of the available words. It does not imply that the words were chosen to provide instructions.

## What was guaranteed?

| Which list | Actually matched | Guaranteed at least once | Guaranteed only by single-window groups | Expected under exchange |
|---|---:|---:|---:|---:|
| 191 editorial choices | 129 | 77 | 60 | 132.28 |
| Their 191 paired orders | 128 | 77 | 62 | 133.15 |
| 88 approved choices | 63 | 39 | 31 | 61.75 |
| Their 88 paired orders | 60 | 32 | 29 | 60.56 |

A group of one leaves no room for exchange. Of the 39 guaranteed matches, 31 have only this kind of guarantee. Eight have at least one larger group forcing a match, like the example above. Of the 27 readable edits with a single original location, 12 were guaranteed. A unique location can be predetermined by the two pairs. The original fixed draw of an address and the subsequent words there are **separate questions**. The guarantee does not extend to them.

* **T01-2, the Arabic greeting.** No group forces the editor’s arrangement. But the chance of finding it somewhere under this exchange is about 99.993%. Of its 35 alternative orders, 24 are guaranteed.
* **T23-1, the Persian selection.** A single eligible window around أعمالهم in [BB00111 ¶24, from word 46](https://portlandiator.github.io/PI_browser/?id=BB00111&paragraph=24&lang=original) forces the pattern at least once. The draw used a *different* location, [the seven-letter run](seven.md). Five of 17 other orders are guaranteed.

## When only one reading makes sense

In 87 of 191 pairs, precisely one version passed the reading test. The editor supplied the accepted version in 78 and the fixed comparison supplied it in nine. In 43 of these pairs both orders had matching numbers. In 12 neither did. The numbers therefore distinguished the two in only 32 pairs. Of these, 19 favored the accepted version and 13 the other. The Arabic split was 9 to 9 and the Persian split 10 to 4. This last division was noticed after looking at the results. It is a small subset with multiple edits from the same paragraph. The original paragraph-weighted comparison for Persian gave p = .362.

The checks also address a worry raised by [the name Jacob](rearranged.md). What if the model rejects perfectly good original language? In 17 of the 24 available primary continuations, both the untouched prose and the original edit continued with ordinary prose received two top grades at **both lengths**. All 17 numerical continuations still failed to carry the passage through six more steps. Across the full 24, none of the 48 ratings at that length was a 3. Both calls gave a 2 in 22 cases. This allows plenty of readable fragments.

## How to check the calculation

For the same normalized middle word within a work, count N windows, L positions with the required left measurement, and R with the right measurement. If L + R exceeds N the match is certain. Otherwise, the fraction of permutations that miss is

```text
choose(N − R, L) / choose(N, L)
```

Multiply these fractions over the groups with that middle measurement and subtract the product from one. Each group has its own independent exchange. The algorithm counts unusable measurements in the denominators. It uses integer fractions for the calculation and prints probabilities as decimals. It checks all placements of two sets up to N = 9, all original match counts and the number of mandatory specifications in each of the five original comparisons.

For each edit subtract the average probability of its other orders. Average within each target, then equally across targets. The resulting expected difference is **3.3231 percentage points**. The original 999 random exchanges gave 3.2857 points on average. The observed difference was 4.7800 points. The [original p = .302](data/order-test.csv) compares the observed result to the distribution of the whole search. The exact marginal calculation checks its center. It does not supply a replacement p-value.

Run `python3 -B research/selection-patterns/pair_audit.py "$OUT/indexed"` after [preparation](replay.md). The **forced** column gives the exact yes or no. The last six columns show the largest group forcing that outcome, the two margins and an example address, left blank when none exists. The **forced_others** column concerns alternative orders of these same amounts. It counts each distinct order once.

**For the next investigation** report how much choice is left under the proposed control before interpreting an exact match. A guaranteed match under a control that keeps pairs fixed can motivate studying the pairs. It cannot supply evidence of additional ordering beyond them. This condition was chosen by the investigators. No assertion follows about other ways to read the Writings.
