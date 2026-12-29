# Protocol: do the manuscript’s verse marks give forty-two verses to a chapter?

Written on 12 December 2026 after the six readers had been started and before any of their readings had been received.

## Witnesses

- Manuscript: INBA 3, facsimile PDF published by the Afnan Library, SHA-256 `cd363a697ec647c79d4e969ebdc9bfba997af8f95efcafe5ea1c52fda0a19357`. A PDF page is the written page number plus 4, except that the scan carries written pages 62–63 before 56–61.
- Typed transcription of the same manuscript, Afnan Library, `textutil` export, SHA-256 `7d3ac420bb478e3b39873c6dc12775dc2e10483b033e9c26f6d737d093937189`. It marks verse ends with asterisks.

## What was known when this was written

- Every one of the 111 typed chapter headings says the chapter has forty-two verses.
- The typed asterisks do not: they number between 36 and 46 in 110 chapters, and 42 in only 25.
- A pilot reading of chapter 1 by the author of this study found 39 divider marks or verse ends in the manuscript, one of them missing from the typed transcription and one typed asterisk with no mark in the manuscript. Chapter 1 is used below only to calibrate a reader.

## Sample

Chapters 70, 12, 29 and 30 are the first four of `random.Random(4662).sample(range(2, 112), 19)`. Chapters 32 and 67 were added because the typed transcription gives them the fewest and the most asterisks (36 and 46) outside the last chapter, which ends with a colophon. The plan was cut from eight random chapters to four before any reading came back, to limit cost.

## Reading

`kit.py` numbers every place in a chapter where a verse could end: after every word that carries the accusative ending *-an*, after every typed asterisk, and at the chapter’s end. The kit does not show which of these the typed transcription marks. One language-model reader per chapter looks at enlarged crops of the manuscript pages and records for every numbered place whether a divider mark follows (`D`), does not (`N`), or cannot be decided (`U`), and reports any divider elsewhere. Readers are told not to total their marks. A further reader does the same for chapter 1, where the pilot reading is the answer key. That reading came back first. It found 39 marks, as the pilot had, and the same two kinds of disagreement with the typed transcription: one mark that the transcription lacks and one asterisk with no mark. Both readings place the invocation of chapter 1 inside the heading line. The pilot was not recorded place by place, so the comparison goes no further than that.

## Scoring

1. Agreement between each reader and the typed transcription over all numbered places.
2. Every place where the reader and the typed transcription differ, and every `U`, is looked at again on a tighter crop and settled individually. The settled list is published.
   - *Added after the calibration reading of chapter 1 had come back and before any reading of the six sampled chapters had been received.* The second look is given to a second language-model reader who has not seen the first reading or the typed marks. That reader receives the disputed places of one chapter mixed with at least as many control places drawn with `random.Random(4662 + chapter)` from the places where the first reader and the typed transcription agree, and is not told which are which. A disputed place is settled as the second reader records it. If the second reader records `U`, the place keeps the typed transcription’s reading and is listed as unresolved. The control places measure how often two readers agree.
3. A chapter’s count is the number of divider-marked units between its heading and the next heading, plus one if text follows the last divider. The invocation counts as one unit whether it stands in the heading line or after it.

Two predictions are scored for each of the six chapters:

- **Forty-two.** The count is exactly 42.
- **Thirty-nine.** The rhymed verses that follow the detached letters number exactly 39.

The stated number is taken to be exact in this manuscript only if all six chapters give 42. Otherwise the counts are reported as found.

## Limits known in advance

The readers are language models reading photographs of one manuscript. Six chapters cannot establish the count for all 111.
