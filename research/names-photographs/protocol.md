# Protocol: the three derived names in the photographs of INBA 29

Written on 15 December 2026, before any photograph named here was rendered or read for this study. Its SHA-256 is kept in [`frozen.sha256`](frozen.sha256) together with the sample file that `select.py` draws.

## Question

The [names-order study](../names-order/README.md) found that in the typed transcription of INBA 29, the Báb’s *Kitáb al-Asmá’*, the first-mode opening of a gate repeats an epithet of the form الأXYZ and, after the first «إنه كان», has the three words XYاZا XاYZا XYيZا. After the discovery case the typed text has this exactly at 42 of 51 eligible openings. Four of the nine exceptions were then compared with the photographs.

Two questions are left.

1. **The five unread exceptions.** At manuscript pages 68, 178, 208, 352 and 543 the typed text breaks the rule. Is the break in the manuscript or only in the typing?
2. **The 42 typed hits.** The typed file opens with a note that it was keyed from an editor’s corrected words while the manuscript was not at hand. An editor who knew the pattern could have made the triplets regular. Do the typed hits stand in the manuscript?

## What I have seen before writing this

The typed words at all nine exceptions, from `openings.csv` and the collation table of the earlier study, and the earlier study’s readings of the photographs at pages 85, 132, 170, 383, 509 and 535. I have rendered and looked at no photograph of INBA 29 in this session.

## Sample

- **Test places (5):** the first-mode openings preceded by page markers 68, 178, 208, 352 and 543.
- **Replication places (4):** pages 132, 170, 383 and 535, already read once by the earlier study. They measure whether blind readers repeat that reading.
- **Control places (10):** drawn by `select.py` with `random.Random(20261215).sample` from the 42 exact first-mode openings after the discovery case, sorted by line of the typed file.

The 19 places are put in one order shuffled with the same seed, so that readers cannot tell test, replication and control apart.

## Images

The facsimile is the Afnan Library PDF of INBA 29 (SHA-256 `6debbb38146519d42f6a00ae623f2d627c45efa832c7a74ced8b0688cf84d46c`). Each PDF page holds two manuscript pages, the odd one on the right. The earlier collation gives PDF page = (manuscript page + 1) ÷ 2, rounded down, + 1. Each place gets the PDF page of the page on which the anchor stands in the typed text, and the next PDF page as well, rendered whole with `render.swift` at scale 2. If the anchor is not on those images, I may add the PDF page before, and record that.

## Readers

Two language-model readers for each place (Claude subagents), working from the images only. Each reader is told:

- the opening invocation to find, «بسم الله الأXYZ الأXYZ», written as in the typed heading, because this is how the place is found;
- to find the first «إنه كان» after it and to write the next three words exactly as written, letter by letter, including or leaving out each alif and yāʾ as the ink has it, and to mark uncertain letters;
- to write also the word before «إنه كان» and the word after the third word, and the page side and line.

They are not shown the typed text, the earlier readings, the rule or the purpose, and are not told that the place may be a test or a control. No reader sees another reader’s answer. At most four readers work at a time.

## Scoring

Readings are normalized as `check.py` normalizes the typed text (hamza forms and alif maqṣūra folded, marks removed). Dots that a reader marks as uncertain count as read.

- A place is **as predicted** if both readers give the predicted three words.
- It is **as typed** if both give the typed three words.
- It is **other** if both give the same three words that are neither.
- It is **unresolved** if the readers differ, or either cannot find the place.

At a control place, predicted and typed are the same words.

## What counts

- **Question 1.** Each test place that is as predicted is a typing slip in the earlier study’s denominator. Each that is as typed or other is an exception present in the manuscript. The result is reported as counts. A corrected tally for the first-mode rule is given with both readings, typed and photographs.
- **Question 2.** If every resolved control is as typed, the editorial-regularization worry is not supported, and the one-sided 95% upper bound on the share of typed hits that the manuscript lacks is reported (Clopper–Pearson). One or more controls that are other is reported as evidence of regularization, and the corrected tally uses the photographs.
- **Replication.** Agreement with the earlier study’s reading at the four replication places is reported. If the readers disagree with the earlier reading at two or more, the readings of this study are not used to correct anything, and the result is written up as a reader-reliability problem.
- Only two pre-planned questions are asked. No p-value is needed for Question 1, since a chance match to the exact predicted words is not a live alternative. Question 2 reports a bound, not a test. Anything else noticed while scoring is labelled noticed afterwards.

## What this cannot show

The readers are models from one family and may share errors. A reader who sees the epithet may expect a regular derived form. That expectation works for the rule at the test places and against detecting regularization at the controls, so a null at the controls is weaker evidence than it looks, and is reported as such. One manuscript is read; agreement with it says nothing about the Báb’s original.
