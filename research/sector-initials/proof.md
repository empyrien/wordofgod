# How long could a run be if the cuts are in the wrong place?

**Status.** This is a method and a proof. The author of this note could not run code, so no results are given here. [check.py](check.py) computes them from the source rows.

The answer is an exact maximum. For each letter ring, the script finds the longest run of filled sectors that any allowed division can produce. It gives a division that reaches this length and a certificate that no division exceeds it.

## What is fixed

- **Prayer.** BB00381 ¶5, with each detached و joined to the next word. The initials follow the saved parse in [initial.tsv](initial.tsv).
- **Rings.** The first nineteen letters of ¶8, ¶9 and ¶10, in their written order and with their present start.
- **Spelling.** أ إ آ ا count as one letter, and ى counts as ي. Marks and tatweel are removed.
- **Guided division.** The sector ends in [placements.json](../alignments/results/placements.json), converted to joined units.

The words, letters and guided cuts are evidence, as transcribed. The rule that a ring letter should match a word in its own sector is an analogy from the Cambridge design. The bound tests how much that rule depends on the cuts. It does not support the rule itself.

## Definitions

There are *n* units with initials a₁ … aₙ, and *K* = 19 sectors with ring letters r₁ … r_K. A division is a list of cuts

0 = c₀ < c₁ < … < c_K = n.

Sector *k* holds units c₍ₖ₋₁₎+1 to cₖ. It is **filled** if one of those units has initial rₖ. A run is a set of consecutive filled sectors, without wrapping.

Let gₖ be the guided cuts. With **displacement** *d*, every inner cut may move independently by at most *d* units, so |cₖ − gₖ| ≤ d. The cases are *d* = 0, 1, 2 and "all", where the cuts may stand anywhere. Since no sector may be empty, cut *k* lies between

- lₖ = max(k, gₖ − d)
- hₖ = min(n − K + k, gₖ + d).

For "all", only the first term of each applies. The ends are fixed: l₀ = h₀ = 0 and l_K = h_K = n. The guided sectors are nonempty, so lₖ ≤ hₖ, and both limits rise by at least one from each cut to the next.

## The ordered-subsequence test

Choose a first sector *s* and set C₍ₛ₋₁₎ = l₍ₛ₋₁₎. For *k* = s, s+1, … let

- pₖ = the first unit after C₍ₖ₋₁₎ with initial rₖ
- Cₖ = max(lₖ, pₖ).

Stop at the first *k* for which pₖ does not exist or is greater than hₖ.

**Theorem.** Some allowed division fills every sector from *s* to *e* if and only if this trace gets through sector *e*.

**If a division exists, the trace succeeds.** Take such a division. We show that cₖ ≥ Cₖ at every step. This is true at *s* − 1, because C₍ₛ₋₁₎ is the lowest allowed cut. Suppose it is true at *k* − 1. Sector *k* contains a matching unit *q*, with C₍ₖ₋₁₎ ≤ c₍ₖ₋₁₎ < q ≤ cₖ ≤ hₖ. The first match after C₍ₖ₋₁₎ cannot be later than *q*, so pₖ ≤ q ≤ hₖ and the trace continues. Also cₖ ≥ lₖ and cₖ ≥ pₖ, so cₖ ≥ Cₖ.

**If the trace succeeds, a division exists.** Use l₁ … l₍ₛ₋₁₎ for the cuts before the run and Cₛ … Cₑ within it. After the run, put each cut at the larger of lₖ and the previous cut plus one. Both limits rise by at least one each time, so every cut is allowed and the last one is *n*. Each sector *k* in the run contains pₖ. ∎

**When the cuts may stand anywhere,** the test becomes simple. Sectors *s* to *e* can all be filled exactly when rₛ … rₑ occur in that order among the initials, at units pₛ < … < pₑ with

pₛ ≥ s and pₑ ≤ n − K + e.

The two conditions leave one unit for each remaining sector.

## The sharp upper bound

Trace from each of the nineteen possible first sectors. The longest trace is the bound.

- **Nothing is longer.** Any longer run would start at some *s*, and the theorem says that its trace would have continued.
- **The bound is reached.** The second half of the proof builds a division with a run of that length.

The certificate records, for each start, the earliest matching units and then one empty stretch: "no unit from *x* to *y* has the letter needed by sector *k*". Anyone can check it by looking for letters in the named stretches. If a ring letter never occurs among the initials, its sector blocks every run that would cross it.

### A small invented example

Units **a b b a c**, ring **b a c**, guided cuts after units 1 and 2.

| Displacement | Trace from sector 1 | From sector 2 | From sector 3 | Longest run |
|---:|---|---|---|---:|
| 0 | blocked: first b is unit 2, limit 1 | blocked: next a is unit 4, limit 2 | c at 5 | 1 |
| 1 | b at 2, then blocked: next a is unit 4, limit 3 | blocked: next a is unit 4, limit 3 | c at 5 | 1 |
| 2 | b at 2, a at 4, c at 5 | a at 4, c at 5 | c at 5 | 3 |
| all | b at 2, a at 4, c at 5 | a at 4, c at 5 | c at 5 | 3 |

Cuts after units 2 and 4 reach the run of three. They move by one and two units. The table also shows that a displacement of one is not enough, even for a run of two.

## Mismatches in eight sectors

For each of the twelve possible stretches of eight sectors, keep the lowest possible cut for each number of mismatches so far. At each sector there are two choices:

- move to the next matching unit, with no added mismatch
- move forward one unit and add a mismatch.

Raise the result to lₖ if necessary, and drop it if it exceeds hₖ. For a given number of mismatches, a lower cut permits everything that a higher cut permits, by the same argument as above. It is therefore enough to keep the lowest. The smallest number left after eight sectors is exact. It is zero exactly when a run of eight is possible.

## How far must a cut move to reach eight?

The value reported is the smallest possible maximum displacement: the least *d* for which some division within *d* units has a run of at least eight. Increasing *d* only adds divisions, so the first success in the order 0, 1, 2, … is exact. Two certificates establish it:

- a division at *d* with the run
- blocked traces at *d* − 1 from every start (not needed if *d* = 0).

If even "all" stays below eight, no movement of the cuts is enough, and the script reports this as impossible. Distances are in joined units, not in words or in degrees on the drawing.

## Uncertain letters

The **literal** bound uses the letters as transcribed. The **optimistic** bound lets each letter flagged in `guided_caution` match any unit, independently of the others. No reading of the flagged letters can give a longer run, so it is an upper bound over all of them. It is exact when each flagged letter may be anything, and may be generous if the traces on the page exclude some letters.

The three flags for each sector are taken to follow the order ¶8, ¶9, ¶10, as the three transcribed letters beside them do.

## Checks in the script

1. **Audit.** A separate function checks every matching unit, every empty stretch and the division that reaches the bound.
2. **Second method.** Tables over all pairs of neighboring cuts recompute the runs, mismatches and displacements. They keep every reachable cut and do not use the theorem.
3. **Every division of small cases.** Both methods are compared with a complete list of divisions, at displacements 0, 1, 2 and all. By renaming the letters, texts can be assumed to begin with *a*.

   | Units | Sectors | Run sought | Ring letters | Cases |
   |---:|---:|---:|---|---:|
   | 6 | 3 | 2 | a, b, uncertain | 32 × 27 × 10 = 8,640 |
   | 6 | 4 | 3 | a, b | 32 × 16 × 10 = 5,120 |

   Each case is one text, one ring and one guided division.
4. **A planted example with nineteen sectors.** Each letter occurs once, three units after its guided sector ends, except the last. The run must be 1 at displacements 0, 1 and 2, and 19 without restriction. Eight must need a displacement of exactly three.
5. **Source.** The word count, detached conjunctions, articles, guided unit counts and ring letters must agree with the saved tables. The literal runs on the guided division are compared with the 2, 1 and 2 stated in [bounds-plan.md](bounds-plan.md), and any difference is shown.

Any failure in checks 1–4, or in the source tables, stops the script before it writes a result. A difference from the plan's 2, 1 and 2 is only reported.

## What the bound can and cannot say

- **A maximum below eight** means that misplaced cuts alone cannot be hiding a run of eight, given the fixed parse, letters, order and start.
- **A maximum of eight or more** means only that this explanation cannot be excluded. The cuts were chosen to help. Long prose offers many opportunities, and the bound has not been compared with turned rings.
- The optimistic bound covers flagged ring letters only. It does not cover errors in the prayer's words, their parse, the start or the direction.
- The cuts in the output are witnesses for a bound. They are not a proposed division or a reading, and the script does not print the words they would select.

## Run it

```
python3 -B check.py RAW OUT
```

`RAW` contains `forms.tsv`. `placements.json` and `initial.tsv` stand beside the script. If `line.tsv` and `bands.tsv` are there too, they must match the source rows. `OUT` is a directory, which will receive `check.json`, or a file name with a suffix. The script uses only the Python 3.9 standard library and does not overwrite an existing result.
