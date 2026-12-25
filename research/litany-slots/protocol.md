# What varies inside a repeated formula?

The [reading protocol](../../READING.md) suggests a direct test. A prayer repeats a formula, changing just one word. Read those variable words in the order in which they appear. Do they tell us anything together? The formula may force several nouns or matching verbs. A reading needs a connection beyond belonging to the same grammatical class.

Claude Code proposed this implementation. Compare the earlier [refrain endings](../refrain-endings/README.md), [new words](../extra-words/README.md) and [two halves of prayers](../paired-leaves/README.md). This is an exploratory search of familiar works. Use **python3 -B test.py RAW OUT** before any reading.

## The unit

Use a **two-sided one-word
slot**: a template `L X R` where `L` and `R` are *identical written material*
across many occurrences within one work and `X` is a single token that changes.
The classic carrier is a vocative litany, e.g. a chain `… یا A یا B یا C …`, in
which every name sits between two occurrences of the same particle. Read in
document order, the changing tokens `A, B, C, …` are the *thread* the carrier
intercalates.

The experiment reads that thread and asks whether it is ever a connected
fragment rather than a mere list. Because each `X` sits *inside a longer
formulaic statement*, a coherent thread is exactly "a coherent fragment inside a
longer statement".

### An illustration on unrelated material

Invented, Latin, unrelated to the corpus. Suppose a carrier reads

```
o first ! o rose ! o light ! o sea ! o dawn ! o star ! o gate ! o reed !
```

The frame `o _ !` recurs eight times; the thread is
`first rose light sea dawn star gate reed` — eight nouns, a **list**. Now suppose
instead the carrier were

```
o i ! o turned ! o toward ! o the ! o sea ! o at ! o first ! o dawn !
```

The identical frame now yields `i turned toward the sea at first dawn` — a
**connected fragment**. The method cannot tell these apart by construction; the
whole point of the controls (§7) and the blinded reading (§10) is to separate the
list case from the clause case, and to make sure a clause does not arise by
chance.

## 3. Why this is a single, non-arbitrary direction

* **No step size.** The reading order is document order of the slot; there is no
  interval to choose, reverse or sweep.
* **No offset choice.** The slot is the *single* token between the two fixed
  neighbours. Gap length is fixed at one — the smallest possible — so there is
  no "which position after the formula" parameter. (A one-sided anaphora would
  force a choice of offset; a two-sided slot does not, which is why it is the
  primary model.)
* **No hand-picked formula.** The frame is any `L`/`R` pair that actually recurs;
  `L` and `R` are then extended outward to their *maximal* constant span, which
  is uniquely determined by the text. There is nothing to tune.
* **No arithmetic.** Abjad values are ignored on purpose, to keep the direction
  grounded in literary form rather than number.

The only free thresholds are eligibility counts (how often the frame must
recur, §5); these are fixed in advance here and are not scored over.

## 4. Data and eligibility

Inputs under `RAW/`: `records.csv` (metadata), `records.tsv` (normalised-form id
stream with cumulative paragraph endings), `forms.tsv` (original-script surface
tokens per paragraph), `forms-index.tsv` (id → abjad, normalised word; **not
used** here). Both token indices are 1-based and ordered by paragraph.

* **Candidate works.** Main records only, i.e. `pin == family`. Panels **BH** and
  **BB**. Splits **0,1,2,3** only. An earlier experiment drew on split **4**, so
  those works are not independent of prior work and are excluded from the
  search. Language must be `ar` or `fa`; records marked `-` are skipped because
  the scorer (§6) is language-specific.
* **Scoring corpus.** The language score is learned only from ‘Abdu'l-Bahá
  (**AB**) main records, splits 0–3, which share no work with any BH/BB
  candidate (different author/panel ⇒ different family). This mirrors the house
  practice of scoring with separate ‘Abdu'l-Bahá prose (`paragraphs-plan.md`,
  `twelve.md`).
* **Detection ignores editorial paragraph breaks** when locating a frame,
  because the inventory's paragraph divisions are editorial while the refrain is
  the author's; coordinates nevertheless record the exact paragraph and word of
  every token. Intact "plain" controls are taken *within* a single paragraph.
* **Independence.** At most one candidate is promoted per work, and a frame
  signature (its maximal `L`,`R`) is used at most once across works, so a formula
  shared by related works is not counted repeatedly (cf. `whole-words.md`:
  "Counting these repeated expressions as independent experiments would
  exaggerate the evidence"). Related text-families beyond exact signature matches
  are a residual dependence, noted in §13.

Any record that cannot be parsed, or whose `forms.tsv` paragraph lengths disagree
with `records.tsv`, is dropped and counted in `summary.json`; the script never
guesses at positions it cannot verify.

## 5. The frozen rule

For each candidate work, over its full normalised-id stream:

1. For every interior position, read the triple `(left, slot, right)`. Group all
   positions by the ordered pair `(left, right)`. A group is a **frame**.
2. A frame **qualifies** if it recurs at `k ≥ 8` positions with `≥ 2` distinct
   slot tokens. (`k ≥ 8` guarantees an eight-word opening; see §6.)
3. For a qualifying frame, extend `left` and `right` outward one token at a time
   as long as that token is identical across *all* occurrences. The result is the
   maximal frame; its `(L, R)` is the frame's **signature**.
4. The frame's **thread** is the sequence of slot tokens in document order. The
   **opening** is the first 8 slot tokens. The **continuation** is the next up to
   6 slot tokens. A frame with `k ≥ 14` yields a full six-word continuation
   (Tier A); `8 ≤ k < 14` yields a shorter or empty continuation (Tier B).
5. The work's **candidate** is its qualifying frame with the highest opening
   score (§6). A within-work **matched frame** — a *different* qualifying frame,
   `k ≥ 8`, signature distinct from the candidate, `k` as close as possible to the
   candidate's — is recorded when one exists.

The continuation is fixed by the same rule and is withheld from readers (§10), so
selecting on the opening leaves the continuation a genuinely fresh test.

## 6. Scoring, selection and calibrated order test

* **Language score.** From AB prose, per language, count unigrams and adjacent
  bigrams within paragraphs. With add-one smoothing over the AB vocabulary of
  size `V`, `P(w₂|w₁) = (c(w₁,w₂)+1)/(c(w₁)+V)`. The score of a sequence is the
  mean of `log₂ P(w₂|w₁)` over its adjacent pairs. A connected thread, whose
  neighbours really do follow one another in prose, scores high; an
  enumeration of nouns (with the joining particles stripped into the frame)
  scores low. This is why the method prioritises possible *clauses* over *lists*.
* **Selection.** Qualifying candidates are ranked by opening score, deduplicated
  to one per work and one per signature, and the top **24–40** are carried
  forward. If fewer than 24 qualify, all are reported and the shortfall is
  recorded; no threshold is relaxed to manufacture candidates.
* **Order test (calibration of chance).** For each selected opening, 999
  permutations of its own 8 tokens are generated by ordering the indices on the
  SHA-256 of `within-opening-shuffle-v1/<cand>/<trial>/<i>`. The reported rank is
  `1 + #{permutation score ≥ observed}`, out of 1000. A low rank means the source
  order, not merely the word choice, is special. This mirrors the permutation
  ranks used in `paragraphs-plan.md`/`twelve.md`. The rank is a **diagnostic
  reported alongside each candidate**, never the sole gate; the live test is the
  blinded reading.

## 7. Controls (matched for proximity, formula frequency and joins)

Each candidate is presented together with up to three controls built from the
**same single work** wherever possible:

| Arm | What it is | What it matches |
|---|---|---|
| `kept` | the candidate opening, source order | — (the thing under test) |
| `shuffle` | the same 8 tokens, reordered by hash | identical words, positions, **proximity** and number of **joins**; only order differs |
| `matched` | another qualifying frame's opening in the same work | comparable **formula frequency** and join count, presumed unintended |
| `plain` | an intact 8-token span from one paragraph of the same work | ordinary connected prose at full contiguity |

All extracted arms carry the same 7 non-adjacent joins. `shuffle` isolates
"does order matter"; `matched` isolates "does any recurring slot read this well";
`plain` is the sensitivity anchor — readers *should* find it connected. If a work
offers no second qualifying frame or no paragraph of length ≥ 8, the
corresponding arm is omitted and the omission is recorded.

## 8. Calibration

* **Sensitivity (positive).** The `plain` arms are genuine connected prose hidden
  among the extractions. If blinded readers do not reliably rate them as
  connected, the reading test is too weak for this corpus and no negative result
  is informative (`READING.md`: "If readers or a program miss those, the test may
  be too weak").
* **Expected baseline (negative).** The honest prior is that most threads are
  *lists* — the refrain calls for nouns. Recovering a known ordered list (e.g. a
  litany of divine names) would confirm the method finds *real intended*
  sequences, but a list is **not** new connected language and is recorded as
  familiar, not as a discovery.

## 9. Difficult counterexamples

Kept deliberately in the packet and in the analysis:

1. A name-litany thread that is *meaningful and familiar* yet only a list — it may
   earn high "is this Arabic/Persian" marks while asserting nothing new.
2. An enumeration frame (`و _ و`, "… and X and Y and Z …") whose stripped nouns
   happen to chain grammatically.
3. A `shuffle` arm that happens to read — the order test and reader judgement
   must survive it.

A candidate counts only if it beats these: it must read as a *connected thought*
where its matched and shuffled companions do not, and the continuation must
extend that thought (§10).

## 10. Blinded reading plan

The script writes the reading packet; the reading itself is done afterwards by
independent readers, per `READING.md`.

* Readers receive **only** `cards.txt`: numbered cards, original script,
  opening tokens only, in hash-shuffled order, with no labels, sources, scores or
  expected subjects. Candidate and control arms are interleaved.
* Each reader works alone and records, for every card: a literal reading, the
  grammatical joins, unresolved tokens, and whether they recognise a quotation —
  **before** any key is opened.
* Only then is the withheld `continuation.txt` revealed (same card numbers), and
  readers are asked whether the thought continues.
* A linguistic lead requires: a comprehensible span of ≥ 8 words with ≥ 2
  non-adjacent joins; a coherent continuation of ≥ 6 further words with ≥ 2 new
  joins; agreement between readers on the relations between words (not just the
  topic); a check of whether the wording is a known quotation; and separation of
  "the idea is new" from "the wording is new." Neither a grammatical fragment nor
  a low order-rank alone settles anything.

## 11. Outputs (written to a fresh `OUT/`)

* `summary.json` — parameters, corpus counts, frame and tier counts, the selected
  candidate table with scores, order-ranks, `k`, tier and continuation length.
  **No words and no ids.**
* `coordinates.csv` — for every card, one row per token: card number, arm,
  section (opening/continuation), `pin`, paragraph, word. **Positions only, no
  text.**
* `key.json` — the private key: card number → arm, candidate, work, frame
  signature, positions, normalised ids, scores, order-rank. Used only to unmask
  after reading.
* `cards.txt` — the shuffled, numbered, original-script opening cards (the blind
  packet).
* `continuation.txt` — the withheld continuation cards, same numbering, kept
  separate until the opening judgements are recorded.

All ordering and shuffling is deterministic via SHA-256 namespaces, so the whole
packet reproduces exactly. The script makes no network or subprocess calls and
imports only the Python 3.9 standard library.

## 12. What would convince us, and what would count against

A single work in which the two-sided slot yields a connected ≥ 8-word fragment
that (a) two readers independently read the same way, (b) beats its shuffle and
matched arms, (c) extends ≥ 6 words into the withheld continuation, and (d) is
not a known quotation, would be a genuine lead worth tracing to other witnesses.
Finding only lists, only shuffles that read equally well, or continuations that
break, would be evidence that the structure carries composition, not a second
message — the same conclusion the cross-work searches reached, now tested on the
narrower, form-grounded direction.

## 13. Explicit limitations

* The method can only find a thread that lives in a *tight* two-sided slot; a real
  hidden sentence spread across one-sided or variable-width cells would be
  invisible to it. A null result is specific to this structure.
* The language score is a bigram model learned from ‘Abdu'l-Bahá; it rewards
  local plausibility, not grammar or meaning, and will mis-rank elliptical or
  unusual-but-genuine wording (`READING.md`: "A screen can miss unfamiliar or
  elliptical language"). It is a prioritiser, not a judge.
* `ar`/`fa` labels are approximate and some works mix languages internally; the
  single-model-per-work choice is a simplification.
* Editorial paragraph divisions, transcription of marks, and unknown tokens all
  affect detection; works whose two token sources disagree are dropped rather
  than reconciled.
* One candidate per work and one per signature reduce, but do not remove,
  dependence among related text-families, which this study does not map.
* This is linguistic evidence only. Coherence — if any is found — would leave
  deliberate encoding, authorship, novelty, interpretation and any religious
  authority entirely open, exactly as stated throughout `READING.md`.

## 14. How to run

```
python3 -B test.py RAW OUT
```

`RAW` is the directory holding `records.csv`, `records.tsv`, `forms.tsv`,
`forms-index.tsv`; `OUT` is a fresh output directory. (The supplied runner may
invoke the same file as `study.py`; the program does not use its own name.)
