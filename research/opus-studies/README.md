# Does the Arabic read on across the Persian?

**No, not by this rule.** In 13,071 tested places the Arabic stops for Persian and later resumes. What follows the gap fits the Arabic before it no better than other nearby pieces of the same record do. The same test found planted Arabic in all 60 trials. No passage is claimed.

[Plan](plan.md), public in commit 6809a65 before scoring · [Program, with the choices the plan left open](study.py) · [Results](result.json) · [Every join and its score](joins.csv)

## Result

Fit measures how readily the first word after the gap follows the last word before it in all-Arabic records. **D** is the mean fit of the real joins less the mean over all pairings of nearby pieces. It came to −0.004.

| Fixed condition | Needed | Found |
|---|---:|---:|
| p, from 99,999 shuffles | .01 or less | .658 |
| Controls beaten, of 99 cut from all-Arabic records | 95 | 11 |
| D without the three records with most joins | above 0 | −0.011 |

All three fail. The sample passed its size limits, with 1,828 records in 1,805 families. The program read 12,312 records, of which 5,396 are labelled mixed or Persian and could supply joins.

| Joins | The Báb | Bahá’u’lláh |
|---|---:|---:|
| Tested | 669 | 12,402 |
| Set aside, as both sides run on together in another record | 59 | 1,813 |
| Exact repeats of an earlier join | 9 | 1,118 |
| Alone in their record, so not testable | 8 | 1,236 |

The plan had no test by author. The Báb’s joins gave D = 0.085 and Bahá’u’lláh’s −0.009. I draw nothing from that.

## Could the test have seen a thread?

[Arabic planted](plantings.csv) in 5, 10 and 20% of records was found 20 times out of 20 at each level. D had to pass 0.025, and the weakest 5% planting reached 0.051.

Real text is harder. I read [40 joins drawn by digest](edges.csv), with six words on either side of each edge, and judged [both edges right in 20](edge-audit.csv), against 66% of planted joins. The labels often cut an Arabic phrase at a word common in the Persian records, such as يسئل. Scaled down to match, the weakest 5% planting would give about 0.039, still enough. A thread in one or two records in a hundred could be missed. This audit is one AI reading, made after the result.

## The strongest ordinary explanation

**The Arabic comes in finished units, or in phrases the Persian finishes.** In [BH03028 ¶7](https://portlandiator.github.io/PI_browser/?id=BH03028&paragraph=7&lang=original) one piece ends انه خير لكم عما انتم تتوهمون, “it is better for you than what you imagine”. Fifteen Persian words later the next begins ان ربك لهو العليم الخبير, “your Lord is the All-Knowing, the All-Informed”. Each is whole, so its neighbor could be almost any other whole sentence. In [BH00006 ¶221](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=221&lang=original) the Arabic swears فوالله الذي لا اله الا هو, “by God, besides whom there is no God”, and the Persian says what is sworn. Of the 40 pieces I read, 35 finish themselves and the Persian finishes five. None is left for later Arabic to complete. The glosses are mine.

**Next check.** Take the next 400 joins in the same digest order. Show two readers the end of each Arabic piece and the Persian after it, with the next Arabic hidden. They mark any sentence that neither completes. Finished units predict none. A text running through the Arabic predicts some, and the next piece must complete them. None in 40 still allows about 7%. None in 400 would allow under 1%. I have not started this.

## The reading pack

[Forty-eight unlabelled items](pack/items.csv) come from the 12 best of 26 runs. The supervisor runs the readings separately, under [this protocol](readings/protocol.md). I have not acted as a reader, opened the ratings or looked at a withheld piece.

I expect little from the pack. High scores met in 28 neighboring pairs, where independent scores would give about 24. Most of the withheld pieces are also spent. [Eight runs ended](key/run-ends.csv) because the next join scored low, so the withheld piece had already helped choose the run. Only the one for set D played no part.

## Gaps

- The verse that prompted the rule comes in pieces of two and three words. The five-word minimum could not have found it.
- A shuffle can make a piece follow itself, which cannot happen on a page. I missed this. The supervisor [raised it](supervision.md) before the scores existed, and their [recount](review.py) gives the same D. Barring such shuffles moves it to [0.003](review.json), still close to zero. The plantings had the same feature.
- Only real joins were screened for [known wording](known.csv), which tends to lower D. The plan has no control for that count, so 1,872 may be ordinary.
- Dropping an opening و changed 164 of 26,142 edge words, sometimes wrongly, as in واحد.
- The all-Arabic controls ignore sentence edges.
- The three excluded families hold five records, four of them labelled mixed or Persian.
- Exact repeats count once, but looser parallels remain. The joins are not all independent.
- These are typed texts. I consulted no manuscript.

The rule is new. The texts are not. PR #15 had already put nearly all of them through 1,424 fixed positional rules.

## Reproduce

Python 3.9 or later, with no packages, from the repository root.

```sh
python3 -B research/opus-studies/check.py .work/collection     # the parts, on invented and excluded text
python3 -B research/opus-studies/study.py .work/collection     # the run
python3 -B research/opus-studies/verify.py .work/collection    # a replay, byte for byte
python3 -B research/opus-studies/edges.py .work/collection     # the 40 joins for the audit
python3 -B research/opus-studies/describe.py .work/collection  # figures added after the result
```

The program logged its SHA-256, `c36a6ff34817f77957fac42b5170bdd2daf0bf09b9d6890e32b9c3280bbfb428`, in [frozen.json](frozen.json) before loading any text. It was scored once, and `study.py` has not changed since. Two replays under Python 3.9.6 gave the same 11 files.
