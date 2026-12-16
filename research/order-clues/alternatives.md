# Where the numbers run out of information

A good place to look for a second clue is a place where a real author uses two words of **equal length and value** in the same position. We can demonstrate this problem in Bahá’u’lláh’s own text. It is possible to know exactly how many letters to supply and what they must add up to, yet still be unable to recover the word.

## One change inside fourteen words

| Nine preceding tokens | Word in the gap | Four following tokens | Complete span |
| --- | --- | --- | --- |
| بانه لا اله الا هو و ان عليا قبل | محمد | مظهر ذاته و مظهر | 41 letters, sum 3,962 |
| بانه لا اله الا هو و ان عليا قبل | نبيل | مظهر ذاته و مظهر | 41 letters, sum 3,962 |

Read each column in the order shown. The phrase uses ‘Alí *before* a second name. Muḥammad gives 40 + 8 + 40 + 4. Nabíl gives 50 + 2 + 10 + 30. Both equal **92**. The inflection عليا has a final alif. The diagram uses the letters in the sentence and retains it.

* **Muḥammad.** [BH00029 ¶17, token 240](https://portlandiator.github.io/PI_browser/?id=BH00029&paragraph=17&lang=original). [Printed Asrár-i-Áthár, vol. 5, p. 323, left page, lines 6–7](https://bahai-library.com/bahailib/431.pdf#page=175). The next word after the common right side is آياته.
* **Nabíl.** [BH04148 ¶2, token 19](https://portlandiator.github.io/PI_browser/?id=BH04148&paragraph=2&lang=original). [INBA 36 p. 92](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=93) and [INBA 71 p. 255](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=258). The next word is امره.
* **Nabíl again.** [BH03456 ¶3, token 14](https://portlandiator.github.io/PI_browser/?id=BH03456&paragraph=3&lang=original). [INBA 36 p. 146](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=147) and [INBA 71 p. 316](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=319). This copy also continues with امره.

There is a reason to treat the last two as a single comparison. Their catalogue recipients differ, but removing paragraph boundaries gives 101 identical initial tokens and 199 shared five-token strings out of 210 distinct ones in the shorter record. The common span appeared shorter because a paragraph break falls in a different place. [Comparison code](dependence.py) · [Measured overlap](dependence.json)

Even a flawless algorithm receiving this span with a blank, the exact written length, all neighboring word totals and the total of the whole span gets **the same inputs for two different answers**. It must fail on at least one. A longer span, an individual letter, a source identifier or a different cue could distinguish them. The theological connection is already explicit elsewhere. Compare [Bahá’u’lláh, BH00020 ¶41](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=41&lang=original) and [Stephen Lambden’s presentation of the commentary on the disconnected letters](https://hurqalya.ucmerced.edu/node/451/).

## Try predicting the word

The strict lead starts with لا and ends with قبل in the table above. We knew the aggregate counts, nine محمد and eleven نبيل in 19 records. We allocated eight previously exposed records to training, one example apiece. The one additional occurrence in those records was recorded separately. The other eleven first occurrences were withheld from the predictors. The [plan](choice-plan.md) and [forecasts](https://github.com/empyrien/wordofgod/blob/0a2a8a1/research/order-clues/choices.json) preceded the [answers](choice-scores.json). This is a precommitted prediction in familiar data.

Give 8, 4, 2 and 1 point for exact matches to the next four words of a training example. Take the majority among the best examples. The controls used the abjad values instead, then the four words before the whole prefix in nearest-first order. All three methods scored **5/11**. The training majority alone would get 4/11. The strongest fixed answer in the test data would get 7/11. The numerical and literal right-hand forecasts were identical. The left method fell back to training frequency four times. Dropping exact training continuations left all eleven. For each method 210 of 330 possible assignments of seven and four labels performed at least as well. The single-test tail is .636 and all three Holm-adjusted values are 1. No call was possible from the three-position outputs عدم and علن or their totals in the next four tokens.

The [wider search](frames.py) counted all explicitly listed forms of ‘Alí just before قبل and these two names. It found 67 and 68 examples in the BH partition, 19 and 5 in the BB partition. These totals are descriptions of an overlapping, spelling-dependent collection, with no numerical inference. The 9 + 4 match is the longest combined common flank across different recorded works with opposite answers. [All counts and longest contexts](frames.json)

## Search for every similar exchange

The [precommitted rule](exchange-plan.md) holds four tokens on each side fixed, within one paragraph per record. The alternatives must occur under different catalogue IDs, have the same length of at least two written letters and have scorable spellings. Ignore permutations. Cancel shared letters after ordinary project spelling folds. Count each remaining difference once, in either direction, even if several contexts or several word pairs display it. Remove the محمد / نبيل difference everywhere, including affixed forms. This test asks whether the usual abjad weights yield more equalities than alternative weight assignments on the very same comparisons.

| Source | Remaining differences | Equal | Full shuffle mean and upper tail | Within decimal groups mean and upper tail | Holm on larger tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Báb | 17,403 | 30 | 21.289 · .0709 | 24.514 · .1809 | .1809 |
| Bahá’u’lláh | 1,337 | 5 | 1.532 · .0226 | 1.842 · .0381 | .0762 |
| ‘Abdu’l-Bahá, descriptive | 159 | 1 | .169 · .1567 | .112 · .1050 | outside family |

Neither source passes the agreed .05 test. Each calibration uses 9,999 random keys, linked spelling variants, upper tail including ties, and one added to numerator and denominator. Blocks are 1–9, 10–90, 100–900, 1000. The test randomizes the weights. It leaves repeated phrases, morphology, syntax and subjects in the data. It cannot distinguish deliberate juxtaposition from the effects of the historical distribution of letters.

Before collapsing changes and dropping the known pair, the Báb had 32 equal word pairs out of 20,718 and Bahá’u’lláh 6 of 1,807. Changing to six tokens on each side leaves 3/1,773 and 0/179 distinct differences after exclusions. With two each side the figures are 88/55,569 and 57/34,262. We did not select a width by the smallest tail. [Full data](exchange.json) · [Enumeration and calibration](exchange.py) · [Independent recount](checks.py)

### Every remaining four-token match in Bahá’u’lláh

| Two written forms | Value | One pair of locations | Caution |
| --- | ---: | --- | --- |
| فرمايد · فرموده | 335 | [BH00814 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00814&paragraph=7&lang=original), [BH11742 ¶5](https://portlandiator.github.io/PI_browser/?id=BH11742&paragraph=5&lang=original) | Ordinary Persian morphology. The same change appears in نمايد and نموده in the commentary collection. |
| السلام · الصلوة | 162 | [BH04418 ¶1](https://portlandiator.github.io/PI_browser/?id=BH04418&paragraph=1&lang=original), [BH07396 ¶1](https://portlandiator.github.io/PI_browser/?id=BH07396&paragraph=1&lang=original) | Changing و to ا in the second word breaks the equality. |
| في · من | 90 | [BH04827 ¶3](https://portlandiator.github.io/PI_browser/?id=BH04827&paragraph=3&lang=original), [BH04554 ¶2](https://portlandiator.github.io/PI_browser/?id=BH04554&paragraph=2&lang=original) | Frequent prepositions, five contexts. |
| سمو · علو | 106 | [BH01899 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01899&paragraph=2&lang=original), [BH00375 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00375&paragraph=2&lang=original) | Related terms for height. The same subtraction explains the earlier [two addresses](../equal-names/README.md). |
| العلام · المنان | 172 | [BH01826 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01826&paragraph=2&lang=original), [BH02581 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02581&paragraph=2&lang=original) | Two different frames. One is independently readable in [the next study](cadence.md). |

The last pair occurs between اله الا هو العزيز and و الصلوة و السلام in the transcriptions. The two records cite Or 15717.256 and Or 15700.246 / 15711.143. We did not inspect these British Library copies. These are openings, with possible secretarial text. A second frame in the same inventory is particularly useful because the originals or published editions can be checked and the previous word supplies a cue.

## The same subtraction in two related works of the Báb

The two differences shared across the primary authors are ف + ي = م + ن = 90 and **ع + ل = ن + ن = 100**. In the latter the Báb’s forms are علمه and مننه (145). They occur in [BB00003 ¶3195](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3195&lang=original) and [BB00016 ¶119](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=119&lang=original). [Bayanic D 404, right, lines 2–5](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-404.jpg) confirms the first series. The other record is the *Summary of the Book of Names*. It repeats the first series as well, at [¶63](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=63&lang=original). A summary and its longer counterpart are a single book family.

| Row | Opening | Noun | First closing | Second | Third |
| --- | --- | --- | --- | --- | --- |
| 17 | اعلم | علم | علام | عالم | عليم |
| 70 | امنن | منن | منان | مانن | منين |
| Abjad for either row | 141 | 140 | 141 | 141 | 150 |

The five equalities come from related forms of the same two roots. They should never be multiplied together as independent probabilities. The number 100 can also be made with س + م. A common total is a constraint, with several solutions.

## Could the rest of the table predict the next word?

Of 361 rows, 307 have unique five-value profiles. There are 22 pairs, two triples and a group of four. From profiles with exactly two members, exclude 17/70 and the earlier 31/34. Use the three closing columns with an article, unique source spellings, equal length, same column and a nontrivial change. That leaves **84** directed mappings. The [plan](twin-plan.md) specified all rules before predicting. The [60 calls and digest of the other forecasts](https://github.com/empyrien/wordofgod/blob/59105ed/research/order-clues/twin-calls.json) came before scoring.

A training frame containing an eligible member supplied its counterpart. We required the indicated counterparts to agree and predicted the covered word in another work, without observing its length, value, article or whether it had changed. The reserve used identifiers ending in 8 or 9. **Zero of 60** predicted words were correct across 56 records, 60 paragraphs and 20 different two-sided contexts. The most common training word was right 35 times. Even among 54 actual changes of word, scores were 0 and 29. No paragraph recovered in full. All 60 forecasts were novel to their training frames.

The predicted words were الدريج (23), الكوين (22), النفاخ (14) and النافخ (1). None occurred in the reserve. Eleven distinct relevant forms occurred in training, eight in the reserve. Only الخالق and النافخ were both attested as members of the same new mapping across all BH data. This is a severe vocabulary limitation, and it makes indiscriminate exchange implausible. With one word on each side, 0/5,956 against 1,011. With the two known row pairs alone, 0/1,547 against 756 and 0/30,292 against 7,536. **These are overlapping diagnostic opportunities**, not independent experiments. [Score details](twin-scores.json) · [Program](twins.py)

In the separate structural test, remove prior rows, prior differences and pairs seen in four-token contexts. For the two-token comparison, 273 candidate row pairs supplied 265 distinct changes in the five columns. None matched. The two random-key means were .078 and .054. With one-token contexts there were 1,879 pairs and 1,820 changes, also zero, against .357 and .608. The expected counts are small. A null result here has little power. The four-word column is the exclusion reference, so it has no remaining opportunities by construction. [Structural counts](twin-contexts.json) · [Program](twin_contexts.py)

**The next question was which earlier words distinguish the choices.** See [the fixed predictions using the ending before the phrase](cadence.md).
