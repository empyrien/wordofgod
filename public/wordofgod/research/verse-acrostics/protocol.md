# Protocol: do the first letters of the verses of the commentary on Joseph spell anything?

Written on 14 December 2026, before any stream of verse letters was extracted or scored. Seen beforehand: the [acrostic study](../acrostics/README.md) and its scoring code, the [count of typed verse marks](../forty-two-verses/README.md) (4,598 marks in 111 chapters; a separate unit of detached letters in 106 chapters), and the agreement of those marks with the manuscript photographs in six chapters (339 of 352 places). No letter taken from the start or end of a verse has been looked at.

## Question

The acrostic study read the first and last letters of words and of paragraphs in every text of the collection. It named the units it could not see: lines of a manuscript page, couplets typed as one paragraph, and rhymed clauses. The commentary on Joseph, the *Qayyúmu’l-Asmá’*, is the one long work whose rhymed clauses are marked: the typed transcription of INBA 3 puts an asterisk at every verse end, and the photographs agree with those marks at 96% of places. Each chapter says that it has forty-two verses. A verse is the natural line of this book, as a couplet is of a poem. This study asks whether the first or last letters of its verses, read in order, are more like Arabic than the same letters in another order.

A null result is expected. It is useful only with a measured power.

## Material

`inba3.txt`, the typed transcription of INBA 3 (SHA-256 7d3ac420…7189, as in the forty-two-verses study), divided into chapters and verse units by that study's parser [`qa_parse.py`](../forty-two-verses/qa_parse.py). A unit is a stretch closed by an asterisk; text after a chapter's last asterisk is one more unit; empty units are dropped.

**Rhymed verses.** In each chapter the units before and including the detached letters are left out (the invocation, the verse of the Sura of Joseph and the letters), using the census's rule for finding the letters. In the five chapters without separate letters, the first two units are left out. What remains are the rhymed verses, about 39 a chapter.

**Spelling.** The 28 letters of the abjad, as in the acrostic study ([`streams.py`](../acrostics/streams.py)): marks and hamza dropped, ة as ه, ى and ئ as ي, ؤ as و. Words of one letter are skipped, as there.

## Streams

| Family | Letter taken from each rhymed verse |
| --- | --- |
| VF | First letter of its first word of two or more letters |
| VW | The same after a leading و or ف is taken off that word, if three or more letters remain |
| VL | Last letter of its last word |

**Controls**, which no one would use for an acrostic: the second letter of that first word (for VF and VW) and the last letter but one of that last word (for VL).

Each family gives one stream for the whole book, chapter after chapter, and one stream for each chapter. Each stream is read forward and backward, plain and with the two decodings of the acrostic study (abjad order reversed; the Báb's word قيوم as a repeating key in its four starting places): twelve readings.

## Score

The acrostic study's score, unchanged: the text model is the running text of the odd-numbered half of the collection (the commentary, BB00002, is in the even half), and the background is that study's stream model for first letters of paragraphs (VF, VW) or last letters of paragraphs (VL), from the same odd half; controls use the matching control stream models. The score of a stream is the best stretch over its twelve readings.

The bound N·e^−t of that study is **not** used here, since the commentary repeats formulas at its verse openings. The p-value comes from order alone.

**Null.** The rhymed verses are put in random order within each chapter, and chapters stay in their order. The letters of each chapter are kept; only their order changes.

## Test 1: the whole book

For each of VF, VW and VL, the score of the whole-book stream is compared with 999 random orders. Holm's correction over the three. **Hit:** adjusted p below .05, with the matching control not also below .05 unadjusted.

## Test 2: chapter by chapter

For each family and chapter, the score of the chapter's stream is compared with 999 random orders of that chapter. The statistic is the number of chapters with p ≤ .01; chance gives about 1.1 of 111, and the count is compared with the binomial. Any chapter at p ≤ .002 is run again with 9,999 orders, and a chapter counts as a hit only if that p passes Holm's correction over the 333 chapter-family pairs.

## Reading

A stream that passes is printed in full, with chapter and verse of each letter. A stretch that repeats with a period of eight letters or less, runs along the alphabet, or spells out letter names is a known kind of pattern and not a message. Anything else goes to two blind readers mixed with control stretches, as in the acrostic study, and counts as language only if both read at least three words in a row and the same ones.

## Power

Before the real streams are scored: a phrase of 12, 16, 20, 25, 30 or 40 letters, taken from the running text of the odd half, replaces the letters of that many consecutive rhymed verses at a random place of a **shuffled** VF stream, 200 times for each length, plain and with one letter in ten replaced at random. Power for Test 1 is the share that reaches the 1 − .05/3 quantile of the shuffled scores and overlaps the planted place. Power for Test 2 is the same, planting into one chapter's stream (lengths up to that chapter's number of verses) against that chapter's 999 orders at p ≤ .01.

## What will not be concluded

The verse marks are those of one typed transcription, which agrees with the manuscript at 96% of places; a missing or extra mark changes one letter of a stream. A null result does not exclude a hidden text in another unit, another key, or another copy. A hit would be a pattern in a typed text until it is checked in the photographs.
