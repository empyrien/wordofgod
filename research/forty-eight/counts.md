# Is 48 inside another 2,304?

[Plan recorded before the extension](https://github.com/empyrien/wordofgod/blob/6b59967b38f174576abed931f7a5ef95d3b9ebb6/research/forty-eight/plan.md) · [Why this question arose](../maryam/README.md) · [Historical source and diagram](README.md)

## What counts

Take six consecutive written words, with the initial letters of a Qur’anic chapter treated as a single opening where indicated. Require four letters in word three. Look for **حم** in positions 2–3 within it and a sum of **2,304** across the six. Count only the first six words of each eligible paragraph in the main comparison. The Arabic and Persian paragraph divisions are editorial and unequal in length. One paragraph is one opportunity regardless of its length.

| Group | Openings with six counted words | Four-letter third word | With inner حم | Sum also 2,304 | Sum 2,304 regardless of letters |
|---|---:|---:|---:|---:|---:|
| Bahá’u’lláh | 63,504 | 15,623 | 259 | **0** | 11 |
| The Báb | 24,897 | 5,642 | 56 | **0** | 9 |
| ‘Abdu’l-Bahá | 32,669 | 8,345 | 159 | 0 | 10 |
| Shaykh Aḥmad editions | 8,148 | 1,902 | 12 | 0 | 2 |
| Siyyid Káẓim editions | 12,026 | 3,027 | 13 | 0 | 5 |

[Complete table](six.csv). In the Qur’an, taking only the first two verses makes 86 of 114 chapters long enough for the six-unit test. Replacing those two verses with an initial cluster followed by the first ordinary verse in the 29 chapters that have such initials makes 16 eligible. Starting at the beginning and allowing more verses makes all 114 eligible. **Only 19:1–2** passes each version. This is the example that suggested the rule, counted three ways.

## What happens when the boundary is dropped?

| Group | All six-word positions | Any total of 2,304 | With inner حم | Both |
|---|---:|---:|---:|---:|
| Bahá’u’lláh | 3,809,756 | 1,068 | 7,059 | **1** |
| The Báb | 1,475,188 | 464 | 2,625 | **0** |
| ‘Abdu’l-Bahá | 1,789,817 | 584 | 3,720 | 2 |
| Shaykh Aḥmad editions | 1,910,154 | 623 | 3,564 | 0 |
| Siyyid Káẓim editions | 2,364,599 | 796 | 3,525 | 0 |
| Qur’an, inside each chapter | 76,859 | 25 | 74 | 1 |

All three hits outside the Qur’an use **رحمن** in the middle. The source in each case has a different six-word sequence.

* [BH06910 ¶4, word 84, official Persian edition](https://www.bahai.org/r/244604652) gives «و البتّه مظاهر **ظنون ببلاد رحمن توجّه کنند کتاب** سجّین و الواح نار هم همراه دارند». The figures are **1,006 + 39 + 298 + 414 + 124 + 423 = 2,304**. The selection drops مظاهر from the first expression, crosses the clause break after کنند, then cuts کتاب off from سجّین. The letter is signed خادم and includes reported speech. One should leave open the extent of the secretarial frame here. The inventory group alone does not settle the voice.
* [AB00852 ¶5, word 34](https://portlandiator.github.io/PI_browser/?id=AB00852&paragraph=5&lang=original) gives «دریای فیوضات رحمن نصیب بی‌پایان برند».
* [AB00335 ¶1, word 48](https://portlandiator.github.io/PI_browser/?id=AB00335&paragraph=1&lang=original) gives «احسان حضرت رحمن مطمئن باشید جواب».

In the general comparison any two of the four letters can be used, and we require the sum of that pair squared to equal the six-word total. For Bahá’u’lláh the results in order **12, 13, 14, 23, 24, 34** were **96, 84, 44, 96, 88, 102** at all positions. With exact repetitions of the same six words counted once, those counts are 84, 72, 43, 89, 81, 91. For paragraph openings they were **0, 0, 2, 3, 1, 5**, including repeats. The middle pair has no unique advantage. A sequence can pass with more than one pair.

[Pair counts](positions.csv) · [Every location passing any pair rule](all-squares.csv). The latter includes only sums matching a pair, while the `squares` column of the first table includes all perfect squares when the third word has four letters. No p-value is warranted. The seed was noticed after searching and the moving windows overlap.

## Check the nearest copies before calling a miss

The nearest eligible **opening** in the Bahá’u’lláh group is [BH06108 ¶2](https://portlandiator.github.io/PI_browser/?id=BH06108&paragraph=2&lang=original). [INBA 18, ms. p. 32, lines 10–11](https://afnanlibrary.org/d/inba_v018/?page=17) has «آسمان عنایت رحمن مرتفع آفتاب بیان» **2,318**. The following word مشرق completes the second clause. The nearest in the Báb is [BB00002 ¶1600, chapter 68](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1600&lang=original), «المص ذكر رحمة ربك الذي لا» **2,328**. [INBA 3, ms. p. 136, lines 19–20](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=140) and [Princeton MS 41, f. 112v, lines 13–14](https://iiif-cloud.princeton.edu/iiif/2/da%2F69%2Ff7%2Fda69f7748ca64600b94d8ac0e765d9f6%2Fintermediate_file/full/2400,/0/default.jpg) support رحمة, with a tied tā. The reading continues لا إله إلا هو. Both are fragments.

All four one-unit misses in Bahá’u’lláh’s group are **interior** spans. [Nearest cases across groups](nearest.csv).

| Span in the catalogue | Difference | Manuscript and reading |
|---|---:|---|
| BH00341 ¶2 w10 · بجانب فرات رحمت خود راه نمود | −1 | [INBA 27 p. 42](https://afnanlibrary.org/d/inba-v027/?page=22) confirms this complement after دوستان را, ending at the first coordinated verb. |
| BH00088 ¶2 w15 · این فجر رحمن باشراقات انوار شمس | +1 | [INBA 66 p. 187, line 2](https://afnanlibrary.org/d/inba_v066/?page=190) begins the construction with در and continues to عرفان. |
| BH02981 ¶3 w21 · که مظهر رحمن بر عرش بیان | −1 | The [catalogue](https://bahai-library.com/inventory/BH%2A%26sort%3Dinventory-asc%26start%3D2000/) lists BL Or15726.052. Image unverified. The inventoried clause still needs مستقرّ است. |
| BH02072 ¶5 w21 · افتاد ان احمد اللّه بهذا الفضل | +1 | [INBA 51 p. 271](https://afnanlibrary.org/d/inba_v051/?page=274) confirms the Persian verb ending one clause and the Arabic passage continuing with الّذی سبقک. [KB 620](https://bahai-library.com/bahailib/620.pdf#page=264) shows the same handwriting. |

The three checked witnesses preserve the misses. There is no basis for repairing the fourth. Even an exact reading after a word shift would still fail the boundary test.

## Where did we look for an instruction?

[Search definitions](references.py) · [Edition totals](index.csv) · [All matched forms](phrases.csv) · [Figures found before normalization](figures.csv)

* The reader keeps digits for a separate pass. There are 625 verbal records including overlaps, duplicate editions and false positives, and eight occurrences of 48 in digits. These include figures in numerical lists in the Báb’s texts and a footnote number in BH00115. None of the eight gives the proposed calculation. Neither a written-out 2,304 in the tested forms nor the figure 2,304 appeared.
* A flag in the verbal table marks a possible operation, letter term, number or other cue in the same paragraph within 30 words of either end, including the expression itself. These are prompts to inspect the wording. For example, لحم can mean flesh. [BH00426 ¶22](https://portlandiator.github.io/PI_browser/?id=BH00426&paragraph=22) has the letter names in an address. In [BB00289 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00289&paragraph=12&lang=original) الضرب is earlier in a list of passages to read. The text does not tell the reader to square حم. [BB00012 ¶71](../masud/witnesses.md) gives a numerical relationship with the five-letter initials.
* وتر has several uses. See [the Báb’s paired references to subtraction](../alignments/witr.md) and [a different example in the commentary on al-Ḥamd ¶26](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=26&lang=original), with an explicit multiplication of the value of هو by the value of و. The numerical treatments cannot be substituted for each other merely because a term recurs.
* [Siyyid Káẓim, Reply to ‘Abdu’lláh Beyg, p. 25](https://oceanoflights.org/file/autogenerated/sayyid-kazim-rashti-102_ar.pdf#page=25) explains the initials through Muḥammad. [Lessons ascribed to him, p. 32](https://oceanoflights.org/file/autogenerated/sayyid-kazim-rashti-139_ar.pdf#page=32) give another account of the letters. [Ṭanṭāwī Jawharī, a twentieth-century commentator on Q41, p. 86](https://mc.dlib.nyu.edu/files/books/aub_aco002400/aub_aco002400_lo.pdf#page=90) notices the letters in الرحمة among other words. None of these observations supplies our proposed square. The search cannot rule out other terms or omitted material in unexamined manuscripts.

## Repeat it

Use the [source lists and input checks described here](../the-four-birds/reproduction.md), with quran-json 3.1.2 and the inventory’s original-language TARs. The [enumerator](middle.py) uses the same spelling values as the [earlier analysis](../masud/counts.md). One inventory representative per family is used for the two Authors. Miniature recitation letters are removed. Any window containing an unvalued word is skipped. Earlier editions are reported as editions, without treating their overlaps as independent.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection /path/to/docx /path/to/quran.json
```

[Verification](verify.py) repeats the searches and compares all eight data files byte for byte, checks the two names by explicit last-to-first rotation and verifies the sums for the passage and the controls. Python 3.12 with the standard library suffices.
