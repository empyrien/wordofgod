# Do words in a tablet add up to its year?

A chronogram is a phrase whose letters, taken as numbers, add up to a year. In Persian and Arabic it is the most common way to put a number into words, and so the first place to look for a number hidden in a text. The Báb also names a year by a word: “after a while”, «بعد حين», where the letters of حين make 68. This study asks whether dated texts carry their own year in their words, and where the two authors say that “after a while” is a year.

**Result: the texts do not carry their year in their words. “After a while” is called a year once, by Bahá’u’lláh, in so many words.**

- **No chronograms.** In 4,262 texts dated to the month, the opening line, the first and last 20 words, short lines, and the words after «سنة» or «تاريخ» add up to the year no more often than they add up to the year of another text (lowest adjusted p = .51). A habit in about one text in a hundred would have shown.
- **The Báb’s short form is not used either.** A single word worth the year less 1200, as حين is worth 68 for 1268, is no more common than chance (p = .24).
- **The years of the Báb’s declaration, the year nine and the Riḍván year** are not more often the sum of an opening line or short line than numbers near them (p = .18).
- **The one explicit key.** In [BH06517 ¶8](https://portlandiator.github.io/PI_browser/?id=BH06517&paragraph=8&lang=original) Bahá’u’lláh says that the Báb quoted the Qur’an’s “you shall surely know its tidings after a while” in several places, and adds: “and *after a while* is the year nine”. Both blind readers found this, and found no other place where either author gives the words a year or a number.

No hidden words were found.

## Part A: the year in the words

The [protocol](protocol.md) was fixed before any sum was compared with a year, with one exception, given below. The answer for each text is the catalogue’s date, taken only where it gives a year and a month without “?” or “ca.”: 4,160 texts by Bahá’u’lláh and 102 by the Báb. Figures in the text are not letters and were not counted.

The tests count different pairs of phrase and month, so that one phrase in a batch of letters written in the same month counts once. For chance, the months are dealt out again among the years of the same block of four or so years, 9,999 times. This keeps a formula that was in fashion for a few years from passing for a hidden date. As a second check, every year is moved by −10 to +10, and a real effect should be largest at 0.

| Test | Hits | By chance | p | Adjusted p | Largest at 0 of −10 to +10? |
| --- | ---: | ---: | ---: | ---: | --- |
| 1. The whole opening line | 3 | 1.2 | .10 | .60 | no (4 at −4) |
| 2. Any run of words in the first 20 | 234 | 216.1 | .07 | .51 | no (242 at −6 and −5) |
| 3. Any run of words in the last 20 | 213 | 219.9 | .72 | 1 | no |
| 4. Any later short line, whole | 1 | 2.2 | .90 | 1 | no |
| 5. Words just after «سنة», «تاريخ», «عام» or «سال» | 11 | 7.3 | .10 | .60 | yes |
| 6. One word worth the year less 1200 | 162 | 155.1 | .24 | .73 | no (181 at −10) |
| 7. Phrases worth 1260, 1269 or 1280, all texts | 14 | 10.8 | .18 | .71 | |

Holm’s correction is over the seven tests. Before the years were compared, the [power run](power.json) showed what a pass needs: 5 opening lines, 6 short lines, 10 phrases after a date word, or about 40 texts (one in a hundred) in tests 2 and 3.

**Every hit of tests 1, 4 and 5 was read** ([`hits.csv`](hits.csv)). None is a chronogram.

- The three opening lines are ordinary invocations, such as «هو المهيمن المقتدر القدير» in a text of 1307.
- The one short line is «في رمضان سنة», “in Ramaḍán of the year”, worth 1296, in a text of 1296. The figures 1296 follow it. It is a date heading, and its sum is chance.
- Three of the eleven hits of test 5 are a fault of the method. The written figure of the year was dropped, so a run started after «سنة» and crossed the figure into the next line. «عرض ديگر», “a further matter”, which opens the next paragraph in BH00897 and BH00470, is worth 1304, and both are letters of 1304. In BH03105 the figure 1292 is followed by «غصنين اعظمين امنعين», “the two most great, most mighty Branches”, of which the last two words are worth 1292. These are chance too, and the count of test 5 is not even significant with them.
- The rest are ordinary words after «سنه», as in “this year they complained”.

**One sum was seen beforehand.** While planning I added up «هو الأقدس الأعظم الأبهى», a common opening, and got 1298. 1298 is also the year with the most dated texts, 530. The phrase was left out of tests 1 and 2. Afterwards I counted it ([`after.json`](after.json)): it opens 11 of the 530 texts of 1298, 2%, against 7 of 209 in 1293 and 8 of 147 in 1296, and none after 1302. It belongs to a period and not to its year.

**The year nine, looked at afterwards.** Of the three years of test 7, 1269 has 12 phrases, more than any other number from 1239 to 1299 (mean 3.6, highest 8). Two of the twelve are one invocation, «هو الله تعالى شأنه العناية والألطاف», spaced in two ways. The rest are other invocations and lines of prose, such as «هو المستوي على العرش» and «هو الله العلي العظيم». None says anything about a year. I noticed this after the planned test, which does not pass, and it should not be counted as a find.

## Part B: “after a while”

Every place in the collection with «بعد حين» was listed: 169 after dropping exact repeats. 131 stand in the Báb’s litany “at every while, before a while and after a while”, where the words cannot be a year. These were set aside before anyone read the rest ([addendum](protocol.md)). Two model readers, without the author’s name and without the question, coded the other 38 ([instructions](reader-instructions.md), [`readings.csv`](readings.csv)). They agree on 37 (kappa .95).

| | Plain time or formula | A time foretold, no number | A year named |
| --- | ---: | ---: | ---: |
| The Báb, 22 places | 16 | 6 | 0 |
| Bahá’u’lláh, 16 places | 8 | 5 | 2, and 1 on which the readers differ |

Five of the Báb’s six foretold places quote the Qur’an 38:88, “you shall surely know its tidings after a while”. Three of them give it as Shaykh Aḥmad’s answer when he was asked about the coming Cause, and the *Seven Proofs* adds that he declined to name the time ([BB00015 ¶97](https://portlandiator.github.io/PI_browser/?id=BB00015&paragraph=97&lang=original)). The Báb does not say in any of them what the time is.

**Bahá’u’lláh’s gloss.** In BH06517 ¶8, a letter of 1305, he quotes the *Bayán*, “in the year nine ye shall attain unto all good” and “in the year nine ye shall attain the presence of God”. He then says that the Báb mentioned the Qur’an’s verse in several places, and adds: «و بعد حين سنهٴ تسع است», “and *after a while* is the year nine”. Both readers coded the two marked places in this sentence as a year. Here a phrase that the Báb used is given a meaning by Bahá’u’lláh, and the meaning is a date.

**The arithmetic fits, but he does not give it.** حين is 68, and the year after 1268 is 1269, the year nine of the Báb’s era. Bahá’u’lláh names the year and not the number. The rule “a word’s value gives the year, with 1200 understood” is therefore my explanation of his gloss, and one that is often given, and not his own words. Part A found no sign that either author uses this rule in dating his own texts.

**The place on which the readers differ.** [BH11432](https://portlandiator.github.io/PI_browser/?id=BH11432&paragraph=1&lang=original) has only one paragraph: “wait until nine of the *Bayán* have passed … for after a while you shall know a matter”. One reader took “after a while” as the year nine, the other as a foretold time not tied to the nine. The words themselves are the Báb’s well-known message to ‘Aẓím, and the catalogue lists the piece among Bahá’u’lláh’s texts with ‘Aẓím as the recipient. I have not found out why. The same words of the *Bayán* are quoted in [BH00005 ¶223](https://portlandiator.github.io/PI_browser/?id=BH00005&paragraph=223&lang=original) without a gloss.

## What this means for the project

The project looks for a key in the Báb’s writings that opens a passage in Bahá’u’lláh’s. “After a while is the year nine” is such a key, of the open kind: Bahá’u’lláh states it himself, it rests on the Báb’s words, and the answer is known. It reads a time and not hidden words. It is also the only one of its sort here. Neither author dates his own texts in letters, so a number found in an opening or closing phrase should not be read as a date without a statement in the text.

## Limits

- **Dates from the catalogue.** Most dated texts are by Bahá’u’lláh from 1290 to 1309. The Báb has 102, too few to test alone. Dates with “?” or “ca.” were left out.
- **One way of counting.** ة counts 5, hamza nothing, doubled letters once. Chronograms often allow other ways, and letters added or taken away. Such licences give more chances, and were not tried.
- **Only phrases at the edges and after a date word.** A chronogram in the middle of a text without a cue word would be missed.
- **The figures of dates were removed, not marked.** So a run after «سنة» could cross into the next line. This made three chance hits of test 5 and is described above.
- **Typed texts only.** No manuscript was consulted. The texts’ own dates in figures may have been added by a secretary.
- **Model readers.** The readers and the investigator are the same model, Claude Opus 5.5. No person has checked the codes or the translations, and the literature on “after Ḥín” was not searched.

## What to check next

1. A manuscript of BH06517 for the sentence on “after a while”, and other letters in which Bahá’u’lláh explains the Báb’s dates.
2. The source of BH11432 and why the catalogue lists it under Bahá’u’lláh.
3. If a chronogram is proposed for a single text, it should come with a word in the text that points to a date, as the protocol asks.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 run.py COLLECTION power
python3 run.py COLLECTION score
python3 after.py COLLECTION
python3 places.py COLLECTION
python3 score_b.py
```

[`result.json`](result.json) has the totals of part A, [`power.json`](power.json) the power, [`hits.csv`](hits.csv) every hit, [`places.csv`](places.csv) every place of part B, [`reader-1.json`](reader-1.json) and [`reader-2.json`](reader-2.json) the readers’ codes and [`readings.json`](readings.json) their agreement. [`frozen.sha256`](frozen.sha256) has the hashes: the first two lines from before the power run, the third from before the scoring, and the rest from before the readers began. `after.py` and `score_b.py` were written later.
