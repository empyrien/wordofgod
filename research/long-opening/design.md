# Does opening success predict a held-out continuation, more than a matched control?

One prespecified experiment. It takes the [pilot](plan.md)'s rule unchanged and asks the
single question the pilot could not answer with twelve pairs: when the first **12**
cumulative-advance selections read as connected language, do the **next 6** (words 13–18)
continue that language more often for the real rule (**O**) than for a control that shares
the same destination, the same step sizes and the same selection procedure? A further
suffix (words 19–24) and a disjoint batch of fresh pairs are held back untouched for
replication. The design permits a null or inconclusive result as readily as a positive one.

This file is the frozen plan. `continuation.py` prepares the materials and the supply
counts; it states no reading and opens no judgement. The reading is done afterward by blind
readers against the prespecified analysis below.

> **Script name.** The folder already contains the pilot's `study.py`, which must not be
> changed. The new runnable script is therefore `continuation.py`; the supplied runner
> should be pointed at it: `python3 -B continuation.py RAW OUT`. Nothing else differs from
> the requested invocation.

## 1. Source and motivation

* **Passages.** The Báb (`BB`) and Bahá'u'lláh (`BH`) panels of this inventory; long prose
  records (≥ 1000 normalized tokens); the Aqdas family `BH00001` excluded from both roles
  because it was heavily studied elsewhere ([wide.md](wide.md)).
* **Why this operation.** [READING.md](READING.md) asks that a candidate be chosen on an
  opening and then confirmed on a *reserved continuation* applied without revision. The
  pilot ([plan.md](plan.md)) fixed the rule and reserved words 13–18 and 19–24 for exactly
  this. The [funnel](funnel.json) shows 156,517 ordered pairs reach word 18; twelve were
  displayed. With twelve pairs a continuation effect of any plausible size is undetectable.
* **Prior expectation (not a prediction built into the test).** The whole-book attempts in
  [wide.md](wide.md) found that even the best opening "came largely from a familiar
  invocation" and "the words after it broke down." The honest prior is therefore a null.
  The experiment is designed so that outcome is reportable, not a failure of the instrument.
* **Exposure.** The pilot's coordinator saw one row of its key and the first display row.
  This experiment draws a fresh, prespecified sample by digest; its selection does not
  depend on the pilot's twelve pairs, and its words are not inspected before reading.

## 2. The frozen rule (unchanged from the pilot)

* **Unit of inference.** One ordered pair of long works *(S, D)* with **different catalogue
  families**, both in `BB` or `BH`, Aqdas excluded.
* **Instructions.** The steps are the full written abjad values of the consecutive words of
  *S* **from its first word**, read from the cached `forms-index.tsv` values and never
  recomputed. A non-positive value stops the run.
* **Reading.** Count straight through the whole of *D* from a zero before its first word;
  after step *k* the running total is the position of the *k*-th selected word. Paragraph
  boundaries inside *D* never reset the count, and there is **no wrap-around**: a step that
  would pass the end of *D* simply fails to land, and the pair does not reach that length.
  Positions are strictly increasing, so selections never collide. **No paragraph is surveyed
  for a readable window**; the rule is deterministic and offers no route to choose.
* **Segments.** Opening = selected words 1–12. Held-out continuation = words 13–18. Reserved
  far suffix = words 19–24 (where *D* is long enough). A pair is used only if it reaches
  word 18.
* **Spelling and order.** Selections are shown in their delivered order in the original
  script with hamzas and marks preserved, as quotations. **Nothing is reordered or wrapped
  after selection.** Folding is used only to classify words, never for display or values.

## 3. The matched supply, and selection without best-of-many

The pilot's weakness is dependence: 156,517 pairs rest on ~1,029 works in far fewer
families, two of which dominate. This design removes that dependence before any reading.

* **Ordinary prose only.** A source qualifies only if its opening twelve words are *lexical*
  under the pilot's rough rule (≥ 6 content words, ≤ 2 lone letters, no symbols). This keeps
  the source side to ordinary language rather than alphabets, lone particles or bare
  formulae — the population the paragraph ceiling excluded ([short-reach-plan.md](short-reach-plan.md)).
* **Distinct instruction sequences (repeated quotes).** Sources are de-duplicated by their
  first-18 **step-value tuple**, so two families that open with the same invocation (and so
  carry the identical instruction sequence) cannot both enter. The script reports how many
  distinct sequences exist and the largest number of families sharing one — the direct
  repeated-quote diagnostic on the instruction side.
* **One family per role, families disjoint across pairs.** Every displayed pair uses a
  source family and a destination family that appear in **no other pair, in either role**.
  The displayed pairs are therefore mutually independent at the family level. A consequence
  used below: any set of passing pairs is automatically spread over that many distinct
  families, so a positive result cannot be one repeated work counted many times.
* **Selection by digest (no best-of-many).** Source families, their representative work, and
  each destination are fixed by SHA-256 digest, never by how the selection reads, its
  subject or any score. The sample size is fixed in advance (§6). Within a pair the rule is
  deterministic, so there is no window, route or spelling to optimise. The script records
  the full denominator (the matched supply of independent prose pairs) alongside the few
  that are drawn.

The script reports the **matched supply**: distinct eligible source families, distinct
destination families, distinct instruction sequences, and the independent pairs obtainable.
If that supply is itself small, that is a finding about the rule, recorded in §7.

## 4. The arms: what is matched, what is tested

Every arm reads its words from the **same destination *D***, so vocabulary, genre and
function-word density are held constant (addressing "controls exactly matched to target"
and "ordinary language and function words"). Three arms are read; each has an opening, a
continuation and, where *D* allows, a far suffix, so the two-stage reading applies to all.

| Arm | What it is | Matched to O on | What it isolates |
|---|---|---|---|
| **O** | the real selections under the rule | — | the test |
| **R** | the **same 18 (or 24) step values**, order permuted by digest | destination, step multiset, total span, count, function-word exposure | whether the cumulative **order** of advances carries the continuation |
| **P** | a contiguous real excerpt of *D* of the same length, start by digest | destination, length | sensitivity: ordinary prose should read and continue |

**R is the primary matched control.** It shares *D* and O's exact gap sizes, differing only
in their cumulative order; because a sum is order-free, R's final selected word coincides
with O's, which makes the continuation contrast, if anything, conservative. The pilot's
word-shuffle arm is dropped because shuffling 1–18 mixes the held-out continuation into the
opening and so cannot support a two-stage holdout; it is available as a secondary control if
wanted. **Source-position dependence** (the risk that the first word is special or
formulaic) is handled on the supply side by the lexical restriction and the step-tuple
de-duplication, and on the reading side by R, which breaks the cumulative sequence while
keeping its parts; a shifted-start arm is noted as an extension but is not part of the
primary, to protect power and the reading budget.

The script reports, per arm, the content/particle/letter/symbol counts of the selected
words and the number of distinct tokens, so that (a) O and R can be checked to carry similar
function-word profiles, and (b) an arm built from a few repeated tokens is visible before
reading.

## 5. Two-stage blind reading

Readers never see the key (`arms.csv`), the arm labels, the sources, the panels, scores or
any expected subject. Cards carry only a `card_id` and words, shuffled across the whole deck
by digest. Independent readers familiar with the register (blind AI readers as in
[wide.md](wide.md), with a human-audited subset) work separately, two per card.

* **Stage A — opening (words 1–12 only).** The continuation is physically absent from the
  Stage A file. For each card record the longest connected run ending at word 12, the
  assertion, any recognised quotation, and notes. *Opening success* = both readers mark a
  connected fragment of **≥ 8 consecutive words ending at word 12** and agree on the
  assertion (the pilot's acceptance rule, [read-plan.md](read-plan.md)).
* **Stage B — continuation (words 1–18).** Opened only after every Stage A answer is
  recorded and locked. Words 13–18 were genuinely unseen in Stage A. Different readers
  judge, for each card, the length (0–6) of the connected continuation through the new
  words and whether a single thought carries across. A preserved or skipped word may **not**
  be traded for a guessed synonym. *Continuation success* = both readers agree a thought
  continues through all six new words.
* A *full pass* = opening success **and** continuation success on the same card.

## 6. Prespecified analysis

Fixed before any card is opened. Sample: the **primary batch** of up to **24** independent
family-pairs (the script uses all available if fewer; §7). Each pair contributes a paired
observation because its O and R arms read from the **same destination**.

**Primary test (one test only).** Exact **McNemar** on the full-pass outcome, O vs R, over
the primary batch. Let n₁₀ = pairs with O full-pass and R not, n₀₁ = R full-pass and O not.
Under the null that the rule is an artifact, each discordant pair is an even coin, so the
two-sided p-value is the exact binomial tail of n₁₀ out of n₁₀+n₀₁ at ½. This is the literal
form of the question — "does success on the first 12 predict a genuine connection at the
following 6, beyond the matched control" — because a full pass is opening success *followed
by* continuation success, and R applies the same selection and reading.

**Calibration (gate).** Among the P arms, the fraction achieving a full pass. If fewer than
**two-thirds** of P arms full-pass, the instrument cannot read ordinary prose through this
protocol and the result is **inconclusive**, whatever O and R show
([read-plan.md](read-plan.md): "If fewer than eight of twelve prose controls get two clear
readings, flag the instrument").

**Secondary (descriptive, not used for the primary claim).**
1. Conditional continuation rate: among opening-successful arms, the fraction with a
   continuing thought, for O and for R — the direct "prediction" quantity, with Wilson
   intervals.
2. Graded continuation length (0–6): paired Wilcoxon signed-rank, O vs R, across the batch.
3. Opening-success rate, O vs R (whether cumulative order already matters at the opening).
4. O vs P on full pass.

**Replication (only if the primary is positive and the gate passes).** Apply the rule
unchanged to the reserved materials, read blind in the same two-stage way:
(a) the **far suffix** words 19–24 of the O pairs that passed — does the sense continue
further; (b) the **confirmation batch** of up to 12 further independent pairs (disjoint
families, drawn by the same digest rule) — does the primary contrast reproduce out of
sample. These confirm; they cannot rescue a null.

A short reference implementation of the two tests (exact McNemar and Wilcoxon, Python 3.9
standard library) is included at the end of `continuation.py` as a function that an analyst
runs on the filled review files; the preparation run does not call it and emits no result.

## 7. What would convince us, power, and limits

**It would count for a lead** if: the calibration gate passes; the exact McNemar p is small
(two-sided, single test); the passing O pairs are not flagged as recognised quotations and
do not rest on a few repeated tokens (`arms.csv` profiles); and both the far suffix and the
confirmation batch reproduce the direction. Because pairs are family-independent, several
passes already mean several distinct families.

**It would not support authorship or encoding.** A single fluent fragment, a recovered
formula read out of order, or agreement on a topic without agreement on the relations
between words, is not enough. Linguistic coherence, even if found, leaves intent, novelty
and authority open ([READING.md](READING.md)).

**Any answer is allowed.** Equal full-pass rates for O and R (symmetric discordants) are
reported as no support — the continuation is then a property of landing in prose, not of the
rule. A failed gate is reported as inconclusive.

**Power and its ceiling.** The paired McNemar's power rests on the number of *discordant*
pairs, which is bounded by how often openings read as connected at all — expected to be low
(§1). The script reports the matched supply so the achievable sample size is known in
advance. With 24 independent pairs this design cannot detect a weak continuation effect; it
can detect a strong one (e.g., several O passes with no matching R pass gives a small exact
p). If the independent prose supply is itself small (few distinct families or few distinct
instruction sequences), the experiment is **underpowered by construction**; the script flags
this in `funnel.json` (`power_warning`), and in that case the honest reading of the run is a
limits statement, not a null about meaning.

**Other limits.** Paragraphs, word divisions and separate letters are editorial; another
edition could move a selection or a length. Cross-panel pairs (Báb ↔ Bahá'u'lláh) test a
different claim than within-author pairs; the script records the split and the primary pools
both as prespecified. R necessarily shares O's final selected word; this is noted and is
conservative. The far suffix exists only for destinations long enough to reach word 24.

## 8. Evidence versus analogy

* **Evidence:** the supply counts; the exact selections, controls and positions; the blind
  readings; the prespecified tests on them.
* **Analogy only:** that a work's first word is a natural, unchosen start; the labels
  "lexical", "content" and "particle", which describe the kinds of words present, not whether
  a run is a sentence; the expectation that the result will be null.

## 9. Files

Run `python3 -B continuation.py RAW OUT` with a fresh `OUT`. Existing files are never
overwritten; the run is Python 3.9 standard library only, with no network, subprocess or
outside import. Everything in `OUT` is free of source text except the `OUT/private/` cards.

| File | Contents |
|---|---|
| `funnel.json` | parameters, self-checks, the matched-supply funnel, step-sequence de-duplication, selection summary, `power_warning`, pilot reference numbers |
| `works.csv` | one text-free row per long work: identity, opening sums, lexical flag, reach |
| `pairs.csv` | one text-free row per selected pair: identities, batch, panels, reach, step sums, shared-sequence flag |
| `arms.csv` | the masking key: `card_id`, batch, item, arm kind, length, positions, per-arm word-class profile, distinct-token count |
| `private/review_open.tsv` | **source text.** Stage A cards (words 1–12), blank reviewer columns |
| `private/review_cont.tsv` | **source text.** Stage B cards (words 1–18), blank reviewer columns |
| `private/reserved_far.tsv` | **source text.** Reserved far suffix (words 1–24) for the primary batch |
| `private/reserved_confirm_open.tsv`, `private/reserved_confirm_cont.tsv` | **source text.** The held-out confirmation batch |

Cards carry only `card_id` and words; the map from `card_id` to arm and pair lives only in
`arms.csv`, which readers open after Stage B is locked. The private cards are justified: the
blind reading is the experiment, and holding words 13–18, 19–24 and the confirmation batch in
separate files is how the continuation stays genuinely unexamined.
