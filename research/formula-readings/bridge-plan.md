# Can two other passages supply four new words in order?

[One missing word](missing-plan.md) was sometimes recoverable from the overlap of two contexts. We gave Claude Code the protocol and its two aggregate results on Bahá’u’lláh's works. It designed the following experiment and supplied the [reference implementation](four_bridge.py) before any four-word results. The task is recovery of language. It does not assume the words to be recovered are known sentences.

Leave out a whole paragraph, including every instance of the answer in that paragraph. In a different paragraph of the same work, find the last two visible words before the gap and keep the next three. In a third paragraph find the two words after the gap and take the preceding three. The two three-word proposals must agree on their two overlapping words. If **any** resulting four-word sequence already occurs intact elsewhere in the work, skip this position. No rearranging, extending or spelling corrections.

For each side, at least two more words within the next eight visible words beyond the two already matched must agree in the same positions with the corresponding donor. Require two distinct donors even after this step. Keep only an unambiguous answer. The comparator ignores alignment beyond the two boundary words and takes the candidate with the largest product of the occurrence counts on the two sides, breaking ties by the lexicographically last normalized four-word string.

Use the same 449 works as in the one-word experiment. In increasing order by SHA-256 of the inventory ID, the first 49 are for development, including BB00009 at position 48. Use its 309 complete opening units as before. Keep the two and eight parameters fixed on the other 400. Mask all consecutive four-word stretches in turn with at least two words visible on each side. No credit for partial matches. Keep results separate for the Báb, Bahá’u’lláh and ‘Abdu’l-Bahá as well as combined. Language labels come from the inventory preparation.

All of Claude’s four requirements must hold in the 400.

1. At least 100 answers in at least 25 works.
2. At least half of all answers correct in full.
3. Among answered cases with multiple initial candidates, a positive difference in accuracy over the comparator.
4. Among cases with one initial candidate, a positive difference in accuracy between candidates that pass the extra matching test and those that fail it.

For 3 and 4 use a two-sided percentile interval from 20,000 resamples of whole works with replacement, seed 95101. Require the lower end to exceed zero. If the comparison is undefined or too sparse to form a finite interval in at least 97.5% of resamples, the test fails. Show the denominators. Report a separate sensitivity check of whether a qualifying four-word phrase is already printed intact in **another work** in the collection. Longer passages, different parameters or a different treatment of formulaic language require a fresh test. Cases from the same work can overlap. A success here would establish a way of combining existing prose, without establishing any intended additional message.
