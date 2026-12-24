# When adjacent words do not require a string of ones

The [primary question](literal.md) used just one representation. A run of eight consecutive words is expensive to describe with individual jumps. Two interval boundaries can describe it cheaply. We tried several ways to exploit that difference, including ways in which high numbers are useful.

## The other nine original procedures

Apply every procedure to the same 50 edits and 50 matched alternatives over the same set of other works. Count distinct recovered selections. Counts in parentheses give starting sites. A complete numerical description must end naturally. [Plan](aqdas-plan.md) · [Results](reverse-results/matches.csv) · [Every occurrence](reverse-results/occurrences.csv)

| What a source supplies | Edits | Controls |
|---|---:|---:|
| Individual letter values as steps | 0 | 0 |
| Word lengths as steps | 0 | 0 |
| Word values reduced to 1 through 19 as steps | 0 | 0 |
| Full word values as absolute positions | 0 | 0 |
| Alternating runs using word lengths | 0 | 0 |
| Alternating runs using reduced word values | 0 | 2 (9) |
| Alternating runs using letter values | 0 | 0 |
| Odd or even as a keep or skip decision | 0 | 0 |
| Pairs of positions bounding intervals | 6 (8) | 7 (57) |

The last procedure is the only one to reproduce an exercise. All six such edits have two kept runs, so **four numbers** specify them. The procedure then continued at the next unconsumed instruction. Across the 16 attempts in §§4–5, six produced no words and ten simply copied an uninterrupted stretch. No two previously separated words came together. The 66 control starts produced four valid cases with a new join in their 132 attempts. [All continuations](reverse-results/continuations.csv) · [Order checks](reverse-results/copy-orders.csv). High scores for copying ordinary prose tell us how strongly that favors the score.

## A different answer for the four illustrative numbers

The Báb’s [commentary on the Sura of Unity](https://oceanoflights.org/bab-inba-014-209-221-ar/) gives several counts for the same word. The [reconstruction](../machine/switches.md) gives 134, 17 and 8 for Ṣamad. To get 17, reduce the letters separately and add 9 + 4 + 4. The last number is the digital root. The commentary does not direct us to turn these into jumps. [Plan and ambiguity](scales-plan.md)

The middle convention really does give consecutive words worth **5, 6, 4, 10**. For example, in [BH00663 ¶14, word 27](https://portlandiator.github.io/PI_browser/?id=BH00663&paragraph=14&lang=original) the four words are قم و قل الهی. Qāf contributes 1, mīm 4, lām 3 and yāʾ 1 on this scale. The result is 1+4, then 6, then 1+3, then 1+3+5+1. It jumps to 5, 11, 15, 25 **and continues to 35 and 40**. We cannot select the ending by hand.

* The illustration occurs [20 times in 19 records](scales/starts.csv), never stopping after exactly four. Seven of [24 orders](witness/four-orders.csv) occur at least as often. With the smallest convention, value 10 is impossible.
* Neither variant recovered a whole edit or a complete control. There were no exercise cases one instruction away. [Complete census](scales/summary.csv) · [Seven close control spans](scales/near.csv). The first numbers of a familiar expression can readily coincide with four supplied numbers in a large collection.

## Charge each target word its own abjad value

A word can now consume hundreds of units. [Three procedures](mass-plan.md) require the exact end of a word, allow a landing in the middle, or begin a fresh count after each landing. Under fresh counting, if two successive target words cost 40 and 50 and the source supplies 70, read the second and start the next count after it. [Algorithm and checks](mass-program.md)

For the two §3 spellings (14,579 and 14,578 units) and the three procedures, **no exercise ended as proposed**. Only the fresh count matched a control to a natural stop. That was B01c eight times at source endings, with no further words for the [planned extensions](mass-results/mass-next.csv). The comparison with the best of six alternatives across 199 reordered collections gave rank 200/200 including ties. [Counts](mass-results/mass-counts.csv) · [Trials](mass-results/mass-ranks.csv)

### What looked better before we kept reading

Fresh counting began with four of our exercises in 15 places. A11 occurred twice, A15 eleven times, C04 and C12 once each. The 15 starts introduce only two different new joins across this set. Every one continues for a further 10 to 19 words in §3. Control B01c occurred as a prefix in 1,021 places under the inventory spelling and 1,013 under the alternative.

For each of the 15, keep reading in §§3–190 without a reset. Test the next 19 words twice, reordering the source steps and then the selected words. Among 4,095 trials of each kind, no case passes both rankings at .05/15. The best worse-case rank is 139/4,096, for BH06181. Three of the 986 complete control continuations beat even the top exercise score. [Prespecified follow-up](prefix-plan.md) · [Sites](more/prefixes.csv) · [Order controls](more/scores.csv)

Of 120 requested judgments 118 returned. The following counts require a complete pair of ratings. A shared span can still have two competing interpretations.

| Material | At least 12 new words in common with two new joins | Both called the entire 22 words coherent |
|---|---:|---:|
| Exercise continuation | 9/14 | 1/14 |
| Matched B01c continuation | 11/15 | 3/15 |
| Same words in exchanged blocks | 6/14 | 2/14 |
| Uninterrupted prose | No jumps by design | 8/15 |

In the one complete exercise reading, [BB00012 ¶44, word 92](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=44&lang=original) supplies the directions. The presented panel starts only three words before the new part. That permits treating ربّکم as a subject. Opening the rest of the preceding text reveals its role in a possessive construction. The attractive interpretation then depends on starting at that cut. [Reported spans](extra-review/spans.csv) · [Unedited responses](extracards-answers/).

The results give a practical distinction. An intelligible partial selection is a good place to begin investigating. It becomes stronger evidence when the unchanged procedure supplies more coherent words than the controls, including across the cut that first drew attention.
