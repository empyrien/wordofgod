# The difference between two quotations is twice their opening

Two 19-letter passages at the close of the Báb’s instructions for a circle admit a short mathematical description. We can find the pair **in order without supplying either quotation or any target sum**. A second, purely verbal rule finds the same two. Both descriptions were constructed with knowledge of the example. This is a finding about one transmitted prayer. It does not show how to read a new message.

## See it in four words per line

Read the columns in order. The formula is attested in [INBA 69, p. 151, lines 7–8](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=153) in [the Báb’s Commentary on al-Ḥamd ¶76](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=76&lang=original). The two parts are the ends of [Qurʾān 3.173](https://quran.com/3/173) and [8.40](https://quran.com/8/40). Each line is one excerpt here. These are analytic line breaks, not an assertion about the arrangement of the manuscript.

| | 1 | 2 | 3 | 4 | Sum |
|---|---|---|---|---|---:|
| First ending | حسبنا | الله | **ونعم** | الوكيل | |
| Written abjad | 121 | 66 | 166 | 97 | **450** |
| Second ending | **نعم** | المولى | **ونعم** | النصير | |
| Written abjad | 160 | 117 | 166 | 381 | **824** |

Both lines start with nine letters before the repeated word. The central letter of each 19-letter line is the conjunction و. The first line means approximately ‘God suffices us, an excellent trustee.’ The second praises the protector and helper.

* **Opening** is 121 + 66 = **187**.
* **Difference** is 824 − 450 = **374**, exactly **twice 187**.
* **Midpoint** is 637. Subtract 187 and we have 450. Add 187 and we have 824.

The [Persian phrase compared earlier](measure.md) has whole value 1,274 and opening value 187, so it supplies both the midpoint (1,274 ÷ 2) and the distance. These ways of writing the same equality count as one observation. The additional fact is that **the Arabic itself** supplies the 187 that splits its two halves.

## Find it without naming it

In the [simple spelling](https://tanzil.net/download/) there are 1,144 different 19-letter verse endings beginning at word boundaries. Ignore vowel signs, count each written letter once, and treat final ى as worth ten. Compare the [exact normalization](verify_187.py). No words or target values enter the following search.

| Require of the two different endings | Remaining ordered pairs |
|---|---:|
| Nineteen letters each, four words each (556 possible lines) | 308,580 |
| Also share their third word | **2,134** |
| Also the second weighs the first plus twice the first two words of the first | **1** |

The arithmetic on four-word pairs alone leaves 88. **The same one survives across four versions** using both Tanzil Simple Clean and Uthmani, with and without optionally removing a single initial و. There are respectively 2,134, 2,848, 2,374 and 3,094 pairs before the arithmetic. They overlap. The intersection contains 744 pairs and the union 4,982. They cannot count as four independent discoveries. [Question recorded before the enumeration](balance-no-input-plan.md) · [Output](balance-no-input.json)

**An equally specific verbal alternative.** Start over at the 2,134 possibilities. Require the shared third word to begin with و and what follows it to be the first word of the second line. This again leaves just the same ordered pair in all four searches. In this example ونعم becomes نعم. Moreover, given the first line, simply repeating its third word in a different 19-letter second line selects the right continuation even among all 13,786 possible within-verse extracts, including optional removal of initial و. The number 824 by itself would leave 11 such extracts. Ordinary repetition is a very strong rival. [Verbal comparisons](balance-words.json) · [Rule search](isolation.json)

## How fragile is it?

* Keeping the two lines at four words but releasing the verse endings leaves 12 possible pairs in Simple and 11 in Uthmani. Allowing the change to initial و raises those figures to 14 and 17. Asking that the third word start exactly at letter ten in both lines reduces those figures to one each for Simple and two each for Uthmani. This last choice uses information from the answer.
* Starting from the Persian sums and allowing all earlier cuts gave 119 answers. Adding the new equation cuts this to 11. Only one first half then survives. The other ambiguity is entirely in the second. Using the literal end-of-verse rule with both sums was already sufficient in simple spelling. [Forecast counts](balance-calls.json)
* Keeping final ى as alif gives the second half 815 and the difference becomes 365. A preceding و attached to حسبنا adds six both to the opening and to the first total. An intervening و before the second half adds six, and وهو adds 17. Omitting الله changes the first half by 66. The historical witnesses actually differ on several of these points. In the [independent nested loops](verify_187.py) a value of one for ى gives **zero** joint results in either spelling, though the verbal rule still succeeds. Counting every explicit shadda as another copy for both width and value also gives zero joint results in Uthmani. Under that change the verbal rule selects a different pair, 4.66 then 4.84. [Manuscript notes](measure-controls.md) · [The earlier prayer tradition](hijab.md)
* The Báb [explicitly discusses 11 × 6 = 66](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=26&lang=original), using هو and و to reach الله. A [different passage](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5286&lang=original) quotes verse about multiplying هو by itself. This gives 121, also the value of حسبنا. Bare وكيل is another 66. In the Persian phrase, 110, 77 and 110 start the series and the central word قدر weighs 304, a value [given in the next paragraph of the commentary](../two-counts/README.md). Only two of the 2,991 measured contrast frames begin 110 and 77, just one continues with 110. I found no instruction joining these operations to the prayer. The [screen for instructions](directions.json) found no explicit 187, 374, 450, 637 or 824 in its digit and number-word searches. This is limited by the regular expressions and the corpus. It cannot detect every way to express a number.

## How often does a rule isolate something?

We tried 18 related choices by stopping after word 1, 2 or 3 and multiplying that subtotal by ±1, ±2 or ±3. At 19 letters **five** had unique results in simple spelling. Just the present rule had an identical unique result under all four versions. At all seven lengths 16 through 22 there were 30 single-answer rules in simple spelling out of 126 tried. Another rule also worked across all four versions at length 17. Using three times the first three words produces [5.42](https://quran.com/5/42) followed by [3.76](https://quran.com/3/76). These are two other phrases sharing a word. No special connection is inferred.

For each simulation, we kept all wording fixed and reassigned the values of the alphabet once for all four versions. The question was how often the rule finds **anything unique**. [Plan](isolation-plan.md) · [Results](isolation.json)

| Out of 99,999 draws each | One answer in Simple | One identical answer across all four | Specifically this prayer across all four |
|---|---:|---:|---:|
| All values shuffled | 13,201 | 3,813 | 5 |
| Shuffle within the 1–9, 10–90 and 100–900 groups | 30,233 | 6,082 | 36 |
| Keep ا ل ه و ي fixed | 22,280 | 5,485 | 9 |

The last column would be the right question for a target chosen independently of the rule. We chose the rule from studying that target. These conditional tallies are **not discovery-wide p-values**. Choices such as four words, sharing the third, the boundary, the language, and the original prayer were all available to the researchers.

Across the previously collected 114 pairs of adjacent Qurʾānic fragments 16–22 letters each, only this prayer satisfies the exact half-difference. Only it has 19 + 19 letters, four words apiece and a shared third word in the first place. One additional 19 + 22 pair in [BB00004 ¶41](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=41&lang=original) works after *one* word. That comparison stops after لعلكم, leaving its clause unfinished. Under uniform shuffling, 1,017 of 99,999 runs give some match at the fixed two-word cut in this set. Allowing other cuts and the six factors raises this to 18,825. Requiring both cross-text sums as well on all 5,499 contrast frames and 114 pairs gave zero at the fixed rule (one when shuffling only within magnitudes), and two at the broader family (16 within magnitudes). These controls address only this limited set of choices. [Detailed audit](balance-random.json)

## Does it lead us to a new answer?

[We fixed a trial](balance-plan.md) and [saved the 1,144 calls](https://github.com/empyrien/wordofgod/commit/2b52aaa) before joining them to their continuations. Given a first ending, predict the value of the next. There were **201 single answers**, including the known one, 72 ambiguous cases and 871 giving none. After excluding the motivating records, exact next-word matches for the new predictions were **zero**.

| Source | Distinct endings seen including those split across paragraphs | Different contacts | After exclusions | After exclusions with a unique forecast |
|---|---:|---:|---:|---:|
| Báb class | 183 | 6 | 2 | 1 |
| Bahá’u’lláh class | 90 | 1 | 0 | 0 |
| ‘Abdu’l-Bahá class | 70 | 1 | 1 | 0 |
| Ten [OpenITI books](prayer-sources.json) | 178 | 11 | 8 | 5 |
| al-Jāḥiẓ | 40 | 0 | 0 | 0 |

The exclusions cover already collected pairs in either order, uninterrupted consecutive verses, and contacts involving the original halves. Only six new pairs even afforded a unique prediction, four beginning with the basmala in the older sources. None of the new contacts met the four-word-plus-repetition condition. Reversal and the ±1 controls had no successes. Simple repetition of a whole formula got one in the older books. With the first two sums plus this new constraint, 12 of the 35,164 previous seven-word predictions remain, yielding 11 distinct pairs. All twelve inputs are unmarked and there is still no new contact. [Scores and locations](balance-score.json) · [Fresh trial in the Writings themselves](native.md)

A description that finds two known lines exactly is a useful object to examine. The decisive evidence would be a source giving the procedure in advance, or the successful recovery of another connected passage under the fixed rule. Neither has been demonstrated.
