# The printed *Kitáb-i-Badí‘* at the Báb’s numbers

**Result.** A typeset edition of the *Kitáb-i-Badí‘* (BH00004) was read blind at the six places where earlier studies found Bahá’u’lláh working with a number that the Báb set. At five the print has the typed word. At ¶346 it spells the years of the Qur’an «غریس», with yá’, as typed, which gives 1270, and its editors add the figure [۱۲۶۰] in brackets. The two figures need not conflict. The Báb writes in the *Persian Bayán* that the year 1260 “is the year 1270 from the Call” of Muḥammad, so 1270 is the span and 1260 is the date it ends. At ¶224 the print has «أجبنا», “We answered”, where the typed text and the prediction have «اجبناك», “We answered you”. The print agrees with Bahá’u’lláh’s other quotations on the letter jím, against the «احببناك» of the typed Book of Five Modes, but drops the pronoun. Either the editors or their source left it out. The print is not the manuscript, so neither word is settled for Bahá’u’lláh’s own text.

## Why this was asked

Two open points rested on single words of the typed *Kitáb-i-Badí‘* in the pinned Partial Inventory collection.

- The [number-objects study](../number-objects/README.md) found that six of the eleven number steps that Bahá’u’lláh takes from the Báb’s words stand in this book. One of them is «عدد غريس» at ¶346, the years given to the Qur’an. Its two readers differed on the value, 1270 as typed or 1260 for غرس. It asked for another witness.
- The [lost-words study](../lost-words/README.md) found the Báb’s promise to ‘Aẓím, “this is what We promised you before the moment when We answered you (اجبناك)”, in Bahá’u’lláh’s quotations, while the typed Book of Five Modes, BB00005 ¶855, has «احببناك», “We loved you”. BH00004 ¶224 is one of the quotations.

The project’s local sources include a typeset edition of the book that no study had used: 225 PDF pages, one book page to each, with footnotes and an index. Its front matter has a photograph of the last two pages of a manuscript in the hand of Zayn al-Muqarrabín, which a caption names as its source. The edition’s title page and date were not identified in this study.

## What was done

The [protocol](protocol.md) was written and hashed ([`frozen.sha256`](frozen.sha256)) after only four pages of the edition had been seen, none of them holding a place to be read. It fixed six target words and one prediction:

| Place | Paragraph | Typed | Prediction |
| --- | --- | --- | --- |
| G1 | ¶346 | «غريس» after «عدد» | none, the form is reported |
| G2 | ¶224 | «اجبناك» | «اجبناك» |
| G3 | ¶224 | «تسعة» after «فرق القائم و القيّوم عدد» | as typed |
| G4 | ¶532 | «واحد» after «بعدد» | as typed |
| G5 | ¶608 | «المستغاث» after «الى عدد» | as typed |
| G6 | ¶608 | «واحد» before «از بلّور» | as typed |

The investigator located the pages from the position of each paragraph in the typed text, and cut overlapping strips of the page at three times the PDF’s size, with the footnotes ([`places.csv`](places.csv) gives the pages and bands). The investigator saw the strips while cutting them. Two fresh model readers (Claude Opus 5.5) read each place. They were told only that this was a printed Persian and Arabic book, and were given a start and an end phrase at least four words from each target. They were not told the targets, the typed text, the alternatives or the question ([`reader-instructions.md`](reader-instructions.md)). Their replies are in [`readings.json`](readings.json). [`score.py`](score.py) compares them with the typed text after removing vowel marks, punctuation and footnote calls and joining the words, and writes [`result.json`](result.json).

## Results

| Place | Reader 1 | Reader 2 | Print | Typed | |
| --- | --- | --- | --- | --- | --- |
| G1, ¶346 | غریس [۱۲۶۰] | غریس [۱۲۶۰] | **غریس**, with the editors’ figure 1260 | غريس | as typed |
| G2, ¶224 | أجبنا | أجبنا | **أجبنا** | اجبناك | prediction missed |
| G3, ¶224 | تسعة | تسعة | تسعة | تسعة | as typed |
| G4, ¶532 | واحد | واحد | واحد | واحد | as typed |
| G5, ¶608 | المستغاث | المستغاث | المستغاث | المستغاث | as typed |
| G6, ¶608 | واحد | واحد | واحد | واحد | as typed |

**The readers.** After normalising, the two readers of each place gave the same letters throughout, in 919 letters of typed text across the four stretches.

**The typed text against the print.** Over the same 919 letters, the typed text and the print differ at six points. One is the missing «ك» at G2, and another is the bracketed figure at G1. Three are matters of spelling. The print writes «به این» and «به عدد» where the typed text joins «باين» and «بعدد», and «بیان است» where the typed text has «بيانست». The last is the closing «انتهى» of the quotation at ¶608, which the print leaves out. So the typed text follows this print closely, or a text close to it, and no number at these places depends on a difference between them.

**The edition’s sources.** The footnotes name the Báb’s sources. At ¶608 the two quotations are cited to the *Arabic Bayán* VI.14 and IX.17, and the ordinance on crystal to X.9. The promise at ¶224 is cited to the printed Book of Five Modes, p. 255, and the sentence before it to a manuscript letter to Mírzá ‘Abdu’l-Karím-i-Qazvíní. A note on the next quotation after ¶608 records that some copies of the *Arabic Bayán* read «سیرکم» for «سرّکم». The editors thus record variants of the Báb’s text but give none for Bahá’u’lláh’s at these places.

## What the two words mean

**G1, the years of the Qur’an.** *Noticed afterwards.* The print keeps the yá’, so the letters give 1270 (غ 1000, ر 200, ي 10, س 60). The editors’ [1260] is not the sum of the letters. It is the year of the Báb’s declaration. The Báb himself joins the two numbers. In the *Persian Bayán* (BB00001 ¶202) he dates the beginning of the Qur’an’s Resurrection to the night of 5 Jumádá I 1260, “which is the year 1270 from the Call”. He gives 1270 years, in words or figures, as the span from the Call or the Qur’an to the Bayán about 25 times in six of his typed texts: the *Persian Bayán*, the *Seven Proofs* (BB00015 ¶8), the *Arabic Bayán* (BB00020) and three Arabic letters (BB00063, BB00135, BB00661). Once he writes that after the planting (غرس) of the tree of the Qur’an its perfection came in 1270 (BB00001 ¶1144). The phrase «عدد الغريس» stands nine times in the Báb’s typed texts with the yá’, in the Book of Five Modes (BB00005 ¶¶236, 674, 1054, 1056) and the Book of Names (BB00003 ¶¶2606, 2811, 3986, 4150, 4262). It stands once without, as «عدد الغرس» (BB00003 ¶4500). In ¶1054 it is the time “between Muḥammad and the Point of the Bayán”. So 1270 is the number of the phrase, measured from the Call, and 1260 is the Hijra year in which that span ended. The number-objects readers were each half right. The step is still a number that the Báb set, as that study found.

**G2, the promise to ‘Aẓím.** The print has the jím of «اجبناك», as the typed texts of Bahá’u’lláh have it at BH00004 ¶224, BH00005 ¶206 and BH00008 ¶36, and not the double bá’ of «احببناك» in the typed Book of Five Modes. It lacks the final kāf, and puts a colon after the word. The footnote sends the reader to p. 255 of the printed Book of Five Modes, which this study did not see. Without the kāf the clause still reads, “before the moment at which We answered”. So the print confirms the verb of Bahá’u’lláh’s quotation and not its pronoun. Whether the kāf is in Zayn al-Muqarrabín’s manuscript, and whether the editors took the clause from the printed Book of Five Modes, are open.

## Limits

- **A print, not a manuscript.** The edition’s editors may have corrected their source, or taken a quotation from a printed edition of the Báb. That is what the footnote at ¶224 suggests. The open points that asked for a manuscript of BH00004 still ask for one.
- **The typed text may come from this print.** The two agree closely, so the print is no independent check of the typed text in general. It does show that the typed text did not introduce the numbers at these places.
- **Model readers.** Both readers and the investigator are the same model, Claude Opus 5.5. The print is clear, and the readers agreed letter for letter, but no person who reads Arabic and Persian has checked the readings.
- **The investigator saw the crops.** The investigator saw the crops while cutting them, including the target at G2, before the readers replied. The readers were not told what to look for.
- **The prompts differed a little from the frozen instructions.** Each prompt also described the strips (“overlapping strips of one page, top to bottom”) and asked readers to keep quotation marks, brackets and figures. It said they might look at the images again more closely, and must not use the web. For places C and D it added that the spacing of the words might differ from the start and end phrases. None of these named a target. The request for brackets and figures may have made the readers more likely to report the editors’ [۱۲۶۰].
- **Noticed afterwards.** The reading of 1270 as the span from the Call, and the count of the Báb’s spellings, were found after the readings came back. The protocol fixed no direction for G1.
- **Six places.** This is a check of a transcription, with no test of significance.

## What to check next

1. Zayn al-Muqarrabín’s manuscript, or another early copy of the *Kitáb-i-Badí‘*, at ¶224 for the kāf of «اجبناك», and at ¶346 for «غریس».
2. The printed Book of Five Modes, p. 255, and a photograph of BB00005 ¶855, for «اجبناك», «اجبنا» or «احببناك».
3. A number read from the Báb’s years should say beforehand whether it counts from the Call or the Hijra. He gives the same moment as 1270 and as 1260.

## Rerun

Python 3.9 or later, no packages.

```
python3 score.py
```

It reads [`places.csv`](places.csv) and [`readings.json`](readings.json) and writes [`result.json`](result.json). The page images are not included. They come from the edition at the PDF pages and bands listed in `places.csv`, rendered with the project’s [`render.swift`](../forty-two-verses/render.swift) at scale 3.
