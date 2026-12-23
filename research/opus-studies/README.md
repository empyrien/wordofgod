# Does the Arabic read on across the Persian?

**The Arabic passages showed no reliable advantage in page order.** At 13,071 inferred language changes, the word pair across a Persian gap fit together about as well as other pairings in the same record (*p* = .65803). The one reading preferred by both initial readers [failed to continue](readings/README.md).

[Claude Code Opus 5.6](https://github.com/empyrien/wordofgod/blob/8aa84f18c95b6d462294cd79d247905c7c9e270c/research/opus-studies/README.md) proposed and implemented this experiment. This reviewed version includes the [independent numerical check](supervision.md), two language-boundary assessments and the [masked reading results](readings/README.md). The five-word minimum excludes the very short quotations that inspired the rule. This test cannot rule out rarer passages, shorter pieces or differently placed language boundaries.

[Plan](plan.md), [committed before scoring](https://github.com/empyrien/wordofgod/commit/6809a65d5fe66127683f47b53cf0f052a5860fbc) · [Program, with the choices the plan left open](study.py) · [Results](result.json) · [Every join and its score](joins.csv)

## Result

Fit measures how readily the first word after the gap follows the last word before it in all-Arabic records. **D** is the mean fit of the real joins less the mean over all pairings of nearby pieces. It came to −0.004.

| Fixed condition | Needed | Found |
|---|---:|---:|
| p, from 99,999 shuffles | .01 or less | .658 |
| Controls beaten, of 99 cut from all-Arabic records | 95 | 11 |
| D without the three records with most joins | above 0 | −0.011 |

All three fail. The sample passed its size limits, with 1,828 records in 1,805 families. Of 12,312 source records, 5,400 carry mixed or Persian labels. Excluding the three development families left 5,396 potential sources of joins.

| Joins | The Báb | Bahá’u’lláh |
|---|---:|---:|
| Tested | 669 | 12,402 |
| Set aside, as both sides run on together in another record | 59 | 1,813 |
| Same four words around the gap as an earlier join | 9 | 1,118 |
| Alone in their record, so not testable | 8 | 1,236 |

The plan had no test by author. The Báb’s joins gave D = 0.085 and Bahá’u’lláh’s −0.009. That difference is exploratory.

## Could the test have seen a thread?

The program detected an aggregate signal in [all 60 artificial datasets](plantings.csv), 20 each with continuations planted in 5%, 10% and 20% of eligible records. The weakest 5% trial gave D = 0.0513. The same detector found both boundaries exactly in 65.6% of individual planted joins. This calibration does not measure sensitivity to a single passage.

The two AI reviewers assessed the same [40 digest-selected joins](edges.csv) outside the reading packet, with six words visible on each side of each boundary. [Claude](edge-audit.csv) accepted both boundaries in 20 cases. A [second reviewer](readings/boundary.tsv), masked to the first assessment, accepted both in 12. These 12 are a subset of the 20. Out of 80 individual boundaries they agreed on 48 as correct, 21 as wrong and one as doubtful. Uncertainty accounts for nine of their ten disagreements. Neither review is a human reference standard. We cannot infer how often a real passage would be detected by scaling the artificial signal by the reviewers’ acceptance rates.

## The strongest ordinary explanation

**An Arabic quotation may stand alone, or Persian may finish the thought.** In [BH03028 ¶7](https://portlandiator.github.io/PI_browser/?id=BH03028&paragraph=7&lang=original) one piece ends انه خير لكم عما انتم تتوهمون, “it is better for you than what you imagine”. Fifteen Persian words later the next begins ان ربك لهو العليم الخبير, “your Lord is the All-Knowing, the All-Informed”. Each is whole, so its neighbor could be almost any other whole sentence. In [BH00006 ¶221](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=221&lang=original) the Arabic swears فوالله الذي لا اله الا هو, “by God, besides whom there is no God”, and the Persian says what is sworn. Claude classified 35 of the 40 examples as self-contained and five as completed by Persian. These are working readings after the analysis. The glosses are provisional.

**Proposed follow-up.** Have independent bilingual readers mark the boundaries and any unfinished sentence in the next 400 examples in the same digest order. Conceal the following Arabic until the judgments are fixed. Test whether it completes the thought better than matched alternatives. Account for shared source families and reader disagreement. This follow-up has yet to run.

## The reading pack

Two masked AI readers each assessed [48 unlabeled excerpts](pack/items.csv) from the top 12 of 26 runs, including comparisons. Their one shared preference, BH01789, failed a [follow-up with equal excerpts and a continuation](readings/README.md). The source preserves the verb نسأل twice where the automatic detector dropped it. [Selection and ratings](readings/protocol.md) · [Which pieces were withheld](key/withheld.csv)

The next join had already affected the selection of eight runs through its score, and one through the known-wording filter. Two runs have no following piece. Only set D stopped at the gap condition. [Reason each run ended](key/run-ends.csv)

## Gaps

- The five-word minimum excludes the two- and three-word parts of the example in Persian Hidden Word 51.
- Reassigning right endpoints allows a piece to follow itself. Excluding such permutations shifted D to +0.002943, still near zero. [Independent recount](supervision.md)
- The [known wording](known.csv) filter removes observed joins that look like previous quotations. Other pairings did not face the same filter.
- Dropping an initial و changed 164 of 26,142 edge words and can affect a root letter, for example in واحد.
- Controls drawn from Arabic records ignore sentence edges. Related examples remain after grouping and deduplication.
- This comparison used typed texts. The manuscript readings remain unverified.

The previous [positional search](https://github.com/empyrien/wordofgod/pull/15) tested 1,424 rules on much of the same inventory. This rule uses inferred language changes. No historical priority is claimed.

## Reproduce

Use Python 3.9 or later from the repository root. Set `PI` to the pinned collection as described in the [setup guide](../../START_HERE.md). The verification script writes to a temporary folder. The study and descriptive scripts regenerate the saved files in place.

```sh
python3 -B research/opus-studies/check.py "$PI"     # the parts, on invented and excluded text
python3 -B research/opus-studies/study.py "$PI"     # the run
python3 -B research/opus-studies/verify.py "$PI"    # a replay, byte for byte
python3 -B research/opus-studies/edges.py "$PI"     # the 40 joins for the audit
python3 -B research/opus-studies/describe.py "$PI"  # figures added after the result
python3 -B research/opus-studies/review.py "$PI"    # independent baseline calculation
python3 -B research/opus-studies/readings/score.py # decode the blinded ratings
```

The program logged its SHA-256, `c36a6ff34817f77957fac42b5170bdd2daf0bf09b9d6890e32b9c3280bbfb428`, in [frozen.json](frozen.json) before loading any text. It was scored once, and `study.py` has not changed since. Replays under Python 3.9.6 and 3.12.14 gave the same 11 primary files.
