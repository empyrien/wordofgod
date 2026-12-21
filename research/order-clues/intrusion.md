# A deliberate extra piece, then an unknown one

[Design recorded before scoring](intrusion-plan.md) · [Earlier test](shared.md) · [What happened to the Persian lead](after-if.md) · [Replay](intact-reproduce.md)

Which of these seven pieces interrupts a passage? When we added the extra piece ourselves the order score often found it. The task changed dramatically when we had to work out whether a passage was there at all.

## What the procedure can recover

Use the [same 48 Arabic and Persian passages](distance-prose.tsv) and the earlier temporary copies of 48 host texts. Leave the first and last piece in place. In a run of seven, try removing each of pieces 2 through 6. In the main search also keep every consecutive six.

In the **known insertion** test, take the first word or first three words of the same 45-word passage as an intruder. Insert it in each of the five possible places inside the six correct pieces. Compute all five omission scores for every puzzle. An exact win requires that the inserted piece alone is selected for removal. Compare against exchanging original pieces 2 and 5 before adding the intruder. Each row compares the **same words**.

| Length of each piece | Valid hosts | Puzzles | Unique wins in order | With 2 and 5 exchanged | More, equal, fewer wins by passage |
|---|---:|---:|---:|---:|---:|
| One word | 43 | 215 | 111 | 49 | 27, 14, 2 |
| Three words | 42 | 210 | 98 | 35 | 25, 10, 7 |

A uniform guess would average 43 and 42 wins. The first row also had four tied correct answers in ordinary order. Retaining all cases, including five and six unplaceable hosts, gives 111/240 and 98/240. With synthetic flanks the unplaceable hosts contributed 12/25 and 17/30 additional ordinary wins. The raw scoring diagnostic gave 114 versus 55 and 100 versus 46 on the actual host flanks.

The [exploratory sign calculation](intrusion-pairs.json) uses one comparison per passage. Under independent equally likely signs among the non-ties, the two-sided tails are about 0.00000162 and 0.00210. These refer to **detecting a deliberate insertion under this particular exchange**. The two widths overlap, the passages were used before, and the five locations within a passage are highly dependent. [Answers for each puzzle](intrusion-challenge.json) · [Code](intrusion_challenge.py)

In the **dispersed insertion** test the passages are spread out in their hosts. Added pieces can come from the host itself. The search must find the six source positions without being told their expression or start. A unique win counts distinct source locations, so two expressions recovering the identical locations count once.

| Case | Exact six located, consecutive → either | Unique winner in entire host, consecutive → either |
|---|---:|---:|
| Single words in order | 28 → 36 of 43 | 27 → 29 |
| Single words exchanged | 28 → 36 of 43 | 26 → 27 |
| Three-word pieces in order | 42 → 42 of 42 | 41 → 41 |
| Three-word pieces exchanged | 42 → 42 of 42 | 41 → 41 |

Eight more sequences of single words became accessible. Only two of the eight newly accessible ordinary sequences won across the host. Seven other hosts had at least two interruptions. Winning against few or no competitors can occur even when the sentence order is wrong. [All 48 hosts](intrusion-carriers.json) · [Code and enumeration checks](intrusion_carriers.py)

## What the search found in the original material

As in the [previous search](shared.md), keep all interior pieces in their source order when scoring a reading. Center the sum of its five links on the mean of the 24 arrangements with its ends fixed. Treat a link supplied by an adjacent source word as zero, and require three successive new links. The trained scorer sees only boundaries. Fluency within a piece earns no credit.

| Group | Words on each side | Consecutive | One omission | Eligible in all | Tail, one omission | Tail, either |
|---|---:|---:|---:|---:|---:|---:|
| Báb | 2 | 17,221 | 81,545 | 71,502 | .403 | .427 |
| Bahá’u’lláh | 2 | 113 | 515 | 10 | .615 | .778 |
| Báb | 1 | 430,077 | 2,093,200 | 2,210,441 | .459 | .481 |
| Bahá’u’lláh | 1 | 27,006 | 122,895 | 134,045 | .341 | .378 |

The two chances are compared jointly. Shuffle pieces within each expression 999 times and redo the **entire search**, including all five ways of omitting a piece. Count maxima at least as high as the observed maximum, adding one above and below. The 2,772,572 opportunities in these four panels overlap. All four corrected tails are 1. Some pieces contribute to multiple expressions, a dependence that the shuffles cannot fully preserve. The two comparison groups, ‘Abdu’l-Bahá and OpenITI, also had no low combined tails (two-word flanks 1 and .264, one-word flanks .656 and .693). [All maxima and opportunities](intrusion.json) · [Search](intrusion.py) · [Inner loop](intrusion.cpp)

## Can two readers follow the omission?

Take the top two eligible skipped results in different families from each panel. Only one family qualified in the two-word Bahá’u’lláh panel, giving **seven** target cases. Two separate sessions of the same AI model saw [50 strings](intrusion-review.json) in different orders without labels or divisions. The [judgments](intrusion-votes.json) record the words each reader could make sense of. These readers share training and may recognize repeated material. Independent human assessment is still needed.

* Of the seven selected omissions, both readers followed at least one join in four. Only **one** shared reading passed three consecutive new joins including the jump over the omitted piece. This was BH00004, the Kitáb-i-Badí‘. Of seven competing omissions, five supported one join and none cleared that stronger test. Both the unabridged seven and the best alternative in BH00004 preserved the same first fifteen words.
* Of five available continuations (three full-length), only BH00004 supplied a further shared three-join fragment. In the [next test](after-if.md) we put the two halves back together.
* On 12 ordinary three-word-piece control passages all 12 passed, against zero in their most competitive different omissions. Even those wrong omissions had a one-join reading in 11 cases. Some of these controls require synthetic flanks when the host lacks an expression.

This is a reason to preserve the short readings, the strongest wrong readings and the words between them. The search did not establish a continuing message.
