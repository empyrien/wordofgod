# Does a *clean* written number choose the reading? (pilot two)

Protocol for `pilot.py`. **Nothing here has been executed.** It is written before
any run; it makes no claim about what the run will show. The supervisor commits
this plan, audits `pilot.py`, runs it offline as `python3 -B pilot.py RAW OUT`,
and returns the counts and blinded decks for analysis. `pilot.py` computes no
language or coherence score; the reading is done later, by assessors.

This revises, and does not repair, phase one (`plan.md`). It is a separate version
with a different selection rule, different controls, author quotas, and saved
per‑step triples. It does not change any file of the earlier study.

## The two problems it addresses

The audit of phase one (`note.md`, `senses.json`) found two faults in how the old
summary chose "numerals":

1. **Sparse repeated ones.** 51 of the 98 fielded steps were value‑1 forms
   (احد, واحد, …). A run of "one" steps simply reads consecutive words, so one
   fielded opening was the first eight words of its own work in order. The number
   did nothing there.
2. **Unwanted clerical entries.** 63 of the 98 steps came from forms the plan
   itself called homographs — نه "no/nor", ده "give", الف the letter *alif*,
   صد "turned away", ستون "pillar", هزار "nightingale", … — i.e. ordinary words
   that merely look like numbers. The old stream stepped by *word forms*, not by
   demonstrable numbers.

Two further faults are addressed by design, not by the rule: author was
confounded with card type (0 Bahá’u’lláh sources, all four plants Bahá’u’lláh),
and per‑step source positions and values were never saved.

## The single frozen selection rule

> **A token is an instruction iff, taking its normalized form and then, in the
> fixed order `raw → drop one leading و → drop one leading ال → drop both`, the
> first of those four candidates that belongs to either list below settles it:
> if that candidate is in the excluded‑homograph set `H` the token is skipped as
> clerical; if it is a listed cardinal of denoted value ≥ 2 it is an instruction
> with that face value. Every other token is skipped. Read each instruction at
> its denoted value.**

* **Value ≥ 2.** Dropping every value‑1 form removes the "sparse repeated ones"
  fault at the source: there are no +1 steps and no runs of "one", so a reading
  can never be a stretch of consecutive words.
* **The excluded set `H`.** The eleven surfaces the audit named in its §4 as
  common ordinary words: `نه, ده, ست, سه, شش, عشر, صد, ستون, سی, الف, هزار`.
  These carry almost all of phase one's clerical entries. `H` is short, explicit,
  and sourced from the prior audit, so the judgement is visible and fixed.
* **As little ambiguity as possible, not none.** `H` is a list, which is a
  judgement; the limit (§"Limits") records that a few retained forms (خمس "a
  fifth", سبع "beast of prey") still have rival readings. The rule does not try
  to disambiguate by context, which would need a noun lexicon and more judgement.
* **Historically reasonable.** The author writes these words to mean the numbers
  they spell; «أربعون» is forty. Reading a spelled number as that number is the
  plain reading, and it is the author — not the analyst — who fixes the unit.
* **Frozen.** The lexicon, `H`, the proclitic order, the threshold and the quotas
  are set here and are never relaxed by the program. If support is thin, the
  program **records insufficiency** and emits whatever qualifies.

The lexicon is method vocabulary, carried in `pilot.py` and echoed to
`method.json`; it is not passage text.

## Destination, start, steps (order preserved)

The destination is the whole eligible corpus serialized once in catalogue order
(a "tape"): every record with `pin == family` and `lang ∈ {ar, fa}`, records
sorted by `pin`. This reuses phase one's tape so that larger clean steps land on
real words. A source counts **onward from the tape position of its own first
instruction**. The cursor advances by each instruction's face value in text
order; the word at each cumulative position is one selected word. Positions are
strictly increasing (values ≥ 2), so there are no ties or repeats. Reading stops
at the tape end or after `OPEN + CONT` words.

Because the retained steps are no longer dominated by ones, a reading can now run
past the end of its own record into later records. **That is deliberate**: it lets
Bahá’u’lláh appear as a *receiver* of words even when the supplying numerals are
another author's, and it is reported (§"Coverage").

Fixed threshold for this pilot: `OPEN = 6`, `CONT = 3`, so a source needs nine
instructions whose nine landings all fall on the tape. One threshold only.

## Controls (matched on run length and on word position)

All arms use the **same cleaned instruction sites and the same tape**, so coverage
and access to words are matched. Each isolates one thing.

| Arm | What it changes | What it rules out |
|---|---|---|
| **FACE** (primary) | — | — |
| **STEPS** (run‑length matched) | the FACE step multiset reordered by hash, same start | the specific sequence/magnitudes — total distance and the distribution of step sizes are identical |
| **PLAIN** (word‑position matched) | an intact consecutive run of equal length, hash‑started **inside the span the FACE reading covers** | selecting‑by‑number beats simply reading straight in the same region |
| **WORDS** | the FACE words reordered by hash | word order, not a bag of the same words, carries any sense |
| **ABJAD** | step = the forms‑index letter‑sum of the same numeral | reading the same word **as a number** vs **as letters** — the unit claim |

ABJAD is a *unit* control, not a distance control: its letter‑sums are large, so it
lands far away. It is **not** distance‑matched, and the summary says so; STEPS and
PLAIN are the matched baselines. An ABJAD path that runs off the tape end is
dropped and recorded, never shown short.

Plus **PLANT** cards: intact prose from non‑candidate records, **balanced across
panels** (not all one author), as a sensitivity check that readers recognise
ordinary language.

Permutations and starts use SHA‑256 of UTF‑8 string keys
(`pilot-steps-v2/{pin}/{i}`, `pilot-words-v2/{pin}/{open|cont}`,
`pilot-plain-v2/{pin}`, `pilot-plant-v2/{pin}`, `pilot-deck-v2/{deck}/{i}`), so
every key is recoverable.

## Author quotas and coverage for BH and BB

Sources (suppliers) are drawn by a fixed per‑panel quota, **BB 2, BH 2, AB 2**,
one per family, ranked within each panel by a content‑blind structural key
(most instructions, then greatest total face distance, then SHA‑256 of `pin`).
This breaks the phase‑one confound: Bahá’u’lláh is guaranteed a supplying slot if
any eligible BH record qualifies, and the Báb is not allowed to crowd the deck by
sheer length. Plants are drawn 2 per panel from non‑candidate records.

If a panel has fewer qualifying records than its quota, the program draws what
exists and **records the shortfall**. It does not backfill from another panel and
does not relax the rule or the threshold. `summary.json` reports, per panel:

* **Supplying coverage** — eligible records, records with ≥ 9 clean instructions
  whose landings fit (the candidate pool), and how many were drawn vs the quota.
* **Receiving coverage** — for the drawn FACE readings, which panels the landed
  words belong to, so Bahá’u’lláh‑as‑receiver is visible even when it supplies no
  source.

"Enough support" is thus an empirical census at the single frozen threshold, not
something the program tunes toward.

## Triples kept

For every step of every value‑bearing arm the program saves the triple
**(source numeral tape position, step value, landing tape position)** — and the
numeral's letter‑sum alongside — in the private `coordinates.json`. This fixes the
audit's complaint that phase one saved neither the source positions nor the step
values, so adjacency of numerals and provenance of every landed word are now
auditable from the file.

## Blinding and delivery

`pilot.py` writes to a fresh `OUT`:

* `summary.json` — counts only, no passage text: the census and coverage above,
  per‑panel candidate pools, quota draws and shortfalls, per‑arm yields, dropped
  cards, the fixed threshold, versions and seeds.
* `method.json` — the frozen lexicon, `H`, the proclitic order and parameters.
* `cards_deckA.json` / `cards_deckB.json` — shuffled, numbered, original‑script
  words only (marks preserved, from `forms.tsv`), no labels, no location. FACE and
  its WORDS shuffle share a word‑set and are placed in **different decks**.
* `continuation.json` — the withheld `CONT` words per card, opened only after the
  openings are judged.
* `key.json` — **private:** card_id → arm, is_control, source pin, source panel, deck.
* `coordinates.json` — **private audit, no text:** per‑card offsets, the per‑step
  triples, landing positions, and the receiver panel of each landing.

Assessors (machine screen, separate AI readings, independent human readers) see
only the decks, work separately, give a literal reading, mark the joins and
unresolved words, and say if they recognise a quotation, before the key or the
continuation is revealed. Use readers different from those judging phase one's
decks. Record the three kinds of judgement separately.

## What would convince us, and what would count against

* **A lead** needs a comprehensible FACE opening of six words with at least one
  non‑adjacent join, a coherent three‑word continuation, reader agreement on the
  *relationships* between the words (not merely the topic), a check of copied
  wording, and an independent textual check — **and** FACE must beat STEPS, PLAIN
  and WORDS on the same material under the same protocol, and read as a number
  rather than as letters (ABJAD).
* **Against:** if STEPS, PLAIN or WORDS reads as well as FACE, if ABJAD reads as
  well, or if the census shows too few clean instructions to fill the quota at the
  fixed threshold, the proposal is not supported by this pilot. A grammatical
  fragment alone settles nothing, and none of this bears on authorship, intent or
  religious authority.

## Limits

* `H` and the lexicon are short and partly a matter of judgement; a few retained
  forms (خمس, سبع, عشرة) still have ordinary readings, and a few excluded forms
  (صد, هزار) are numbers far more often than not. The pilot trades coverage for
  cleanliness on purpose.
* Dropping value‑1 removes the "ones" fault but still permits short runs of twos
  and threes; the run‑length‑matched STEPS control is what neutralises any
  residual near‑consecutive reading, not the rule.
* Compounds are not combined: «ثلاثة عشر» is a three step (عشر is in `H`), not a
  thirteen. Combining them is a separate experiment.
* Cards sample records, not occurrences; each panel's quota is small and can
  expose errors but cannot estimate corpus rates.
* The pilot is a feasibility and layout step. No outcome from it bears on hidden
  meaning, intent or authority.
