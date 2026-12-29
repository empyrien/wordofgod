# When the words survive but the meaning doesn't

A reader who knows Arabic can tell the difference between a sentence about a pilgrim entering Mecca and the same words in a random order. **Our first two automatic checks would let a surprising amount of nonsense through.** That matters when looking for previously unknown language.

| What did the test accept? | Arabic | Persian |
|---|---:|---:|
| Genuine continuous excerpts with their spaces removed | 40 of 40 | 40 of 40 |
| Excerpts cut into small pieces, pieces shuffled | 0 of 40 | 1 of 40 |
| Same words in a random order, spaces removed and then cut as before | **40 of 40** | **40 of 40** |

These are 80 samples from different text families of Bahá’u’lláh. Each is 103 or 105 letters long. One version of each kind was tested. A shuffle can leave real phrases in place. We do not assume every resulting string is ungrammatical. We know that the score fails to distinguish the original order from substantial disruption.

## Why this happens

Claude Code wrote a [program](word_breaks.py) that weighs many possible ways of putting spaces back into a continuous run of letters. It rewards sequences that can be divided into familiar words and allows partial words at each end. The two reference collections from ‘Abdu’l-Bahá contain 263,529 Arabic and 1,607,590 Persian tokens before the program's length filter. Excerpts sharing 32 consecutive normalized letters with either reference were excluded before testing.

An excerpt passes when its score is unusually high compared with reordering its **34 pieces**, preserving halves. The control with jumbled words is itself judged against reorders of its 34 pieces. One can still restore the spaces between those jumbled words. The program has no direct knowledge that a given word makes another word more or less likely to follow.

## A real example with no word boundaries

In [a book with two genuine readings down the page](vertical.md), the history passage defeated an earlier letter test. We used that failure while designing this check. The original readings and the six wrong orders were kept uncorrected. Each reported number is the fraction of trials scoring at least as well, with one added to both numerator and denominator, over 19,999 within-side permutations. Smaller means more unusual.

| Order | First transcription | Second transcription |
|---|---:|---:|
| A · locally shuffled history | .04970 | .17995 |
| B · history reversed | .72265 | .82975 |
| C · neighbouring pieces exchanged | .33845 | .33030 |
| **D · history in page order** | **.01385** | .07075 |
| E · grammar reversed | .18580 | .09550 |
| F · neighbouring pieces exchanged | .21430 | .26130 |
| G · locally shuffled grammar | .83085 | .97600 |
| **H · grammar in page order** | **.00670** | **.02115** |

Both genuine orders ranked first twice. Both passed the .025 threshold in the first transcription. **One ceased to pass when a second reader transcribed the same ink.** None of the wrong orders passed. These are development examples from one book. They establish neither independence nor performance on other books.

## What this changes

Use the score to ask about word formation. An order claim needs controls that keep the words intact. A proposed new passage also needs readers who can explain the relations among words, including what continues at the next break. There is no requirement to predict an already known sentence.

[Plan](breaks-plan.md) · [Scoring and controls](breaks.py) · [Two readings and all foils](data/breaks-historical.csv) · [All 240 control scores, coordinates and digests](data/breaks-controls.csv)

Run `python3 -B breaks.py RAW data OUT` with the [prepared inventory](README.md) and empty output directory. The original scorer ran without optimization. No manuscript corrections, language choices or alternative subdivisions were selected by their scores.
