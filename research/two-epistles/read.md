# Does "gather these two into one" mark a seam where one epistle continues the other?

**Nothing here has been run.** This is a frozen plan and a runnable screen
(`read.py`). It states a theory, the default it must beat, matched controls, a
planted-sensitivity check, and the exact conditions that would **falsify** it. It
produces no findings by itself; the supervisor runs the script offline and reads
the result. No claim of religious authority is made or could be made by this test.

## The instruction and the two readings of it

The exposed lead is **BH00383 ¶6**:

> فی‌الحقیقه این دو صحیفه یکی است باید در یکجلد جمع شود
> "In truth these two epistles are one. They should be gathered in one volume."

Two readings compete:

- **H0 — bibliographic (the default).** "Gather in one volume" is an instruction
  to *bind* two complete, independent letters together in a codex. This is exactly
  what INBA39 shows in [pair.md](../one-volume/README.md): two records, each opening with its own
  red invocation, sitting as separate units. On H0 there is **no** word-level join.
- **H1 — my theory (to be tested).** "These two are **one** … **gather**" also
  licenses a word-level act: the two letters meet at a single **seam** where a
  suffix of one is continued by a prefix of the other, producing **sustained
  Arabic/Persian that is not already continuous on the page** of either letter.

H1 is the strong, falsifiable claim. H0 is what survives if H1 fails.

## Why this is distinctive (not the methods already tried)

The two obvious textual operations are deliberately **not** my rule:

| Prior/obvious operation | What it does | Why mine differs |
|---|---|---|
| **Aligning paragraphs** (interleave A¶1,B¶1,A¶2,…) | many junctions, all paragraph breaks | I use **one** junction, at a discovered word position, not every paragraph edge |
| **Swapping matching repeated phrases** | pivots on shared refrains | my seam is anchored on a **rare content** adjacency, and shared refrains are *down-weighted*, not used as pivots |
| Successive-last-words "cadence" ([pair.md](../one-volume/README.md)) | gave no reading | different unit entirely |

My distinctive rule: **one best seam-splice**, scored by the length of an attested
continuous run that *crosses* the seam, with the crossing bigram required to be a
**rare, content-word** adjacency. "They are one" → a single identity point; "جمع"
→ join (not interleave). The run has to live on *both* sides of the seam, so it
cannot be satisfied by material already contiguous in one letter.

## The frozen rule

**Unit.** Normalized forms. Each record's normalized token stream and paragraph
bounds come from `records.tsv` (`pin family lang split n end1..endN totalTokens
id1..idT`), with each id mapped through `forms-index.tsv` to its `normalized_word`
and then to a compact id. Written forms (`forms.tsv`) are used **only** to display
passages to readers, never to score. Words are never edited; only cut and joined.

**Attestation (the intelligibility proxy).** A bigram `(a,b)` is *attested
elsewhere* if it occurs as a within-paragraph adjacency in the corpus **after
subtracting its occurrences inside the source records of the pair under test**
(count > 0). Weight `= log2(N / count)`, `N` = total within-paragraph adjacencies:
rare adjacencies weigh more; shared refrains weigh little. This is a **reuse**
proxy for "reads as real language," and that limit is stated below.

**Content / informative gates (frozen).**
- *Content word*: global unigram count ≤ `U_MAX = 1500`. Seam endpoints must be
  content words (function words cannot anchor a seam; they may still fill the run).
- *Informative seam*: the crossing bigram's global count ≤ `C_MAX = 16`.

**Seam-splice score** of ordered `(first, second)`: for every content position in
`first` and `second` joined by an informative, attested-elsewhere bigram,
`score = leftRun(first) + seamWeight + rightRun(second)`, where `leftRun`/`rightRun`
are weighted maximal attested-elsewhere adjacency runs ending at / starting at the
endpoint. The pair's score is the **maximum over both orders and all positions**.
Controls receive the identical search freedom (same max-over-all, same budget
`PAIR_BUDGET`), so "best of many cuts" cannot inflate the pair relative to the null.

**Scope.** Census and pairs are restricted to panels **BB and BH** (AB reserved).
Pairs are matched on language and length (ratio ≤ `LEN_RATIO = 2`, length in
`[150, 6000]`). Tuning pool = splits {0,1,2}; the decision null = splits {3,4}.
**BH00085 / BH00018 / BH00383 and their families are held out of every pool.**

## The missing necessary premise (tested first)

H1 presupposes that a "combine two writings into one" instruction (a) **recurs**
beyond the single exposed case and (b) is the kind of instruction that could
specify a *reading*. `read.py` runs a **census**: a paragraph qualifies when a
writing word, a combining word, and a "two/one/together" token all fall within
`CO_WINDOW = 15` tokens. Stems are frozen in the script (`STEM_WRITING`,
`STEM_COMBINE`, `TOK_NUMBER`), hand-built from the one exposed line plus general
knowledge; they are untested and over-broad by design, and the census output is a
**lead list for human confirmation**, not a finding.

- If fewer than `MIN_ANALOG = 5` analogous (non-exposed) instruction paragraphs
  are found, the premise is **unmet**: the rule cannot be tested on analogous
  examples, and only H0 + one anecdote remain. Answer `PREMISE_UNMET`.
- Automated resolution of *which two writings* an analogous instruction names is
  **not** attempted (it is unreliable). This is the honest ceiling: the quantitative
  continuity decision cannot be driven by the single held-out pair, so even a
  positive exposed result is reported as `LEAD_TO_READ`, never confirmation.

## What would falsify H1

Run on splits {3,4} with matched controls and the planted check:

1. **Positive sensitivity (power).** Split real single records mid-text at a
   content/content adjacency, relabel the halves as "two letters," and rejoin.
   The metric must score the **true** rejoin above decoy joins to unrelated
   records, and the planted median must exceed the ordinary-pair 95th percentile.
   If not (`positives_informative = false` → answer `UNDERPOWERED`), the test is
   too weak and **no** conclusion about H1 is drawn.
2. **Matched ordinary-pair null.** Best seam-splice scores for random matched
   pairs of letters. If instruction-linked / exposed pairs sit **inside** this
   null (do not exceed its p99), H1 is **falsified for those pairs** given that
   (1) showed the metric can see real continuations — the result then supports H0.
3. **Lead, not proof.** Only if positives are informative, the premise is met,
   and the held-out exposed pair exceeds the p99 null does the answer become
   `LEAD_TO_READ`: the seam goes to the blind packet. Generalization still
   requires human-confirmed analogous pairs from the census.

So H1 is corroborated (as a lead) only in a narrow corner; every other branch
either falsifies it or declares the test inconclusive. A `NOT_SHOWN` or
`PREMISE_UNMET` result is the expected, informative outcome and leaves H0 standing.

## Blind reading (machine screen ≠ reading)

The script writes `packets/packet.json` as **coordinates only**: the held-out
exposed seam window, census paragraphs, and ordinary-pair seam windows
(controls), in one fixed shuffled order, unlabeled. `marks.tsv` is blank.

    python3 -B read.py RAW OUT --read   # prints written forms per item, saves nothing

Two readers independently, before any unmasking, give for each item a literal
reading, say whether it is a continuation of one text by another (0–3) and which
text if any, mark unresolved words, and note any recognized quotation. Agreement
on *relationships between words* (not topic) is what counts. If readers rate
controls as continuations as often as the focus/census items, the screen is not
separating cases.

## Running it and reading the result

    python3 -B read.py RAW OUT          # RAW has the five inputs; OUT must be empty

Read `summary.json` in this order:

1. `self_check` must be `true` (a planted sentence is recovered on synthetic data;
   `false` → `self_check_failed`, fix the script, nothing else is valid).
2. `counts` and `model`: parse errors near zero; `records_where_written_forms_do_
   not_line_up` near zero (the packet display needs the line-up).
3. `census`: `analogous_non_exposed` and `distinct_analogous_families` — the premise.
4. `positive_sensitivity`: `positives_informative`, `recovered_fraction`,
   `true_median` vs `null_p95_dev`.
5. `null`: holdout p95/p99/max. `exposed_pair`: `best_seam`,
   `percentile_vs_holdout_null` (a **held-out lead**, never confirmation).
6. `answer` and `decision`.

| `answer` | Meaning |
|---|---|
| `self_check_failed` | metric logic broken; correct the script first |
| `inputs_inconsistent` | no usable records parsed |
| `UNDERPOWERED` | planted continuations did not separate from controls; H1 untestable here |
| `PREMISE_UNMET` | too few analogous instructions; the rule cannot be tested on analogues |
| `NOT_SHOWN` | metric has power, instructions recur, but no pair beats the null → supports H0 |
| `LEAD_TO_READ` | held-out exposed pair exceeds p99 null; a lead for the blind packet only |

## Outputs

| Path | Contents |
|---|---|
| `summary.json` | input hashes, frozen settings, self-check, counts, census, power, null, exposed-pair lead, decision |
| `census/instructions.tsv` | every analogous instruction paragraph (coordinates, cue span), for human confirmation |
| `dev/planted.tsv` | planted split-and-rejoin: true / best_self / decoy scores |
| `dev/null_scores.tsv`, `holdout/null_scores.tsv` | ordinary matched-pair best-seam distributions |
| `exposed/seam.json` | held-out BH00085/BH00018 seam (lead only) |
| `packets/packet.json`, `packets/marks.tsv` | blind reading packet (coordinates only) and blank mark sheet |

## Limits (read before trusting any number)

- **Intelligibility is proxied by reuse.** The screen can only see continuations
  whose crossing adjacency is attested elsewhere. A genuinely novel but grammatical
  continuation scores low and is missed; that is why human reading, not the score,
  judges meaning. Conversely a high score can be ordinary reused formula.
- **Referents are not resolved.** The census finds instructions, not the pair of
  writings each one names. The quantitative decision therefore rests on planted
  positives + the matched null + one held-out lead, not on analogous *pairs*.
- **Word lists are mine, untested, and over-broad** (substring stems can over-match,
  e.g. `كتب`). They are frozen; any change after a run is a new, separate study.
- **Normalization is taken as given** from `forms-index.tsv`; I do not re-normalize.
  `abjad_value` is unused.
- `records.tsv` `end*` fields are auto-detected as cumulative ends or per-paragraph
  counts via the `5 + n + 1 + T` length check; records failing both are kept for
  scoring but excluded from paragraph-dependent display and counted.
- Runtime and memory are not measured; the global adjacency model is built once.
  Per-pair work is bounded by `PAIR_BUDGET`; any cap hit is recorded.
- Holdout splits {3,4} and the exposed family stay masked until `summary.json`
  states the answer. The exposed pair is **never** evidence of the rule, only a lead.
