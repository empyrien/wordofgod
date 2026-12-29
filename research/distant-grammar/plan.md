# Plan: a non-local coherence measure for the 9,257 paths

## Problem (from README.md, "What would change this assessment?")
`paragraphs/sites.csv.gz` lists fixed word-selection paths into Bahá'u'lláh
paragraphs: 12 chosen words with room for at least six more. We must decide
whether any path's **first twelve words** read as a connected Arabic/Persian
thought — a thought that could in principle say *anything* — rather than a lucky
list. The decision must survive fair competition and blind reading.

This phase delivers `plan.md` and a runnable `study.py`. The supervised runner
calls `python3 -B study.py RAW OUT`. No results are produced here; the code
computes them from real `RAW`.

## Why a new measure, and how it differs from the old ranker
The old ranker (`order.hpp`, `train.cpp`) scores **adjacent** joins only: it
learns a pointwise association for word pairs that sit next to each other in AB
12-word blocks, then combines consecutive-join scores with a weakest-link rule.
It is blind to any relation that skips a word.

Grammar is not only local. Agreement, a preposition waiting for its object, an
iḍāfa chain, `حتّی` / `تا` binding a later clause, parallel openers — these are
**obligations discharged at a distance**. The old model cannot see them, so a
window of locally smooth bigrams that never actually connects distant words can
outscore a real sentence. Our measure is built to see across the gap.

### Model (learned only from AB, splits 1–4; split 0 withheld)
Materially different along two axes:

1. **Distance-resolved, directional association.** We keep the three cheap
   surface views the old code used — exact form id, first-two normalized
   letters (head/proclitic), last-two (tail/enclitic) — but learn association in
   three **distance bands** over the reading sequence, not just adjacency:
   band A = 1, B = 2–3, C = 4–11. Views are *ordered*
   (`tail(earlier)→head(later)`, `head→head`, `id→head`), so the score reacts to
   order and to long-range relations. Association is a smoothed log-ratio of
   observed band co-occurrence to its **exact** expectation under a random
   permutation of the same 12 tokens (expectation computed per block from code
   counts, so it credits only non-random structure).

2. **Obligation combiner.** For each position we take its best forward partner
   and its best backward partner (top-1 + half of top-2, over *all* distances).
   A word's integration is the *minimum* of its forward and backward strength:
   a word pulled in from one side only is not integrated. The sentence score is
   the validated robust shape from the old code — sum of integrations minus the
   two largest, plus the worst sliding triple — but fed non-local integrations
   instead of adjacent joins. One dangling word therefore caps the score.

### Held-out sensitivity (before touching the paths)
On AB split 0 (never trained on) we measure AUC separating real consecutive
12-grams from (a) same-word shuffles and (b) spliced windows that fake a
non-local join. This is our honest statement of how well the measure reads
unfamiliar prose; it is reported, not tuned to any target.

## Procedure on the paths
* **Input.** Use the runner-supplied `RAW/sites.csv.gz` (sites-sample.csv
  layout; 14,723 rows; the 9,257 with ≥18 continuous positions carry six after
  twelve). Keep every exclusion already baked into the file. Validate each row:
  `positions` are one-based cumulative sums of `steps` within the paragraph;
  `continuous` offsets are one-based within the target **record** from the
  zero-based `base`; sizes agree.
* **Scoring unit.** Exactly the **first twelve** words of `continuous`. The last
  six are never scored and never carded — they are written to a separate
  withheld file and stay closed.
* **Fair competition (controls, 999 trials each, same permutation everywhere in
  a trial, indices ordered by SHA-256 of `new-paragraphs-v1/m/j/i`).**
  `steps` reorders the twelve steps (re-selecting words at the new positions);
  `fixed` holds slot 0 and every unit step, permutes the rest; `words` keeps the
  twelve words and permutes their order. All three preserve coverage, total
  distance and word access. For each trial we take the maximum score over all
  sites; the actual leader's **worst rank** `(1 + #trial-maxima ≥ actual)/1000`
  across the three methods must be ≤ .01 to call a numerical lead. The two
  noticed starts are also ranked separately. External comparisons named in
  `paragraphs-plan.md` (`whole.py` excerpts, insertion redo) run only if those
  files are present in `RAW`; otherwise they are recorded as skipped, not faked.
* **Freeze before reading.** Take the ≤12 highest-scoring sites with no source
  family or destination family reused in either role. Freeze their scores and a
  bootstrap rank interval as the stated uncertainty. Also list every distinct
  maximal first-paragraph result of ≥14 words for the long panel.

## Deliverables in OUT (freshly created)
* `summary.json` — config, model fingerprint, training/held-out metrics,
  validation report, actual-vs-control scores and ranks, the frozen shortlist by
  site id, uncertainty. No original-script text.
* `coordinates.csv` — card number, arm, and all positions/continuous offsets.
  Numbers only.
* `key.json` — private map card → identity/arm/site (analyst only).
* `cards.json` — shuffled, numbered, original-script packets: for each frozen
  site a kept card (the twelve words in order), a mixed card (same words, the
  specified hash shuffle) and a plain card (an intact passage from the same
  destination paragraph at the specified hash offset). Arms/labels anonymized by
  the plan's hashes. This is all readers see.
* `withheld.json` — the six continuation words per frozen actual path, separate
  and closed until after blind judgments.
* `long_panel_coordinates.csv` / `long_panel_cards.json` — the ≥14-word panel.

## Verifiability and efficiency
* Pure Python 3.9 stdlib, no network, no subprocess. Token ids stored in
  `array('i')`; associations in one flat int-keyed dict; sparse pruning
  (min count, clamped) bounds memory.
* Scoring one window is O(12²) with a small constant. The `words` control reuses
  a per-site association matrix; `steps`/`fixed` rebuild per trial. The 999-trial
  sweep is the heavy step and is written tightly.
* An independent second scorer recomputes a sample of actual and trial-maximum
  scores and asserts equality, matching the plan's "separate implementation"
  requirement.
