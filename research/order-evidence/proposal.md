# Can the 24-order reading aid help judge a word-level selection?

The 24-order study used **phrase support**: a join between two four-word pieces
counts as supported when a crossing phrase of at least three words recurs in at
least two reference families (splits 0, 2 and 4). `review.md` is explicit that
this mainly calibrates an instrument, and `design.md` is explicit that support
is *an analogy for local ease of joining, not grammar*. This proposal keeps both
cautions and asks a narrower question.

**Question.** The word-level number-reading studies pick non-consecutive words
from a text by numerical advances and ask a reader whether the result continues
as connected language. That reading step is expensive, and the register records
it almost always failing: of 9,257 openings, 29 originals and 38 rearrangements
had a possible ending and none survived the full test (README; series 284). Can
the 24-order reading aid give a cheap, automatic *signal of readable
continuation* for such a selection — one with an honest error rate — without a
strict screen and without searching over arrangements?

Two constraints shape the answer.

* **No strict screen.** The 24-order draw discarded most passages before
  reading: for example `3 BH ar` kept 306 of 1,226 drawn, dropping 861 as
  common and 57 as copied joins (`verify.json`, retention). A hard "reject
  unless attested" rule applied to single words would discard most unfamiliar
  passages, because a rare genuine phrase is usually attested nowhere. We want a
  graded signal we can calibrate, not a gate.
* **No arrangement search.** Scoring every order of the selected words is both
  combinatorial and, as `design.md` warns, a way to manufacture a best order
  where none was written. The signal must read the selection in its delivered
  order, once.

## The signal

Treat a selection as the ordered word sequence it delivers, `w1 … wn`. At each
interior join — between `w_i` and `w_{i+1}` — ask the 24-order question locally,
using the selection's own neighbours as context:

> Is there a crossing phrase of length 2, 3 or 4 that spans this join and occurs
> in at least two reference families?

A join is **supported** at the deciding level when such a phrase of at least
three words exists. The selection's score is the number of supported interior
joins. For twelve words that is a count from 0 to 11.

This is the 24-order definition of support, moved from piece-joins to
word-joins. It is additive and read in one pass: cost grows with the length of
the selection, not with the factorial of its length. It never permutes the
candidate words to look for a better reading.

**Evidence versus analogy.** That a crossing phrase recurs in the reference is a
fact about the corpus. That a supported join is therefore *readable* is the
analogy, and it is imperfect in both directions: an excellent new join can be
unsupported, and a supported bigram can fail in context (`design.md`, Limits).
The calibration below measures how imperfect, rather than assuming the analogy.

## Calibration against known sources

The real earlier selections live outside this folder, so `study.py` calibrates
on sources present here and freezes the result for later application. It builds
four length-matched classes from the test splits (1 and 3) and attests their
phrases only against the reference splits (0, 2, 4), which never overlap the
test splits, so a selection can never be supported by its own text.

| Class | What it is | Role |
|---|---|---|
| genuine | a contiguous run of words from one paragraph | readable continuation (positive) |
| shuffle | the same words in one fixed reordering | negative control, vocabulary held exactly constant |
| skip | authentic words of the same work at a fixed stride | the number-reading analogue: real words, broken adjacency |
| splice | two authentic halves joined at one seam | a degraded authentic fragment crossing a single unfamiliar join |

The **matched comparisons** are complete and paired within each work, so that
author, language and length are held fixed and only the arrangement differs:

* **genuine − shuffle** holds the exact multiset of words constant. Any
  advantage here is about order and adjacency, not about which rare words were
  selected. This is the negative control the signal must beat to mean anything;
  it mirrors the "words shuffled" column in README and the exchange in
  `design.md`.
* **genuine − skip** is the operational comparison. The skip selection is the
  closest thing in this folder to a number-reading candidate: genuine words of
  the same work, assembled in an unnatural sequence.
* **genuine − splice** is a sensitivity probe. Ten of eleven joins are genuine
  and one is artificial. If the signal cannot tell a one-seam splice from fully
  continuous text, that is an honest limit to report, not a failure to hide
  (`READING.md`: include fragments that cross unfamiliar joins).

## The honest error rate

`study.py` reports, at every threshold `k` (flag a selection when at least `k`
joins are supported):

* the **false-reject rate** — genuine runs scoring below `k`, with a Wilson 95%
  interval. This rate is not small, and that is the point: most genuine
  twelve-word runs contain few phrases common enough to recur in two other
  families, so a strict screen would throw them away. Reporting this rate is
  what keeps the method from being a screen.
* the **false-accept rate** — each negative class scoring at least `k`, with a
  Wilson interval, separately for shuffle, skip and splice.
* a single **separation** number per negative, the probability that a random
  genuine selection outscores a random negative one (0.5 means no separation).
* the paired difference within works, with an exact sign test and, where the
  number of informative pairs is small enough, an exact sign-flip test.

The script freezes one operating threshold — the `k` that best separates
genuine from skip in the pooled Bahá’u’lláh-and-the-Báb data — and reports the
two error rates there. The threshold is fixed on these known sources and would
be applied to the real selections **without refitting**. A selection that clears
it is a candidate for human reading, nothing more.

**What would count against the method.** If genuine does not beat its own
shuffle, the signal is reading vocabulary rarity rather than continuation, and
its verdict on a candidate says little. If genuine does not beat skip in *both*
test splits with at least 20 pairs, there is no transferable signal. The
`decisions` block records both as explicit booleans; `study.py` makes no claim
beyond them.

**What it cannot establish.** A high score cannot show that a join is
grammatical, that a passage means anything, or that anyone intended it. A low
score cannot show a passage is not language. There is no hidden-language
interpretation here, and none is proposed.

## The consequences of too few examples

Direction is cheap to assert and expensive to pin down. The register is full of
underpowered cells — four decimal places short of a rule (series 115), eleven
Persian prayers with too few paragraphs (133), five words required and four
supplied (99). The same arithmetic governs this signal.

* With only a handful of genuine-versus-skip pairs, the paired interval is wide
  enough to include zero even when the true effect is large. `study.py`
  recomputes the comparison on a fixed subsample of 20 pairs beside the full set
  to show the widening directly.
* A class with zero observed errors does not have a zero error rate. With 20
  trials and no event, the one-sided 95% upper bound is about 0.14 (roughly
  three over the count); `study.py` prints this bound.
* Some author-language cells cannot be tested at all. In the test splits only
  eight works are Bahá’u’lláh-or-Báb in Persian outside Arabic — `verify.json`
  shows four works in `1 BB fa` and four in `3 BB fa`. The script marks every
  cell below 20 genuine examples as `too_few` and reports the smallest one, so
  an empty result is never read as a negative one.
* Freezing the threshold on success is a trap. The threshold is frozen on the
  genuine-versus-skip calibration here, before any real selection is scored, so
  that the error rate carries over. Picking the threshold that happens to pass a
  favoured candidate would void the rate, exactly as selecting one of 24 orders
  voids the rank in `design.md`.

## What `study.py` writes, and how to reproduce

`python3 -B study.py RAW OUT` reads `RAW/records.csv`, `RAW/records.tsv` and
`RAW/forms-index.tsv` (and `RAW/forms.tsv` if present, only to confirm that its
token counts match the paragraphs used). It writes two files and no words:

* `study.json` — settings and input digests; the per-class score distributions;
  the full threshold tables with Wilson intervals; the separation numbers; the
  paired comparisons; the frozen threshold and its two error rates; the small
  sample demonstration; and the decision booleans.
* `scores.tsv` — one row per selection: work, split, panel, language, class, an
  anchor coordinate, the counts and the per-join support levels. It lists
  identifiers and counts only.

The draw, the reordering and the subsample are all fixed by a salted digest, so
the calibration is reproducible from the three input files alone.

## Limits

Phrase support is a proxy for local joinability, not grammar; the proxy is what
is calibrated, and it transfers only to the kind of prose these sources contain.
Two catalogued families can hold copies of one text, so a phrase can be
"attested" by a single underlying work. Normalization hides written distinctions
such as the hamza that `READING.md` keeps for the readers. Language labels are
approximate, and one selection per work gives short and long works equal weight.
The skip and splice negatives resemble number-reading selections but are not
those selections; the frozen threshold is a starting point for them, to be
reported with its calibrated error rate and never used as a gate.
