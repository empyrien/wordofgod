# Does a paragraph's closing word count the paragraph?

An exploratory, pre-registered selection rule. It narrows the word stream by **two
independent constraints** and reads the survivors in document order. Neither constraint
consults the meaning, grammar, or identity of the words it keeps, so the resulting reading
is produced without the target language being used to select it. The runner calls

```sh
python3 -B measure.py RAW OUT
```

The script builds a structural census and a blind reader packet. It **cannot** judge
language; all readings follow generation (`READING.md`, `protocol.md`). I could not execute
the code; every data-dependent number below is something the script computes and writes, not
a result I claim in advance (`judgment.md`: "Nothing here has been tried").

## 1. Where and why

This differs by design from the three routes already explored in this folder:

* **Direct jumping** (`word-steps.md`, `whole-words.md`, `unbroken-steps.md`) lets a word's
  value set a *distance* to the next word. The apparent success there "rewarded a feature of
  the scoring procedure" and "survived destroying the word order". No distance is used here.
* **Looking up known passages** (`word-bags.md`) matches a numeric key against a reference
  text. There is no external key or target text here.
* **Predicting divine names** (`map.md`, series 166, 249) aims selection at an expected word.
  Nothing here is aimed at a word; a sieve keeps whatever passes two blind filters.

Instead this rule asks a plainer structural question the corpus has not posed: the endings
of units carry pattern in this literature (rhyme and cadence, series 130–133; initials and
openings, series 89, 110–113), and the number nineteen and the act of counting recur (series
48–50, 58). So: **do the closing words of paragraphs numerically announce how long their
paragraph is, more often than independence would give** — and if they do, do those closing
words read as anything when taken in order?

The primary finding needs no reader at all. It is a clean census: a null (closings match
their length no more than chance) **rules out a broad class** — intentional "closing-count"
structure in the paragraphing — and a surplus is a lead that the reader packet then tests.

## 2. The rule (frozen)

Units are written word-tokens as delivered, within paragraphs, in document order. Spelling,
hamzas and marks are those of `RAW/forms.tsv`; abjad values are taken **as given** in
`RAW/forms-index.tsv` (never recomputed, so hamza and spelling disputes do not enter here).
Both indices start at 1. The rule runs per record and per paragraph.

**Constraint A — structural cue (position).** Keep only the **final word of each paragraph**
— its last token. This is a document-geometry landmark, fixed before any value is read. It
takes the word stream down to one candidate per paragraph, in order. (`POSITION_CUE = final`;
`initial` and a digest-chosen `interior` position are computed too, as matched alternatives.)

**Constraint B — measurement (value equals count).** Keep that closing word only if its
abjad value equals the number of words in its paragraph:

```
abjad(final word of paragraph p)  ==  L_p      (L_p = word-count of paragraph p)
```

`L_p` is an actual measurement in the text (a count); the abjad value is an actual
measurement in the text (a sum). The constraint is an **exact equality** (`TOL = 0`), so it
excludes every paragraph whose closing value differs from its length — a clean negative
ruling-out of the broad class of non-matching closings. (`TOL > 0` widens to a band and is
reported only as a sensitivity knob.)

**The reading.** For each record, the survivors — closing words of the paragraphs where
A and B both hold — are read **in paragraph order**, never reordered. That ordered string is
the candidate. The two narrowings are logically independent kinds of filter (one fixes a
position, one compares two measured quantities), and their *statistical* independence is the
thing §4 measures.

**Boundaries, ties, gaps.** A paragraph of length 1 has final = initial. A closing word whose
id is unknown (absent from `forms-index.tsv`) drops that paragraph for that cue, counted
separately (`audit.md` finding 4). Records are used only if main (`pin == family`), well
formed, and if `forms.tsv` word-counts match the cumulative endings in `records.tsv`
(`audit.md` finding 5); split disagreements between the two files drop the record
(`audit.md` finding 3). All drops are counted in `summary.json`.

### Example on unrelated material (invented, not from the corpus)

A three-paragraph toy record, values shown only for the closing word:

| p | L_p | closing value | A? | B? (value == L_p) | survivor |
|--:|--:|--:|:-:|:-:|:--|
| 1 | 6 | 6 | yes | yes | its final word |
| 2 | 4 | 90 | yes | no | — |
| 3 | 11 | 11 | yes | yes | its final word |

Survivors read in order: `[ final₁ , final₃ ]`. Two of three paragraphs are excluded by the
exact equality. Under independence (§4) the expected number of hits here is
`Σ_x n_x·m_x / P`, with `n_x` = closings of value `x` and `m_x` = paragraphs of length `x`;
e.g. if no length equals any *other* closing value, chance gives exactly these two self-hits,
so two observed is unremarkable — the point the census makes quantitative at scale.

## 3. What the script does and outputs (`OUT`, written fresh)

Deterministic throughout; a fixed `SALT` seeds every ordering and shuffle. No word is kept,
dropped, ordered, or shown because it reads well.

* `summary.json` — parameters, `SALT`, the four input sha256s, forms-index size, record and
  paragraph drop tallies (malformed, non-main, count-mismatch, split-mismatch, missing
  forms, unknown-closing), the census (§4) per cue and per language and panel, the reader
  packet tallies, an `underpowered` flag, a code self-test, and a settings fingerprint.
* `census.tsv` — one row per eligible record per position cue: `pin, panel, lang, cue,
  paragraphs_used, H_observed, E_independence`. The reproducible heart of the result.
* `coordinates.tsv` — for every word of every reader card: `card, slot, pin, panel, lang,
  paragraph, position_in_paragraph, abjad, paragraph_length`. **No words**, so sealed-corpus
  positions are reproducible without leaking text (`protocol.md` §8).
* `cards.tsv` — the reader packet: `deck, card, lang, text` (written forms with their marks,
  one space between words), digest-shuffled; roles, sources and the key absent.
* `key.json` — the withheld unblinding map: card → arm, source pins, paragraphs, deck, lang.

## 4. Calibration

**Independence null (primary, no readers).** For each record and cue, let the closing values
be `a_i` and the lengths `L_i` over its paragraphs. Observed `H = #{i : a_i == L_i}`. The
matched null breaks the pairing while keeping both marginals: a uniform random permutation
`π` of the lengths within the record, `X = #{i : a_i == L_{π(i)}}`. Its exact mean is
`E = Σ_x n_x·m_x / P`, written to `census.tsv` per record; the script also pools a fixed-seed
permutation distribution (`B_PERM`) over all records to report a one-sided `p` for the
aggregate `H` versus the null, per language and panel. `H ≈ E` is a clean null that rules out
closing-count design; `H ≫ E` is a lead. A code self-test checks `E` against a brute-force
permutation count on a tiny synthetic array and records the agreement in `summary.json`.

**Alternative structural cues (same measurement).** The identical equality is applied to the
`initial` word and to a digest-chosen `interior` word of each paragraph. If `final` is not
special — if initials or interiors match their length just as often — that is reported and
weighs against the cadence reading (`READING.md`: give alternatives an equal chance).

**Reader controls (secondary).** For records in a reserved split with at least `MINRUN`
survivors, the packet carries, blinded and intermixed:
`sieve` (the survivors in order), `reorder` (the same words digest-reversed), `scramble`
(the same words digest-shuffled), and `prose` (a real contiguous run of equal length from a
different record, no unknown tokens — the sensitivity anchor). If readers accept `scramble`
as readily as `sieve`, or reject `prose`, the screen is too weak to interpret any null
(`unbroken-steps.md`; series 169, 39, 53). The reading is a weak object even at best: a
scatter of closing words is at most a *list*, and the corpus counts agreement on a shared
topic against, not for, a lead (`protocol.md` §3, `judgment.md`). A pass requires agreeing
grammatical dependencies, under the blind reading of `judgment.md`.

## 5. Critical evaluation of plausibility

* The census is cheap and worth running: it is a clean structural fact either way, like the
  order censuses in series 143, 236 and 250, and it closes or opens the question with no
  language judgment.
* The reading is very likely a **null**, and I expect it. Any value-blind sieve that removes
  most words destroys grammar, so survivors rarely connect. Even a grammatical survivor set
  is only a list across distant paragraphs, with no seams in the strong sense (`protocol.md`
  §3); the corpus repeatedly shows that lists and shared topics are weak (`judgment.md`,
  `map.md` series 191). The honest expected outcome is "no chunk-level reading recovered; the
  instrument worked" — the first row of `protocol.md` §7.
* The yield is unknown and may be small; `MINRUN` candidates could fall short of a testable
  packet. That is reported as `underpowered` and not padded (series 99, 115, 133).
* Risks: closings that pass B could be dominated by a few recurring short words or by names,
  which would make a "reading" trivial or name-heavy — the `reorder`/`scramble` arms and the
  readers' recognition note are there to catch exactly that. Edition and word-division
  sensitivity, and family-level independence of the reserved split, must be checked on any
  lead, as everywhere in this corpus.

## 6. Evidence versus analogy

* **Evidence the script gives:** how often paragraph closings equal their own length, against
  a matched independence null and against the same test at non-closing positions. This is a
  fact about composition and counting; it bears on neither meaning nor authority.
* **Analogy only:** that a surplus, if any, carries a readable message. The reader packet
  tests that separately and blind, and a list is not a passage.
* **Outside its reach:** intention, concealment, novelty of any idea, and religious authority
  (`READING.md`). A clean null is registered as a finding in its own right.
