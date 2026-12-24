I reviewed both implementations, the tests, and the published CSVs by hand.

**Correctness.** No off-by-one or logic defect found in the matching core. `address`/`lead` are equivalent and correctly handle exact-sum, overshoot (returns `""`), and the non-positive break; since the backward run is strictly increasing, the exact start is unique. Boundary guards in `around` (`mid+j`, `mid<j`) and audit `scan` (`i+1+len(tail) > len(values)`) are right, and `index = i+1` matches between versions. Positive-only is enforced throughout (anchor keys `y-x>0`; `<=0` breaks).

Every eligible position is reached: once the first anchor and the consecutive distances are fixed, all later positions are forced, so the non-branching greedy extension loses nothing — e.g. a first position P with source values 3,5,2 forces targets P, P+3, P+8, P+10, with no alternative occurrence possible. Main (central-pair anchor) and audit (first-pair anchor) therefore enumerate identical matches, both scanning all starting occurrences. The `reach` letter DP uses the full alphabet — a sound over-approximation — so its `0` guarantees the audit's empirical letter scan finds nothing; the two agree by construction, not coincidence.

**Material limitations (interpretation).**
1. All four results share one source (BH10307), one prefix (`start=5`), and overlapping indices (13/15/15/17); the case lists are nested windows of one position sequence. They are a single dependent arithmetic run, not four independent corroborations — reporting "four results" risks overstating the evidence.
2. `start` only marks a contiguous positive run summing to the first position; it is not verified to begin at the text's opening (`start≠1`). Calling it "from the beginning" exceeds the computation.
3. Main never scans letters; the "no letter reconstruction" result rests entirely on the `reach` assertion (audit confirms it empirically). State this contingency.

**Not inferable (not defects).** Whether `family == PIN` excludes the same records as audit's `components.csv` mapping depends on `inputs`' unseen `family` field — the `== 12311` assertion and result agreement guard it. Whether main's precomputed word values equal audit's `TABLE`-based `word_value` (0 on unknown letters) depends on tables not shown; agreement on the four implies consistency for the matched distances.
