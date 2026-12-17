# Does remembering the letters change the reading?

17 December 2026 · [Open reading standard](../../READING.md) · [Previous digit counter](../fourteen/cube.md) · [Four-word test](../word-steps/sources.md)

## Before looking at the new outputs

**Reconstruction.** The Báb gives the units, tens, hundreds and thousands in [BB00016 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=12&lang=original). Compare [BB00247 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=7&lang=original) on three successive transitions. The [Tablet of Letters](https://oceanoflights.org/bab-japa-11-16-fa/) supplies nine rows in digit order, the ceiling, the instruction to disregard repetitions in the disconnected letters, and the article in المتكبر. Keep these instructions local. Reproduce the distinct-letter result, the row sequence and the letter names under a decimal shift. Check the last operation against Bahá’u’lláh’s *Commentary on the Disconnected Letters*, an already known example. Search every BH family representative for other explicit cases. Require الالف before العشرات in a paragraph and المات, المئات or الميات after it. Inspect all hits for the next letter in the same series, with the prior letter allowed to recur. Score statements of a transformation separately from incidental proximity. Check the effect of matching prefixes on the place names (one of و ف ب ل). Treat the commentary on the eleven lines as another exposed check. No inference of independent prediction from known examples.

**New hypothesis.** Is it possible to *compose* the distinct-letter instruction with the digit rows to tell a reader when to advance? The fourteen disconnected letters الم ص ر ك ه ي ع ط س ح ق ن have representatives in all nine rows. Count how often this happens among **all** fourteen-element subsets of the 28 worth 693. We noticed coverage before deciding to count it and started with an incomplete 21-letter comparison. Count each subset once. This is descriptive.

**One reading.** Use the pinned PI [cache and family rule](../order-clues/bridge-plan.md), the same joined-waw words and BH representatives as bridge.records. Start anew at the first word of every record. No clause or paragraph resets. For each word add the values of as yet unseen letters of the current row only, once per distinct letter. Use the exact normalized letters, without merging forms of equal value. When its sum is attained, take the *whole* completing word, clear memory, advance one row and start with the next word. No double use or choice of offset. Ignore the remaining letters of the completing word. Stop at end of work or after two cycles. No changing the output to make sense.

| Row | Letters in any order | Sum |
| --- | --- | ---: |
| 1 | ا ي ق | 111 |
| 2 | ك ر | 220 |
| 3 | ل | 30 |
| 4 | م | 40 |
| 5 | ه ن | 55 |
| 6 | س | 60 |
| 7 | ع | 70 |
| 8 | ح | 8 |
| 9 | ط ص | 99 |

For example ا then ا then ي then ق moves the first register through 1, 1, 11, 111. A ك in that last word cannot pay the next row. The nine sums total 693 automatically. This composition, selecting a word and restarting, are our inventions. The arithmetic inside a row is equivalent to remembering a set. A successful reading would still have to distinguish the numerical *grouping* from ordinary letter frequency.

## Comparisons

Use all works for coverage. For scoring require at least 512 words, both cycles with the rule, and two full cycles with every comparison below. This symmetric restriction addresses varying completion rates. Split by parity of integer SHA256 of machine17/ followed by the PIN. Even is primary, odd is a separate replication using the same rules. The corpus has been used extensively. The split is new to this extraction.

* Compare with 199 distinct permutations of the nine rows and 199 distinct reassignments of the fourteen letters among the same row sizes (random.Random(69317), orders first, shuffle from original each draw, exclude identity and repeated partitions). Use each full program on each work. Also evaluate a memory ablation stopping on *any* hit per row and an order control on the same words in positions 3 1 4 2 7 5 9 6 8.
* Apply the frozen [AB adjacency model](../order-clues/distance-score-plan.md) across the eight joins in the first cycle. Compare both sum over records and best record against the full order and reassignment panels with inclusive upper ranks out of 200. Report the same statistics on the next cycle including the join, even after a miss. For a lead require both families of alternatives to lose on the same statistic at one-sided .025 (two statistics) in both halves and then on continuation. These are reference ranks, since the historical key was not randomly drawn. Report the direction of paired differences with memory removed and same words rearranged. Check sensitivity to unattached waw on selected paths.
* Within each half take the two lowest SHA256 sort keys and four highest scoring remaining first cycles (ties by hash). Record the full positions, including failures, and allow local reproduction of all words. Preserve the following cycle without displaying it during first reading. For each case make four anonymized versions on different sheets, original, same words rearranged, first nonidentity random row order, and nine intact words beginning at the first emission. Use two independent masked model readings per sheet. Both must mark an overlapping continuous span of at least six words with compatible sense, allowing open ends, no insertions or repairs, and excluding plain lists. Require at least half the intact cases to pass for sensitivity. Record partial agreements, formulae, joins already adjacent and publicly available parallels for any close case. If any primary version reaches six, test all such cases, otherwise the longest shared fragment (ties by score then hash) diagnostically. Prepare another masked packet before displaying continuation. Use positions 6–14 and the same controls, require agreement on the whole bridge for a continuing reading. Do not treat selection by score as an unbiased hit rate. No predicted wording, theme or translation.
