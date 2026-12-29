# Does each chapter of the commentary on Joseph have forty-two verses?

Every chapter of the Báb’s commentary on the Sura of Joseph, the *Qayyúmu’l-Asmá’*, opens with a heading that gives its name and says that it has forty-two verses («اثنتان واربعون آية»). This study counts the verse marks to see whether they give that number. It counts them first in the typed transcription of the manuscript INBA 3, in all 111 chapters, and then in photographs of the manuscript itself, in six chapters chosen before any was read.

**Result.** The verse marks do not give forty-two verses to every chapter. In the manuscript, two of the six sampled chapters (12 and 30) have forty-two marked units, and the count for chapter 30 is doubtful. The others have 33, 41, 44 and 46. The [protocol](protocol.md) took the stated number to be exact in this manuscript only if all six gave forty-two.

- All 111 typed headings state forty-two verses.
- The typed transcription marks forty-two units in 26 of the 111 chapters, and between 36 and 46 in the rest. Its marks total 4,598, against 4,662 for 111 chapters of forty-two.
- In the two sampled chapters where the manuscript’s marks do give forty-two, the count is made of the invocation, one verse of the Sura of Joseph, the detached letters and 39 rhymed verses.
- The typed marks are close to the manuscript’s. A first reader who could not see them agreed with them at 339 of 352 numbered places in the six chapters (96.3%). A second reader looked at the 13 places where they differed and settled all 13 against the typed transcription. The two readers gave the same answer at 36 of 36 control places.

## The headings

The [census](census.py) finds the words for forty-two verses in all 111 typed headings. The readers of the manuscript copied each heading they met. In the manuscript the invocation stands inside the heading line, between the chapter’s name and the number.

| Chapter | Heading as the first reader copied it |
| --- | --- |
| 1 | سورة الملك وهي بسم الله الرحمن الرحيم اثنتان واربعون آية |
| 12 | سورة العاشوراء بسم الله الرحمن الرحيم اثنتان واربعون آية |
| 29 | سورة الحورية بسم الله الرحمن الرحيم اثنتان واربعون |
| 30 | سورة التبليغ وهي بسم الله الرحمن الرحيم اثنتان واربعون |
| 32 | سورة الحي بسم الله الرحمن الرحيم اثنتان واربعون آية |
| 67 | سورة الانشاء بسم الله الرحمن الرحيم ه اثنتان واربعون آية |
| 70 | سورة القسط اثنتان واربعون ايه |

## The typed verse marks

The typed transcription puts an asterisk at each verse end. A unit is a stretch of text closed by an asterisk, and text left after a chapter’s last asterisk counts as one more. [`typed-counts.csv`](typed-counts.csv) gives the count for every chapter. The protocol’s figure of 25 chapters with forty-two counts bare asterisks. Chapter 2 has 43 asterisks, one of them before its first word, and so 42 units.

| Units in the chapter | 36 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chapters | 2 | 2 | 9 | 17 | 27 | 26 | 19 | 4 | 3 | 2 |

In 106 chapters the transcription sets a group of detached letters apart as a unit of its own, after the invocation and the verse of the Sura of Joseph. 25 of them have exactly 39 units after the letters, and 24 of those have forty-two in all. Chapters 52 and 74 reach forty-two without separate letters. The five chapters without them are 1, 52, 64, 67 and 74.

## Six chapters in the manuscript

Chapters 12, 29, 30 and 70 were drawn at random. Chapters 32 and 67 were added because the transcription gives them the fewest and the most marks outside the last chapter. [`kit.py`](kit.py) numbers every place in a chapter where a verse could end: after each word with the accusative ending *-an*, after each typed asterisk and at the chapter’s end. The [kits](kits/ch012.txt) do not show which places the transcription marks. One language-model reader per chapter looked at enlarged photographs of the pages and recorded for every numbered place whether the scribe’s divider mark follows it. The [instructions](reader-instructions.md) told readers to decide from the ink and not to total their marks. Chapter 1, which the author had read beforehand, was given to a further reader as a calibration.

A [second reader](second-reader-instructions.md) then looked at every place in a chapter where the first reader and the transcription differed, mixed with six control places where they agreed. The second reader saw neither the first reading nor the typed marks. A disputed place was settled as the second reader recorded it.

| Chapter | Places read | First reader agrees with the typed marks | Units by the typed marks | Units in the manuscript | Rhymed verses after the letters | Forty-two | Thirty-nine |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 12 | 57 | 55 | 42 | 42 | 39 | yes | yes |
| 29 | 59 | 57 | 45 | 44 | 41 | no | no |
| 30 | 52 | 49 | 42 | 42 | 39 | yes | yes |
| 32 | 68 | 65 | 36 | 33 | 31 | no | no |
| 67 | 59 | 58 | 46 | 46 | 44 | no | no |
| 70 | 57 | 55 | 41 | 41 | 38 | no | no |
| 1 (calibration) | 53 | 49 | 40 | 40 | 39 | no | yes |

The counts above follow the rule fixed in advance. Two of them rest on a doubtful mark.

- **Chapter 30.** One of its forty-two marks stands above the first word of the next heading, «سُورة العزّ», which shares a line with the chapter’s last words. Both readers recorded it and both doubted it. The author compared it afterwards with other headings. The scribe writes the same looped vowel sign over «سُورة» in at least four of them (PDF images 32, 38, 45 and 78), so this mark is probably that vowel sign. Without it the chapter has 41 units and 38 rhymed verses, and chapter 12 is the only sampled chapter with forty-two.
- **Chapter 70.** A small ring above «المشركون» at a line end could be a vowel sign. Without it the chapter has 40 units.

Chapter 32 has the lowest count in the manuscript as well as in the transcription. Its verse of the Sura of Joseph runs into the detached letters without a mark, and two other typed marks are not in the ink.

The result concerns the marks. It does not show that the heading is wrong. A scribe can leave marks out, and the heading may count by another rule, or repeat a number that belongs to the Sura’s plan and not to this copy. The pattern of one invocation, one verse of Joseph, one group of letters and 39 rhymed verses is the commonest way in which a typed chapter reaches forty-two, but it describes fewer than a quarter of the chapters.

## Where the manuscript and the typed marks differ

`D` is a divider mark and `N` is none. [`places.csv`](places.csv) has every numbered place.

| Chapter | Place | Word | Typed | First reader | Second reader | Settled |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | الرّحيم | D | N | N | N |
| 1 | 3 | وَهّاجاً | N | D | D | D |
| 1 | 50 | لن | D | N | N | N |
| 1 | 53 | عليماً | N | D | D | D |
| 12 | 1 | الرَّحِيمِ | D | N | N | N |
| 12 | 57 | قمطيراً | D | N | N | N |
| 29 | 1 | الرَّحِيمِ | D | N | N | N |
| 29 | 53 | إِناثاً | D | N | N | N |
| 30 | 1 | الرَّحِيمِ | D | N | N | N |
| 30 | 5 | تبديلاً | D | N | N | N |
| 30 | 51 | بعيداً | D | N | N | N |
| 32 | 5 | كَرِيمٌ | D | N | N | N |
| 32 | 18 | مكتوباً | D | N | N | N |
| 32 | 41 | مقضيّاً | D | N | N | N |
| 67 | 59 | شهيداً | D | N | N | N |
| 70 | 6 | عليماً | D | N | N | N |
| 70 | 57 | عليماً | D | N | N | N |

In the six sampled chapters every one of the 13 differences is a typed mark that the readers did not find in the ink. Three follow the invocation and three stand at the end of a chapter, where the next heading begins. The other seven are inside the text. The readers also found three marks at places the kits do not number: two in chapter 30 and one in chapter 70, two of them doubtful as described above.

The typed marks can therefore be used for the general shape of a chapter. A test that depends on an exact verse number should check the photographs.

## Earlier work

The [manuscript screening](../manuscript-screening.md) tried to count the verses of chapter 1 by comparing INBA 3 with the Bayanic scan, and stopped because too few marks could be matched. It asked for the divider rule, controls and exclusions to be recorded before any count. This study does that for one manuscript. The [page concordance](../text-families/order.md) had already established the order of the images in the facsimile.

## Limits

- The readers were language models reading photographs of one manuscript. Claude Fable 5.2 read chapters 1, 12, 29, 32 and 67 twice and chapter 30 once. Claude Opus 5.5 read chapter 70 twice and was the second reader for chapter 30. A person who reads Arabic manuscripts has not checked them.
- The control places show that two readers agree. They do not show that both are right. Readers of the same family of models may share a mistake.
- The second reader saw only the disputed places and the controls. A mark that the first reader and the transcription both missed would not be found, unless it stood at a numbered place.
- Six chapters cannot give the count for all 111, and two of the six were chosen because their typed counts were extreme.
- The detached letters and the verse of Joseph were counted as units because the scribe usually marks them. A count that leaves them out would give other totals.

## Rerun

The scripts need Python 3.9 or later and no packages. `inba3.txt` is the `textutil` export of the Afnan Library’s typed transcription, and `inba3-facsimile.pdf` is its facsimile. The protocol gives the SHA-256 of both. [`crop_pages.sh`](crop_pages.sh) and [`render.swift`](render.swift) make the enlarged page images on macOS.

```sh
python3 census.py inba3.txt typed-counts.csv typed-summary.json
python3 count.py inba3.txt readings.json second-readings.json places.csv results.json
```

[`readings.json`](readings.json) and [`second-readings.json`](second-readings.json) hold the readers’ answers as they gave them, and [`results.json`](results.json) holds the counts. Those two answer files are the evidence. The scripts only tabulate them.
