# Can phrases drawn from different works form a connected passage?

Claude Code proposed this exploratory test. The [9,257 openings](../unbroken-steps/plan.md) overwhelmingly consist of isolated words. Those steps leave little room for an Arabic construct phrase or a Persian compound verb to survive as written. Here the units are short, intact phrases. An intelligible outcome must link the phrases across new boundaries. No score for internal fluency suffices.

Related studies include [refrain endings](../refrain-endings/README.md), [added words](../extra-words/README.md) and [shared wording](../shared-speech/). We have seen material in this collection before. Novelty below means a boundary unattested by a specified search of this corpus. Even a new pair of words can express something familiar. The controls estimate how often the selection itself makes a grammatical connection easy.

Run the fixed generator with **python3 -B test.py RAW OUT**. All judgments follow generation.

## 3. Hypothesis, unit, and what would count as recovery

* **Unit of inference:** the *seam* — the join between two adjacent intact chunks drawn from
  different records. A candidate of `m` chunks has `m-1` internal seams.
* **Novelty is built in, not judged after the fact.** Every seam in a candidate is required to
  be an **unattested** `2k`-gram: the concatenation of its two chunks occurs verbatim nowhere in
  the main-record corpus (§5). A reader who finds such a seam connected is reading language that
  the specified reference does not contain as a normalized eight-word span. This checks split 2 only at generation. This operationalises "genuinely novel language that can pass multiple
  internal joins."
* **Recovery (a lead):** a candidate whose *multiple* seams are read as grammatically connected
  by independent readers, above the matched controls, whose sense **continues** into a withheld
  extension, and which no reader recognises as an existing quotation.
* **Keep idea-novelty and wording-novelty separate** (`READING.md`): a connected seam shows the
  *wording* is novel (unattested join); whether the *thought* is new is recorded separately by
  the readers. Neither bears on authorship or authority.
* **Topic is not connection.** Readers must agree on grammatical dependencies across a seam, not
  on a shared subject; agreement on topic alone counts against, not for, a lead
  (`map.md`, `READING.md`).

## 4. The chunk/word contrast made operational

A candidate is `m` intact chunks of `k` written words each, concatenated in a **fixed**
digest-given order, from `m` **distinct** main records in one language. Readers see the
`m·k`-word original-script string and nothing else. Each chunk is a genuine consecutive run. Its edges can interrupt a construction or leave it without its governing word. Inspect the interior as well as the seams. The whole
design asks one question the single-word apparatus cannot: *do intact phrases from unrelated
places join into connected language at a rate above chance?*

Defaults (all are named constants in `test.py`, documented and tunable):
`k = 4`, `m = 4` (16 words, 3 internal seams), continuation `= 2` chunks (words 17–24, two
further seams), `SPLIT = 2`, target candidates `N_CAND = 32` (clamped to 24–40).

## 5. Exact, hand-free generation

All choices are deterministic functions of the input files and a fixed `SALT`; no candidate is
chosen, ordered, or kept because it reads well. There is no search for good joins and no target
sentence anywhere in the procedure.

**Corpus and eligibility (limits documented in `summary.json`).**
* Main records only: `pin == family` (per instruction). Records where the two files disagree on
  `split`/`lang`, or that are malformed, are dropped and counted (addresses `audit.md` finding 3).
* Candidates and controls are **drawn only from `split = SPLIT`** main records, to stay
  independent of the earlier reading experiment on `split 4` ("shared works are not
  independent") and of the ranker's `split 0` training. The reviewer should confirm family-level
  disjointness from any earlier reader exposure.
* Each eligible record is used in **at most one** item, and a candidate's chunks come from
  distinct records, so no two items and no two chunks of a candidate share a work.
* A token is **unknown** if its id is absent from `forms-index.tsv`; any window containing an
  unknown token is ineligible (addresses `audit.md` finding 4). Word counts in `forms.tsv` are
  checked against the cumulative endings in `records.tsv`; a record with any paragraph mismatch
  is dropped (addresses `audit.md` finding 5).

**Attestation / novelty corpus.** `k`-gram occurrence counts and the set of all `2k`-gram
"fingerprints" are built from within paragraphs only (a chunk cannot cross a paragraph), per
language. By default (`ATTEST_ALL_SPLITS = False`) this corpus is the drawn split itself: a few
hundred works, enough that an absent `2k`-gram is a strong novelty signal, and it keeps both
memory and independence clean. A chunk is eligible only if its exact `k`-gram occurs at most
`T_RARE = 3` times in that corpus, so stock formulae are excluded; a seam is admissible only if
its `2k`-gram fingerprint is **absent** from it (unattested). Setting the switch to `True` widens
the check to all main records (all splits) at higher memory cost. Either way, a corpus-wide and
cross-edition re-check against the full 8.26-million-token text is a cheap, required follow-up on
any lead (the handful of passes), per `READING.md`. Fingerprints are 64-bit `blake2b` digests of
the id-tuple; collisions are astronomically unlikely at this scale but are a stated caveat.

**Candidate assembly.** Eligible records are placed in a fixed digest order. Walking that order,
each disjoint run of `m` records with an eligible rare chunk, whose `m-1` seams in that order are
all unattested, becomes a candidate — in the order the walk produced, never reordered for
coherence. A following run of `continuation` records with unattested bridge seams is attached as
the withheld extension when available (flagged otherwise). If a run's candidate seams are
attested the run slides by one record; this guarantees progress without optimisation. Assembly
stops at `N_CAND` or when records run out; a shortfall below 24 is reported and the run is
flagged **underpowered** rather than padded (the honesty of series 99, 115, 133).

**Matched comparison arms** (one reader task, intermixed and blinded; equal opportunity):
1. `cento` — the candidate. `m-1` unattested seams.
2. `reorder` — the same `m` chunks in a fixed reversed order (a derangement for `m = 4`). Tests
   whether *this* order matters or any order of the same chunks reads as well — the analogue of
   the `fixed`/`steps` permutation controls, and the guard against "the nicest permutation."
3. `scramble` — the candidate's `m·k` words shuffled individually by digest. Breaks every chunk;
   the analogue of `words`/`mixed`.
4. `prose` — a real contiguous `m·k`-word run from one record (zero seams). The sensitivity
   anchor: if readers fail these, the instrument is too weak and no null is interpretable.
5. `graft` — an intact `(m-1)k`-word run with its last chunk replaced by a cross-source graft,
   one unattested seam (the analogue of the `tail` diagnostic). Calibrates detection of a single
   seam break.

Targets `N_PROSE = N_TAIL = 16`; totals and per-language balance are reported, not forced.

## 6. Blind reading (feasible reader count)

Cards are collapsed (identical strings merge, carrying all roles), given opaque numbers after a
digest shuffle, and spread over language-pure decks of 8; a candidate and its `reorder` and
`scramble` go to **different** decks (`second-plan.md`). The default packet is ~128 cards in 16
decks. First screen: **two independent readers per deck** (~32 readings), given only the
original-script quotations and the task below — a feasible load comparable to the prior studies.
Continuation readings are done only for candidates that pass the first screen, with fresh readers.

Task per card (Y / U / N, mirroring `roles.csv` for comparability):
* Give a literal reading. Mark the longest connected stretch and list every position where the
  sense breaks. Mark **Y** if a connected reading covers all internal seams, **U** if exactly one
  internal connection is uncertain, **N** otherwise.
* Name the grammatical dependencies across each seam (what governs what). Agreement on topic
  alone is not agreement on a join.
* State whether the string is, or quotes, something already known. Never repair, reorder, or
  delete a word to make it read; report the awkward parts.

## 7. What counts, and how to read a result

* **Pass (first screen):** both readers give **Y**, with agreeing dependencies across at least
  two seams — a connected reading over *multiple* novel joins.
* **Lead:** a pass that also beats its own `reorder` and `scramble` (paired win fractions, ties
  as one half; `scope.md`), whose sense continues across the bridge into the withheld chunks
  under two fresh readers, and that no reader recognises as existing text.
* **Comparisons answer a bounded question.** The arms compare arrangements of the same material
  under one reading task; they do not estimate the probability that a sentence was intended. Shared
  decks, readers, and digest seed mean the candidates are not independent trials — report raw and
  paired counts with ties, by language and record.
* **Sensitivity gate.** If readers do not reliably mark the single seam in `graft`, or accept
  `scramble` as often as `cento`, the screen is too weak and no conclusion about chunk readings
  can be drawn (the lesson of series 169, 39, 53).

| Outcome | What it supports |
|---|---|
| `cento` passes no better than `scramble`/`reorder`, `prose`/`graft` behave as expected | No chunk-level reading recovered; the blind spot is closed for this split with a working instrument. |
| A `cento` passes multiple seams above controls, continuation fails | A novel connected fragment; record it, its seams, its chunk sources, and where it stops. No claim of a sustained reading. |
| A `cento` passes and the sense continues across the bridge | Provisional evidence of a sustained chunk-level reading for stricter review. Origin, intent, novelty of the *idea*, and authority remain separate, open questions. |

Register the result either way; a clean null is a finding (`scope.md`, `README.md`).

## 8. Outputs (`OUT`, created fresh by `test.py`)

* `summary.json` — parameters, `SALT`, input-file sha256s, eligibility and drop counts, unknown
  and count-mismatch tallies, per-arm and per-language totals, seam-attestation skips, the
  underpowered flag, and a settings fingerprint. No per-card roles.
* `coordinates.tsv` — for every chunk of every item, the geometry `(internal_id, slot, pin,
  panel, lang, paragraph, start_word, length, kgram_count)`. **No words.** Lets the reviewer
  reproduce exactly which sealed-corpus positions were used without leaking text.
* `key.json` — the private unblinding map: opaque card number → internal id, arm, deck, language,
  seam positions, source pins per slot, and the linked continuation id. Kept from readers.
* `cards.tsv` — the reader packet: `deck`, opaque `card`, `lang`, and the original-script text
  (written forms with their marks, one space between words). Shuffled; roles, sources, and scores
  absent.
* `withheld.json` — the continuation chunks (words 17–24) and their coordinates, **separate** from
  `cards.tsv` so the extension is never in the first-screen packet (addresses `audit.md`
  finding 2). Revealed only for candidates that pass.

## 9. Limits

* The code builds the packet; it does not and cannot judge language. Readings, paired fractions,
  and any lead come afterward, by the people and models in §6.
* Results are specific to the cited edition, the chosen `split`, `k`, `m`, and the rarity and
  attestation thresholds. Chunk boundaries at arbitrary interior positions give ragged edges; a
  pre-registered refinement is to cut chunks at the corpus's most frequent (function-word)
  boundaries, applied identically to every arm — kept out of the base test for transparency.
* Cross-author seams would be more striking but confound grammar with register; panel is recorded
  per chunk so the reviewer can stratify same-author versus cross-author seams.
* `2k`-gram novelty rests on fingerprint equality; a stated, negligible collision risk remains.
  Edition and word-division sensitivity must be checked on any lead, as everywhere in this corpus.
* Independence from the `split 4` experiment and the `split 0` training is assumed at the split
  level and should be confirmed at the family level before the null or any lead is reported.
