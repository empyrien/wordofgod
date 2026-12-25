# A positive benchmark for one author letter-operation

This protocol describes **one test**. It is written before execution. Nothing here
has been run; all statements about what the script will find are conditional. The
colleague runs `python3 -B study.py RAW OUT` (equivalently `python3 -B test.py RAW
OUT`) in the offline sandbox and reports the outputs.

## 1. Which branch, and why

The brief asks first for an *author-defined* rule where initials or ordering supply
readable language, other than an acrostic of a known name or a numerical pattern,
and to test it against a continuation.

The notes do not warrant such a rule:

* `six.md` documents the one clear author letter-operation in scope — in the Báb's
  *Ṣaḣīfiy-i-Váviyyih* (BB00038), the letter after the cue اسالك across the
  petitions of prayer three spells the six prayer-headings
  فرد · حي · قيوم · حكم · عدل · قدوس in order. But those six names are, in its own
  words, "well documented"; the reading "does not reveal an unknown sentence." It
  recovers a **known** sequence — exactly the acrostic-of-known-names case the
  brief excludes as a target.
* `commentary.md` (BH00132) works letter values carefully yet cautions that
  "treating it as an instruction to shift letters or positions would add an
  assumption," and warns against extending a local warning "into a universal
  statement about all uses of letters."
* `map.md` records that new-language searches over marked or positional letters
  have repeatedly failed or reduced to repeated formulae (series 68, 110, 111, 112,
  113, 279, 280, 282). Series 110: "Repeated formulas explained the strongest
  results when scanning word initials and endings across texts."

So no hint warrants a fresh new-language rule. Per the brief we switch to a
**positive benchmark**: take the operation the authors actually used and measure,
blind, whether it recovers words and order — and what, if anything, that tells us
beyond the notes.

Evidence vs. analogy. The operation and the six-name target are **evidence** from
`six.md`. The hope that the same operation surfaces new language elsewhere is
**analogy**; it is tested here only as a labelled discovery scan with controls, and
the register predicts it will fail.

## 2. The "letter form that carries the choice"

`six.md` line 18 notes the attribute chosen at each petition "is not simply a
paraphrase of its heading" — the author selected, from a large set of possible
divine attributes, one whose **word-initial content letter** fits the name being
spelled. The carrying form is therefore the *initial* letter of the content word
(the letter right after the grammatical cue/prefix). The "set of choices" is the
synonym-rich roster of attributes; the constraint is on their initials. This
motivates reading the **second written letter** of the word after the cue — exactly
the operation reconstructed in `six.md` ("the second letter of the word after each
occurrence of اسالك"). This paragraph is motivation, not a new claim.

## 3. The frozen operation (one rule)

Applied to one paragraph of written tokens (RAW/forms.tsv order):

1. **Cue.** A token is a *cue* when its normalized form equals اسالك (normalization
   in §11). The script also reports the cue count so the colleague can confirm the
   normalization matched the corpus.
2. **Selected word.** The token immediately **after** each cue, if it exists and has
   at least two base letters.
3. **Carried letter.** The **second base letter** of that selected word, with any
   combining marks (hamza, shadda, vowels) kept on that letter.
4. **Run.** All carried letters of a paragraph, in order. A paragraph qualifies as a
   *run* when it has at least `MIN_RUN` cues (default 6; the six-names paragraph has
   ~34/37, so it qualifies with margin).
5. **String.** The ordered carried letters, concatenated. The *raw* string keeps
   every carried letter; the *reduced* string collapses consecutive letters with the
   same base to one (the documented reduction in `six.md`). The **card** shows the
   **raw** string; readers are told they may collapse adjacent repeats, as a
   manuscript reader would. Both forms are recorded.

No per-case choices, no numerical key, no known target is used **to select** runs.
Direction is fixed (reading order within the paragraph). The one documented target
(the six names) is used only for a **reproduction check** (§6), never to choose
which runs enter the packet.

## 4. Materials and eligibility

* Records: `RAW/records.csv`. Use only **main records** where `pin == family`
  (documented limit: non-main records are excluded entirely).
* Panels BB / BH / AB and languages ar / fa are all admitted; the operation is
  mechanical and language-neutral. Panel and language are recorded per card for the
  keeper, not shown to readers.
* **Independence (split 4).** An earlier experiment used split 4, and shared works
  are not independent. The **discovery scan and all controls** are drawn only from
  splits 0–3. The **reproduction check** (locating the known six-names run) scans all
  splits, because confirming a documented result is not a discovery claim; if that
  run lies in split 4 it is labelled accordingly and kept out of the independence
  accounting.
* Related works are not independent (register series 21). The discovery scan keeps at
  most one run per `family`; since only main records are used and `pin == family`,
  this is one run per main record.

Documented limits. The script uses `records.csv`, `forms.tsv` and `forms-index.tsv`.
It does **not** use `records.tsv`; paragraph order within a record is taken from
`forms.tsv` ("ordered by paragraph within record") and sorted by paragraph number.
Blank `forms.tsv` lines and rows with no tokens are ignored. If a cue's normalized
form never matches, the summary will show a zero cue count and the benchmark cannot
run; that is a reported outcome, not a workaround.

## 5. The packet (24–40 cards)

Every card is a single original-script letter-string of comparable length. Readers
cannot tell the type from the form. Types:

| Type | Meaning | Source |
|---|---|---|
| A — genuine | the six-names run, if the reproduction check finds it | BB00038 (any split), labelled |
| B — planted positive | known-readable strings: the six-name sequence and its six names | documented in `six.md`; synthetic, clearly marked |
| D — discovery | other qualifying runs from splits 0–3 | corpus, blind |
| c2 — letter control | a seeded permutation of a content card's own letters | matched negative |
| c3 — window control | the same operation on consecutive ordinary words (no cue selection), length-matched | corpus, matched negative |

Construction. The **content cards** are B (7 cards) + A (0–1) + D (capped). For every
content card the script builds one length-matched **c2** (its letters shuffled) and
one length-matched **c3** (an ordinary consecutive-word window of the same letter
length from splits 0–3). Total = content × 3, padded with extra standalone c3 windows
to reach at least 24 and trimmed (D first) to at most 40. The whole packet is shuffled
with a fixed seed (§11) and numbered. The seven planted positives alone give 21 cards;
reaching 24 relies on the discovery splits supplying ordinary-word windows (expected at
this corpus size). `summary.json` reports the realized total; if it falls below 24 the
data lacked enough windows and that is reported, not patched.

The planted positives (B) guarantee the test contains recoverable positives even if
the genuine run (A) is absent from the data. They are not counted as corpus findings.

## 6. Reproduction check (a documented result, not a discovery)

Independently of selection, the script tests whether any run's **reduced** string
equals the documented six-name sequence فردحيقيومحكمعدلقدوس (normalized). If so, it
records the `pin`/paragraph and marks that run as card type A. This re-derives, inside
this toolchain, the reading reported in `six.md`. Reporting it is honest reproduction;
it is not treated as new language.

## 7. Controls

* **c2 (same letters).** Each content card's own letters, permuted by the seeded RNG.
  Controls for the letter multiset: if order carries nothing, a shuffle reads as well
  as the card.
* **c3 (operation without selection).** The identical "second letter of each word"
  operation applied to consecutive ordinary words, length-matched to a content card.
  Controls for the operation itself: if the *selection* by cue carries nothing, an
  unselected window reads as well.
* **Search size.** The discovery scan's denominator — the number of qualifying runs
  examined in splits 0–3 — is recorded in `summary.json`. Any D card that reads must
  be judged against that denominator and against the c2/c3 distribution, not alone.

## 8. Blind reading

1. Readers familiar with the register receive only `cards.tsv` — numbered
   original-script strings, shuffled, no types, no sources, no scores, no key.
2. Each reader works independently and, per card, records one of: **no reading** /
   **list or familiar formula** / **connected fragment** / **coherent passage**; a
   literal rendering where any reading is claimed; the joins; unresolved letters; and
   whether a known quotation or name is recognized. Readers may collapse adjacent
   repeats and must say when they do.
3. Only after all judgments are filed is `continuation.tsv` released (§9), then
   `key.json` and `coordinates.tsv`.
4. Machine screening (§10), separate AI readings, and human judgment are recorded
   separately, per `READING.md`.

"Recover words and order" is met for a card when independent readers agree it reads as
connected words (or a recognizable name sequence) **and** agree on the relationships
between the letters/words — not merely on a topic.

## 9. Continuation

For every card with a natural continuation (A, D and c3), the script also extracts the
**next** stretch produced by the same rule immediately past the card's span (for runs:
the next up-to-`CONT_LEN` carried letters in the same record; for windows: the next
length-matched window). These are withheld in `continuation.tsv` and released only
after blind judgments. A reading "continues" only if the continuation also reads to the
same readers under the same rule, with no change of rule. Planted/control-shuffle cards
(B, c2) have no natural continuation and are marked as such at release.

For the genuine six-names run, `six.md` indicates the nineteen-letter structure is
complete; the prediction is therefore that its continuation does **not** read. A
continuation that does read would be the surprising, reportable outcome.

## 10. Machine screen (ranking aid only)

Each card string is normalized and tested for tiling into two or more consecutive
pieces, each a normalized word type present in `RAW/forms-index.tsv` (length ≥ 2). The
maximal piece count is recorded. This is used only to rank discovery (D) candidates for
inclusion and to report a distribution; it never gates positives or controls and never
substitutes for reading. Per `READING.md`, a high screen "cannot establish [a reading's]
meaning."

## 11. Reproducibility

* **Seed.** `SEED = 20261224`. All shuffles, window gating and sampling derive from it.
  The seed is written to `summary.json` and `key.json`.
* **Normalization (approximate; documented).** Unicode NFD; drop combining marks
  (category Mn); map أ إ آ ٱ → ا, ى ئ → ي, ؤ → و, ة ۀ → ه; remove tatweel. This is the
  script's own scheme and may differ from the corpus's. The script therefore reports the
  realized cue count and the reproduction result so the colleague can verify the match
  before trusting the packet.
* **Letters.** A "base letter" is a non-combining character; trailing combining marks
  attach to it. The "second letter" is the second base letter, carrying its marks.
* **Offline, stdlib only.** The script imports only the standard library, opens files
  only under `RAW`, writes only under `OUT`, and starts no network or subprocess.

## 12. Outputs (written to a freshly created OUT)

| File | Contents | Release |
|---|---|---|
| `summary.json` | parameters, seed, counts by type, cue total, run count (the discovery denominator), reproduction flag and location, screen distribution, splits used, limits. No card strings. | with results |
| `cards.tsv` | shuffled, numbered original-script strings only | to readers first |
| `continuation.tsv` | numbered withheld continuations | after judgments |
| `coordinates.tsv` | per card: pin, paragraph, token indices, rule parameters — **positions only, no extracted text** | to keeper |
| `key.json` | private: per card type/subtype, source, planted target, screen score, reproduction flag, seed, parameters | to keeper |

## 13. Failure and success criteria (pre-registered)

* **Sensitivity floor.** If blind readers do **not** rate the planted positives (B) —
  and the genuine run (A) if present — as reading more than the c2/c3 controls, the
  pipeline is too weak to support any claim; report and stop. This is the primary
  guard.
* **False-positive rate.** Record how many c2 and c3 controls readers accept as
  reading. A high rate means the operation alone (without authorial selection) produces
  apparent readings; any D result is then uninformative.
* **Discovery.** A D card is a *lead* only if (a) independent readers agree it reads,
  (b) it exceeds the c2/c3 acceptance distribution, and (c) its withheld continuation
  also reads. Pre-registered expectation, from the register: **no** D lead survives all
  three. Finding none is the predicted, informative result. Finding one is a flagged
  lead for replication on reserved material — not a claim.
* **Reproduction.** Success for the documented part is simply that the reduced
  six-names string is re-derived at its expected location; failure (absence) is reported
  plainly, not repaired.

None of these outcomes, on its own, would bear on authorship, intent, novelty, or
religious authority. Linguistic coherence is kept separate from encoding and origin, per
`READING.md`.

## 14. Record (per `READING.md`)

| Field | Entry |
|---|---|
| Source and motivation | Báb, *Ṣaḥīfiy-i-Váviyyih* / BB00038, prayer three, per `six.md`; operation = second letter of the word after اسالك. Motivation: the author's constrained choice of attribute initials. |
| Frozen rule | §3; `study.py`; MIN_RUN, SEED, CONT_LEN, normalization all fixed; unit of inference = one main record (= one family). |
| Output | `cards.tsv` (raw strings), `continuation.tsv`, `coordinates.tsv`; full reproduction from `OUT` + seed. |
| Blind assessment | §8; shuffled packet, independent readers before unmasking, disagreements kept. |
| Comparisons | c2 same-letters permutations, c3 operation-without-selection windows, planted positives, discovery denominator recorded. |
| Follow-up | Reproduction location; any lead replicated on a reserved record/family under the unchanged rule; limits in §4 and §11. |
