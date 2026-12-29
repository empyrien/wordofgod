# Audit of the reserved test

**I could read files but not run code.** Every figure of mine below was worked out by hand from the tables. `audit.py` recomputes them, but I have not run it. Where a result needs the program, I say so and give no number.

## Findings

1. **All ten numbered predictions were met.** I found no falsification among them. The fixed rule returned "undecided", as forecast.
2. **A forecast outside the ten was wrong.** The Báb's repeated joins were expected to number about 5 (range 1-10). There were 52.
3. **Most of the raw difference is distance.** For Bahá'u'lláh (BH) it falls from 69.5 points to 12.2 in the plan's four bands, and to 8.7 when joins are compared at exactly the same distance.
4. **The four bands do create a confound,** and it favours the idea.
5. **The study does not show that leaving out the verb *keeps* a request open.** It shows that added by-phrases tend to come before the request, and returning verbs after it.

**Terms.** After "I ask Thee by Thy mercy", the writer may add "and by Thy bounty" (**carried**) or "and I ask Thee by Thy bounty" (**repeated**). That addition is the **join**. It is **held open** if no request has come yet and one starts within 64 words. "Points" are percentage points of joins held open.

## The ten predictions

| | Quantity (BH) | Predicted | Reserved | Result |
|---|---|---|---|---|
| 1 | carried minus repeated | +3 to +19.5 (centre +11) | +12.2 | met |
| 2 | sign; interval above zero | positive; yes | +4.4 to +20.4 | met |
| 3 | same, 17-32 words only | +15 to +52 (centre +33); largest contribution | +25.2; supplies 8.9 of the 12.2 points | met, below centre |
| 4 | repeated, 1-16 words, held open | at least 75% | 11 of 12 (92%) | met, few cases |
| 5 | repeated, 17-64 words, held open | at most 8% | 2 of 83 (2.4%) | met |
| 6 | difference among joins still open | -10 to +10 | -4.0 | met |
| 7 | carried minus no join yet | +20 to +30 | +26.4 | met |
| 8 | repeated minus no join yet | 0 to +13 | +4.8 | met |
| 9 | carried minus parallel only | +53 to +79 | +61.7 | met |
| 10 | shuffles reaching the difference | at most 5% | 0 of 200 | met |

I re-derived rows 1 and 3-9 from the counts. The interval in row 2 and the shuffles in row 10 cannot be rebuilt from these tables.

**Ten hits are not ten separate confirmations.**

- Rows 1-3 describe one difference, and rows 7-9 compare the same joins with other baselines.
- Row 2's sign was given a 98% chance beforehand.
- Row 4 rests on 12 joins that lead to only 9 separate requests.
- Row 10 is a weak test. Shuffling breaks the order of verb and request, and gives -8.3 points on average rather than zero.

**The verdict failed on size alone.** The rule needs 15 points and the result is 12.2. The other conditions passed. The definition matters here: if verbs that return *without* a by-phrase also counted as repeated, the figure would be 15.5 (16.0 in the initial part). The plan set them apart, so this is not a pass.

## What was falsified

**The Báb's repeated joins.** `prediction.md` expected about 5, and said both parts together would give "only about 12". The reserved part has 52, and the total is 59.

- 51 of the 52 come from two works, BB00181 (26) and BB00227 (25). In nearly every paragraph the verb returns 14 or 15 words after the first.
- None of the 52 is held open. For those 51, the program finds no request before the join or within 64 words after it.
- The forecast verdict, "too few joins", still held: 19 carried joins, and repeated joins from only 3 works. Even with both parts together there are 9 works, one short of the required 10.

This also limits the account of repetition. In BH, a verb that returns within 16 words usually shares a later request (11 of 12). In the Báb's reserved texts, 0 of 49 do so at 9-16 words. The forecast was tied to BH, so row 4 stands, but the pattern is not general. The Báb's +65.5 points should not be read as support: it mostly compares 3 carried joins with those two works.

**Not settled:** the claim that repeating does *not* grow commoner with distance while a request is open. Both numerical limits were met. But the shares rise at every step (2.5%, 4.7%, 5.9%, 25%), and the last two bands have one repeated join each.

## Could it just be short and long requests?

**Largely yes, and these tables cannot rule out the rest.**

In `study.py`, "held open" depends on two positions only: where the join falls, and where the first request falls. At a fixed join distance, "held open" simply means that the request came late. So a real difference at equal distance has two possible readings:

- adding a by-phrase signals that the request is still to come; or
- petitions with a long wait before the request simply have more room for added by-phrases.

The tables cannot separate these. When a request was finished before the join, its position is not recorded: `request_word` gives the *next* one.

**Evidence against "keeping" it open:** once a request is still open at the join, both forms nearly always reach it (carried 346 of 353, repeated 13 of 13). The forms differ in what came before them, not in what follows.

**Evidence that carried joins do carry information:** at 9-16 words, 92.7% are held open. With no join yet, the figure is 86.3% at only 5 words and 32.4% at 12.

## Do the four bands create a confound?

**Yes.** Inside the 17-32 band, which supplies most of the effect, carried joins average 22.6 words from the verb and repeated joins 27.3. Nearer joins are more often open whatever their form, so this mismatch inflates the difference.

`notes.md` cut that band at 22/23 words after seeing the initial part. For the reserved part, the same cut is a fair new check.

| BH, carried minus repeated | Initial | Reserved |
|---|---:|---:|
| no matching | +66.3 | +69.5 |
| the plan's four bands | +11.3 | +12.2 |
| 17-32 band cut at 22/23 | +8.7 | +8.1 |
| exact word distance | +6.0 | +8.7 |
| exact distance, one vote per work | about +6.6 | +8.7 |

The program's "inside single works" figure (+71.3) is not matched for distance. Only 6 reserved works have both forms in the same band: 4 ties, and 2 in favour of carried. Habit within particular prayers is therefore not ruled out.

## New diagnostic: exact distance, one vote per work

Compare joins only at the *same* word distance. Give each work one vote per form at each distance, so that no work counts by repetition. Resample whole works for the interval.

**Reading fixed beforehand.** I had read both tables and roughly worked through the reserved 17-64-word cells. I had no total for either part, and no interval.

| Result | What I would conclude |
|---|---|
| reserved value zero or below, **or its interval includes zero** | **I change my mind:** the reserved difference is not shown to go beyond distance |
| above zero in both parts, both intervals above zero | the direction is more than distance |
| under half the four-band figure | the size is mostly an artefact of the bands |
| 15 points or more | the bands were hiding the effect |

**Result so far.** The values are positive in both parts, more than half the banded figures, and below 15. **The intervals are still needed,** and section 5 of `audit.py` applies the table above to them.

I expect the reserved interval to be a close call:

- A standard same-distance test (Mantel-Haenszel) gives z = 1.69, p = 0.09 for the initial part and z = 2.01, p = 0.045 for the reserved part. Together, z = 2.54, p = 0.011. It treats joins as independent, which is generous.
- 31 of the 95 reserved repeated joins have no carried join at the same distance, so they drop out.
- The result leans on a few works. Without BH00361 it falls to +6.3. Without BH00361, BH00247 and BH07721 it falls to about +2.4. I picked those three to do the most damage, so this shows fragility and is not a fair estimate.

## What can be said

**Supported**
- The direction recurs in new works by the same author under the plan's own test.
- In BH, a verb that returns after 17 or more words almost always follows a finished request (81 of 83).

**Tentative**
- Some of the difference remains at equal distance, perhaps 6 to 9 points. This depends on the interval above.

**Not supported**
- That leaving out the verb keeps a request open.
- That the effect reaches the 15 points the plan asked for.
- That the pattern is general. The plan required both the Báb and BH, and the Báb cannot be judged.

**Most useful next step.** Record the position of the *first* request for every asking verb, and the number of by-phrases before it. Then ask whether an added by-phrase predicts a longer *remaining* wait among verbs that have already waited equally long. If it does not, the idea fails.
