# What can you query with abjad weights?

The Ocean of Lights edition of the Báb’s *Tablet of Letters* contains 19 rows of 11 names and numbers. This gives us a weight matrix whose dimensions, order and entries come from the source. We tested two meanings of a query. A written name usually recovered the number beside it in the table. A natural-language question did poorly when we used the same numbers to rank Bahá’u’lláh’s published answers. [Try the query tool](https://www.empyrien.com/wordofgod/query/) · [The Báb’s tablet](https://oceanoflights.org/bab-japa-11-16-fa/) · [Editions and arithmetic](letter-table.md)

## Asking for a number

We hid the printed numbers and gave the calculator each written name. Ordinary Eastern abjad recovered **165 of 209** entries exactly. Given the name and its row, the calculated value selected the unique correct column 164 times. One row contained the same value twice. The other 44 names returned no matching column in their own row. For example, **وحيد** gives 6 + 8 + 10 + 4 = **28**, the number printed at row 1, column 1. **متين** gives **500**, which occurs in both columns 6 and 7 of row 8. A single number can therefore represent more than one place. [Advance rule](name-protocol.md) · [Results by cell](name-results.json)

Shifting all numbers one column along the row gave one correct match. The other nine nonzero offsets gave none. In 999 random reassignments of the letter values, the best matched four entries. The name-to-number relationship was known in principle when we designed this check. The measured results describe this edition. A second typed edition agrees on all 19 final-column numbers. The corresponding manuscript page in INBA 64 indicates a figure belongs there and does not reproduce the array. Independent manuscript confirmation of all 209 entries remains open. [Primary transcription](https://oceanoflights.org/bab-japa-11-16-fa/) · [Typed comparison, PDF p. 70](https://bahai-library.com/inba/_typed_pdf/INBA_typed_64.pdf#page=70) · [Manuscript record](https://afnanlibrary.org/inba-volume-64/)

## Asking a question in human language

Bahá’u’lláh’s *Questions and Answers* gives us known answers against which to test a model. The official original-language appendix contains 103 explicitly paired questions and answers, mostly Persian with some Arabic. The last four numbered entries are excerpts. Zaynu’l-Muqarrabín collected the material. The believers supplied the questions, and Bahá’u’lláh gave the answers. We showed each model the words of one question and all 103 possible answers, withholding the pair labels from its scoring function. Each model ranked the answers without learning any parameters from the pairings. This is a retrieval test on a public text used in earlier studies. It does not test generating previously unknown sentences. [Official appendix](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8) · [Official introduction](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/3)

One model used all 209 numbers from the Báb’s table. A second filled the same 209 slots with the abjad values of successive words of the *Long Healing Prayer*, beginning at its first invocation and including its refrains. For both, we assigned question words to 19 bins by their abjad remainder and answer words to 11 bins. Each weight expresses how strongly a question bin connects to an answer bin. Each candidate receives the average weight across its word pairings with the question. The tablet supplied the first matrix. We chose the binning, the scoring rule, the 209-word cut for the prayer, and the set of answer candidates. The choices were public before scoring. [Registered protocol](protocol.md) · [Dated commit](https://github.com/empyrien/wordofgod/commit/c2a1b843eae50fe6e08a77a1fc1a41537644e7c4) · [Arabic Long Healing Prayer](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583990308/1)

| Model | Correct as sole first choice, out of 103 | Median position of correct answer | Mean reciprocal rank |
| --- | ---: | ---: | ---: |
| Báb’s printed table as weights | 1 | 52 | .0504 |
| First 209 prayer word values as weights | 1 | 48 | .0590 |
| Row multiples of the table’s first row | 1 | 52 | .0506 |
| Ordinary word matching (TF–IDF) | 46 | 2 | .5733 |
| Word matching with extra weight for high-abjad words | 48 | 2 | .5623 |

The Báb-table model put **answer 56 first for all 103 questions**. The first question, for instance, concerns the Most Great Festival. Answer 56 concerns the five pieces of cloth used for burial. The prayer model responded to changes in the question, but it put the correct answer first only once. Ordinary word matching recovered almost half as sole first choices. Giving extra weight to high-abjad words gained two sole first choices while slightly lowering the registered reciprocal-rank metric. [Question 1](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8#120464823) · [Answer 56](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8#494999199) · [Ranks for every item](results.json)

For reciprocal rank, placing the right answer first scores 1, second scores ½, third scores ⅓, and so on. We used the midpoint rank for ties. Splitting first-place credit gives 47.0 for ordinary word matching and 48.33 for weighted word matching. Each literal matrix still gets 1.0. All 1,697 question words and 2,898 answer words received numerical values under the fixed normalization.

| Randomization, 999 draws each | Báb’s table, upper-tail p | Prayer, upper-tail p |
| --- | ---: | ---: |
| Permute row and column assignments | .694 | .189 |
| Reassign letter values and recompute features | .638 | .178 |
| Shuffle the correct question–answer pairings | .731 | .177 |

Neither model met the registered requirement of .025 in all three comparisons. A deliberately constructed matrix recovered all 11 correct answers in a synthetic test, and a constant matrix tied all candidates. These checks establish that the scorer can distinguish different questions when its weights encode the required mapping.

## What a generative test would need

A weight is a number used by a specified computation. Turning an old text into a collection of numbers settles only one part of that computation. To ask for a sentence outside the available answers, we would also need a rule that turns the question into inputs and a rule that selects an output word, advances to the next word and stops. The Báb’s table gives a domain in which queries have externally checkable answers: the numbers associated with written names. We did not find a textual instruction assigning those cells to the words of an arbitrary question or specifying how they should emit a sentence. That is the outstanding interpretive problem exposed by this test.

## Reproduce

Use Python 3.10+ and NumPy (the archived run used 2.3.5). Download the [original Aqdas XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml) and the [original Additional Tablets XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml). From the repository root:

```sh
python3 research/abjad-weights/table_check.py
python3 research/abjad-weights/experiment.py kitab-i-aqdas.xhtml additional-tablets-bahaullah.xhtml results.json model.json
python3 research/abjad-weights/name_check.py tablet-of-letters.html name-results.json
```

For the name check, save the [Ocean of Lights tablet](https://oceanoflights.org/bab-japa-11-16-fa/) as HTML. The script extracts the 19 rows and checks their hash against the archived transcription. The browser uses the exported numeric model and answer anchors, performs the calculation locally, and links to the official passages. The published pair labels are used only to evaluate the rankings. [Question parser](questions.py) · [Scoring functions](model_core.py) · [Experiment](experiment.py) · [Randomizations](controls.py) · [Name check](name_check.py)
