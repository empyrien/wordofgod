# Whose words Bahá’u’lláh counts by number

**Result.** Where Bahá’u’lláh writes «عدد», “number”, beside a word and works with its value, the word is usually his own. Two blind readers agreed on 65 number steps in 168 passages, and 11 of them are on words of the Báb (share .17, one-sided 95% upper bound .27, p = .0025 for a share below a third, Holm .005). So the Báb’s words are not a usual object here either. All eleven are numbers that the Báb set himself: al-Mustagháth as 2001, the Váḥid as 19, the nine between al-Qá’im and al-Qayyúm, the years of «الغريس», and the end of his temples at al-Mustaghíth. None brings out a word that the Báb did not state. This completes the [letter-objects study](../letter-objects/README.md), whose frame caught named letters only, and confirms its prediction. [Protocol](protocol.md) · [Reader instructions](reader-instructions.md)

## Why this was asked

The letter-objects study read all 546 passages where Bahá’u’lláh names a letter and found that the Báb’s words were 6 of 86 letter steps. It left out number values given without a letter’s name, “such as «عدد» before a word”, and predicted what they would show: numbers the Báb set himself. If Bahá’u’lláh used a reading rule of the Báb’s to draw something from the Báb’s words, the numbers he takes from them are one place where it should show.

## What was done

The [protocol](protocol.md) was written and hashed ([`frozen.sha256`](frozen.sha256)) before any passage was drawn. Only the size of the frame was known: 246 cue words in 137 texts.

- **Frame.** In all 11,661 texts of Bahá’u’lláh in the pinned Partial Inventory collection, every form of «عدد» (عدد, بعدد, العدد, عدده …), «ابجد» and «حساب الجمل», with 12 words before and 25 after, merged where they overlap. Thirteen passages that overlap the letter-meanings frame were left out, as already read. **168 passages in 133 texts** remain, and all were read. [`extract.py`](extract.py) · [`places.csv`](places.csv)
- **Test 1, by machine.** Do these passages share a run of five or more words with a text of the Báb more often than other windows of the same texts? The matcher and chance model are those of the letter-objects study. [`test1.json`](test1.json)
- **Test 2, by readers.** Four reading sheets of 42 passages, each read by two fresh model readers (Claude Opus 5.5) who were not told the author, the question or that the Báb was of interest. For each passage they said whether the writer works with the number value of a particular word, which word, what number, and whose word it is. [`readers-A.jsonl`](readers-A.jsonl) · [`readers-B.jsonl`](readers-B.jsonl) · [`score.py`](score.py) · [`codes.csv`](codes.csv) · [`result.json`](result.json)

## Results

| | |
| --- | ---: |
| Passages read | 168 |
| Steps, reader A / reader B | 66 / 65 |
| Agreed steps | 65 |
| Agreed source: writer’s own (W) | 46 |
| Agreed source: the Báb (A) | 11 |
| Agreed source: Qur’an / names / cannot tell | 2 / 2 / 1 |
| Readers disagree on source | 3 |
| Kappa, step / source | .99 / .89 |

**Test 2.** 11 of 65, share .17, upper bound .27 against a third. Decision fixed in advance: **not a usual object**. Binomial p = .0025, Holm .005.

**Test 1.** 15 of 165 testable passages touch a match with the Báb, against 9.9 expected (p = .054, Holm .054). Not shown to be more than chance. Five of the agreed steps touch a match; four of them are quotations of the Báb on his numbers, and one is the House of Justice “to the number of Bahá” in the *Aqdas*.

**What his own numbers are.** Of the 46 steps on Bahá’u’lláh’s own words, 23 give the number nine: the Most Great Name, or Bahá, by its value. Others are the value of a divine name chosen to match a count, such as Wahháb or Javád for 14, and the Váḥid for 19 as a unit of his own sentences. These are open statements of a number, not a reading of hidden words.

## The prediction

The letter-objects study predicted that a frame of numbers would find, on the Báb’s side, “numbers he set himself”. I read all eleven agreed steps with source A ([`checks.csv`](checks.csv)). Each is a number the Báb stated:

- **al-Mustagháth, 2001**, as the most guests at one gathering, the gifts to believers and the lamps before him (BH00004 ¶608, BH04609 ¶1, BH00830 ¶6).
- **al-Mustaghíth** as the end of the Báb’s series of temples, beyond which no divine name has a greater number (BH00132 ¶¶18, 26, 31). This is the same scheme as one of the six letter-object steps.
- **The Váḥid, 19**, in the Báb’s ordinance on crystal (BH00004 ¶608) and in Bahá’u’lláh’s own sentence on the Bayán (BH00004 ¶532).
- **Nine between al-Qá’im and al-Qayyúm**, and between a‘ẓam and ‘aẓím, quoted from the Báb (BH00004 ¶224, BH00060 ¶33).
- **«عدد الغريس»**, the years given to the Qur’an (BH00004 ¶346). The Báb writes this phrase in the Book of Names, BB00003 ¶¶3986, 4150 and 4262. The readers differ on its value, 1260 or 1270.

The prediction holds at 11 of 11. In none of them does Bahá’u’lláh take a number from the Báb’s words that the Báb did not give.

## Where I differ from the readers

The decision uses the readers’ codes. I would add four places to A: the person whose name equals Nabíl (BH06472 ¶15, A and N), the eleven lines of the Báb’s temples that equal هو and بهّاج (BH00132 ¶¶26, 28, A and W), and the Báb’s eight Váḥids for Quddús (BH00006 ¶209, which one reader did not take as a step). With these, the count is 15 of 66, upper bound .33, still just below a third (p = .04). The decision would not change, but it would be close. All four are again numbers the Báb stated.

## The article

The [article rule](../article-rule/README.md) found that the Báb gives a word’s number without «ال». Among the agreed steps, four objects written with the article have a number that can be checked: البهاء (9), الحبّ (10), المستغاث (2001) and النبيل (92). All four fit the word without the article. This is a count and not a test, and in all four the number is a well-known one.

## Limits

- **One cue word.** The frame catches «عدد», «ابجد» and «حساب الجمل». A value given without any of them, such as “X, which is Y” where both have one value, is outside it.
- **Overlap with the earlier frame.** Thirteen passages near a named letter were left out, as already read. Some number steps may be in them; the letter-objects study counted those.
- **Few texts.** The eleven steps on the Báb’s words come from five texts, six of them from the *Kitáb-i-Badí‘* (BH00004) and three from one tablet on the temples (BH00132). They are closer to five witnesses than to eleven.
- **Model readers.** All readers and the investigator are the same model, Claude Opus 5.5. No person who reads Arabic and Persian has checked the codes.
- **Typed texts only.** No manuscript was read. The value of «الغريس» depends on its spelling, which the typed texts give with ي.

## What to check next

1. The *Kitáb-i-Badí‘* gives six of the eleven steps. Its manuscript would settle «الغريس» or «الغرس» at ¶346. *Added 15 December 2026:* a [printed edition](../badi-print/README.md) has the typed words at all six steps, and spells «غریس» with yá’ (1270), with the editors’ figure 1260 beside it. The Báb gives the same moment as 1260 of the Hijra and 1270 from the Call, so both readers’ values fit. The manuscript has still not been read.
2. A frame for values given with no cue word would need a different method: pairs of words with equal value that the text sets side by side. It should be tried on passages with a known answer first.
3. The question of whose words Bahá’u’lláh takes apart by letters or numbers need not be asked again of this collection. Both frames give the same answer.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md), and `QURAN_JSON` the file used in the [changed-word study](../changed-word-reading/README.md).

```
python3 extract.py COLLECTION QURAN_JSON --write FOLDER
python3 score.py
```

`extract.py` prints test 1 and writes the four reading sheets to `FOLDER`. `score.py` reads the two reader files and writes `codes.csv` and `result.json`.
