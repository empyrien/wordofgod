# Does the author's own written number choose the reading, read as a number?

## Best insight first

Every earlier series in [the map](../landscape/map.md) let **us** fix the unit — the whole-word
abjad value (277, 278, 281), the letters of an invocation (after.md), or a
sentence total (53) — and then hunted for a source, a start and a stopping point
that happened to read. The controls in README.md match coverage, distance and
word access, but they can never fully absorb that the unit itself was an analyst
choice.

There is exactly one quantity in these texts whose unit is fixed **by the author,
in plain sight: a number he wrote out as a word.** ‌«أربعون» means forty, not the sum
of its letters. So the spelled numbers — *only* where they occur, and *only* with
the value they denote — can act as a reading instruction that nobody chose after
the fact. The text itself says "forty"; you step forty. This removes the analyst's
freedom over start, unit and stop at a stroke, and it yields a single clean
decider for the whole "unit" question:

> If reading a written number **as a number** is special, it should beat reading
> the *same* word **as letters** (abjad) on the *same* sites. If it is just more
> counting, it will not.

That face-value-versus-abjad contrast on identical self-selected sites is the
experiment. It is novel (no prior series lets the source pick the unit), falsifiable
(a pre-registered reading comparison with matched controls), and philologically
motivated (the author demonstrably uses numbers as numbers throughout).

This is phase one: a frozen rule, a feasibility census over the whole source, and
— if the census allows — blinded decks. The supervisor commits this plan, audits
and runs `study.py` offline, and returns results for analysis. No results here.

## Where and why (READING.md §"What to record")

* **Motivation / lead.** Series 274/277/278 show that whole-word abjad steps need
  long runs of "one" that the text never supplies, and that letter streams
  overfit. None of those methods asked what happens if the instruction set is
  restricted to the author's *explicit* numerals read at face value. The lead that
  suggested this rule is the pervasive enumeration in the corpus (e.g. the
  calendrical and "nineteen"/"nine"/"forty" material behind series 80–86, 92–93,
  161, 165, 251). That material **designed** the rule; per READING.md it is kept as
  a lead and the frozen rule is tested on all eligible records, not on it.
* **Interpretive choices (marked).** (a) The destination is the whole eligible
  corpus serialized once in catalogue order (a "tape"), and each source counts
  *onward from its own first word*. This is the register's "give the numbers a
  longer text" frame (wide.md / series 275), chosen so that large abjad jumps land
  on real words and the face-vs-abjad contrast is fair; there is **no search over
  destinations or starts** — one deterministic path per source. (b) Compounds
  (e.g. «ثلاثة عشر») are **not** combined: each single-token numeral is its own
  step. (c) Detection is by surface form, so homographs (نه "no", ده "give") are
  included; because every arm uses the *identical* detected sites, this inflates
  only the feasibility census, never the internal comparison. We also report a
  "strict" census with the worst homographs removed.
* **Reserve.** We do not reuse the 9,257 paths of `paragraphs/sites.csv.gz`; the
  sources here are self-selected by where numerals occur, independent of that set.

## The frozen rule

* **Unit of inference.** One *reading* = the ordered words a source's numerals
  select; the claim is judged on an opening and a withheld continuation.
* **Eligibility.** Every record with `pin == family` and `lang ∈ {ar, fa}`, using
  the pre-existing paragraph splits. No other filter. The destination tape is the
  concatenation of these records' written tokens, records sorted by `pin`.
* **Instruction stream.** Scan a source record's tokens in order (paragraph by
  paragraph, from `records.tsv` ids → `forms-index.tsv` normalized form). A token
  is an **instruction** iff its normalized form — optionally after removing one
  leading «و» and/or one leading «ال», tried in the order raw → و → ال → both —
  equals a listed cardinal (`method.json`, frozen in `study.py`). Non-numerals are
  skipped (recorded as "skipped").
* **Steps, direction, start, stop.** Start just before the source's first word
  (offset = the source's first position on the tape). **FACE:** each instruction
  adds its *denoted integer value*; cumulative sums give 1-based positions on the
  tape; read those words in order. Positions are strictly increasing, so no ties or
  repeats. Stop at the tape end (no wrap, no skipped token) or after
  `OPEN + CONT` selected words.
* **Example on unrelated material.** On a neutral tape `w1 w2 w3 …`, a source
  reading «… ثلاثة … و سبعة …» gives steps 3, then +7 → positions 3 and 10, i.e.
  the words `w3`, `w10`. The abjad control reads the *same two words* as letters
  instead: their forms-index letter-sums are in the hundreds or thousands, so it
  lands on words far later in the text, nowhere near `w3` and `w10`.

## Controls (README.md §"Give alternatives an equal chance")

All controls use the **same self-selected instruction sites** and the same tape, so
coverage, total distance and word access are matched, and each isolates one thing:

| Arm | What it changes | What it rules out |
|---|---|---|
| **FACE** (primary) | — | — |
| **ABJAD** | step = the forms-index abjad value of the same numeral | "read as a number" vs "read as letters" — the unit claim |
| **STEPS** | the FACE step multiset reordered by hash | the specific sequence / magnitudes matter (distance matched) |
| **WORDS** | the FACE words reordered by hash (same words) | word order carries the sense, not a bag of words |
| **PLAIN** | an intact consecutive tape run of equal length from a hashed start inside the source | selecting-by-numbers beats simply reading straight |

Plus **PLANT** cards: intact prose from records that are not candidates, as a
sensitivity check that readers recognise ordinary language (README.md §"Sensitivity").

Permutations use SHA-256 ordering of UTF-8 `units-steps-v1/pin/i`,
`units-words-v1/pin/i`; PLAIN start uses `units-plain-v1/pin`; deck shuffles use
`units-deck-v1/deck/card`. All seeds are strings, so the key is fully recoverable.

## Blinding and delivery (READING.md §"Give alternatives an equal chance")

`study.py` writes to a fresh `OUT`:

* `summary.json` — counts only, no passage text: eligibility, the per-record numeral
  census (full and strict), attempted starts, tokens skipped, retained-run lengths,
  which `(OPEN, CONT)` threshold was fielded, how many candidates, per-arm yield,
  truncations, versions and seeds.
* `method.json` — the frozen cardinal lexicon and parameters (method vocabulary,
  not passages).
* `cards_deckA.json` / `cards_deckB.json` — shuffled, numbered, **original-script**
  words only (with hamzas and marks, from `forms.tsv`), no labels, no location.
  Variants that share a word-set (notably FACE and its WORDS shuffle) are placed in
  **different decks**; decks are balanced.
* `continuation.json` — the withheld second reading (next `CONT` words) per card_id,
  a separate deck opened only after the openings are judged.
* `key.json` — **private:** card_id → arm, is_control, source pin, deck. Labels
  recoverable.
* `coordinates.json` — **private audit, no text:** card_id → offsets, step values
  (face and abjad), tape positions.

Assessors (machine screen, separate AI readings, independent human readers) see only
the decks, work separately, give a literal reading, mark the joins and unresolved
words, and say if they recognise a quotation — before the key or the continuation is
revealed. Machine screening, AI readings and human judgement are recorded separately.

## Feasibility and selection (no opaque scoring)

Run length is capped by the number of numerals in a record. The strictest register
standard is an 8-word opening with two non-adjacent joins plus a 6-word continuation
→ ≥14 numerals in one record. `study.py` reports the census so feasibility is
empirical, and fields the **strictest** `(OPEN, CONT)` in `[(8,6), (6,3)]` that
yields ≥5 deduplicated candidates; if neither does, it records insufficiency and
emits whatever qualifies. **Record if insufficient material.**

Candidates are chosen by a content-blind structural key only — (most numerals,
then greatest total face distance, then SHA-256 of pin) — one per family, capped at
7 (so ≤ 7×5 + 4 plants = 39 cards, within the 24–40 budget). No language or
"coherence" score is ever computed by us; readers do the reading. This keeps the
assessors unaware of labels and location and avoids presupposing any message, theme
or sentence.

## What would convince us, and what would count against

* **A lead** needs a comprehensible FACE opening of ≥8 words with two non-adjacent
  joins, a coherent ≥6-word continuation with two new joins, reader agreement on the
  *relationships* between the words (not just the topic), a check of copied wording,
  and an independent textual check — **and** FACE must beat ABJAD, STEPS, WORDS and
  PLAIN on the same material under the same reading protocol.
* **Against:** if PLAIN (plain reading) or ABJAD (same word as letters) reads as well
  as FACE, or if the census shows too few numerals to produce any assessable run,
  the unit hypothesis fails. A grammatical fragment alone settles nothing, and none
  of this would bear on authorship, intent or religious authority.
