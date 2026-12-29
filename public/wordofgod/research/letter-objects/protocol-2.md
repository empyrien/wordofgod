# Protocol, second part: the other 446 passages

Written on 15 December 2026, after the first sample of 100 was read and scored, and before any of the other 446 passages was drawn, printed or read.

## Why

The [first part](protocol.md) read 100 of the 546 passages. Both readers found 14 letter steps, 2 of them on the Báb’s words, and the test could not decide (upper bound .39 against a third). Its README estimated that the whole frame would give about 75 steps. This part reads the rest under the same rules, so that the decision fixed in the first protocol can be made on the whole frame.

## What was seen before this was written

Everything in the first part: its protocol, its 100 passages, the readers’ codes and the result. The 446 passages themselves have not been read. Their file `../letter-meanings/passages.csv` was opened earlier only to check its columns (first row, BH02788).

## What is unchanged

- The frame, the categories, the definitions of an agreed step and an agreed source, and the decision rule of the [first protocol](protocol.md).
- The [reader instructions](reader-instructions.md), word for word, except the number of items, which is stated to each reader as the number in its file.
- Test 1, which already covered all 538 testable passages. It is not rerun as a new test.

## Sample and reading

`extract2.py` rebuilds the first sample with the same seed and takes the other 446 passages of the frame. It shuffles them with seed 20261216, numbers them P101 to P546, and writes them in four reading sheets of nearly equal size (P101–P212, P213–P323, P324–P434, P435–P546; corrected from an earlier draft of this sentence, by the rounding in `extract2.py`, before any sheet was read), with the same context of about 40 words on either side. Each sheet is read by two fresh model readers, so that every passage is read twice. The readers see only the sheet and the instructions.

## Decision

The decision of the first protocol is made on all 546 passages together: k agreed steps with agreed source A, out of n agreed steps. At least a third A: the Báb’s words are a usual object. One-sided 95% Clopper–Pearson upper bound below a third: they are not. Otherwise the test cannot decide, and also if n is below 10.

The 446 alone are reported with the same rule as a replication of the first 100. The pooled result is the test. The binomial p for a share below a third enters Holm with test 1 as before, in place of the p of the first 100.

## Checks reported without a test

As in the first part: sources of the agreed steps; kappa on step and source; agreed steps that touch a match with the Báb; and I read every agreed step whose source is A, every step either reader gives as A, and every agreed step that touches a match, and say whether I agree. A disagreement of mine is reported beside the readers’ count and does not change it.

## What would change the plan

If a reader’s file is incomplete, or ids are missing, that sheet is given to a new reader with the same instructions, and this is reported. No reader’s answers are edited.
