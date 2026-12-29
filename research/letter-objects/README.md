# Whose words does Bahá’u’lláh take apart by letters?

The [study of marked quotations](../marked-quotes/README.md) found that Bahá’u’lláh applies the Báb’s words as they stand, even where those words name a letter or a number. It proposed to start from the other end: take the places where Bahá’u’lláh himself works with letters, and ask whose words he is working on. If he carried a reading rule over from the Báb, the Báb’s words should be among the things he takes apart. This study does that for the 546 passages of Bahá’u’lláh in which the [letter-meanings study](../letter-meanings/README.md) found letters named.

**Result: mostly the Qur’an’s “Be” and his own words. With all 546 passages read, the Báb’s words are 6 of 86 letter steps (share .07, upper bound .13), so they are not a usual object of Bahá’u’lláh’s letter steps. All six read letters or names that the Báb himself had already made numbers: the inheritance shares of the Bayán, “the Kāf” as the twentieth year, and the nineteen temples of divine names that end in al-Mustaghíth. None brings out a word.**

The first sample of 100, reported first below, could not decide. A second part, below, read the other 446 under the same rules and settled the question.

- **Letter passages are no closer to the Báb’s words than other passages of the same texts.** 36 of 538 passages share a run of five or more words with a text of the Báb, where 32.3 were expected (p = .26). Most of the shared runs are formulas such as “the Mighty, the Wise”.
- **Few passages take a word apart.** In a random 100 both readers found a letter step at the same 14 places and nowhere else. In the other 86 letters are titles of persons, calls to places such as “O land of Ṭá”, or praise of letters in general.
- **The 14 steps:** six on the Kāf and Nūn of the Qur’an’s “Be”, three on the writer’s own words (the Há’ and Wáw of *Huwa*, *al-Bahá’*), one on Shaykh Aḥmad’s Wáw, one on a place name (Sinai), two on words of the Báb, and one on which the readers disagree.
- **The two of the Báb’s read letters as the numbers he meant.** At P044 (BH00197 ¶7) a question about the “books” of Ṭá, Khá and Zá in the Bayán’s law of inheritance is answered: Ṭá is nine, each unit is sixty. At P058 (BH00132 ¶20, Bahá’u’lláh’s commentary on the Báb’s *Seven Proofs*) “it will not reach the Kāf” is explained as “the twentieth year will not be completed” before the Promised One appears. Both are numbers written as letters. Neither brings out a word.
- **The planned test cannot decide.** 2 of 14 is a share of .14, but with 14 steps the 95% upper bound is .39, above the third that the protocol set. The one-sided p for a share below a third is .11 (Holm .21).

No hidden message was recovered. The result agrees with the [study of dates in words](../year-words/README.md) and the [study of counted words](../counted-words/README.md): where Bahá’u’lláh reads the Báb’s letters as numbers, they are dates or shares that the Báb himself set down as numbers.

## The other 446 passages

A [second protocol](protocol-2.md) was written after the first 100 were scored and before any of the other 446 was drawn. It kept the frame, the reader instructions and the decision rule, and moved the decision to the whole frame. Its hash and that of [`extract2.py`](extract2.py) are in [`frozen-2.sha256`](frozen-2.sha256). One sentence of it, the id ranges of the four sheets, was corrected to the rounding of `extract2.py` before any sheet was read. [`extract2.py`](extract2.py) rebuilt the first sample, checked it against [`places.csv`](places.csv), shuffled the rest with a new seed and wrote four sheets of 111 or 112 passages ([`places-2.csv`](places-2.csv)). Eight fresh readers read them, two to a sheet ([`readers-5.jsonl`](readers-5.jsonl) to [`readers-12.jsonl`](readers-12.jsonl)). [`score2.py`](score2.py) scores both parts and the whole ([`codes-2.csv`](codes-2.csv), [`result-2.json`](result-2.json)).

| | First 100 | Other 446 | All 546 |
| --- | ---: | ---: | ---: |
| Letter step, first reader / second reader | 14 / 14 | 82 / 90 | 96 / 104 |
| Agreed steps | 14 | 72 | 86 |
| Agreed source | 13 | 65 | 78 |
| Agreed source A (the Báb) | 2 | 4 | 6 |
| Share A, one-sided 95% upper bound | .14, .39 | .06, .12 | .07, .13 |
| Decision | cannot decide | not a usual object | **not a usual object** |
| Kappa on step / source | 1.0 / .90 | .80 / .86 | .83 / .87 |

| Whose words are taken apart, all 546 (both readers) | Steps |
| --- | ---: |
| Qur’an, mostly the Kāf and Nūn of “Be”, then the letters of الم | 34 |
| The writer’s own words | 26 |
| The Báb | 6 |
| Shaykh Aḥmad or Siyyid Káẓim | 5 |
| A name of a person or place | 5 |
| A tradition | 1 |
| Cannot tell | 1 |
| Readers disagree | 8 |

| Planned test, on all 546 | Result | p | Holm |
| --- | --- | ---: | ---: |
| 1. Letter passages touch the Báb more often than other windows of the same texts (unchanged) | 36 against 32.3 expected | .26 | .26 |
| 2. The Báb’s words are a third or more of the letter steps | 6 of 86, upper bound .13: they are not | 6 × 10⁻⁹ (share below a third) | 1 × 10⁻⁸ |

The decision does not depend on how a step is counted. If a step counts when either reader finds one, and the Báb when either reader names him, he is 7 of 114 (.06).

**The four new places of the Báb.** I read all four and agree with the code. None takes his words apart to find another word.

- **P209, [BH01964 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01964&paragraph=3&lang=original)** explains in Persian the “books” of Ṭá, Ḥá, Zá, Wáw, Há’, Dál and Jím in the Bayán’s law of inheritance as shares in sixtieths, and how the doubled share of the children changes them. This is P044 again.
- **P442, [BH00001 ¶21](https://portlandiator.github.io/PI_browser/?id=BH00001&paragraph=21&lang=original)**, the *Kitáb-i-Aqdas*, gives the same shares by the numbers of letters and words and says “thus hath My Herald decreed”. The first part found it by machine; here the readers coded it.
- **P324 and P342, [BH00132 ¶30](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=30&lang=original) and [¶27](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=27&lang=original)**, the commentary on the *Seven Proofs* that also holds P058. The Báb’s nineteen temples of divine names grow by number until the nineteenth ends at al-Mustaghíth “with the Alif and Lám”, the largest name; nothing is to be added beyond it.

So all six places of the Báb, in both parts, read letters or names as the numbers he gave them: shares, a year and the count of the names. This agrees with the [study of dates in words](../year-words/README.md) and the [study of counted words](../counted-words/README.md).

**Other checks.** One place was given A by one reader only: P126, [BH00051 ¶52](https://portlandiator.github.io/PI_browser/?id=BH00051&paragraph=52&lang=original). It explains the verse of the *Kitáb-i-Aqdas* on inheritance, “this is the hidden knowledge that shall never change, for it begins with the Ṭá”. The words are Bahá’u’lláh’s own, on the Báb’s scheme. I would code it W. Of the 72 agreed steps in the second part, 11 touch a match with the Báb. At nine the shared words are a formula away from the letters (“the Mighty, the Wise”, “O He, O He who is He”). The other two are P442 above and P243, [BH00388 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00388&paragraph=3&lang=original), where the shared words are the phrase on the Há’ and the Alif. There the text itself says “al-Káẓim told of it, saying …” (اخبر عنها الکاظم بقوله). That answers the question left open below: the phrase is Siyyid Káẓim’s, as Bahá’u’lláh says, though it has still not been checked against an edition. One reader gave this step S and the other W.

**About the readers.** Readers 6 and 7 gave the same stock note to about 80 of their N codes. The note is not scored, but it suggests they gave less attention to passages they judged N. Reader 7 found 10 steps on its sheet where reader 8 found 24, so the agreed count on sheet 2 rests on the stricter reader. Agreed steps need both readers, so a careless N can only remove a step. 28 places of the second part were marked by one reader only. Counting all of them would add 28 steps, and none of the 28 was given A by the reader who marked it, so the Báb’s share would fall.

## How it was done

The [protocol](protocol.md) was written before any passage of the sample was read, and its hash and those of [`extract.py`](extract.py), [`score.py`](score.py) and the [reader instructions](reader-instructions.md) were kept in [`frozen.sha256`](frozen.sha256) before any code was seen.

**Frame.** The 546 passages of Bahá’u’lláh in [`../letter-meanings/passages.csv`](../letter-meanings/passages.csv), in 389 texts. A letter is named close to another letter’s name, a word for “letter”, or a word for “meaning” or “sign”.

**Test 1, by machine.** A passage touches the Báb if any run of five or more words shared with a text of the Báb overlaps it. The matcher and its rules are those of the [marked-quotation study](../marked-quotes/extract.py): no Qur’an, no formula found in more than 12 of Bahá’u’lláh’s texts or 4 of the Báb’s, no text of Bahá’u’lláh more than half made of such runs. Chance is the share of all windows of the same length in the same text, outside the frame, that touch a match. Eight passages in texts with no window left were dropped.

**Test 2, by readers.** `extract.py` drew 100 passages at random and wrote them with about 40 words of context on each side. Four model readers each read half, so every passage was read twice. They were not told the author, the question or that the Báb was of interest. For each passage they said whether a word is taken apart by letters, which word, and whose words it is, choosing among the Qur’an, a tradition, Shaykh Aḥmad or Siyyid Káẓim, the Báb, the writer’s own words, a name, or cannot tell.

| | Count |
| --- | ---: |
| Frame | 546 passages in 389 texts |
| Test 1: passages tested | 538 |
| Test 1: touching a match with the Báb, observed / expected | 36 / 32.3 |
| Test 2: passages read | 100 |
| Letter step, reader 1 / reader 2 / both | 14 / 14 / 14 |
| Same source given by both | 13 |
| Agreement (kappa) on step / source | 1.0 / .90 |

([`test1.json`](test1.json), [`result.json`](result.json), every code in [`codes.csv`](codes.csv))

| Whose words are taken apart (both readers) | Steps |
| --- | ---: |
| Qur’an: the Kāf and Nūn of “Be” | 6 |
| The writer’s own words | 3 |
| The Báb | 2 |
| Shaykh Aḥmad: the Wáw | 1 |
| A name: Sinai | 1 |
| Readers disagree (Shaykh Aḥmad / cannot tell) | 1 |

| Planned test | Result | p | Holm |
| --- | --- | ---: | ---: |
| 1. Letter passages touch the Báb more often than other windows of the same texts | 36 against 32.3 expected | .26 | .26 |
| 2. The Báb’s words are a third or more of the letter steps | 2 of 14, upper bound .39: cannot decide | .11 (share below a third) | .21 |

I read the two places coded as the Báb’s and the one disputed place, and agree with the codes. At P046 (BH00151 ¶32, the *Lawḥ-i-Qiná‘*) a quoted text calls *Huwa* “the inverted Wáw from the whispered Há’”. It ends with “end of quotation”, so it is not the writer’s own step. Whose it is was not checked.

## What the two places of the Báb are

- **P044, [BH00197 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00197&paragraph=7&lang=original).** The text is a petition in the first person, reporting an answer it was given about the Bayán’s law of inheritance. The Bayán names each heir’s share by a letter whose number is the count of parts. The answer reads Ṭá as nine and the unit as sixty, as the Báb meant. The same notation stands in the *Kitáb-i-Aqdas* law of inheritance (BH00001 ¶21), which shares the words “from the book of Jím, the number of Qáf and Fá’” with the *Arabic Bayán* (BB00020). That passage is in the frame but not in the sample. It was found in test 1.
- **P058, [BH00132 ¶20](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=20&lang=original).** Just before, the text cites the Báb’s “in the year nine ye shall attain unto all good”. Kāf is 20. The phrase “it will not reach the Kāf” does not occur in the Báb’s texts in the collection, which may not hold the *Seven Proofs*. That is why test 1 could not see this place.

## Noticed afterwards

- **A phrase about the Há’ and the Alif that looks like the Báb’s but is quoted by him.** Three texts of Bahá’u’lláh in the frame (BH00388, BH04736, BH00550) share with the Báb’s *Epistle of Ja‘far* (BB00012 ¶250) the words “the ornament of the Point, from which the Há’ appeared with the Alif, without lengthening or division”. In BB00012 the Báb quotes them, and blesses their author. They appear to be the opening of Siyyid Káẓim’s commentary on the *Qaṣída*. This was not checked against an edition. If it holds, this run, too, is a Shaykhí source and not the Báb’s own words.
- The matcher found 6,635 matches here. The marked-quotation study reported 6,029 for the same rules. The 6,029 seem to be the matches of up to 40 words that the marked-quotation study kept; this was not checked.
- In 86 of 100 passages a named letter is not a step at all. It is mostly a title or a call to a place. A frame of named letters finds letter steps poorly.

## Limits

- **Few steps in the first part.** 14 agreed steps could not tell a share of a seventh from a third. The second part read the rest of the frame, gave 86 steps and decided it.
- **Named letters only.** Number values given without naming a letter, separated letters written as single characters, and code names of persons (see the [name-code study](../name-code/README.md)) are outside the frame.
- **Source by recognition.** A reader can only call words the Báb’s if the passage says so or the reader knows them. Test 1 checks this by machine, but only against the Báb’s texts in the collection. P058 shows that some of his works are missing from it.
- **Model readers.** All twelve readers and the investigator are Claude Opus 5.5. No person has checked the codes. Two readers of the second part gave stock notes to their N codes (see above).
- **Typed texts only.** No manuscript was opened.

## What to check next

1. Done: the other 446 passages were read and the question is decided.
2. Check the *Qaṣída* opening against an edition of Siyyid Káẓim’s commentary. BH00388 ¶3 already gives it to him.
3. A frame for number values without named letters, such as «عدد» before a word, would catch steps this one misses. The six places of the Báb suggest what it would find: numbers he set himself.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md), and `QURAN_JSON` the file used in the [changed-word study](../changed-word-reading/README.md).

```sh
shasum -a 256 -c frozen.sha256
python3 extract.py COLLECTION QURAN_JSON --write FOLDER
python3 score.py
python3 touching.py COLLECTION QURAN_JSON
shasum -a 256 -c frozen-2.sha256
python3 extract2.py COLLECTION QURAN_JSON FOLDER
python3 score2.py
```

`extract.py` writes [`test1.json`](test1.json) and [`places.csv`](places.csv) here, and the reading sheet to `FOLDER`. Readers 1 and 2 read P001–P050 ([`readers-1.jsonl`](readers-1.jsonl), [`readers-2.jsonl`](readers-2.jsonl)), and readers 3 and 4 read P051–P100 ([`readers-3.jsonl`](readers-3.jsonl), [`readers-4.jsonl`](readers-4.jsonl)). The frozen instructions say 100 items. Each reader was told that its file held 50 of them. `touching.py` was written after scoring and lists the passages of test 1 that touch a match ([`touching.csv`](touching.csv)).
