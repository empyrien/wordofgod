# Can we recognize an unfamiliar sentence before adding spaces?

The question here is whether we can tell a readable stretch of Arabic or Persian from the same letters out of order **without predicting what it will say**. This is a check on local letter order. It cannot establish that a passage makes sense. A pile of intact but unrelated words may look excellent to this test.

**None of the eight sequences selected by [the pen rule](pen.md) passed.** The positive result concerns the reader. On ordinary unspaced text it recognized both halves of **150 of the 160** samples at least 35 letters long. On the same samples with letters reordered it accepted **zero**. The shorter sequences are less conclusive.

[Procedure before the run](unspaced-plan.md) · [Every score](data/unspaced.csv) · [Implementation](unspaced.py) · [Blind reading key](data/unspaced-panel.csv) · [Responses and word lengths](data/unspaced-reader.csv)

## What was held back?

We took the first letters of all the names in each qualifying series in the Báb’s writings. No sequence was selected for producing an appealing first word. All eight series at least 19 calls long were tested. The last 40%, rounded down with a minimum of eight letters, was set aside. We chose no alternative start, ending or word break.

The reader learned letter transitions from **other writings**, using only AB families separate from all BB and BH records. It learned Arabic and Persian profiles from paragraphs labelled accordingly. At each letter it asks how much the previous one to three letters help compared with knowing only the general abundance of this letter. It takes the better language score, including on every control. No dictionary lookup and no known sentence are required.

We compared each half separately with 19,999 random rearrangements of its own letters and another 19,999 keeping odd and even positions separate. This matters in litanies where every alternate word can start in the same way. The less favorable comparison governs. The opening had to beat a cutoff of .05 / 8 = .00625 and the continuation had to meet .01. We recorded both halves even when the opening failed. No claim depends on picking the better half afterwards.

| Source, paragraph, first word of run | Letters | Opening tail | Last part tail |
|---|---:|---:|---:|
| [BB00070 ¶42](https://portlandiator.github.io/PI_browser/?id=BB00070&paragraph=42&lang=original), 1 | 25 | .11125 | .37975 |
| [BB00139 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00139&paragraph=4&lang=original), 5 | 85 | .80020 | .15800 |
| Same, 189 | 46 | .31535 | .52165 |
| [BB00179 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00179&paragraph=2&lang=original), 5 | 43 | .98120 | .08475 |
| [BB00305 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00305&paragraph=7&lang=original), 36 | 19 | .65010 | .44605 |
| [BB00328 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00328&paragraph=2&lang=original), 5 | 35 | .22825 | .99845 |
| Same, 76 | 20 | .27540 | .75465 |
| [BB00599 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00599&paragraph=2&lang=original), 5 | 19 | .86595 | .88775 |

A tail of .80 means about four in five rearrangements under the more demanding comparison scored at least as well. It is not the probability that a text was arranged by chance. No BH series met this length requirement.

## Calibration on unseen sequences from Bahá’u’lláh

We sampled twenty Arabic-labelled and twenty Persian-labelled BH passages per target, from separate families, with arbitrary endpoints in the first sufficiently long paragraph. None of the unspaced strings occurs verbatim anywhere in the training material as a whole. Shorter fragments and conventions can be shared. The language is a catalogue label for the work, not a determination of the language of every sentence. The same text of 19 letters arose twice in different families, leaving 319 distinct strings. Both copies passed. They remain in the prespecified 320.

| Length | Opening passed | Both parts passed | Shuffled copies passing both |
|---:|---:|---:|---:|
| 19 | 64/80 | 39/80 | 0/80 |
| 20 | 34/40 | 17/40 | 0/40 |
| 25 | 35/40 | 26/40 | 0/40 |
| 35 | 38/40 | 35/40 | 0/40 |
| 43 | 39/40 | 37/40 | 0/40 |
| 46 | 40/40 | 38/40 | 0/40 |
| 85 | 40/40 | 40/40 | 0/40 |
| **All** | **290/320** | **232/320** | **0/320** |

The two stages recovered 114/160 Arabic-labelled and 118/160 Persian-labelled controls. Without a split the diagnostic score alone recognized 317/320 ordinary controls but also 5/320 scrambled ones. That version received no credit. There were no positives among the eight actual sequences even with that easier test.

## Reading without labels

After scoring, Claude Code received a different, purely linguistic task. Each of 24 unmarked strings could begin or end inside a word. It was asked to read a connected fragment in Arabic or Persian by adding **spaces only**, with no expectation about the number of real samples. It accepted all eight ordinary fragments and rejected all eight initial sequences and all eight novel shuffles. Removing the spaces from every affirmative response reconstructs the entire original input character for character. The code checks this with word lengths and digests. This is one withheld-label exercise, with eight positive cases and visibly different kinds of repetition. It is a useful sanity check, not an estimate of human expert performance or a second corpus.

## Repeat

First run [the pen comparison](pen.md). Use Python 3.12, NumPy 2.3.5, the prepared inventory in RAW and the pinned original archive in COLLECTION. The private folder holds the unspaced strings. Keep it outside version control. The reader exercise can be repeated with new readers using only the questions in that folder.

~~~sh
D=research/formula-readings
PRIVATE=$(mktemp -d)
python3 -B "$D/unspaced.py" "$RAW" "$COLLECTION" "$OUT" "$PRIVATE"
python3 -B "$D/unspaced_panel.py" "$OUT" "$PRIVATE"
~~~

The second program regenerates the question set and checks the existing answers. It does not contact a remote service. The stored lengths reproduce the reader's proposed spaces, which need not match editorial word division.
