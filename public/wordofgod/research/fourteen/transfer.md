# Can a number and a rhyme recover a missing name?

**Follow-up.** [Number and neighboring words](../constraints/README.md) uses actual written numerals in place of a value supplied by the experiment. [The initials of three invocations](../constraints/letters.md) give a separate test of how much the shared ending can determine.

Cover one name in invocation 20 of Bahá’u’lláh’s [Long Healing Prayer](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583990308/1). Keep the outer names in their original order.

| First | Middle | Third |
| --- | --- | --- |
| قيوم | ? | علوم |

Both visible words end in **وم**. The first begins with **ق**, worth **100**. Among 85,578 distinct normalized spellings with computable abjad values in the Báb’s original-language records, **191** end in those two letters. **171** sum to 100. Just **one** satisfies both conditions.

**ديموم** gives د = 4, ي = 10, م = 40, و = 6, م = 40. The total is 100. That is the middle name in [the prayer, ¶21](https://portlandiator.github.io/PI_browser/?id=BH00870&paragraph=21&lang=original).

The numerical association has a specific source. In the same reply, the Báb gives **ديموم with 100** in [¶17](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=17&lang=original), identifies **qāf** as its letter in [¶21](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=21&lang=original), and brings **القيوم and الديموم** together in [¶40](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=40&lang=original). [Ocean of Lights transcription](https://oceanoflights.org/bab-camb-21-065-077-ar/)

**We knew the answer before devising this check.** The Báb gives the association. Taking the first letter of the preceding name as the clue is our proposal. It recovered no additional middle name in the 36 other qualifying lines or the 14 other triples tested. The example shows how two constraints can identify a single word in a specified vocabulary. Its value as a predictive rule remains unestablished.

## Why the source matters

The two names occur together in an earlier devotional tradition. [Al-Ṭabrisī, *Iʿlām al-warā*, vol. 2, p. 187](https://ablibrary.net/book_content/b/1539/187?lang=en) has Daymúm before Qayyúm with another name between them. In the Báb’s records, eight paragraphs contain both names when allowing the definite article. Three contain the bare pair next to each other in reverse order to the Long Healing Prayer, including [BB00011 ¶160](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=160&lang=original). The search found no direct forward pair under the [specified bare spellings and formula](rhyme-plan.md). Shared devotional vocabulary and rhyme are credible explanations. Direct borrowing and an additional message would each need further evidence.

The Báb’s reply gives seven values. The following table uses **bare** word forms. The [Ocean of Lights reading](https://oceanoflights.org/bab-camb-21-065-077-ar/) supplies هو beside eleven, while the PI text has the number at this point without that pronoun. The first and last examples occur with articles. The printed parenthesis 1,011 next to المظلل is problematic. The whole word gives 1,031, and مظلل alone gives 1,000. These choices matter.

| Value | Example | Distinct BH spellings at this value | Occurrences of this example |
| ---: | --- | ---: | ---: |
| 10 | حب | 32 | 1,243 |
| 11 | هو | 41 | 18,140 |
| 100 | ديموم | 145 | 1 |
| 101 | عال | 178 | 6 |
| 110 | علي | 187 | 47,252 |
| 111 | اعلي | 184 | 6,287 |
| 1,000 | مظلل | 38 | 0 |

These counts use standalone normalized tokens. Conjunctions and articles can create new forms. Normalization can also merge words of different meanings, including the preposition *ʿalá* and the name ʿAlí. The single ديموم is word **373** of the 935 normalized words in the prayer, counting the opening. Word 100 is يا. None of the six in-range addresses yields its corresponding bare example. [Vocabulary and conventions](counts.json) · [Positions in the prayer](rhyme.json)

## What happens when the answer is covered elsewhere?

The [initial benchmark](rhyme-plan.md) takes all 37 paragraphs of the prayer that open with three repetitions of بك يا followed by one word apiece. Take the longest written ending shared by the outer words up to two letters. An empty ending allows any word. The vocabulary comes entirely from **651 nonempty BB records**. A unique result is correct only if it matches the normalized middle spelling exactly. The target spelling occurs somewhere in that vocabulary for 29 of the 37 lines.

| Information supplied | Correct unique | Wrong unique | Several choices | No choices |
| --- | ---: | ---: | ---: | ---: |
| Ending only | 0 | 0 | 37 | 0 |
| True middle value only | 0 | 1 | 36 | 0 |
| Ending and true middle value | 7 | 1 | 25 | 4 |
| Ending and all seven source values | 1 | 4 | 28 | 4 |
| Ending and value of first initial, retrospective | 1 | 0 | 14 | 22 |

The third row measures what we could do **if someone gave us the missing number**. Beyond ديموم it uniquely recovers قدسان, مشهور, جميل, قدوم, معاذ and مستغاث. Its wrong unique result is روف against رؤف, a spelling distinction the score retains. Only two actual middle words have values in the seven-number set, ديموم at 100 and عالي at 111. Adding the other seven stages covers no more middle words.

The very next line after the motivating example gives a useful counterexample. In [¶22](https://portlandiator.github.io/PI_browser/?id=BH00870&paragraph=22&lang=original), عظوم and كروم also end in وم. The seven-number filter predicts ديموم again. The actual middle is **قدوم**, worth **150**. Its correct value would select it uniquely. The initial of عظوم is worth 70, so that rule also fails.

[**Follow-up fixed before testing other records**](https://github.com/empyrien/wordofgod/commit/bc76940) · [Exact definitions](other-prayers.md) · [Every target and prediction](other.json)

Outside this prayer the two invocation patterns yielded 20 occurrences in nine BH records, comprising 14 different triples. The seven-value filter included the actual middle spelling in **zero**. Requiring the same ending and an adjacent pair from the Báb’s texts also failed in either direction. Only one triple had a shared final letter, and some matches are ordinary forms of address. This sample offers little coverage of rhymed prayers. We retained every case. The first-initial rule was added **after** both sets were seen. [Initial values, pair locations and all 51 checks](initial.json) · [Code](initial.py)

## What if the fourteen numbers are book addresses?

The [fourteen stages](README.md) naturally give seven pairs of consecutive positions, from 10–11 to 1,110–1,111. We [published a separate test before extraction](https://github.com/empyrien/wordofgod/commit/35678153562949d2c311b98bed3ffe2fc256b1b4). All **721** BH records long enough to contain those positions were included. Each pair was kept intact. We scored only the six newly created joins between pairs using 2,399,945 within-paragraph word pairs from 10,940 shorter records, including two empty ones. That prevents an extraction from getting credit for words already next to each other. [Exact scoring and hypotheses](protocol.md)

| Reading | Orders at least as strong out of 5,040 | Joins attested in shorter works |
| --- | ---: | ---: |
| Commentary on the Disconnected Letters | 3,984 | 3 of 6 |
| Arabic Hidden Words | 2,520 | 1 of 6 |
| Persian Hidden Words | 1,302 | 3 of 6 |
| All targets together | 160 | All six in 0 of 721 |
| Consecutive prose control, all targets | 1 | All six in 267 of 721 |

For the joint comparison we applied each possible order to all records together. The unadjusted tail was 160 / 5,040 = .0317. The smallest individual count was 24. **None survived the predeclared Holm correction** across 722 comparisons. All adjusted values were 1. Seven extractions had five attested joins. The consecutive prose benchmark used the first eligible paragraph of each target. It had no missing controls.

An [exploratory check specified after the scores](nearby.md) retained the short distances while moving four groups of positions up to four words either way. Of 6,561 alternatives including the original, 2,400 equaled or beat it on the 719 records long enough for every shift. Moving the whole pattern forward one word also beat the original. Overlapping records, fixed positions, formulaic openings and rhetorical organization limit the permutation model. We have no verified sentence to translate. [All words, positions and scores](address-results.json) · [Nearby comparisons](nearby.json)

## What would count as a stronger clue?

[In the commentary, ¶43](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=43&lang=original), Bahá’u’lláh describes raising two alifs to the tens, obtaining twenty, and subsequently joining with nūn. [Stephen Lambden, section XLV](https://hurqalya.ucmerced.edu/node/451/) reads twenty as kāf and the combination as كن, “Be!” That reading is an interpretation of the wording in the [Arabic text](https://oceanoflights.org/bahaullah-st-145-ar/). It is a useful example of a numerical step accompanied by a separate constraint on the next letter.

[Paragraph 56](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=56&lang=original) describes four levels, writing the letters’ *istintāq*, dividing into four and applying different operations. The useful missing evidence is a worked example that specifies the operations and where the input begins. Such an example could fix a prediction of a missing value **before** seeing the answer. [Reproduce all tests](README.md)
