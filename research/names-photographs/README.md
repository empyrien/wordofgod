# The three derived names of the Book of Names, read in the photographs

In the first-mode opening of a gate of the Báb’s *Kitáb al-Asmá’* the epithet is repeated, and after the first «إنه كان» come three words built from its root, as in «رشادا راشدا رشيدا». The [names-order study](../names-order/README.md) counted this order in the typed transcription of INBA 29. It is there exactly at 42 of 51 openings after the discovery case. That study read four of the nine exceptions in the photographs. This study read the other five. It also read ten of the typed hits, because the typed file opens with a note that it was keyed from an editor’s corrected words while the manuscript was not at hand. An editor who knew the pattern could have made the triplets regular.

**Result.** The typed text is mostly faithful at these places, the manuscript has real exceptions, and readers from one model family are not reliable on dots and short strokes in this hand.

- **Two exceptions are not in the manuscript.** At p. 208 the typing has «ارسلا» for the manuscript’s «راسلا». At p. 178 the scribe splits «ساخرا» at the end of a line and the typed text copies the split, which the earlier count read as two words. With the earlier study’s pp. 132 and 535, four of the nine exceptions are not in the manuscript.
- **Real exceptions.** At pp. 352 and 543 the manuscript breaks the rule too. Both readers read «لهاما لاهما الهما» and «مدادا مادا مديدا».
- **The typed hits stand, with one spelling difference.** Of the ten typed hits, seven read as typed. At p. 490 both readers have «سابا» where the typed text has «ساببا». That is the short spelling of the same participle of a doubled root, so the transcriber did write a form the scribe did not, but it is not a different word. Two places were left unresolved. The bound on the share of typed hits that the manuscript lacks is wide: 1 of 8 resolved, one-sided 95% upper bound .47.
- **The replication failed by the protocol’s rule.** At pp. 170 and 383 the new readers disagreed with the earlier collation, so by the [protocol](protocol.md) these readings correct nothing. A second round, noticed and planned afterwards, settled one of the two: at p. 383 two new readers see the dot of «ذ», as the earlier collation did, and not «ز» as the first readers chose. At p. 170 the two new readers disagree with each other.
- **A facsimile fault, noticed afterwards.** The Afnan PDF repeats the photograph of manuscript pages 59–60 at PDF page 35, where pages 67–68 should be. It is the same spread as PDF page 31. So the gate typed as «الأعظم» on p. 68 cannot be checked in this facsimile. Its body is about «العصمة» and has «عصاما عاصما عصيما» further on, so the typed heading may be a slip for «الأعصم».

Nothing here bears on a hidden text. The study gives a more exact picture of one witness and its transcription, which any count on the typed Book of Names inherits.

## What was fixed in advance

The [protocol](protocol.md), the sampling script [`select.py`](select.py) and the drawn sample [`places.json`](places.json) were hashed in [`frozen.sha256`](frozen.sha256) before any photograph was rendered. The sample was five test places (the unread exceptions), four replication places (the exceptions read by the earlier study) and ten controls drawn with a fixed seed from the 42 typed hits. The 19 places were put in one shuffled order.

Each place was read by two language-model readers (Claude Opus 5.5 subagents), from page images only. They were given the invocation to find and asked to copy the three words after the first «انه كان», letter by letter, without being told the typed text, the rule, the earlier readings or the purpose ([instructions](reader-instructions.md), [places](reader-places.txt)). A place counts only where both readers give the same three words. [`score.py`](score.py) normalizes the readings as the earlier study’s `check.py` normalizes the typed text.

## The planned reading

| Group | Places | As typed | As predicted by the rule | Other | Unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Test: the five unread exceptions | 5 | 0 | 2 | 2 | 1 |
| Replication: exceptions read before | 4 | 0 | 4 | 0 | 0 |
| Control: typed hits | 10 | 6 | — | 1 | 3 |

[All 19 places with both readings](results.csv) · [Counts](results.json) · [Readers’ answers](readings.json)

| Page | Group | Typed | Both readers | Verdict |
| --- | --- | --- | --- | --- |
| 178 | test | سخارا سا خرا | سخارا ساخرا سخيرا | the scribe splits the word at a line end, and the typing follows |
| 208 | test | رسالا ارسلا رسيلا | رسالا راسلا رسيلا | typing slip |
| 352 | test | الهاما لاهما لهيما | لهاما لاهما الهما | the manuscript breaks the rule at the third word |
| 543 | test | مدادا ماددامديدا | مدادا مادا مديدا | the manuscript has the short form of the middle word |
| 68 | test | علي كل شييء | — | not on the image: see the facsimile fault below |
| 490 | control | سبابا ساببا سبيبا | سبابا سابا سبيبا | short form of the same word |
| 451 | control | قساطا قاسطا قسيطا | one reader «قسطا» | unresolved |
| 465 | control | نعاما ناعما نعيما | one reader «انعيما» | unresolved |
| 201 (typed), 301 | control | سماقا سامقا سميقا | not found | the typed page marker reads «٢٠١» for 301 |

At the four replication places both readers gave the rule’s triplet. At pp. 132 and 535 that agrees with the earlier collation, which found a typing slip at each. At p. 170 the earlier collation read «فطا» in the manuscript, and at p. 383 «ذراعا» with ذ. The new readers gave «فطارا» and «زراعا». Both first-round readers of p. 383 said the dots were unclear. Two disagreements out of four met the protocol’s stop rule, so no reading of this study is used to correct the typed text. The table above reports what the readers saw.

## Afterwards

Three things were followed up after scoring. Each is labelled as such, and none changes the planned counts.

**A second round.** Two new readers took four tasks ([instructions](second-round-instructions.md), [answers](second-readings.json)).

- Place 4, read on its true page, 301: both readers give «سماقا سامقا سميقا», as typed. One reader rated the second and third words low. Counting it, the controls are 7 as typed, 1 other, 2 unresolved, and the upper bound is .47.
- An enlarged strip of p. 383: both see one dot above the first letter of the first two words, «ذراعا ذارعا». This agrees with the earlier collation.
- An enlarged strip of p. 170: one reader reads «فطارا فاطرا فطيرا», the other a run of ink that they cannot divide. Unresolved.
- The upper part of the image given for p. 68: both readers transcribe a first-mode opening, which they read as «الأكثن» and «الأكنز».

**The facsimile fault.** The typed text has the «الأكنز» opening at the top of p. 60, word for word as the readers transcribed it. The page numbers and text of PDF pages 31 and 35 show that both hold the spread of pages 59 and 60. PDF page 34 holds pages 65–66 and PDF page 36 pages 69–70. Pages 67 and 68 are not at their place in this facsimile. A rescan or another copy is needed for the «الأعظم» gate. The [page concordance](../text-families/order.md) for INBA 3 records a similar fault in that facsimile.

**A prediction on doubled roots that failed.** Four first-mode gates have a doubled root letter. At pp. 490 and 543 the manuscript has the short middle word where the typed text has the long one. Before pp. 108 and 549 were rendered, this was written down as a [prediction](geminate-prediction.md): the scribe writes «ضارا» and «ظالا». Two new readers did not bear it out ([answers](geminate-readings.json), [result](geminate-result.json)). At p. 108 both see a fifth letter in the middle word, the long form, but one of them marks it unreadable. At p. 549 both are unsure of the middle word. Neither place is resolved, and neither reader saw the short form. The short spelling is not shown to be the scribe’s habit.

## What this means for the names-order count

Counted on the photographs where they have been read, the first-mode rule holds at 45 of the 51 openings, against 42 in the typed text. That is 42, plus the four places where the break is not in the manuscript (pp. 132, 208 and 535 typing slips, p. 178 a word split at a line end), less p. 490, which has the short spelling. Four exceptions are in the manuscript: pp. 170 (on the earlier reading), 352, 383 and 543. P. 68 is not in the facsimile. The 33 typed hits outside the sample have not been read in the photographs. Two of the four manuscript exceptions are the short spelling of a doubled root (543) or a different word (352). The other two are a single letter (170, 383).

## Limits

- All readers were Claude models. They share training and may share errors. At p. 383 two of them misread a dot that two others saw.
- A reader who sees the epithet may expect a regular form. That bias favours the rule at the test places and hides regularization at the controls. The control result is therefore weaker evidence than its numbers suggest.
- Ten controls give a wide bound. The worry about editorial regularization is reduced, not settled.
- One manuscript is read. Agreement with it says nothing about the Báb’s autograph.

## Rerun

Python 3.9 or later, no packages. `inba29.txt` is the `textutil` export of the Afnan Library’s Word file (SHA-256 `4b66895c7ad2398447f46a7b99255b798ff3dc0b430d50fd559dceb993862bcc`). The facsimile is the Afnan PDF of INBA 29 (SHA-256 `6debbb38146519d42f6a00ae623f2d627c45efa832c7a74ced8b0688cf84d46c`). Page images were made with [`render.swift`](../forty-two-verses/render.swift) at scale 12, the odd page from 0.40 to 0.92 of the spread’s width and the even page from 0.05 to 0.57.

```sh
python3 select.py inba29.txt places.json
python3 score.py places.json readings.json results.csv results.json
python3 geminate.py geminate-readings.json geminate-result.json
```
