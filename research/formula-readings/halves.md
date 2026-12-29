# A line preserved inside two lines

Claude Code proposed using the Arabic poetic practice of *tashṭīr* as a control for finding a second, coherent text. It wrote the [selector and decision rule](halves.py). A second poem really is there by construction. Can we recover it and, separately, recognize that it is there from the grammar alone?

**We recovered all but one line against the chosen edition. A different edition prints the missing line.** The grammar test, however, could not be validated. We stopped before any Bahá’í target, as specified in the [plan](halves-plan.md).

## How a missing line was checked

Read the first half of line 1 with the second half of line 2. Repeat for 3 and 4, then 5 and 6, always in the printed order. In [the second example, lines 11–12](https://almoajam.org/lists/inner/6748#target19630), the two halves in bold are the recovered line. Spelling is simplified.

| Line | First half | Second half |
|---|---|---|
| 11 | **ولا أعارتك ثوبي عبرة وضنى** | طوارق زرن والظلماء كالفحم |
| 12 | ولا أثارت هموم القلب إذ سكنت | **ذكرى الخيام وذكرى ساكن الخيم** |

The grammatical subject at the end of the recovered line is the memory of the tents and their inhabitant. A tentative sense is “Nor would the memory of the tents and of the one who lived there have clothed you in tears and wasting.” There is no editing, reordering or addition of words.

* The [primary source text](https://diwanlibrary.com/poems/busiri-burda) moves from its fifth line to a different sixth line. Neither missing half came within the required distance of any half in the allotted column of its 159 lines. The failed comparison is still in the [table](data/halves-comparisons.csv).
* In the [masked reply, H025](data/halves-recognition.csv) the reader said the verb needed a subject. It accepted **two** of the eleven alternatives, the ordinary ending and the ending on line 12. It marked the group as familiar. This is a test on published poetry.
* After checking the initial failure we found [*Kappens dikt*, p. 20, verse 6](https://noor92publications.no/wp-content/uploads/2026/02/Kappens-dikt-1.pdf#page=20). Its Arabic line agrees **letter for letter** after the original simplifications, 21 letters and 24 letters. The [comparison of witnesses in the edition of Ibn Marzūq's commentary, printed p. 28](https://data.nur.nu/Kutub/Arabic/Busiri_Burda_text-collection/commentaries-and-more/Abu-AbdiAllah-b-Marzuq_Burda-Sharh.pdf#page=32), discusses a variant with different wording and records the absence of a corresponding verse from some texts. We did not amend the primary answer or infer which version is earliest.

This is a useful reason to retain a failed comparison with a source. A missing line can be checked by its words and its precise position even when the rest of a book agrees.

## How much could the reader tell?

The [first expansion](https://qafiyah.com/poems/CmRW) gave 15/15 exact pairs, mapping to source lines 1–15. The second gave 10/11, in two excerpts, 1–5 and 21–25. All 25 matches were exact after normalization. In the second case the rest is **not** a continuous run of eleven lines in our first edition. Both expansions passed the direct textual comparison.

In the separate test, the reader had no marked answers. For each opening half it saw 6 to 11 unordered alternatives from within five lines, in all 200 questions in 28 sessions. There were 2,000 comparisons with 1,782 distinct ordered pairs of strings, counting reversed openings separately. No duplicate opening and option set occurred within a panel and direction. Opening halves already complete on their own or too uncertain could receive no judgement. An ending counted if it completed a specific grammatical construction left open.

| Printed text | Usable starts | Ordinary fit | Fit one line further on | Reversed opening fit | Nominal tail | Rule |
|---|---:|---:|---:|---:|---:|---|
| A · 30 expanded lines | 5/15 | 5 | 5 | 0 | .000042 | Supported |
| B · 22 expanded lines | 3/11 | 3 | 3 | 0 | .002 | Abstain |
| C · Source 1–30 | 5/15 | 5 | 0 | 0 | 1 | Rejected |
| D · Source 31–52 | 7/11 | 7 | 1 | 0 | .229 | Rejected |

Shifting the starting line by one gave 0/4, 0/4, 1/4 and 0/4 fits. The two tests of five or more usable rows and a nominal tail ≤ .01/9 both fail for B. None of these comparisons turned on equality at the 20% reversed threshold. The raw computation gives 1.0000000000000002 for one shifted tail, a floating point representation of 1. For reversed controls the original routine treats abstention as no fit, so the last count of fits is particularly permissive.

**The reader reported recognizing source material in all 52 primary questions** (the four groups of 15, 11, 15 and 11 openings). Sometimes recognition concerned only an option. Recognition, overlapping alternatives, shared poems and selective abstention preclude treating the nominal tails as discovery probabilities. The returns were judged by a language model. We cannot tell what a reader encountering truly unfamiliar language would do.

[Positions and option order](data/halves-deck.csv) · [first returns saved before grading](https://github.com/empyrien/wordofgod/blob/86e0e07a/research/formula-readings/data/halves-blind.csv) · [recognition](data/halves-recognition.csv) · [full results](data/halves-judgements.csv) · [source fingerprints](data/halves-inputs.csv)

## Repeat

Place the three pages in the order A, B and source in the [inputs table](data/halves-inputs.csv) under the names halves-expansion.html, halves-second.html and halves-poem.html. The later PDFs are halves-n92.pdf and halves-marz.pdf. Run in this directory with a private directory for the anonymous text prompts. The comparison uses the frozen answers, preserving leading zeroes in the binary strings.

~~~sh
python3 -B halves.py
python3 -B halves_check.py "$SOURCES" data "$PRIVATE" compare
python3 -B halves_check.py "$SOURCES" data "$PRIVATE" deck
python3 -B halves_check.py "$SOURCES" data "$PRIVATE" judge
python3 -B halves_edition.py "$SOURCES" data
~~~

The last command verifies the PDFs against their saved hashes. It compares the recovered halves to a **manual transcription of the Arabic print** on p. 20, not an OCR layer. Inspect the lettering directly. No gold text from the alternate edition is supplied to the selection or judgement code.
