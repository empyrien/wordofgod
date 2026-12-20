# When a name really is a number

[Five names fixed from the first unit](https://github.com/empyrien/wordofgod/blob/412650f/research/twenty-eight-relations/gate-number-plan.md) · [Two troublesome headings](broken-gates-plan.md) · [Calendar test](year-labels-plan.md) · [Arabic text](https://portlandiator.github.io/PI_browser/?id=BB00035&paragraph=1&lang=original) · [Stephen Lambden on the Haykal al-Dīn](https://hurqalya.ucmerced.edu/node/1281)

**The Báb gives us an exceptionally useful control.** In the *Haykal al-Dīn* the position of a chapter, or gate, supplies an answer that can be checked independently of the word used to number it. This is a way to distinguish actual numerical usage from finding a total after choosing words. It is an overt numbering system. The numbered gates are known. See also the [provisional rendering](https://anis.oceanlibrary.com/doc/lawh-i-haykalud-din-provisional-translation-the-bab-956823).

## Can we predict the words?

The first unit has five particularly informative headings. Strip the article ال. Count the written consonant once even if doubled in pronunciation. Keep a final yāʾ at ten. These instructions are for these headings, with [an independent precedent for excluding the article](../article-rule/README.md).

| Position predicted | Heading | Sum | Exact words at the same positions in later units |
|---:|---|---|---:|
| 11 | البهاج | 2 + 5 + 1 + 3 | 6/7 |
| 14 | الوهاب | 6 + 5 + 1 + 2 | 7/7 |
| 16 | البدي | 2 + 4 + 10 | 6/6 |
| 17 | البهي | 2 + 5 + 10 | 6/6 |
| 18 | الحي | 8 + 10 | 6/6 |

**31 of 32** later headings use precisely the expected word. The exception is VI.11. I had already seen parts of other units. These chapters repeatedly use the same conventions in one text. The counts do not represent 32 independent experiments. All six available nineteenth headings say الواحد, 6 + 1 + 8 + 4 = 19. The late stone offering headed الاد lands in **VIII.5** as expected, 1 + 4. This parallel is already in Lambden’s description.

## Which counting operation?

The [parser](gates.py) looks at the form of the label before scoring its position. It was written for this book. The rules for additional spellings are descriptive fits, separate from the earlier five-word test.

| How the position is expressed | Matches | Check |
|---|---:|---|
| Ordinary ordinal | 44/44 | Read as language. These cannot validate abjad. |
| Name of one letter | 20/22 | Read the sign. Adding the letters of its pronounced name gives **0/22**. |
| One numerical name | 74/80 | Retaining the article gives **0/80**. With assumed doubles, **37/80**. Counting a final yāʾ as one gives **53/80**. |
| Two names joined by “and” | 1/1 | [VII.15](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL30.jpg) الجاد والأبد gives 8 + 7. Counting the conjunction wāw would give 21. |

There are 95/103 agreements outside ordinary ordinals, or **139/147** overall. 146 headings have الباب. IV.1 has الواحد instead. Of these 146, 138 agree. The repeated opening الابد occurs 145 times. Only a form *in the numbering position* licenses us to read it as seven. See [every heading](gate-heads.csv) and [results by form and unit](gates.json). No heading requires reversing the order. Addition alone cannot distinguish 8 + 7 from 7 + 8.

### Where the eight discrepancies actually are

* **II.7** says الأبدي. The written letters give 17. The [editor’s note on p. 7](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL07.jpg) suggests الأبد. That would give 7. The discrepancy stays in the score.
* **VI.5 through VI.11** are a single run. After a fourth gate on greetings, there is another fourth gate on water. The next labels through ten come one position late. The next ordinal is twelve. The word البهاج does occur in the paragraph marked ten, in a clause about **age**, which cannot be counted as a heading. See [p. 22 and its note](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL22.jpg), [p. 23](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL23.jpg) and [p. 24](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL24.jpg).
* In the [Arabic Bayán, VI](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=107&lang=original) greetings and water do occupy 4 and 5. Gate 10 concerns a stone and ring, 11 the discipline of children, 12 divorce. Our forecast for two separate sections on discipline and instruction therefore failed. The [Persian Bayán](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=980&lang=original) has water at 2, houses at 3, land at 4 and [greetings at 5](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1015&lang=original). Subject parallels cannot tell us which words were lost or altered.
* Separate from those eight, **I.19** is absent from the indexed series. See [p. 5, note 3](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL05.jpg). The note discusses the absence from three sources. I have added no nineteenth case there. VIII stops at 15 in this transcription.

## Can it locate a year or tell us to reverse?

Compare with the [published year names](https://bahai.works/Bah%C3%A1%E2%80%99%C3%AD_World/Volume_5/Bah%C3%A1%E2%80%99%C3%AD_Calendar_and_Festivals) and the [project’s spelling list](../alignments/joined.py). Only **58/80** of the nominal headings match the actual year word at the same position. Another **15/22** of the signs match the year glyph. At 5 the heading can be اد and the year باب. At 10 compare اواب and حب. At 12 the ordinal can be “second after ten”, at 15 the two summands differ from وداد. At 18 حي and ابهى both give 18. **A position can be determined even when the word cannot.** Counting the hamza in بهاء as six rescues none of the errors and loses five successes. See [the other method in its own context](fifteen.md).

[II.3](https://portlandiator.github.io/PI_browser/?id=BB00035&paragraph=24&lang=original) does say سنة الأبد, compatible with the seventh year, as does the material in the [register study](../day-register/README.md). None of the date contexts distinguishes the competing names at 5, 10, 12, 15 or 18 securely. [BH01399 ¶4](https://portlandiator.github.io/PI_browser/?id=BH01399&paragraph=4&lang=original) has هذه سنة البهاء. That phrase alone does not independently date it to year nine. Many apparent examples of year six are just the conjunction و.

### What transfers to Bahá’u’lláh?

**Counting the written word** is independently useful. A [previous check of dispatches](../machine/switches.md) reports بهّاج at 11, وهّاب twice at 14 and حبّ at 10. The first two match these very gate labels. The third illustrates the calendar alternative. Some numbers are glosses, and the dispatches contain secretarial material. The [Kitáb-i-Aqdas, note 50](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/14) explains a different explicit use of the value nine. Neither source supplies an order for words after those numbers.

We found no new BH ordered heading series with two or more independently checkable positions, nor a second exact 8 + 7 or 7 + 8 expression. The two additional BB occurrences of الأبد near seven are [already known](../alignments/gate-month.md). The mention of seven letters in a prayer and a numerical ordinal in a heading need separate readings.

[Heading search](head-locations.csv) · [Pairs](head-pairs.csv) · [Strings](head-strings.csv) · [Seven and fifteen](abad.csv) · [Calendar values](year-heads.csv) · [Dates](year-dates.csv) · [Nearby terms](year-cues.csv.gz) · [Successive candidates](year-successive.csv) · [Calendar summary](year-labels.json) · [Gates and stones](stones.md)
