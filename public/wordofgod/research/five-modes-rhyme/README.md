# Rhyme at paragraph ends across the five modes of the Book of Five Modes

**Result.** The digital text of the Báb’s Book of Five Modes (BB00005) falls into **twelve days of five sections each, 60 in all**, the same as the printed compilation, and short of the 17 groups (85) that MacEoin and Lambden describe. In every day the sections come in the same order: verses, prayers, homilies, a fourth mode that opens «الحمد لله الذي لا اله الا هو …», and Persian.

Adjacent paragraphs end in the same letter far more often in the **verses** than in any other mode. The verses section ranks first in 11 of 12 days (mean rank 1.25 of 5, p = .00002, planned test 1, a hit). The **Persian** section was predicted to rhyme least. It does not stand out from the prayers, homilies and fourth mode (mean rank 3.71, p = .044, planned test 2, a miss at the corrected limit of .025). Noticed afterwards: each mode has its own usual last letter. The verses end most often in ن in all 12 days, the prayers in ك in 11, the homilies in ه in 10, the fourth mode in ه in 9, and the Persian in د in 9.

**What this means for reading endings.** A run of like endings, or a stream of last letters, is first of all a mark of the mode. A claim that rhyme letters in a passage of the Báb carry a message should compare them with the same mode elsewhere, and not with his writing at large. Nothing here concerns a hidden message.

## Why this was asked

[Frontier 2](../frontiers.md) asks which parts of the Book of Five Modes survive in each witness, and proposes comparing “a fixed measure, such as rhyme-ending entropy, across modes within each group.” Frontier 7 asks that rhyme be separated from any words being read. No earlier study had measured endings by mode. [panj-forms](../panj-forms/README.md), [word-chains](../word-chains/README.md) and [day-register](../day-register/README.md) worked on parts of ¶¶1194–1304 and on the register.

## What was done

The [protocol](protocol.md) fixed the segmentation, the measure and two tests before any paragraph ending was counted. It was hashed before the first run ([`frozen.sha256`](frozen.sha256) holds the hash of the protocol without its addendum). To fix the segmentation I had looked at the headings, the first words of each section and the opening of the last eighteen paragraphs, but not at any ending.

The first run stopped because day 1 did not split into five sections. The addendum at the end of the [protocol](protocol.md) records the two repairs, made before any ending was printed. ¶¶55–56 are two headings in a row and start one section. ¶107 is a heading cut short in the typed text, «بسم الله الإله الإل».

[`measure.py`](measure.py) takes the last letter of the last word of each paragraph, with the project’s normalization and ة folded to ه. For each section **R** is the share of adjacent paragraphs whose last letters agree, and **R2** the same for the last two letters. The five sections of each day are ranked by R. The null shuffles the five values within each day, 100,000 times.

## Results

### The catalogue

[`catalogue.csv`](catalogue.csv) gives, for each day and section, the heading, the paragraph range, paragraph and word counts, the opening words, R, R2, the most common last letter and its share.

| Day | Name | ¶¶ | Sections (paragraphs) |
| --- | --- | --- | --- |
| 1 | الإله | 2–128 | 32, 20, 25, 24, 21 |
| 2 | الاوحد | 130–239 | 28, 21, 18, 22, 16 |
| 3 | الإحد | 241–365 | 30, 16, 21, 27, 26 |
| 4 | الاحیی | 367–465 | 25, 15, 18, 19, 17 |
| 5 | الاقوم | 467–578 | 28, 20, 24, 18, 17 |
| 6 | الابهی | 580–709 | 29, 27, 19, 27, 23 |
| 7 | الاجلل | 711–835 | 30, 23, 21, 21, 25 |
| 8 | الاجمل | 837–966 | 30, 19, 22, 29, 25 |
| 9 | الانور | 968–1086 | 32, 18, 23, 23, 18 |
| 10 | الاقدم | 1088–1192 | 79, 4, 8, 4, 5 |
| 11 | الاقرب | 1194–1409 | 110, 24, 28, 23, 26 |
| 12 | الاعلم | 1411–1566 | 36, 26, 22, 42, 25 |

Day 10 has four short sections after a long first one. In day 1 the third heading names الارفع and not الإله.

After day 12 the text has a lone heading for الاظهر (¶1567), then an editor’s afterword in Persian (¶¶1568–1575), then the register (¶¶1576–1584), which the [day-register study](../day-register/README.md) read. The afterword says the edition was made from photographs of the Báb’s own hand and from several trusted copies, one in the hand of Mírzá Muṣṭafá the scribe. It says that by the register the days after al-Ajlal, al-Ajmal and al-Aqdam had further names (A‘azz, A‘ẓam, Akmal, Aḥkam and Asláṭ are named), of which no copy was found. For al-A‘lam it says no trusted copy was found, and that doubtful readings were left as they stood. So the twelfth day is the weakest text in the work, and the missing days are missing from the editor’s sources and not only from this file.

### The two planned tests

| Mode | Mean rank by R (1 = most rhyme) | Mean R | Mean R2 | Usual last letter |
| --- | --- | --- | --- | --- |
| Verses | **1.25** | .52 | .28 | ن, 12 of 12 days |
| Prayers | 2.92 | .25 | .07 | ك, 11 of 12 |
| Homilies | 3.38 | .19 | .08 | ه, 10 of 12 |
| Fourth mode | 3.75 | .18 | .04 | ه, 9 of 12 |
| Persian | **3.71** | .18 | .06 | د, 9 of 12 |

1. **Verses rhyme most. Hit.** Mean rank 1.25, one-sided p = .00002. The verses are first in 11 of 12 days. The exception is day 11, al-Aqrab, whose first section is mostly the list of 96 lines «قل ما شاء الله من ذلك …» that end in derived forms of a new root each time (R = .18).
2. **Persian rhymes least. Miss.** Mean rank 3.71, one-sided p = .044, above the limit of .025. The Persian section is lowest in four days, the fourth mode in five (in day 10, where four sections tie at zero, the tie is counted for the prayers). Below the verses, the four other modes are close together.

The ranks differ across modes overall (Friedman statistic 20.5, permutation p = .0001). The same order holds for the last two letters (verses mean rank 1.17).

**Noticed afterwards.** The usual last letter follows the mode’s grammar. Verses close on -ūn and -īn, as the Qur’an does. Prayers close on the second person, “-ka”, addressed to God. Homilies and the fourth mode close on the third person “-hu” or on «ه» for ة. Persian closes on the verb, “-ad”. This was not tested, and it is the plainest way to tell the modes apart from endings alone.

## Limits

- **Paragraph breaks are the editor’s.** A verse in the Báb’s sense may span several paragraphs, or a paragraph several verses. R measures the endings of paragraphs as typed, not of verses as the Báb marked them.
- **One witness, digital.** The Partial Inventory text derives from a printed compilation. Neither was compared here with a manuscript or with the print, so the catalogue describes this file. INBA 1, 64 and 82, named in the catalogue, were not read.
- The last letter ignores vowels and the final long vowel of Persian verbs written with «ه». Two adjacent paragraphs ending «-ون» and «-ين» agree in ن and are counted as rhyme, as in sajʿ.
- Day 10’s short sections give few pairs (three to seven), so their R is coarse.
- The test of the verses is close to certain in advance for anyone who knows the genre. Its use is as a calibrated baseline, not a discovery. The Persian test was a genuine prediction and failed.

## What to check next

1. Compare the same measure in the four-mode *Kitáb-i-Asmá’* (BB00029 and the printed second part), with matched language and length, as frontier 2 proposes.
2. Collate the twelve days with INBA 1, 64 and 82, and the afterword’s list of missing names with the register.
3. Before any reading of last letters in a passage of the Báb, record its mode and compare with the [endings by section](endings.csv) here.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 measure.py COLLECTION
```
