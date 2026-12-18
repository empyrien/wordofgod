# Can an order travel to another work?

[The Báb’s question and answer](../order/anagram.md) · [First plan](orders-plan.md) · [Matched comparison](triples-plan.md) · [Where this led](patterns.md) · [Replay](replay.md)

The question is unusually helpful. Its answer rearranges the same fifteen letters, including repetitions. Repeated letters make **96** different orders possible. None of the 96 reproduced a second eligible case. We then dropped the requirement that the answer occur in any book and asked whether any proposed reading made sense on its own.

## Start with everything that has the right letters

Use the [pinned transcription](../partial-inventory/README.md), including both languages. Set aside the source work BB00506. Look anywhere within a paragraph for exactly fifteen letters in three or more complete tokens. Keep free و as a token. There were 417,325 spans in BB (331,404 distinct word sequences) and 1,137,396 in BH (808,192 distinct). Two different works can contain some of the same text, so require a changed order of letters and no whole word in common.

| Comparison | Unordered pairs with matching letters after those filters |
|---|---:|
| Báb with another work of the Báb | 1,067 |
| Báb with Bahá’u’lláh | 2,794 |
| Bahá’u’lláh with another work of Bahá’u’lláh | 3,135 |
| All | 6,996 |

Test both directions, 13,992 ordered comparisons. For each letter in the original question, gather the positions where it occurs. Do the same in the known answer. A new pair can follow one of the 96 orders exactly when the two new collections of letters in **each** corresponding group agree. Checking all 96 individually gave the same answer. To allow a single replacement anywhere, also search outside the equal-letter pairs. At least one of two disjoint sets of groups must be exact even if one letter is wrong. The two preliminary passes gave 77,125 and 1,245 eligible comparisons before verifying the full distance. The passes can overlap.

**Zero exact and zero one-substitution cases.** Known and artificial examples worked, including a check at each number of replacements from 0 to 15 on distinct labels. This is a narrow test. It does not allow inserted or omitted letters. The conditional expectation after randomly relabelling the answer groups is only 0.000274 successes summed across directions. Zero supplies little evidence against other orders or a rare mechanism. The planned shuffle following a hit was unnecessary. [Method](anywhere.py) · [Totals](results/anywhere.json.gz)

### Let the order itself be unknown

The 2,794 cross-author pairs correspond to 7,039 combinations of occurrence sites. At 327 of them the next fifteen letters also formed three or more complete words on each side. At 318 sites the next nineteen did. Those represent 203 and 198 distinct initial pairs. No next block matched even its inventory of letters at either length.

Could **any one order**, not necessarily among the 96, work twice? Put two examples one above the other. Each column is now a pair of letters. An order that moves both rows together exists exactly when the same columns occur with the same multiplicities on the other side. This checks every possible permutation by comparing fifteen columns.

Of 3,901,821 two-example comparisons, 85 admit a shared order. **All reuse at least one word across the two examples.** Eighty also repeat a whole unspaced side or have fewer than seven distinct letters. Two more cannot supply different records on each side. Among the 2,097,800 comparisons meeting all the original requirements, zero work. The rule identified the planted positive controls. The [locations](results/consistency.json.gz) include all 85, so a different assessment can be tested directly. [Program](consistency.py)

Looking at the five with enough distinct letters and changed sides led to three explanations. Moving a free conjunction explains three, a change of Arabic word form explains one, and [two names and six other letters](patterns.md) explain the last. This was exploratory follow-up on exclusions.

## Leave the message open

Use the [103 Persian questions in the Kitáb-i-Aqdas](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8). The published answers are excluded from extraction and scoring. Joining letters without spaces leaves 69 questions with 30 letters and 43 with at least 60. From the beginning, rearrange two consecutive blocks of 15 letters with the same map. There are 6,624 question and map combinations. Never shift the start. Save the next 30 for continuation.

For each combination score the weaker block by the likelihood of its letters in context. The two models learn conditional probabilities from 6,061,053 letters of the Báb (excluding BB00506) or 8,086,369 letters of ‘Abdu’l-Bahá. Each averages the log probabilities using the two and three preceding letters, with 0.1 added to counts, from the fourth letter of each block. No windows cross a training paragraph. Shuffle the answer labels 999 times and repeat the entire selection. The table includes ties and the observed outcome. Apply Holm correction to all four comparisons.

| Character model | Choice | Question for reading | Raw p | Adjusted p |
|---|---|---:|---:|---:|
| Báb | Best individual output | 54 | .666 | 1 |
| Báb | Best map across questions | 31 | .049 | .196 |
| ‘Abdu’l-Bahá | Best individual output | 46 | .823 | 1 |
| ‘Abdu’l-Bahá | Best map across questions | 5 | .176 | .528 |

Even the best rearranged text scored below 19 and 34 of the 69 intact passages respectively. To check that an answer can be detected, take each scorer’s **strongest intact** passage (questions 21 and 54) and invert the first rule on its two blocks. Its original text ranks first among the 96 alternatives in each case. This favorable control cannot estimate sensitivity to subtle writing. [Scores, choices, positions and hashes](results/unseen.json.gz) · [Program](unseen.py)

### Could two readers read the same thing?

Two fresh-context AI readers received the same 24 anonymous 30-letter strings in different orders. They could insert spaces and let a sentence continue beyond the fragment. No target topic or known text was required. The criterion was at least four shared consecutive words with the same boundaries across the midpoint and both readers judging a syntactic connection there.

| Material after deduplication | Strings | Passed |
|---|---:|---:|
| Proposed openings | 4 | 0 |
| Their available continuations | 2 | 0 |
| Optimized alternatives | 8 | 0 |
| Additional alternatives with the very same input letters | 4 | 0 |
| Intact question excerpts | 6 | 5 |

The readers each marked the same five intact excerpts. Two alternatives also belonged to the same-letter set and count only once. The readers used the same model. These are fallible judgments with a check on their ability to recover intact prose. [Segment lengths and votes](letter-divisions.json) · [Joint scoring](judgments.py) · [Scores by anonymous ID](results/divisions.json). Regenerate the strings from the local edition with [the replay guide](replay.md).

## Why the initial comparison looked promising

The two best common orders agree on 13 of 15 slots. Both preserve letters 8–10 in a row and 12–14 in their original places. Even ordinary pieces of words can then score well. The [next plan](triples-plan.md) froze a more exact comparison before trying them on the Arabic and Persian *Hidden Words*. Keep those two runs, keep letter 6 in slot 6, and introduce no other fixed points or forward adjacencies. Of the 8! assignments of the remaining slots, 11,974 meet the conditions. The two orders are included. Ordinary comparison uses 9,999 random permutations. The two blocks begin at letters 1 and 31 of the bodies, excluding the addresses as in the previous parser.

| Language and start | Passages | Unrestricted p, BB / AB | Same intact stretches p, BB / AB |
|---|---:|---|---|
| Arabic, 1 | 71 | .0239 / .0289 | .7867 / .6041 |
| Arabic, 31 | 42 | .0135 / .0446 | .4224 / .8304 |
| Persian, 1 | 82 | .0346 / .0283 | .5688 / .6676 |
| Persian, 31 | 79 | .0951 / .0228 | .8124 / .5635 |

With unadjusted p below .05 the tally changes from **7 of 8 to 0 of 8**. All eight matched p-values equal 1 after Holm correction. The questions on which the choices were made have matched ranks .0327 and .1556. They are training comparisons. No additional reading follows from these scores. A future test should match the amount of intact source language before deciding what looks unusual. [Program](triples.py) · [Full comparison](results/triples.json.gz)
