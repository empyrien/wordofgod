# Do the first letters of the verses of the commentary on Joseph spell anything?

The [acrostic study](../acrostics/README.md) read the first and last letters of words and paragraphs in every text of the collection. It named three units that the typed texts do not mark: lines of a manuscript page, couplets typed as one paragraph, and rhymed clauses. The Báb’s commentary on the Sura of Joseph, the *Qayyúmu’l-Asmá’*, is the one long work whose rhymed clauses are marked. The typed transcription of INBA 3 puts an asterisk at each verse end, and the photographs agree with those marks at 339 of 352 places ([forty-two verses](../forty-two-verses/README.md)). This study reads the first and last letters of its 4,269 rhymed verses in order.

**Result: no hidden text was found. A phrase of 16 letters in the first letters of verses would very probably have been found.**

- **The whole book.** The first letters of the verses, read through all 111 chapters, are no more like Arabic than the same letters in random order within each chapter (p = .10, adjusted .31). Taking off a leading «و» or «ف» first gives p = .59.
- **Chapter by chapter.** One chapter of 111 reaches p ≤ .01 where chance gives 1.1. It is chapter 2, at p = .0003 with 9,999 orders, adjusted p = .10 over the 333 chapter tests, so it does not pass. Its best stretch is nine letters with no phrase in it.
- **The last letters of verses carry nothing.** 4,254 of the 4,269 verses end in alif, the rhyme of the book. A message there could not be found by this method, and the protocol did not foresee this.

The verse is the natural line of this book, as the couplet is of a poem. This closes the plain verse acrostic in the one copy whose verses are typed.

## What was fixed in advance

The [protocol](protocol.md) was written and its hash recorded in [`frozen.sha256`](frozen.sha256) before any verse letter was taken out. It fixes:

- **The verses.** Units closed by the typed asterisks, divided by the forty-two-verses study’s [parser](../forty-two-verses/qa_parse.py). In each chapter the invocation, the verse of the Sura of Joseph and the detached letters are left out, so that what remains are the rhymed verses, 33 to 44 a chapter.
- **Three families.** VF, the first letter of each verse’s first word of two or more letters. VW, the same after a leading و or ف is taken off. VL, the last letter of the last word. The controls are the second letter of that first word and the last letter but one of that last word.
- **The score.** The acrostic study’s [score](../acrostics/streams.py), unchanged: a letter model of running text against a model of paragraph openings or endings, both from the half of the collection that does not hold the commentary. Each stream is read forward and backward, plain and under that study’s two keys, the abjad reversed and the Báb’s word قيوم.
- **The null.** The verses of each chapter in random order, chapters in their order. So each chapter keeps its letters. The study’s bound of N·e^−t is not used, since the verses open with the same few words again and again.

## How long a hidden phrase would have to be

Before the real streams were scored, pieces of running text from the other half of the collection were planted in shuffled streams of first letters, 200 times for each length ([`power.json`](power.json)). Halves are rounded down.

| Planted letters | 12 | 16 | 20 | 25 | 30 | 40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole book, found | 68% | 92% | 98% | 100% | 100% | 100% |
| Whole book, one letter in ten wrong | 40% | 58% | 78% | 84% | 90% | 98% |
| One chapter at p ≤ .01 | 91% | 97% | 99% | 100% | 100% | |
| One chapter, one letter in ten wrong | 76% | 90% | 94% | 96% | 98% | |

A phrase of 16 letters is three or four words, and would take sixteen consecutive verses, less than half a chapter. The test is stronger than the acrostic study’s test of paragraphs, because a random order of the same letters is a closer comparison than a model of all paragraphs.

## Test 1: the whole book

[`result.json`](result.json) has every figure. The score is the best stretch over twelve readings.

| Family | Score | Mean of 999 orders | p | Holm | Best stretch |
| --- | ---: | ---: | ---: | ---: | --- |
| VF, first letters | 16.84 | 14.48 | .102 | .31 | 9 letters, chapter 2, verses 24 back to 16 |
| VW, after و or ف | 13.42 | 14.13 | .594 | 1 | 5 letters, chapter 109 |
| VL, last letters | 2.98 | 3.03 | .970 | 1 | 1 letter |
| Control of VF | 14.23 | 16.63 | .942 | | 1 letter |
| Control of VW | 14.23 | 17.07 | .978 | | 1 letter |
| Control of VL | 17.60 | 18.40 | .589 | | 5 letters |

The verse numbers count the invocation and the verse of the Sura of Joseph, as the forty-two-verses study does. Some best stretches are one letter long. The score compares the text model with the stream model of paragraph openings, and a single letter that is rare in the openings of paragraphs but common in running text scores high under a key. That is why the p-value comes from random orders of the same letters and not from the score alone.

## Test 2: chapter by chapter

[`chapters.csv`](chapters.csv) has all 666 chapter tests, real and control.

| Family | Chapters at p ≤ .01 | Chance | Binomial p |
| --- | ---: | ---: | ---: |
| VF | 1 | 1.1 | .67 |
| VW | 0 | 1.1 | 1 |
| VL | 0 | 1.1 | 1 |
| Control of VF | 0 | 1.1 | 1 |
| Control of VW | 1 | 1.1 | .67 |
| Control of VL | 2 | 1.1 | .30 |

Real families have as few low chapters as the controls. The one real chapter, chapter 2, is the same stretch that leads Test 1. Its verses 16 to 24 open «و عسى», «و إن», «لتعلموا», «و إن», «يسئل», «فسوف», «يا أيها», «تالله», «و ما», and the letters taken from them, read backward, give «متيفيالاع». The letter model sees «متى في» in it. It does not reach the adjusted bound, and by the protocol it was not sent to blind readers.

## What the streams are made of

[`streams.csv`](streams.csv) prints every chapter’s three streams. The first letters are mostly ا (45%), from «إن», «إنا», «الله» and «اتقوا», and ي (20%), from «يا». The rest follow the few words that open most verses: ه from «هو», م from «ما» and «من», ق from «قل» and «قد», ل from «لا» and «لقد», ف from «فسوف». Ten words open 2,807 of the 4,269 verses once a separate «و» is passed over. A stream so made of openings that recur has little room for a second text, and none was found.

## Limits

- The verse marks are those of one typed transcription. A missing or extra mark changes one letter of a stream. The photographs have been read for marks in six chapters only.
- The last letters of verses are the rhyme and so cannot carry a message that this method would find. The family VL tests nothing, and should not be counted as a null.
- Only the keys of the acrostic study were tried.
- The commentary is the only long text here with typed verse ends. Bahá’u’lláh’s rhymed Arabic and the Báb’s other works would need a rule for finding clause ends before the same test.

## Reproduce

The scripts need Python 3.9 or later and no packages. `inba3.txt` is the typed transcription used by the [forty-two-verses study](../forty-two-verses/README.md), and `COLLECTION` is the pinned Partial Inventory collection.

```bash
python3 run.py inba3.txt COLLECTION --power
python3 run.py inba3.txt COLLECTION --score
```

[`run.py`](run.py) writes `power.json`, then `result.json`, `chapters.csv` and `streams.csv`. Random orders are seeded, so a run gives the same numbers.
