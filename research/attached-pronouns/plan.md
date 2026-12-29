# Does the attached pronoun mark where an independent fragment begins and which way it reads?

A single pre-registered rule for extracting original-script fragments from
Bahá'u'lláh, with the Báb's writings used only as the lead that motivated it.
This plan is frozen before any run. It names one rule, one set of controls, and
one way candidates reach readers. It makes no claim about what the run will find;
I cannot run code here, so nothing below should be read as a result.

Read `READING.md` first. This plan follows its three headings for what to record
before reading.

## 1 · Where and why

### The lead (motivation, not evidence)

Three study notes converge on one narrow fact and one repeated failure.

* **The fact.** Grammatical person is a cue the authors actually use. In the
  firstness/lastness prayers the four attributes all carry the second-person
  suffix ـك ("Thy"); when the comparison swaps in "His" for "Thy" the set of
  matches changes and the assigned pairing still scores zero
  (`README.md`, the 12,022-work table). Elsewhere in the register direct
  address predicts a single following pronoun or initial (Series 197, 212, 218).
  So the *person* carried by an attached pronoun is a real, machine-detectable
  signal, not an invention of the reader.
* **The failure.** Every attempt to turn a change of speaker into a *direction*
  — a reversal or an exchange — has failed to carry to new material. The ه/و
  assignment for inward/outward held once and the proposed later exchange failed
  (Series 149). "The address of the speaker does not supply a reliable switch"
  (Series 188). The Báb's paired-change rule "missed all fourteen direct trials
  after قد" (Series 219). The Báb's own reversal instruction فاجعل الأوّل الآخر
  reverses a known list locally but yielded "no general direction rule or
  additional sentence" (`letters.md`).

The lead I take from this is deliberately modest: person marks *which words
belong together* and *where one speaker's span ends*, but there is no evidence
that a speaker change tells a reader to reverse. The only direction cues with
positive support in the notes are **lexical** (the word ثم before a verb pair,
Series 146; the explicit instruction فاجعل الأوّل الآخر), not grammatical person.
I therefore refuse to build a reversal into the rule. Direction is left as an
empirical question and tested, not assumed. This is the sense in which the
procedure does not rely on symmetry.

### Material already examined, and what is reserved

The notes were designed around specific works. These are **excluded by catalogue
family** from the candidate pool so the frozen rule is tested on unused material:

`BB00005, BH00181, BB00485, BB00038, BB00055, BB00247` (and the St. Petersburg /
Ocean-of-Lights items cited in the notes, which are of the Báb's panel and are
excluded automatically because candidates are drawn only from Bahá'u'lláh).

Candidates are drawn only from the Bahá'u'lláh panel (`panel == BH`). The Báb
(`BB`) and `AbdulBahá (`AB`) panels are never a source of candidates; `BB`/`AB`
contiguous prose is available only as comparison material. Split 4 is held back
as a replication sample and reported separately from splits 0–3.

### Novelty check against the map

| Near neighbour | What it did | Why this rule is not that |
|---|---|---|
| 110 acrostics; 136 final letters | select by a word's *initial/final letter* | this selects by *grammatical person of an attached pronoun*, a different condition |
| 149, 188, 219, 141 | use a speaker/transition as a *reversal or exchange switch* | this adopts **no** switch; direction is tested as a plain forward/reverse control |
| 197, 212, 218 | predict *one* following pronoun or initial from address | this extracts a *multi-word fragment*, not a single next letter |
| 263 isolated words near a quotation edge | positional selection near a literal quotation | selection here is grammatical and corpus-wide, not tied to a quotation boundary |
| 275, 280, 282, 283 | non-contiguous readings by number steps or inserted words | selection here is by person, not by arithmetic distance or structural slot |

No register series selects a reading by attached-pronoun person. The selection
condition is new. The direction comparison (forward vs. reverse of the same
words) is ordinary and is used only as a control, as `READING.md` recommends.

I checked the map and did not find this procedure. If a reviewer locates it, the
rule should be withdrawn as derivative.

## 2 · The frozen rule

### Units and spelling

* **Token** = one written token as given in `forms.tsv` (original script, marks
  preserved). The searchable form is the matching `normalized_word` from
  `forms-index.tsv`. Written and searchable forms share one position
  (`READING.md`). Person is detected on the normalized form; cards show the
  written form.
* **Person tag of a token.** Computed by a fixed suffix test on the normalized
  form, by language. A token gets at most one tag; longer suffixes are tested
  before shorter ones. The stem left after removing the suffix must be ≥ 2
  letters. A short fixed stop-list is never tagged.

  *Arabic (`lang == ar`), primary run:*

  | Person | Suffixes (normalized, longest first) |
  |---|---|
  | 1 (speaker) | نا، ني، ي |
  | 2 (addressed) | كما، كم، كن، ك |
  | 3 (referent) | هما، هم، هن، ها، ه |

  Stop-list never tagged: `الله، هذا، هذه، هؤلاء، التي، الذي، هو، هي، في، علي، الي`.

  *Persian (`lang == fa`), exploratory run, reported separately:* only the
  unambiguous plural clitics `مان، تان، شان` (person 1/2/3 respectively). The
  singular Persian clitics م/ت/ش collide with verb and plural endings and are
  excluded. `lang == -` records are excluded entirely.

  This tagger is a **crude proxy**, not a parse. Final ه collides with tāʾ
  marbūṭa; final ي with the nisba and sound plural; نا with the verbal "we".
  Mis-tags are expected and are the reason for (a) the alternative-suffix control
  below and (b) handing the final judgment to blind readers. Before excluding a
  surprising form a reader should follow `READING.md` and check the author's use
  elsewhere.

### Boundaries, start, stop, gaps, repetitions, ties

* Work **within one paragraph** (paragraph boundaries from `records.tsv` cumulative
  endings). A fragment never crosses a paragraph boundary.
* Walk the paragraph left to right. Keep only tagged tokens, in order, ignoring
  untagged tokens between them. This produces a subsequence; the fragment is
  **non-contiguous** by construction (untagged words are skipped), so it is a
  genuine independent reading rather than a copy of the running prose.
* A **change of speaker** is a point where two consecutive *tagged* tokens carry
  different person tags. A maximal run of tagged tokens that share one person,
  bounded on both sides by a change of speaker or by the paragraph edge, is a
  **person-run**.
* A person-run **qualifies as a candidate core** when: its tagged-token count is
  in `[4, 9]`; and its span (last minus first token index, inclusive) is at least
  `ceil(1.5 × count)`, i.e. it actually skips words rather than naming adjacent
  ones; and no single normalized word fills more than half the run (so a refrain
  repeating one clitic word cannot by itself make a run).
* **Repetitions** inside a run are kept in place. **Direction** of the delivered
  core is the paragraph's own left-to-right order; no reordering is applied by the
  rule itself. The forward/reverse/person-ordered variants below are controls and
  arms, not part of selection.
* **Ties and caps.** If more cores qualify than the cap, order them by the stable
  key `blake2b(pin|paragraph|first-index|count)` (hex, ascending) and take the
  first, with at most 2 cores per catalogue family. Target `N = 28` cores, floor
  24, ceiling 40. If fewer than 24 qualify, proceed and record the shortfall; do
  not relax the thresholds.

### Routes counted

The rule is one route: *person-run, forward, Arabic.* Everything else is a
control or an arm and is counted explicitly in `summary.json`:

* **Direction arms (the task's question).** For each core we also form its
  *reverse* and the two *person-priority* orders `1→2→3` and `3→2→1` (used only
  when a packaged cross-boundary pair is built; see below). Each arm's mechanical
  score is recorded. Only *forward* and *reverse* are put before blind readers,
  to keep the packet legible; the two person-priority orders are scored
  mechanically and counted as routes but not carded. Counting all four arms is
  the denominator for any later claim about direction.
* **Cross-boundary option.** Because the task asks specifically about a *change
  of speaker*, for each change-of-speaker point between two qualifying runs we
  also record the pair as a single coordinate set; its arms are the four orders
  above. This is the only place a speaker change is used to *join* text, and it
  is tested, never assumed.

### Controls (same access, same size)

For every candidate core, matched one-for-one and scored identically:

1. **Same-word reverse** — the core's tokens in reverse order.
2. **Same-word permutations** — 3 seeded shuffles of the core's tokens.
3. **Matched prose** — a contiguous window of the same length, same panel and
   language, from a different Bahá'u'lláh record (drawn by seeded reservoir).
   Contiguous prose should score near the top on any corpus-bigram measure; it is
   the hard baseline.
4. **Alternative-suffix selection** — a subsequence from the *same paragraph*,
   same length, selected by a frequency-matched **non-pronoun final-letter class**
   (a letter of comparable corpus frequency to the chosen person's clitics but not
   in any person table). This "retains the same pieces of words" (cf. Series 69)
   so a win cannot come from vocabulary alone.

All controls and arms are drawn with one fixed seed recorded in `summary.json`.

### Example on unrelated material (illustration only, not evidence)

Schematic paragraph, tags in brackets, `·` an untagged word:

`· A[2] · · B[2] · C[2] · · D[2] · E[3] · F[3] · · G[3] · H[3]`

Two person-runs: `A B C D` (person 2, span 1→10, count 4, skips words → qualifies)
and `E F G H` (person 3). The change of speaker is between `D` and `E`. The
delivered forward core for the first run is `A B C D`; its reverse control is
`D C B A`; the cross-boundary pair is `A B C D | E F G H` with person-priority
arms `2-then-3` and `3-then-2`. No Arabic is asserted here; this only shows the
mechanics on invented tokens.

## 3 · What would convince us

* **How much must make sense.** A core is a *fragment*; it may open or close mid
  sentence. A reader must account for the words *inside* it and for the joins
  between skipped positions, per `READING.md`. Report every unparsed word.
* **The direction question, stated as a test.** For each core, record whether the
  *forward* order outscores its *reverse* and its *permutation mean* on the
  mechanical screen, and — the real instrument — whether independent blind readers
  prefer the forward order. Pre-registered bar for calling direction a *lead*
  (not a result): forward strictly beats both reverse and permutation-mean on the
  screen for ≥ 70% of cores **and** a majority of blind readers independently
  read the forward order as more connected. Anything less is reported as null,
  which — given Series 149/188/219 — is the expected outcome.
* **Mechanical screen is weak by design.** The screen is the attested-bigram rate
  (fraction of adjacent normalized pairs seen anywhere in the same-language
  corpus) plus a smoothed log-probability, computed identically for cores and all
  controls, with the same denominator. Non-contiguous cores will usually score
  near zero on both orders; that is informative, not a defect. The screen cannot
  establish meaning. Separate machine screening, AI readings and human judgment
  (`READING.md`).
* **Continuation.** For each core the next 8 written tokens after its last
  selected position (in record order, within the record) are withheld in a
  separate file, never shown with the opening packet. The continuation may say
  something unexpected; the rule is applied to it without revision only after the
  blind readings are in.
* **How candidates reach readers.** A shuffled, numbered packet of original-script
  cards with no sources, no keys, no expected subjects and no scores. Cores and
  all controls are mixed together. Readers familiar with the register work
  separately, give a literal reading, mark unresolved words, and say if they
  recognise a quotation, before any unmasking.
* **What would count against the method.** Forward order no better than reverse or
  than permutations; cores no more readable than the alternative-suffix control;
  cores losing to matched prose with no independent signal of their own; readers
  recognising the cores as ordinary invocations or lists (`READING.md`'s middle
  rows) rather than connected clauses; failure to recover planted fragments if any
  are added later. Any of these closes the lead.

## Feasibility and outputs

Offline Python 3.9 standard library only; no network, no subprocess, no imports
from outside this study. Two streaming passes over `records.tsv` (selection, then
counting only the pairs that appear in cores and controls) and one targeted pass
over `forms.tsv` for the written tokens of the few records involved. Memory is
bounded by the number of distinct normalized words and by the small set of cards.

`test.py` is invoked by the supplied runner as `python3 -B test.py RAW OUT`. It
creates `OUT` fresh and writes exactly:

* `summary.json` — parameters, seed, rule version, denominators (runs found,
  qualifying cores, cores carded, per-arm counts, control counts, shortfalls),
  and the screen's score distributions for cores vs. each control and arm. No
  original text.
* `coordinates.csv` — one row per card: card id, role, source pin, language,
  paragraph, the selected token indices, length. **No text.**
* `key.json` — private. Card id → true role, source, person tag, arm/permutation,
  screen score, and the id of its withheld continuation. The unblinding key.
* `cards.json` — the shuffled, numbered original-script cards: `{card, text}`
  only, delivered order preserved, marks intact, no other field.
* `continuation.json` — the withheld continuations, keyed by a private
  continuation id (not by card number), kept apart from `cards.json`.

Nothing here establishes deliberate encoding, origin, novelty, interpretation or
religious authority. Linguistic coherence, if any is found, would be a lead for
review under the register's criteria and nothing more.
