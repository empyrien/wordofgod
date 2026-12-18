# Which Arabic words best fit the inner ring?

[Forecast before the two Ottoman pictures](https://github.com/empyrien/wordofgod/blob/8b5b5a58c3348849bc68c182516d383338acb1d3/research/alignments/an-am-plan.md) · [Second reading](ottoman-plan.md) · [Image comparison](hand-plan.md) · [Letter scores](results/letters.json) · [Image scores](results/hand.json)

**One image strongly favors the opening of Qurʾān 6:122.** The initial clue came from seeing the image and learning the chapter. It was possible to check that reading against thousands of alternatives using just the shuffled handwriting samples. We did not obtain the complete forecast on either of two additional images.

| In reading order | اومن | كان | ميتا | فاحييناه |
|---|---:|---:|---:|---:|
| Written letters | 4 | 3 | 4 | 8 |
| Position in the ring | 1–4 | 5–7 | 8–11 | 12–19 |

In the spelling tested, these nineteen letters sum to **784**. The sense of this part of [the verse](https://quran.com/6/122) is “one who was dead and whom We brought to life.” It continues with the giving of light. The first four letters alone also fit [43:18](https://quran.com/43/18). Adding the fifth, or just the nineteenth to those four, gives 6:122 alone in the specified collection of phrases.

## What was already known

- [Ghajarjazi, Fig. 1, p. 117](https://doi.org/10.1080/17458927.2021.2020629) reproduces the Tehran lithograph and describes the inner letters in terms of initials of names. The alternative Qurʾānic reading here concerns that line. A symbolic interpretation could coexist with a quotation.
- [Çakın, pp. 281–283, 288, 291 and 295](https://doi.org/10.7827/TurkishStudies.45979) gives a clue to sūra 6 and discusses the separate unfamiliar characters. The diagram tradition is known. The [circulating devotional table](../order-clues/number-lookup-plan.md) already pairs the verse with 784. In [Çelebi’s manual, pp. 344 and 351–352](https://havassite.com/wp-content/uploads/2020/02/kupdf.net_usulul-bast-fi-sirril-evfak-vel-havas-1.pdf#page=344) the three ingredients are explicit. The comparison here is about a particular image and the discriminatory power of the clues. It makes no claim to historical priority.
- The two manuscript figures in [Çakın, plate 1](https://isamveri.org/pdfdrg/D03262/2020_6/2020_6_CAKIN.pdf#page=19) are Ankara, Adnan Ötüken 06 Hk 437/4, and Konya, Karatay Yusufağa 42 Yu 395. In Ankara the dates 1138 and 1130 AH belong to other parts of the volume. In Konya a 1209 AH endowment seal is evidence about the volume. None is a secure date for drawing the figures on the photographed leaves.
- After seeing the chapter clue and the Tehran opening ا و م ن ك, we wrote down 6:122. **Tehran is a reconstruction.** The subsequent direct prediction for the two new figures required a whole line in the prescribed order.

## Shuffled letter check

AI readers were shown isolated, enlarged inner cells in different orders without the chapter, proposed answer, neighboring letters or outer formula. Each nonblank primary call of one letter earns one point if it matches at its true position. The bank uses all runs of **whole consecutive words within one verse** giving nineteen normalized letters in [the specified Qurʾānic text](numbers.md). There are 13,180 locations, 12,154 word strings and 12,152 distinct letter streams. These counts are conditional on the spelling rules. No numerical value, chapter filter, guessed start or rotation is used to rank this table.

| Image | Primary calls matching 6:122 | Closest competitor or rank | Judgment |
|---|---:|---|---|
| Tehran | 14/19 and 13/16, **27/35** pooled | Next best 17. Both readers independently rank it first. | Strongly preferred match with eight disagreements. |
| Ankara | 2/18, 1/18, 4/18, **7/54** pooled | 332 better letter streams. [6:99](https://quran.com/6/99) scores 8/54. | Does not independently establish the reading. |
| Konya | **1/54** pooled | 8,361 better letter streams. | Fails. See the [separate alternative](centres.md). |

For Tehran, none of 9,999 common shuffles of positions matched the best score when **every** phrase was tried again on each shuffle. The pooled maximum has Holm-adjusted p = .0022 in the planned family of 22 comparisons. This measures the organized letter resemblance against shuffled positions. It cannot establish a purpose for the diagram. The exact complete-letter test fails, and just **zero of two** fresh diagrams met the complete transfer requirement.

In Ankara, allowing the readers’ additional options moves 6:122 to first at 26 against a runner-up at 22. This weaker check allows multiple guesses. It does not change the primary result. With the value 784 supplied, 6:122 is also the best of seven in the pooled primary calls. That narrower result depends on obtaining 784 independently. See the [square calculation and its rival](square.md).

### Check without transcribing letters

A separate [image comparison](hand.py) tests whether marks at positions requiring identical letters resemble each other, both within the line and across lines. First require the measuring method to recognize the two known outer letter rows. Across 99,999 permutations and 15 Holm-adjusted comparisons, Tehran passes calibration and both checks for 6:122 (each .00015). Ankara and Konya fail calibration. The smaller Konya cross-row value of .01752 is recorded but cannot be treated as a successful reading given the failed calibration. This uses the same pixels as the readers and is not a new manuscript.

## What happens in Bahá’u’lláh’s Writings?

We find the exact normalized opening at [BH00330 ¶17](https://portlandiator.github.io/PI_browser/?id=BH00330&paragraph=17&lang=original), [BH00012 ¶70](https://portlandiator.github.io/PI_browser/?id=BH00012&paragraph=70&lang=original) and [BH00002 ¶130](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=130&lang=original). All three continue into the same Qurʾānic words. See the discussion of spiritual life and Ḥamzih in [Gems of Divine Mysteries, §§67–69](https://www.bahai.org/library/authoritative-texts/bahaullah/gems-divine-mysteries/4) and the [Kitáb-i-Íqán](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-iqan/5).

The Báb’s twenty candidate citations in [BB00032 ¶69](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=69&lang=original) do not supply this exact nineteen-letter line. The wider Báb search found no exact instance. A nearby spelling in the comparison collection [AB00538 ¶6](https://portlandiator.github.io/PI_browser/?id=AB00538&paragraph=6&lang=original) begins differently. No passage inspected directs a reader to put this quotation into the Báb’s circle. The three continuations in Bahá’u’lláh illustrate why a familiar quotation is a vital control when testing for new language.

[Local copy of the test plan](an-am-plan.md)
