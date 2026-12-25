# Does a cadence reading of two parallel Tablets carry a sustained thought?

## The two texts and the question

Two Persian Tablets of Bahá’u’lláh share an opening frame of divine attributes and
then diverge:

* **A** — incipit `هو الظاهر الباهر المبین العلیم الخبیر یک تجلی از تجلیات اسم کریم`
  (BRL_DA#210; Ishráqát p. 85).
* **B** — incipit `هو الظاهر الناطق المقتدر العلیم الحکیم الحمد لله الذی اظهر بسلطانه ما اراد`
  (BRL_DA#221; Ishráqát p. 2).

Both are dated to roughly 1889. The two incipits are quoted above only to locate the
records; `proof.py` confirms which catalogue families they are and reports their panel,
language, paragraph and word counts from `RAW`. Nothing below assumes a word of either
Tablet in advance.

The register already contains two results that point in opposite directions when a reading
test is used to judge a *continuous* passage. One calibration found that masked readers
preferred genuine consecutive prose over a matched comparison in every differing case it
could fill (`bench.md`). A later paired-word study found no jointly agreed continuation and,
worse, its own intact-prose control fell below the sensitivity gate it had set for itself
(`findings.md`). The lesson is that a reading test is only interpretable when its ability to
detect ordinary connected prose is measured **inside the same draw**, not assumed. This
method builds that measurement into the primary analysis.

The aim is narrow: decide whether a fixed, word-agnostic way of reading these two Tablets
produces a **new sustained thought** — a connected, grammatical stretch that reads as
deliberate literature — more often than a matched control, and to say honestly whether a
pilot confined to two short Tablets can answer that at all.

## The frozen rule (specify before reading)

**Unit.** The written word token as transcribed in `forms.tsv`, with its marks preserved.
No normalisation is applied to anything a reader sees; normalisation is used only to *locate*
the two records and is replayed separately.

**Selection — the cadence chain.** Within a record, take the final written word of each
paragraph, in paragraph order. This is the primary selection. It is literarily motivated:
in rhymed prose the terminal word of each colon is a deliberate compositional choice, so the
sequence of terminal words is a place a designed secondary reading could plausibly live. The
rule chooses nothing by meaning or by value; it chooses by position only.

**Direction and boundaries.** The chain is read strictly left to right (earlier paragraph
before later). A *window* is `w` consecutive chain words. The chain is tiled into
non-overlapping windows from the start (offsets `0, w, 2w, …`); each tile is one card. The
**continuation** of a tile is simply the neighbouring tile — itself already a card in the
packet — so no word is ever shown twice. The key records each tile's index and whether a
neighbour exists, which lets a later grader judge the continuation as an attachment between
two adjacent cards.

**Start, stop, ties, repetitions.** Start at paragraph one. Stop when fewer than `w`
chain words remain. Repeated words are kept exactly as they fall. There are no ties to
break because selection is positional.

**Routes counted.** The only free parameters are the window length `w` and the definition
of “cadence”. The pre-registered variants are `w ∈ {4, 6, 8}` and cadence = {paragraph-final
word}. Any rhyme-letter variant, any other `w`, or any numeric selection is a *different*
experiment and is not read here. `proof.py` reports eligibility for each `w` so the choice
is made on counts, not on output.

**Example on unrelated material.** On a four-paragraph note whose paragraphs end in the
words *dawn, river, patience, gate*, with `w = 4`, the single opening window is
`dawn river patience gate`; there is no continuation. This illustrates the rule without
touching either Tablet.

## What reaches readers

Each masked card carries one window of original-script words in delivered order and nothing
else: no source, no family, no key, no expected subject, no score, no arm label. Readers
familiar with the register work independently and, for each card, give a literal reading,
name the grammatical connections between the words, mark the words they cannot place, state
whether the card reads as a single connected thought, and say whether they recognise a
quotation. The translation is left blank in this document. Card texts are ordinary prose in
the original language; readers judge prose, not glosses.

Four arms appear in the packet, shuffled together:

* **CAND** — a cadence-chain window (the reading under test).
* **PERM** — the *same words* of a CAND window in a shuffled order (seeded). This is the
  matched control: identical vocabulary and length, differing only in arrangement, so a pass
  for CAND over PERM isolates whether the *order* carries a thought rather than whether the
  words happen to co-occur. Repeated words are preserved.
* **INTACT** — a window of genuine consecutive prose taken from inside a paragraph of a
  matched Tablet. This is a stretch we already know to be a sustained thought. It is the
  **positive benchmark, hidden among the alternatives**: if readers cannot prefer INTACT over
  its own shuffle, the instrument is blind and no verdict on CAND is admissible.
* **INTACT-PERM** — the same words of an INTACT window, shuffled; the matched control for the
  benchmark.

The matched material for INTACT and for any corpus comparison is chosen mechanically:
Persian (`fa`) Tablets of the Bahá’u’lláh panel (`BH`) whose own opening begins with the same
`هو ال…` frame, excluding the two focal families. This holds language, author, register and
opening genre as close as the question requires. Each arm uses exactly `w` tokens, so token
count is matched by construction; `proof.py` records the residual mean character length per
arm, because a length difference was a disclosed clue in the earlier calibration and must be
visible before reading.

**Search-size parity.** The rule has no read-time choices, so the denominator is simply the
number of windows produced; `proof.py` reports it. PERM and INTACT-PERM receive the same
window lengths and the same number of windows as the arms they match.

## Keeping discovery and testing apart

* The selection is positional and fixed, so no word of the continuation is ever used to
  choose or rank an opening. **Later language does not choose earlier words.** The forward
  reading commits each word from left to right using only the text up to that point.
* The continuation relation is sealed when an opening is judged. A card passes the opening
  stage on its own terms; only afterwards is the neighbouring tile's attachment considered, to
  ask whether the same reading is sustained into the next window and ties back to a word
  already named in the opening.
* No card is included or excluded by its content. Inclusion is determined only by position
  and by whether the record is long enough. This removes a researcher degree of freedom that
  weakened earlier searches.
* If any part of the design (the cadence idea, the `هو ال…` frame) was suggested by a text,
  that text is a lead, not evidence. The fixed rule is then run on the reserved material.

## Decision rule

1. **Sensitivity gate first.** Among `B` benchmark pairs, require INTACT to pass at or above
   a pre-registered rate `g/B`. The pass rule for a pair is the strict rule used in the
   register: both readers code the ordered card as a connected thought, agree on a literal
   reading with at least two distinct words in the shared grammatical roles, and do **not**
   give the same credit to its shuffle. If the gate is not met, the study reports
   **“cannot tell”** and makes no claim about CAND. This is the single change that most
   directly answers the contradictory prior results.
2. **Primary comparison.** With the gate met, compare CAND against its matched PERM control
   across the windows as a matched set. The test is the exact two-sided sign test on the
   discordant pairs (CAND passes where PERM fails, or the reverse), `α = 0.05`. The reported
   effect is the number of discordant pairs favouring CAND.
3. **Two-stage reading.** A CAND tile is counted as a sustained reading only if it passes as
   an opening **and** its neighbouring tile both passes and is judged by a reader to attach to
   a word already named in the first tile. This continuation relation is scored by a separate
   grader after the opening ballots are fixed, using only cards already in the packet.
4. **What would count against.** Any of: the gate fails; PERM passes as often as CAND; the
   same cadence rule applied to the matched `هو ال…` corpus passes as often as it does on the
   two Tablets; or a passing opening does not continue. A high reading score suggests a
   passage for review; it does not establish its meaning, its novelty, deliberate encoding or
   any authority.

## Is a pilot on two Tablets credible? (power)

The weak point is not the logic of the test but the supply of independent observations. Two
short Tablets yield only a handful of non-overlapping cadence windows. `proof.py` therefore
(a) reports the achievable focal count `N` from the two Tablets at each `w`, (b) computes the
exact power of the sign test as a function of `N` and of the true effect, and (c) computes the
operating characteristics of the sensitivity gate as a function of `B`.

The power model treats each matched window as independently favouring CAND with probability
`a`, favouring PERM with probability `b`, and concordant otherwise; the exact distribution of
discordant pairs and of the sign-test decision is summed with no approximation. Scenarios
reported span a null (`a = b`), a weak effect, a moderate effect, and an intact-like strong
effect taken from the earlier calibration. `proof.py` also reports the minimum `N` reaching
80% power at the moderate and strong effects.

The honest expectation, stated before seeing the counts: a draw confined to the two Tablets
will be **underpowered** — too few windows for the sign test to separate CAND from its control
at conventional power — while the sensitivity gate and the matched control are both
satisfiable. The method therefore defines a controllable `N`: the two Tablets are registered
as the focal cases, and the power-bearing sample is enlarged by drawing CAND windows from the
matched `هو ال…` corpus under the identical frozen rule. Enlarging `N` this way changes the
claim from “these two Tablets” to “this rule class on Tablets of this frame”; the two-Tablet
result is then reported descriptively alongside the powered corpus result. If the colleagues
prefer to keep the claim strictly to the two Tablets, the correct report is a descriptive one
with the power limit stated, not a significance test the data cannot support.

A compositional reading of the same preparation stands on its own regardless of power:
whether the two Tablets’ cadence chains read as connected thoughts, relative to matched
rhymed prose, is reportable as an observation about composition. It would not, by itself,
show a second text, deliberate design, novelty of idea or wording, or religious authority —
each of those is a separate claim.

## What `proof.py` does, and does not do

The supplied runner calls:

```sh
python3 -B proof.py RAW OUT
```

`proof.py` uses only the Python 3.9 standard library, opens no network or subprocess, imports
nothing from outside this study, and reads only from `RAW`. It writes only inside `OUT`.

It (1) locates Tablets **A** and **B** in `RAW` by a tolerant, replayed normalisation of the
two quoted incipits and reports the matches, refusing to guess when the match is not unique;
(2) applies the frozen rule to build the masked packet — CAND, PERM, INTACT and INTACT-PERM
cards in a deterministic seeded order — writing the cards and, separately, a withheld key;
(3) reports achievable `N`, matched-pool size, per-arm residual length, input digests; and
(4) computes the exact power and sensitivity tables and a plain verdict on adequacy.

`proof.py` does **not** read, score, translate, or decide whether any card is a sustained
thought. Those are human and separate-model judgments made later on the masked packet, scored
by a separate grader against the withheld key, exactly as in the archived studies. The script
makes no statement about data it cannot see; each stage is guarded so that a missing or
unexpected input is reported rather than guessed around, and the power tables — which need no
corpus — are always produced.

## Outputs in `OUT`

* `summary.json` — located Tablets, per-arm counts, achievable `N` by `w`, matched-pool size,
  per-arm mean character length, seed, input SHA-256 digests, and the adequacy verdict.
* `cards.tsv` — the masked packet: `card_id`, stage, and the original-script window, in
  shuffled order, with no arm or source.
* `KEY.tsv` — withheld: `card_id` to arm, pair link, stage and source coordinates.
* `power.json` — the sign-test power grid, minimum `N` for 80% power, and the sensitivity-gate
  operating characteristics.

## Limits

Linguistic coherence, if found, leaves deliberate encoding, origin, novelty of idea,
interpretation and religious authority all open, and these are recorded separately.
Shared-training errors across AI readers, word-division and register uncertainty in the
source, and the test’s known preference for matchable non-repeated prose remain as
qualifications. A confirmation requires a fresh fixed draw and new readers.
