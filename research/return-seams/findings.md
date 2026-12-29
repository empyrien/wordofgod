# Return seams: findings

**Outcomes: the primary study found an opposite average effect; the harder test found `no habit detected` in both parts.** In the [initial method](seam.md), distinctive recurring phrases marked parallel wording more often than a return to the earlier subject. The primary excess was −0.2011 (95% interval −0.2501 to −0.1520) in 581 families on splits 0–2, and −0.1824 (−0.2338 to −0.1309) in 421 families on splits 3–4. The combined mean was −0.1932 (−0.2289 to −0.1575); planted interruptions gave +0.1975 (+0.1570 to +0.2381). Distinctive seams scored −0.0701 below stock repetitions (−0.1128 to −0.0274). The supplementary different-word measure was also negative overall (−0.4704 percentage points, −0.9026 to −0.0381) with intervals crossing zero separately in both parts. Only 38 of 4,197 seams met the clean-return rule, against 179 expected by the decoy rule. Shorter-copy matches gave four families with more putative returns versus one with more loops (sign-test p=0.375). These are corpus-level results; none establishes the direction of literary dependence.

The [harder review](review.md) compares each proposed continuation to the actual next words and to a mirrored backwards loop. The precursor results were already known, and [part-one interpretation](first.md) was fixed before the harder check opened its own holdout. The harder check gave:

| Measure | Splits 0–2 | Splits 3–4 |
|---|---:|---:|
| Measured seams | 1,814 | 1,547 |
| Share resembling planted returns (95% interval) | 0.0037 (−0.3004, 0.3078) | 0.1861 (−0.2224, 0.5947) |
| Cases with return / loop pattern | 8 / 15 | 10 / 11 |
| Families with more return / loop cases | 7 / 13 | 8 / 6 |
| Family sign-test p | 0.2632 | 0.7905 |

The estimated accidental share of the listed returns was capped at 1.0 in both parts. Known-return controls separated in both parts. The observed effect failed the two-part criterion for a habit, and the broad intervals leave room for infrequent genuine resumptions. The estimated share assumes genuine returns are as cohesive as planted ones, and should not be interpreted as the literal observed proportion.

Separate independent masked low-setting AI reader pairs were used in each harder-test part. Required sensitivity was 15 joint exclusive selections of the real next continuation from 20 plain controls. Only 1/20 succeeded in each part. The first panel had 7 return and 13 loop items; the second had 6 return and 6 loop items (minimum 15 each). Both reader gates were insensitive and too small. The readings are descriptive only. Neither the original case counts nor these failed AI panels prove that a sentence was broken. A repeated quotation, a deliberately framed passage, or scribal eye-skip can also account for local patterns.

A separately prespecified [short grammatical form](short.md) searched Arabic conditional or temporal repetitions over 4–39 words. On study splits 0–3 the reply-marker screen returned `COULD_NOT_TEST`: 13 target, 15 conjunction-control, 80 other-control and 59 planted families, with a minimum of 30 per group. The target-minus-control means were −0.0098 (−0.2800, 0.2063) for the conjunction control and −0.0409 (−0.2625, 0.1830) for the other control. Even the planted means were negative. Only seven reader triples were available, below the minimum of 15, and no short-form grades are reported. The separately reserved split 4 remains closed. This study gives no reliable answer about short-form resumptions.

## Reproducing and examining the evidence

Use the original published transcription tables as `RAW`, with fresh output directories. From this folder run `python3 -B seam.py RAW OUT`, `python3 -B hard.py RAW HARD_OUT`, and `python3 -B hard.py RAW HOLDOUT_OUT open-holdout` for the completed corpus checks. `python3 -B short.py RAW SHORT_OUT` reruns the short-form study without opening its reserved split. A private reader coordinator can rerun `python3 -B panel.py RUN SCORES.csv RESULT` with the generated key and numerical reader scores. The original seam script scores both of its parts at once; the harder method separates them. The hard study’s holdout is separate from its own first phase, with families already used in the earlier method. It supplies a check of the harder procedure rather than independent historical evidence.

- [Initial numerical findings](evidence/initial.json), [harder study part one](evidence/hard-a.json), [harder holdout](evidence/hard-b.json) and [short study](evidence/short-study.json).
- [First reader gate](evidence/reader-gate-a.json), [scores](evidence/reader-scores-a.csv) and [graded coordinates](evidence/reader-coordinates-a.csv).
- [Second reader gate](evidence/reader-gate-b.json), [scores](evidence/reader-scores-b.csv) and [graded coordinates](evidence/reader-coordinates-b.csv).

The coordinate files identify the already graded windows; `p12w5` represents paragraph 12, word 5, counted from one. The corpus has transcriptions and editorial paragraph boundaries. Conclusions about manuscripts, composition, hidden text or religious authority require evidence beyond these numerical tests.
