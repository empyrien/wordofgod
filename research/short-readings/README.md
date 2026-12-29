# Do the words after a mark carry a thought?

**28 December 2026 · Arabic and Persian.** In [an earlier study](../two-openings/README.md), a rule that assembled prayers supplied much of the grammar itself. Here we let the source decide what kind of words came next. We tested addresses to the Temple, text beside Qur’án parallels, patterns of written letters and five abjad values. **No new connected passage survived.** Two openings stood out on a measure of word order. Both lost their advantage on the next four pieces.

[Source passages and selection rules](sources.md) · [Individual readings](data/outcomes.csv) · [Reproduce or prepare an outside reading](replay.md)

## Short readings

Could a reader follow one specific thought through every cut, first in a short selection and then through its extension? Neither the subject nor the words were specified. Open sentence edges were allowed. Readers saw Arabic or Persian without method labels. Each row had two ratings at each length. A pass here requires all four grades to be 3, meaning unbroken discourse. A discovery would require further checks on meaning, sources and replication.

| Selection | Experimental, both lengths | Continuous source, both lengths | Shuffled, both lengths |
|---|---:|---:|---:|
| [Members and addresses to the Temple](sources.md#twelve-addresses) | 0/3 | 3/3 | 0/3 |
| [Around Qur’án parallels](sources.md#around-a-quotation) | 0/4 | 1/4 | 0/4 |
| [After three written marks](sources.md#written-marks) | 0/12 | 9/12 | 0/12 |
| Highest scores at the cuts by mark and language | 0/14 | 13/14 | 0/14 |
| Largest advantage over other orders by mark | 0/8 | 6/8 | 0/8 |
| **All appearances** | **0/41** | **32/41** | **0/41** |

The 41 main appearances contain **37 distinct readings**. Four reappeared under a second ranking. The continuous controls also contain 37 distinct readings. Of those, 28 passed every time and one more passed once and failed once. The two readers agreed on top marks for 33/41 continuous openings and 36/41 full passages. No experimental selection passed jointly even at one length. The same holds for the shifted cuts and other alternatives. The low success rate for genuine contexts near quotations limits our confidence there. [Repeated texts](data/repeated-displays.csv) · [Source overlap](data/overlap.csv)

## After five numbers

Take a word worth **5, 9, 19, 95 or 361** in written abjad. Keep the next three words. Continue in the same work and language, leaving room on both sides for comparison. Apply the same procedure separately to opposite dotted and undotted words, alternating letters and words that read the same backwards. Only groups of twelve complete selections qualify. The first eight give 24 opening words. The last four supply 12 further words, kept out of the ranking.

We found **2,660 groups in 591 inventory records**. Each has a comparison beginning one word later. We excluded [104 previously exposed or ineligible identifiers](data/trail-excluded.csv). The groups are disjoint within a work, language and rule. A source can serve more than one rule. This is an exploratory use of a collection studied before.

| Mark | Groups of twelve | Records used | Most frequent numerical trigger |
|---|---:|---:|---|
| 5 | 1 | 1 | جاء · 6/12 |
| 9 | 81 | 67 | بهاء · 808/972 |
| 19 | 35 | 19 | واحد · 153/420 |
| 95 | 181 | 107 | فيه · 815/2,172 |
| 361 | 16 | 8 | كلشيء · 175/192 |
| Opposite words | 478 | 212 | |
| Alternating letters | 525 | 280 | |
| Reversal | 1,343 | 509 | |

[Plan](trails-plan.md) · [All work and word coordinates](data/trail-blocks.csv) · [Tails shorter than twelve](data/trail-counts.csv) · [Trigger spellings](data/numeric-forms.csv)

## Moving the pieces

At each of seven cuts we counted whether the new adjacent pair and each of the two triples crossing the cut occur in a separate index of ‘Abdu’l‑Bahá's paragraphs. Each contributes at most one point. No credit is given for the words already together inside a piece. This measures familiarity at a join. It cannot judge a whole sentence.

The top score was **14/21**. After a reversible word in [BH00248 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00248&paragraph=3&lang=original), the reading gave **هو و انّا** eight times in a row. The displaced leader in BB00483 likewise repeated **ربّ السّموات و**. All 999 searches after shuffling whole pieces equalled or exceeded the best score. [Winners](data/trail-winners.csv) · [Search maxima](data/trail-maxima.csv)

After seeing the repetition we [specified another comparison](difference-plan.md). What does placing the pieces in source order add to the score? Subtract the mean of all 40,320 orders of those same eight pieces, counting positions even if words repeat. Constant repetition now earns zero.

| Opening | Score | Mean of all orders | Advantage | Orders at least as high |
|---|---:|---:|---:|---:|
| [BH00026 ¶¶42–52](https://portlandiator.github.io/PI_browser/?id=BH00026&paragraph=42&lang=original) · Arabic, after alternating letters | 9 | 3.75 | +5.25 | 186/40,320 |
| [BH00169 ¶¶22–44](https://portlandiator.github.io/PI_browser/?id=BH00169&paragraph=22&lang=original) · Persian, one later after 9 | 10 | 4.75 | +5.25 | 59/40,320 |

These were the only two openings tied for the largest advantage. The Persian figure looks rare in isolation. We chose it after comparison across 5,320 openings. **338 of 999** shuffled searches of the same size reached at least that advantage, including 82 ties. With a plus-one adjustment the estimate is **0.339**. Restricting to the immediate arm yields 0.167. Shuffling preserves the pieces and assumes their order is exchangeable, a simplification for literary material. [Exact local counts](data/difference-blocks.csv) · [Search comparison](data/difference-maxima.csv)

## Four more pieces

Repeat the scoring only at cuts 8–9 through 11–12. Keep piece eight in place. Arrange the next four pieces in every possible order. Here is the result of the [reserved comparison](last-plan.md) on those two opening leaders.

| Continuation | Score in source order | Mean of all orders | Orders at least as high |
|---|---:|---:|---:|
| Arabic | 3 | 4 | 24/24 |
| Persian | 1 | 1.25 | 24/24 |

**In both cases the source order scored at the bottom.** Both readers gave each opening and full reading a 1, meaning separate fragments or a formula. In the Persian opening all eight cuts originally fell after بهاء, immediately before الله. Moving one word later simply read after the same two-word name each time. The text also contains a servant's framing words and reported speech. An inventory identifier alone cannot establish the speaker of every line.

[All continuations](data/last-blocks.csv) · [Ranked cases](data/last-winners.csv) · [Outcomes, IDs 414cf9d9 and 491f2d72](data/outcomes.csv)

## What the numbers selected

The apparent advantage of **361** deserved a check. In 12 of 16 opening groups the immediate cuts scored higher than the cuts one word later, with three ties. Only eight scored above their own mean over all orders. All 16 groups came from eight Arabic records of the Báb.

For the four reserved pieces we gave each record equal weight. Six of eight beat their displaced comparisons and two tied. After subtracting each side's mean over its 24 possible orders, only three beat the alternative, four tied and one lost. Against other orders of the immediate pieces alone the tally was three above mean, three equal and two below. [Per record](data/last-works.csv) · [By rule](data/last-summary.csv)

In **175 of 192** places 361 picked the same joined spelling, كلشيء. Ignoring the separate hamza would leave only 17 of these original 192 marks at 361. This checks loss of existing sites only. The inventory also prints the expression as two words. These are frequencies across records, without a manuscript comparison of the same passage. For 9, 687 of 972 occurrences were بهاء followed by الله. A numerical rule can therefore select a familiar expression again and again. A useful future comparison would hold that expression fixed and test whether the number adds anything elsewhere.

[Spelling check](context-plan.md) · [Joined and separate forms](data/spellings.csv) · [Trigger summary](data/numeric-summary.csv)

## Scope

Claude suggested the Temple and quotation approaches and helped tag verbs and assess readings. Both panels used separate calls to the same requested model. The CLI recorded `claude-opus-5-6` and warned that it did not recognize the model name. We have no independent human review of these packets. The readings and generated combinations are experimental. None should be cited as words of the Báb or Bahá’u’lláh. These results narrow the specific procedures above. They cannot settle whether other meaningful structures exist.
