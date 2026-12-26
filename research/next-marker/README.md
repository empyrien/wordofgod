# Can grammar tell us which abjad value to seek next?

**The first reader missed its own positive control.** We cannot use its failure on the Writings to exclude this idea. This tests one particular way for the last word to direct the next step. [The plan](plan.md) was committed before opening the main results.

Claude Code proposed the experiment and wrote [the reader](selector.py). Codex built the interface to the prepared original-language texts, tested the walk, ran it, audited the adjacency check and traced the simulated readings below. Author codes are BH for Bahá’u’lláh, BB for the Báb and AB for ‘Abdu’l-Bahá. Attributions, work boundaries, order and paragraphing are those of the working corpus. It has 8,260,110 positions, 23,211 work records and 22,933 text families. One of the 168,603 spelling types is empty after normalization. A number here belongs to the normalized spelling.

## What changed at each word

A word with value 5, 9, 19, 95 or 361 points to its immediate follower in the same paragraph, provided the follower is outside the chosen set. Read that follower. Use its word class to choose the next marker value. Take the next eligible occurrence of that value, even if it leads to a poor choice. Continue in the same work until the required marker runs out. All choices are fixed on other families. The 16 classes describe what tends to follow a word. They have no guaranteed grammatical interpretation.

The competing reader always chooses one value. For the control we keep the real marker/follower combinations but rotate the followers between nearby occurrences of the *same spelled marker*. We score a transition only when it spans at least 19 positions and the word pair never occurs together within a paragraph in its family. A line has to sustain the score in both halves, without changing the order or omitting a difficult word.

## What the unaltered texts did

| Collection | Values | Approximate check | Exact check | Exact, Holm | Eligible links in each test third, exact | Stretches passing both halves → also all 16 links eligible |
|---|---|---:|---:|---:|---|---|
| BH | Five proposed | .827 | .597 | 1 | 2267, 2214, 1931 | 0 → 0 |
| BH | Twelve frequent | .357 | .167 | .667 | 7959, 4652, 5389 | 0 → 0 |
| BB | Five proposed | 1 | 1 | 1 | 334, 414, 251 | 3 → 0 |
| BB | Twelve frequent | .927 | 1 | 1 | 653, 279, 560 | 1 → 0 |
| AB | Five proposed | 1 | 1 | — | 643, 590, 580 | 0 → 0 |
| AB | Twelve frequent | 1 | .903 | — | 3165, 3019, 2766 | 0 → 0 |

The two checks give the predeclared combined tail probabilities before correcting for the four main comparisons. A small p in one third alone does not pass. Both BB rows have at least one third below 300 eligible links. The four apparent stretches in BB are counts of windows, which can overlap. Four stretches also arose across the six scrambled controls in the exact run. None of the real stretches had all its links eligible. No candidate was promoted for a reading or a translation. [Original run](data/index.json) · [Exact run](data/exact.json)

## Where the known reading was lost

The simulation replaces selected followers in a **copy** with comparison prose. The true rule chooses 9 for frequent words very unlikely to end a paragraph, 19 for remaining words beginning with ال and 95 otherwise. It also removes marker words from the donor stream and sometimes crosses paragraphs. A full-strength plant means every eligible host was used. Only 1,545 of the 4,516,307 BH positions were replaced. [Diagnostic plan](recovery-plan.md) · [One row per host](data/recovery.csv)

| Diagnostic | Full strength | 40% |
|---|---:|---:|
| Host works / families | 85 / 81 | 36 / 36 |
| At least 17 words inserted | 35 | 17 |
| True next choices at 9 / 19 / 95 | 827 / 26 / 607 | 349 / 13 / 280 |
| Correct next positions, given each true current position and the actual rule | 1460 / 1460 | 642 / 642 |
| Correct with learned rule at the same positions | 779 / 1460 | 342 / 642 |
| Correct with the trained constant choice | 827 / 1460 | 103 / 642 |
| Longest correct prefix using learned choices, given the true start | 7 | 9 |
| Entire 17-word planted stretches reached from ordinary first marker, learned rule | 0 | 0 |
| Same, true rule, any start within that walk | 385 | 174 |
| Distinct sliding windows in planted paths | 469 | 192 |
| Within one uninterrupted donor paragraph | 381 | 155 |
| All 16 gaps at least 19 | 140 | 32 |
| No existing adjacency at any link | 67 | 30 |
| Both link conditions | 28 | 7 |
| Both link conditions and both score thresholds | 8 | 0 |
| Same on the grid every eighth step from the planted start | 1 | 0 |

The last filters are measured on the actual planted paths. Donor continuity is reported independently. Counts of overlapping windows are descriptive. At full strength even the generous sliding check retains only eight windows with the true choices supplied. One out of 76 windows on the grid from the planted start passes. The learned rule loses the path well before that. The positives have combined p = .972 and .895 respectively with exact matching. Calling either of the real comparisons evidence against all grammatical selection would be unwarranted.

## Reproduction

Use the prepared original-language folder described in [the companion study](../nineteen-rivers/). In this folder, with NumPy installed, use a separate Python process for each run.

```sh
python3 -B test_selector.py
python3 -B study.py "$RAW" data index
python3 -B study.py "$RAW" data exact
python3 -B recover.py "$RAW" data
```

The last command tests 294 exact membership decisions against direct counts, then reruns the 42 jobs with the same seed. It verifies policies, thresholds, link counts and p values against the exact run. The published output contains counts and decisions only. The two simulated strengths share texts and are not independent replications.
