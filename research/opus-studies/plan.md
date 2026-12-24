# Does the Arabic read on across the Persian?

Fixed 22 December 2026 at 442c798, before opening any collection text.

Many Tablets alternate between Arabic and Persian. Read only the Arabic pieces, in page order. Does each continue the last?

**Reason.** [Persian Hidden Word 51](../switches/README.md) sets two parts of Qur’án 35:15, in verse order, inside a Persian sentence. In the *Ishráqát* Bahá’u’lláh [names each language](../languages.md) at the change. Neither tells us to skip the Persian. That is my hypothesis.

**Strongest ordinary explanation.** An Arabic text is quoted in parts and explained in Persian, or stock phrases follow their usual order.

**Exposure.** This is the rule’s first test, on a collection other rules have already searched. They checked two language changes for quotations (register 1.33), fixed word positions ([fragments](../fragments/README.md), PR #15), petition initials (PR #12) and [resumed verses](../unfinished-verses/README.md). I have read only repository reports. Three families whose interrupted quotations they describe (BH00113, BH00095, BH00436) serve only for debugging.

## Rule

1. Read all 12,312 records with [`inclusion.readings`](../all-records/inclusion.py). Hosts are the 5,400 labelled `mixed` or `Per` in [coverage.csv](../partial-inventory/coverage.csv). Halve the families by the parity of SHA-256(`opus-studies/` + family label). Counts applied to a host come from the other half.
2. Apply the project’s `normalize`. Drop و when it stands alone or opens a word of four or more letters.
3. Score each word by ln(add-½ frequency in `Ara` ÷ `Per` records), limited to ±4. Unseen words score 0. Words with پ چ ژ گ score −4. Label words Arabic or Persian to maximize the Arabic words’ total score minus 2 per change of label.
4. A piece is an Arabic run of five or more words. A join links neighboring pieces across a gap of 4–300 words holding two different words from كه را از است در چه اگر شده شود باشد بود نمود. Joins with the same two words on each side count once.
5. Set aside known joins: three consecutive words from the last five before the gap, then three from the first five after it, at most 12 words apart in another record with no listed Persian word between.
6. A join from last word *a* to first word *b* scores ln[(n(ab) + 5p(b)) ÷ ((n(a) + 5)p(b))], limited to ±3. Here n counts `Ara` text within paragraphs and p(b) is b’s add-½ frequency.

## Test

Group each host’s remaining joins in fives, in order, adding a single leftover to the previous group. Hosts with one join are only counted. **D** is the mean score of the real joins minus the mean over all pairings within groups. Reassign the following pieces within groups 99,999 times (seed 20261222 throughout). Pieces stay whole, so formulas inside them survive.

Support requires:

- one-sided p ≤ .01, counting ties (the only significance test)
- D above at least 95 of 99 controls, which put each group’s word positions at random in all-Arabic records of the same author and half
- D above zero without the three hosts with most joins

## Reading

Take the 12 top-scoring runs of two or more neighboring joins, each scoring at least 2. Save their Arabic and positions, but withhold the next piece. Mix them unlabelled with their two best-scoring wrong orders and equally long continuous Arabic. A passage needs two blinded readers, not me, who agree on its literal sense across every join and prefer the real order. The withheld piece must then continue it. Check outside sources before calling it new. Short of this, a positive D is a literary effect.

## Stopping

Before scoring the real order, replace the pieces in 5, 10 and 20% of shuffled hosts with successive slices of 5–40 words from one Arabic passage. Do this 20 times each and repeat steps 3, 4 and 6. The result is inconclusive with fewer than 300 joins or 100 host families, or fewer than 16 of the 20% plantings found. Otherwise any failed condition means no support for this rule. Debug only on artificial and excluded material. Record the script’s SHA-256, run once and publish every score.

## Not chosen

- Do attribute initials in other litanies fit language better than reshuffled rows?
- Does any passage avoid one letter, as the [dotless prayer](../prayer-witness/dotless.md) avoids dots?
