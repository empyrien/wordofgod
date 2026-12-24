# Protocol: the printed *Kitáb-i-Badí‘* at the places where the Báb’s numbers are quoted

Written on 15 December 2026, before any page of the edition that holds one of the places below was viewed.

## The question

Two open points of the project rest on single words of the typed *Kitáb-i-Badí‘* (BH00004) in the pinned Partial Inventory collection:

1. The [number-objects study](../number-objects/README.md) found that in BH00004 ¶346 Bahá’u’lláh gives the years of the Qur’an as «عدد غريس», a phrase the Báb writes as «عدد الغريس» in the Book of Names. Its two readers differed on the value: 1270 with ي as typed, or 1260 for غرس. It asked for another witness.
2. The [lost-words study](../lost-words/README.md) found that Bahá’u’lláh quotes the Báb’s sentence “this is what We promised you before the moment when We answered you (اجبناك)” in four texts, while the typed Book of Five Modes, BB00005 ¶855, has «احببناك». The typed BH00004 ¶224 has «اجبناك». It did not ask what a printed or written copy of Bahá’u’lláh’s text has.

The *Kitáb-i-Badí‘* also gives four other number steps on the Báb’s words (number-objects `checks.csv`). Their words are checked at the same time.

## The witness

`badi-print.pdf` in the project’s local sources: a typeset edition of 225 PDF pages, one book page to a PDF page, with an index at the end and, in its front matter, a photograph of the last two pages of a manuscript in the hand of Zayn al-Muqarrabín, which a caption names as its source. What was seen before this was written: PDF pages 1, 10, 14 and 220, at low resolution. None of them holds a place below. The edition is a print, not the manuscript. Its readings show what its editors printed, and any footnote shows what they say about their source.

## The places, fixed now

Each place is a stretch of the typed text with one or two target words. Paragraph numbers are those of the pinned collection.

| Place | Paragraph | Target as typed | What would count |
| --- | --- | --- | --- |
| G1 | ¶346 | «غريس» after «عدد» | Report the form. No direction is predicted. |
| G2 | ¶224 | «اجبناك» after «الّذى» | Prediction: «اجبناك». A miss is any other form agreed by both readers, such as «احببناك». |
| G3 | ¶224 | «تسعة» after «فرق القائم و القيّوم عدد» | As typed. |
| G4 | ¶532 | «واحد» after «بعدد» | As typed. |
| G5 | ¶608 | «المستغاث» after «الى عدد» | As typed. |
| G6 | ¶608 | «واحد» after «عدد» and before «از بلّور» | As typed. |

For G3 to G6 the prediction is that the print has the typed word. For G1 the result is descriptive.

## Locating

The investigator finds the PDF page of each place from the share of characters before the paragraph in the typed text, checks the first lines of candidate pages against the typed text, and crops the part of the page that holds the place, with at least two lines before and after. The investigator sees the crop while cutting it. That cannot steer the readers, who are not told the target words or what is in question. Any footnote on the page is cropped as well.

## Readers

Two fresh model readers per place (Claude Opus 5.5 subagents), at most four at a time. Each reader gets the crop images and is told only that this is a page of a printed Persian and Arabic book. For each crop the reader:

- transcribes, letter by letter with any marks that are printed, the whole sentence or clause that begins at a start phrase and ends at an end phrase given to them. The start and end phrases are chosen at least four words away from the target word, and do not contain it;
- transcribes every footnote on the crop;
- marks any letter they are unsure of with [?].

Readers are not given the typed text, the target word, the alternatives, the paragraph number, the study or its purpose.

## Scoring

- A place is **read** when both readers give the same form of the target word, letters and dots, ignoring vowel marks and shadda. The form is then compared with the typed text and with the alternatives above.
- If the readers differ on the target, the investigator reads the crop at a higher resolution and says so; that reading is reported as the investigator’s and not counted as blind.
- **Calibration.** For every other word of the transcribed stretches, the investigator counts the words where both readers agree with each other and differ from the typed text, ignoring vowel marks, shadda, hamza seats, final yá’ and alif maqṣúra, and the joining of words. These differences are reported in full. They show how close the typed text is to this print in the neighbourhood of the places.
- There is no test of significance. Six places is a check of a transcription, not a sample.

## What would change earlier results

- G1: «غرس» in the print would make the value 1260, the year of the Báb’s declaration; «غريس» would keep 1270. Either way, the number-objects study’s count of steps on the Báb’s words is unchanged, since both readers took the number from the Báb’s phrase.
- G2: «احببناك» in the print would make the typed BH00004 the odd one, and weaken the lost-words study’s claim of a steady wording in Bahá’u’lláh’s quotations. «اجبناك» leaves BB00005 ¶855 as the place where the two authors’ texts differ.
- G3 to G6: a different word would change the number of that step.
