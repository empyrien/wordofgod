# Which name will close the phrase?

**A specific ending anticipates an exact word in two forms of a prayer formula.** The choice usually preserves an abjad total. We found a way to reproduce every one of these predictions without consulting a single number in the Báb’s table.

## Try reading it before seeing the answer

Read in Arabic order. After the earlier word, step over a separate و if present, then read the four fixed words. Cover the very next word. There is no requirement that the covered word end a sentence or even be a name.

| Earlier ending | Fixed words in order | Prediction | Written sum |
| --- | --- | --- | ---: |
| ـام | انك انت المقتدر العزيز | العلّام · al-ʿAllām, the All-Knowing | 172 |
| ـان | انك انت المقتدر العزيز | المنّان · al-Mannān, the Bestower | 172 |

These are working glosses. The spelling test ignores vowel and doubling marks. The ending we use is two written letters, not an analysis of recitation. The written ا ل at the start of each answer supplies 31. Both **علّام** and **منّان** supply 141. If the doubled letter is counted twice that last equality breaks, since ل adds 30 and ن adds 50.

What suggested the rule? In [INBA 33, manuscript p. 161, final three lines](https://www.datocms-assets.com/74307/1659043536-inba_v033.pdf#page=163), the earlier word is الأوهام and the answer is العلّام. In [another Tablet](https://www.bahai.org/r/966615677), the earlier word is البيان and the answer is المنّان. The next six words, لا اله الا انت الفرد الواحد, also agree. Compare [BH03589 ¶6](https://portlandiator.github.io/PI_browser/?id=BH03589&paragraph=6&lang=original) with [BH11375 ¶5](https://portlandiator.github.io/PI_browser/?id=BH11375&paragraph=5&lang=original). We had seen both passages. Eleven identifiers from the two motivating contexts were removed from both training and scoring. The formula test also accepts attached وانك. Full rules and exclusions are in the [plan](rhyme-plan.md) and [calls made before scoring](https://github.com/empyrien/wordofgod/blob/756626f/research/order-clues/cadence-calls.json).

## The first comparison

The formula with these exact two adjectives had **338** positions with an earlier cue and a next word. Only **39** ended with the specified cue letters. The rule says nothing at the other 299 positions. It was correct at 34 of the 39. The most frequent word over the entire 338 was الفضال (65), just ahead of الوهاب (64). There were 32 different continuations. On the 39 calls alone, the strongest single answer in hindsight was المنان (28).

| Predicted | Written العلّام | Written المنّان | Written المستعان | Written الوهّاب |
| --- | ---: | ---: | ---: | ---: |
| العلّام | 6 | 0 | 0 | 0 |
| المنّان | 0 | 28 | 4 | 1 |

All 34 times one of the two proposed words occurred, the rule chose correctly. Counting only those would improperly drop five difficult cases. Four of the five misses still end in ان. At [BH03111 ¶6](https://www.bahai.org/r/936932774) the earlier word الافتتان is followed after the formula by **المستعان** (652). The total 172 is not compulsory.

### How strong is the association?

Each of the 39 calls comes from a separate catalogue identifier. Under the restricted null, assign the six ام predictions to any six of the 39 positions with fixed results. All six have to land on العلّام to do this well. That is one assignment among 3,262,623. With the second comparison below, the Holm-adjusted upper tail is **0.000000613**. This tests the association within these two specified comparisons. It cannot price in the full history of searching the Writings. It is not the probability that chance, authorship, intention or a cipher explains the pattern.

* **Repeated language matters.** البيان accounts for 23 calls, 22 correct. Only 11 distinct inputs remain when we retain the alphabetically first identifier per cue and formula. Now 9 are correct against a best constant of 5, one-sided exact tail 1/330. Adding one surrounding token each side to the literal input produces 22 distinct contexts, three each side give 32, and six give 39. The last number cannot establish independent composition.
* **Unfamiliar cues.** Dropping both motivating words البيان and الاوهام afterwards leaves 9/13 against 6/13. This is a sensitivity check. Dropping the target positions previously included in the twin diagnostics gives 33/38.
* **Other leads.** Changing المقتدر العزيز to other consecutive tokens beginning with ال produced only 15 calls among 1,575 positions. The rule got 2 right. A constant got 4. The unstratified tail is 13/15 and the lead-stratified tail is 1. A pattern confined to one lead cannot justify assigning the same answer throughout the corpus.
* **Báb control.** No calls in the two appearances of the original lead, no successes in four calls with other leads among 213 positions. No inference about a difference between authors from such sparse opportunities.

[All first-test scores including every fixed answer](cadence-scores.json) · [Calculation](cadence.py)

## Can it travel to another grammatical person?

After scoring, we [specified three new comparisons](rhyme-transfer.md). In two we moved to انه هو or وانه هو, roughly “He, verily, is…” instead of the direct address. In two we tried the other familiar pair from rows 31 and 34 of the Báb’s table. After اد we predicted الجواد, after اب الوهاب. Each of these has the written total 45. The [calls](https://github.com/empyrien/wordofgod/blob/74048a8/research/order-clues/other-calls.json) include the comparison forecasts, prior overlap flag and locations.

| Form in Bahá’u’lláh | First called position per work | Best constant | By ending and BH frequency alone | Raw exact tail | Holm in this family |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct address, 45 | 3/4 | 3 | 3 | .25 | .50 |
| Third person, 172 | **27/30** | 26 | 27 | 3/406 | .0222 |
| Third person, 45 | 0/4 | 3 | 0 | 1 | 1 |

There were 109 third-person lead positions before filtering for the two endings. The 172 rule made 31 calls, including two in BH00350. Counting both gives 28/31. The first-position score is one word better than a constant. The three ام cues included two العلّام and one المنّان. Of 27 ان cues, 25 gave المنّان, one المستعان and one العليم. That is why a small absolute gain can have a small tail probability. The two rare العلّام outcomes both landed among three forecasts. Retaining 13 distinct inputs yields 10 correct versus 9 constant. First positions bearing a cue absent from the initial 39 gave 7/7. Excluding prior twin calls gives 26/29. Removing the two motivating cue words after the fact leaves 14/16 against 13/16.

The earlier 45 pair supplies no evidence for a second productive choice. In the direct address only الوهاب succeeded and the third-person 45 rule always called الجواد. There were no corresponding 45 trials in the other two collections. Across the four rules ‘Abdu’l-Bahá provided only two calls, both for the original 172 form, one correct. The Báb supplied none. [Counts, all continuations by cue, answers, and controls](other-scores.json) · [Code](other_endings.py)

### Can we explain the choices without the numbers?

Count which words follow المقتدر العزيز in **other** works by Bahá’u’lláh. Take the most frequent word ending like the cue, falling back to the overall most frequent continuation and resolving ties by Unicode order. Exclude the eleven motivating records. This is a retrospective comparison trained separately for each target work. **Across all 70 positions of the two 172 tests, its answers agree word for word with the numerical pair rule, including the errors.** Training the frequency rule on the Báb alone gives 1/39 and 0/30. This favours a local convention of wording. A test distinguishing a numerical choice from a rhyme would need the two methods to predict different words.

## Check the actual writing

These locations were read against the linked sources. Relevant textual differences, including a separate conjunction, are preserved in the witnesses. The display here uses normalized words.

| PI location | Cue → answer | Check |
| --- | --- | --- |
| [BH04033 ¶1](https://portlandiator.github.io/PI_browser/?id=BH04033&paragraph=1&lang=original) | الاوهام → العلام | [Prayers and Meditations, XXIV, opening paragraph](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/prayers-meditations/2#446178032). A separate و precedes the direct address. |
| [BH05232 ¶4](https://portlandiator.github.io/PI_browser/?id=BH05232&paragraph=4&lang=original) | البيان → المنان | [INBA 19 p. 342, right, sixth line](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=174). |
| [BH03296 ¶5](https://portlandiator.github.io/PI_browser/?id=BH03296&paragraph=5&lang=original) | الاوهام → العلام | [INBA 41 p. 136, lines 7–8](https://www.datocms-assets.com/74307/1659043431-inba_v041.pdf#page=138). The final word is at far left, separated from العزيز by the heading of the next text. Check the space on the page. |
| [BH00022 ¶65](https://portlandiator.github.io/PI_browser/?id=BH00022&paragraph=65&lang=original) | الانام → العلام | [INBA 19 p. 283, left, lines 5–6](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=145). Third person. |
| [BH00397 ¶19](https://portlandiator.github.io/PI_browser/?id=BH00397&paragraph=19&lang=original) | الايقان → المنان | [INBA 19 p. 229, left, lines 8–10](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=118). Earlier الاحيان and البيان also share the ending. |
| [BH11885 ¶3](https://portlandiator.github.io/PI_browser/?id=BH11885&paragraph=3&lang=original) | الالهام → العلام | [Published Tablet](https://www.bahai.org/r/986178754). Third person, an earlier word absent in the original calls. |
| [BH00009 ¶58](https://portlandiator.github.io/PI_browser/?id=BH00009&paragraph=58&lang=original) | البيان → المستعان | [Published Tablet](https://www.bahai.org/r/757545811). Miss despite the ending. |
| [BH00840 ¶9](https://portlandiator.github.io/PI_browser/?id=BH00840&paragraph=9&lang=original) | الامكان → العليم | [Risālih-yi Rūḥānī, p. 33, lower section](https://adibmasumian.files.wordpress.com/2021/02/rsr.pdf#page=37). Miss in the printed source. |

Important counterexamples still resting on the inventory are [BH10459 ¶2](https://portlandiator.github.io/PI_browser/?id=BH10459&paragraph=2&lang=original) (Or 15712.100a), البيان → الوهاب despite the same longer phrase بجنود الحكمة و البيان as BH05232, and [BH00982 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00982&paragraph=11&lang=original) (Or 15716.038.21), الاعلام → المنان. The latter gives the right number but the other name. The direct-address successes [BH00186 ¶19](https://portlandiator.github.io/PI_browser/?id=BH00186&paragraph=19&lang=original), [BH01011 ¶9](https://portlandiator.github.io/PI_browser/?id=BH01011&paragraph=9&lang=original), [BH06792 ¶3](https://portlandiator.github.io/PI_browser/?id=BH06792&paragraph=3&lang=original) and [BH06823 ¶3](https://portlandiator.github.io/PI_browser/?id=BH06823&paragraph=3&lang=original) likewise await inspection of British Library copies. All numerical scores use the fixed inventory version, including every miss.

### Could duplicate copies account for the result?

After scoring, the [document check](dependence.py) removed paragraph boundaries and compared sets of consecutive five-word strings across the 69 scored identifiers, the 11 excluded sources and the two known parallel letters in the [name-choice study](alternatives.md). We joined documents sharing at least 60% of the smaller set, repeated at 80%, dropped groups with motivating records and retained the first identifier per group. We repeated this with a distinct placeholder for each tested word. The only pair above either threshold was the known parallel pair. The two test sets shared no identifiers and their scores were unchanged. [Counts](dependence.json). This check can miss shorter shared prayers, dependence on a common model, and copies embedded in longer works.

## When even the two intervening words are hidden

Supply just the word before انك انت or وانك انت under the same rule. Predict all three following words, irrespective of part of speech. Fit the modal triple by final two letters on 2,425 locations in the 0–4 final-digit partition. Compare with the modal triple for one letter, the single most common triple, and a two-letter model using only the 1,968 Báb examples. The frequent triple المقتدر علي ما is a phrase fragment.

| Held-out set | Two letters | One letter | Most common triple | Báb only |
| --- | ---: | ---: | ---: | ---: |
| All 2,401 | 668 | 673 | **684** | 15 |
| First per work, 1,528 | 489 | 492 | **500** | 11 |
| Cue word absent from BH training, 401 | 62 | 71 | **75** | 1 |

There were 47 gains and 63 losses for the two-letter predictor compared with the most common triple. The previous word can help when the frame is known. It did not reliably supply that frame. The 2,401 forecasts are committed by digest in [cadence-calls.json](cadence-calls.json). The [full results](cadence-scores.json) include partial scores and separate comparisons for unfamiliar cue words.

## Scope and prior work

The literary use of rhyme is well established. See [Notes on Some Aspects of the Book of Certitude](https://bahaichair.huji.ac.il/sites/default/files/bahaistudies/files/notes_on_some_aspects_of_the_book_of_certitude_kitab-i_iqan.pdf#page=1) and the [earlier project’s address study and sources](../parallel-composition/sources.md). The project contribution is a narrow rule with predictions and counterexamples. No historical priority claim. A recoverable word already visible in a prayer is different from a new message. No new Arabic or Persian text has been established.
