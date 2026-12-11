# Predicting the first word of seven

**Six words in a Persian tablet by Bahá’u’lláh pointed to a seventh.** The Báb gives one sequence of the stages of creation in [BB00064 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00064&paragraph=3&lang=original). In [BB00029 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00029&paragraph=3&lang=original), He reverses the fifth and sixth terms. We specified both orders before searching Bahá’u’lláh’s records.

| Place | BB00064 | BB00029 | Working English gloss |
| ---: | --- | --- | --- |
| 1 | مشيّة | مشيّة | Will |
| 2 | إرادة | إرادة | Purpose |
| 3 | قدر | قدر | Predestination |
| 4 | قضاء | قضاء | Decree |
| 5 | إذن | أجل | Permission / fixed term |
| 6 | أجل | إذن | Fixed term / permission |
| 7 | كتاب | كتاب | Book |

**Later source comparison.** In the [Báb’s commentary on the Hidden Treasure](guidance.md), the same order as BB00064 organizes an entire saying. Four single words and three two-word expressions each receive a stage. We found this example after the predictions below.

## From an incomplete result to a checkable prediction

The first program showed six terms at positions 22, 24, 26, 28, 30 and 32 of BH00634 ¶2. The order matched the last six entries of BB00064. We had the sequence and token positions but had not opened the surrounding text. We [committed a prediction](https://github.com/empyrien/wordofgod/commit/9fd6106) that position 20 would be the missing first term and 21 the conjunction و. We allowed a short list of spellings and prefixes. The second prediction specified positions 33, 34, 36 and 37 of ¶11, where the first pass had taken an earlier occurrence of قدر.

| Location | Prediction | Reading after opening |
| --- | --- | --- |
| [¶2, words 20–21](https://portlandiator.github.io/PI_browser/?id=BH00634&paragraph=2&lang=original) | Will, then “and” | بمشیّة و |
| [¶11, words 33–34](https://portlandiator.github.io/PI_browser/?id=BH00634&paragraph=11&lang=original) | Will, then “and” | بمشیّة و |
| ¶11, words 36–37 | “and”, then predestination | و قدر |

**All specified positions matched.** In both places a prefixed ب had prevented the first program from recognizing the term for Will. The second passage includes a separate earlier قدر. Both complete runs, read every two words with و between them, are in the BB00064 order. These are two uses in a single tablet. The term was missing from the program’s list, present throughout in the text.

The opening explicitly mentions seven stages. Paragraph 11 introduces a traditional saying and goes on to explain it. See the [Persian and Arabic excerpt](https://oceanoflights.org/bahaullah-pub22-217-fa/) and [Brown’s provisional translations and source discussion](https://bahai-library.com/brown_seven_stages_creation). Earlier reports in [al-Kāfī, book 3, chapter 25](https://thaqalayn.com/ar/chapter/1/3/25) use the same terms in variant orders. The first gives Book before fixed term. A shared theological tradition can explain the correspondence.

## How rare was the original result?

The first program retained the first appearance of each term in a paragraph and required at least four distinct terms. Each candidate seven-word order was applied unchanged to every qualifying paragraph, skipping terms absent from that paragraph. We counted exact predictions of distinct observed sequences. This measures the selectivity of an external list relative to rearrangements of the same list.

| Rule | Distinct sequences matched | Orders at least as successful | Holm-adjusted tail |
| --- | ---: | ---: | ---: |
| [Six divine names](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=26&lang=original) | 0 of 1 | 720 of 720 | 1 |
| Seven stages in BB00029 | 1 of 5 | 636 of 5,040 | .2524 |
| Seven stages in BB00064 | 2 of 5 | 8 of 5,040 | .00476 |

The last result is statistically unusual against the stated comparison. It depends on two passages. Excluding the tablet with the seven-stage explanation leaves a raw tail of **623/5,040 = .124**. Excluding the other successful record, BH00610, leaves **434/5,040 = .086**. Neither survives alone. The comparison does not model the frequency of an established religious formula in actual prose. There is no estimate here of the probability of a cipher.

None of the full sequences was detected in BH on the original first pass. For comparison, in the Báb’s own records the BB00064 order agreed with 21 of 46 distinct sequences of at least four terms, including 15 full occurrences among 23 paragraphs with all seven terms. This comparison includes the passages used to choose the rule.

## What fixes the direction?

There is a second version of the sequence worth distinguishing. In the [Báb’s weekday assignments, BB00175 ¶14](https://portlandiator.github.io/PI_browser/?id=BB00175&paragraph=14&lang=original), the first five are Will, Purpose, Predestination, Decree and **Ratification**, امضاء. The fifth term differs from both lists above. After reading the four-term results we looked for this longer form in both directions.

| Passage | Sequence in reading order |
| --- | --- |
| [Súriy-i-A‘ráb, BH00610 ¶13](https://www.bahai.org/r/419866980) | مشيّة → إرادة → قدر → قضاء → إمضاء |
| [BH01636 ¶6](https://portlandiator.github.io/PI_browser/?id=BH01636&paragraph=6&lang=original) | إمضاء → قضاء → قدر → إرادة → مشيّة |

In the first passage the stages are personified, culminating in Decree being prevented from Ratification. The other traces dependence backwards, repeating **يرجع إلى**, roughly “goes back to”. This is a useful linguistic cue for orientation. The five-term comparison was made after seeing the surrounding words.

The expanded search allowed prefixes and Persian final ت and examined every consecutive run of relevant terms. It found the full seven twice in BH00634 and the five forward and backward once each, as above. The order of an established list helped to recover words. Where the passage marks the direction, that wording supplies information a bare numerical value lacks.

[Original protocol](protocol.md) · [Initial results](lists.json) · [Prediction record](seventh.md) · [Follow-up results](seventh.json) · [The four-letter examples](README.md) · [Reproduce](reproduce.md)
