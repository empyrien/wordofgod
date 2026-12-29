# Is the recipient’s name spelled in a tablet?

Many Writings of the Báb and Bahá’u’lláh were sent to a named person. If either of them put names into initial letters, final letters or number values, a text should contain its own recipient’s name more often than it contains the names of other people’s recipients. The *Partial Inventory* catalogue names the recipients, so this can be tested without guessing what a hidden message would say.

**Result.** No hidden names were found. An open habit was.

- **Eight tests for a hidden name, no result.** In 6,869 texts the recipient’s name does not appear in first or last letters of words or paragraphs, or as an equal number value in the opening, more often than chance gives. The smallest adjusted p is .55. The letter tests are sensitive: 14 texts with a name spelled in word initials, about one in 500, would have been enough for a significant result.
- **An open play on names, found afterwards and then tested.** The opening words of some texts use a divine name from the same root as the recipient’s name. Bahá’u’lláh writes «بسمي الهادي» to a Hádí and «بسمي الصادق الأمين» to a Ṣádiq. With a rule fixed before it was run, this is more frequent than chance for both authors (adjusted p = .0002 each).
- **The habit is rare and plainly visible.** After the checks below, 33 of 3,454 typed texts by Bahá’u’lláh have it. Of seven that could be looked up in photographs, six are confirmed. For the Báb it rests on about four people. It hides nothing and gives no support to a cipher.

The [protocol](protocol.md) and its three addenda were written before each step. One rule in it was changed after a control failed, as explained below.

## How a name was looked for

[`names.json`](names.json) turns 231 romanised names in the catalogue into Arabic spelling. People described only through a relation (“wife of …”) are left out. The sample has 194 texts by the Báb and 6,675 by Bahá’u’lláh.

For each test, the recipients were dealt out again 9,999 times among texts of the same author, language, length group and sex of recipient. This keeps every letter of every text in place and breaks only the link between a text and its recipient.

| Test | Where the name was looked for | Texts with their own recipient’s name | Score | Score by chance | p | Adjusted p |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | First letters of paragraphs | 0 | 0 | 1.1 | 1 | 1 |
| 2 | Last letters of paragraphs | 2 | 15.6 | 5.4 | .13 | .89 |
| 3 | First letters of words | 54 | 222.8 | 218.6 | .43 | 1 |
| 4 | Last letters of words | 83 | 294.6 | 268.3 | .18 | 1 |
| 5 | First letters of words from the very beginning | 0 | 0 | 0.4 | 1 | 1 |
| 6 | A word of equal value in the opening, Bahá’u’lláh | 41 | 162.5 | 177.9 | .71 | 1 |
| 7 | The same, the Báb | 3 | 24.4 | 11.8 | .07 | .55 |
| 8 | Two names run together, six letters or more | 0 | 0 | 0 | 1 | 1 |

A rare name counts for more in the score. The 54 texts in test 3 look like many, but shuffled recipients give the same score. This is what short names do in long texts.

### How small an effect would have shown

Names were planted in randomly chosen texts until four runs in five came out significant.

| Test | Texts long enough | Planted texts needed |
| --- | --- | --- |
| 1 | 4,088 | 2 |
| 2 | 4,088 | 3 |
| 3 and 4 | 6,852 and 6,844 | 14 |
| 5 | 6,869 | 2 |
| 6 (estimated afterwards) | 5,763 | about 23 |
| 7 (estimated afterwards) | 158 | about 3 |

The protocol also asked for five different recipients, so five is the least that could have counted in tests 1, 2, 5 and 7. A single tablet with a name in it would not be noticed this way, except in test 8, where every match was to be read and there was none.

## A control that failed

Two controls were run first. The name as an ordinary word of the text was found in 3,316 texts, far above chance, so the spelling table works. The second control looked for names spelled in letters written apart or named («ميم», «هاء»). It found one, which is what chance gives, p = .61.

The protocol said that the eight tests should not be run if a control failed. I looked into the failure and changed that rule before scoring any of them. The detector had a fault: it missed the one known case, [BH03402](../order/README.md), where the letters of «مهدي» are addressed one by one. The control was also a poor one, because only 477 texts have three or more such letters. The corrected detector finds the known case, but in the whole sample it still finds only two names, p = .12. [`control-b.json`](control-b.json) has the details. Instead, names planted in each of the five letter streams were found in 100 of 100 trials.

Changing a stopping rule after it has said stop is a weakness. I said beforehand that a positive result would then count only as a lead. The result was null, so this did not arise.

It also means that spelling a person’s name letter by letter, as in BH03402, is not a general practice in texts whose recipient is known.

## The open play on names

All three matches for the Báb in test 7 turned out to share the recipient’s root and not merely the number: «الأجود» to Javád twice, and «أدين» to Dayyán. A second addendum fixed a rule for this, with a [table of roots](roots.json) written from the names alone. Those two people were left out, and each recipient had one vote.

| Opening paragraph, first 16 words | Recipients | Texts | Texts that match | Score | By chance | Adjusted p |
| --- | --- | --- | --- | --- | --- | --- |
| The Báb | 121 | 158 | 26 | 55.9 | 16.6 | .0002 |
| Bahá’u’lláh | 1,861 | 5,185 | 425 | 331.6 | 218.6 | .0002 |

Both pass the fixed rule. Reading the matches showed that some are no play on words. They are address lines that name the person, such as «لجناب الأحمد» or «الملقب بالقدوس». The following checks were therefore added **afterwards** and are descriptive. They use only openings that are an invocation in a paragraph of their own.

| Invocations only | Recipients | Texts | Texts that match | Score | By chance | p, not corrected |
| --- | --- | --- | --- | --- | --- | --- |
| The Báb | 87 | 110 | 15 | 21.5 | 6.7 | .0003 |
| The same, without the name ‘Alí | 84 | 107 | 13 | 17.1 | 3.7 | .0001 |
| Bahá’u’lláh | 1,507 | 3,828 | 313 | 173.5 | 132.8 | .0006 |
| The same, without ‘Alí | 1,327 | 3,461 | 36 | 67.5 | 20.7 | .0001 |
| The same, without ‘Alí and Amín | 1,323 | 3,454 | 33 | 64.3 | 19.9 | .0001 |
| The same, not counting the name itself with an article, ‘Alí included | 1,507 | 3,828 | 198 | 131.4 | 114.9 | .07 |

- **‘Alí shows nothing.** «العلي» opens 565 texts by Bahá’u’lláh, 19% of them to someone named ‘Alí. Of all texts, 19% are. This is a standing formula.
- **Amín is left out in the fifth row** because the pattern for that name also matched «الأمنع», which has another root. That was my mistake in the table.
- **In Bahá’u’lláh’s texts the effect is mostly the name itself with its article.** The last row, which does not count those, is not significant.

### Examples

| Divine name in the opening | Texts | Of these, to a namesake | Namesakes among all 5,752 texts |
| --- | --- | --- | --- |
| الهادي | 5 | 3 (Hádí, Hidáyat) | 3.9% |
| الصادق | 5 | 3 (Ṣádiq) | 1.5% |
| الناصر | 12 | 2 (Naṣru’lláh) | 0.9% |
| الكريم | 84 | 5 (Karím, ‘Abdu’l-Karím) | 1.7% |
| الكبرياء | 64 | 8 (Akbar) | 3.8% |
| العلي | 565 | 109 (‘Alí) | 18.5% |

The count for «الكبرياء» can be checked inside one formula, «هو الله تعالى شأنه العظمة و …». It ends in «الكبرياء» 63 times, 8 of them to an Akbar, and in «الاقتدار» 415 times, 15 of them to an Akbar (one-sided p = .007 over all endings, not corrected). [`divine-names.csv`](divine-names.csv) has every pair that was looked at, including those that show nothing.

For the Báb, the clearest cases are «بسم الله الأكرم الأكرم» and «الله أكرم» to ‘Abdu’l-Karím of Qazvín, and «الله أعظم» to ‘Aẓím.

## Is the catalogue arguing in a circle?

A cataloguer might have guessed a recipient from the divine name itself. Two checks speak against this for Bahá’u’lláh. In 22 of the 33 texts the recipient’s name also stands in the body of the text. And some openings could be looked up in photographs.

### Seven openings in the manuscripts

Seven of the 36 matches without ‘Alí have a link to a photographed INBA volume. Two language-model readers copied the lines above these texts and above five others chosen at random ([instructions](reader-instructions.md)). They were not told the purpose, the typed opening or the recipient. They gave the same opening at all twelve places, and at the five others it is the typed one.

| Text | Photograph | Opening in the manuscript | How the manuscript names the recipient |
| --- | --- | --- | --- |
| BH02511 | [INBA 83, image 196](https://afnanlibrary.org/d/inba_v083/?page=196) | هو البصير في افق الأبهى | «ان يا بصير» in the text. One reader also found ابا بصير in a line above |
| BH02673 | [INBA 51, image 92](https://afnanlibrary.org/d/inba_v051/?page=92) | الأقدس الأعظم الأكرم | «عبد قبل كريم» above the text |
| BH04183 | [INBA 51, image 43](https://afnanlibrary.org/d/inba_v051/?page=43) | هو الحافظ و هو الهادي | «جناب ميرزا هادي» above the text |
| BH07135 | [INBA 51, image 141](https://afnanlibrary.org/d/inba_v051/?page=141) | هو العزيز الحميد | «جناب ميرزا احمد علي» above the text |
| BH10085 | [INBA 41, image 360](https://afnanlibrary.org/d/inba_v041/?page=360) | بسمي الصادق الأمين | «يا صادق» in the text |
| BH11029 | [INBA 41, image 447](https://afnanlibrary.org/d/inba_v041/?page=447) | هو العزيز العظيم | «اي عزيز» in the text |
| BH10653 | [INBA 38, image 59](https://afnanlibrary.org/d/inba_v038/?page=59) | **none** | «بجناب ميرزا يحيى نوشته شده» above the text |

**Six of the seven are confirmed,** and there the manuscript itself names the person. The seventh is not. The typed «هو الحي» above the letter to Mírzá Yaḥyá is missing in this copy, which I checked myself. The catalogue gives no other copy. The tables above still count it, because they describe the typed texts.

I had seen the place in BH04183 before the readers did.

For the Báb the doubt remains. Only 7 of the 15 texts name the person in the body, and the matches come from about four people: ‘Aẓím, ‘Abdu’l-Karím, Quddús and an ‘Alí. The catalogue lists them under several descriptions, and the test counted these as separate recipients. **For the Báb this is a lead and not an established result.**

**Correction, 13 December 2026.** The detector took only the letter directly after «يا». It missed names with letters joined by «قبل», and others in texts it did not count. A [later study](../name-code/README.md) finds ten tablets by Bahá’u’lláh that spell a name this way. The habit is still rare, and the eight tests above are not affected.

## What this means for the search

- Names of recipients are not a key that has been overlooked in these five letter streams or in equal values. A new test of initials or finals should bring a different rule.
- A divine name in an opening is weak evidence for a recipient. Even «الهادي» or «الصادق» went to a namesake only three times in five, and «الكريم» five times in 84. It should not be used alone to identify an unnamed recipient.
- Play on a recipient’s name is well known to readers of these Writings. What is new here is a count with a control.

## Limits

- The texts are typed, and paragraph divisions may be the editors’. Tests 1 and 2 depend on them.
- The name table covers given names and some titles. Places, family names and people given only by letters are not in it.
- Only forward order, without gaps, was tested. Nothing is said about skips, reversed order or other alphabets.
- The 194 texts by the Báb are few. Tests 1 to 5 are not reported for him alone.
- The same person can appear in the catalogue under more than one description, which makes the p-values of the second part somewhat too small.
- The two readers of the photographs were the same language model, Claude Opus 5.5. No person has checked them.
- I know of statements that the Báb paired people with divine names of equal value ([frontier 2](../frontiers.md)). They concern particular works. Test 7 does not contradict them.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 make_names.py
python3 run.py COLLECTION controls
python3 control_b.py COLLECTION
python3 plant.py COLLECTION
python3 run.py COLLECTION tests
python3 after.py COLLECTION
python3 roots.py COLLECTION
python3 roots_after.py COLLECTION
python3 habit.py COLLECTION
```

[`tests.json`](tests.json) and [`roots-result.json`](roots-result.json) have the totals, [`tests-hits.csv`](tests-hits.csv), [`roots-hits.csv`](roots-hits.csv) and [`roots-after-hits.csv`](roots-after-hits.csv) every match. [`frozen.sha256`](frozen.sha256) lists the hashes of the rules as they stood when the tests were run. The protocol has grown by its later addenda since.
