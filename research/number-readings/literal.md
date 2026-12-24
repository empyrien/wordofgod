# Fifty Arabic shortenings and the exact distances between words

**None of the fifty selections can be described by consecutive, unreduced word values in the available other works.** The obstruction is unusually simple. Every one of our fifty includes at least five neighbors in a row. Keeping five neighbors requires four consecutive instructions of value one. This corpus never gives even three in succession.

[Protocol](aqdas-plan.md) · [Language decisions](aqdas-readings.md) · [Frozen positions](aqdas-review/fifty-pairs.csv) · [Search](reverse.py) · [Independent scan](audit_literal.py) · [Local lookups](reproduce.md)

## Count from zero, then from the last word kept

Suppose a reader kept positions **5, 11, 15 and 25**. Subtract each previous position, starting with 0. The search needs the consecutive whole-word values **5, 6, 4, 10** in that order. The second word advances six places from 5 to 11. No text before the start, space between instructions or matching number elsewhere in a record can supply a missing step.

| Position kept | Required advance | Starts still matching everything so far |
|---:|---:|---:|
| 5 | 5 | 3,032 |
| 11 | 6 | 50 |
| 15 | 4 | 0 |
| 25 | 10 | 0 |

[Figures](origins/examples.csv) · [Direct archive check](audit/example.csv). The four positions illustrate the procedure. They were never submitted as an intelligible sentence.

## Fix the language before looking for the numbers

We chose [numbered §3 of the Kitáb-i-Aqdas](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6), [inventory BH00001 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00001&paragraph=4&lang=original). Both texts give 52 words in this convention. The visible spelling of word 2 differs, as do three marks of doubling. No address changes. A separate study tests what the spelling changes when counting the target by value.

We made 64 different shortenings by deletion alone and 64 controls matched for size, runs, and inclusion of the first and last words. We obtained 384 masked AI judgments, three per item, and reviewed the selected readings for sense. All 64 edits were unanimously accepted. We fixed 50 by the predetermined tie rule [before matching](https://github.com/empyrien/wordofgod/commit/abe5a7fc). Seven of their paired controls also received three affirmative readings. These remain in the denominator. The 50 share sentences and vocabulary. The exercise does not give 50 independent pieces of evidence about intent.

Take the shortest example, **B01**, an artificial edit. Its condition and consequence still fit together.

> لو یجد احد حلاوة البیان لینفق ما عنده

Roughly, “If someone were to taste the sweetness of the utterance, he would spend what he possesses.” This working English describes the **edited exercise**. The selected positions are 24–28 and 35–37. The directions must be **24, 1, 1, 1, 1, 7, 1, 1**. There are 5,222 occurrences of 24. None is followed by 1.

## What was actually ruled out?

* [651 BB and 11,660 BH records](reverse-results/extent.json) supply **6,145,662** starting words outside the family of the Aqdas. The direction stream can begin anywhere but cannot cross a record end. [159 words](capacity/sources.csv) with unavailable values interrupt a match. Target words are in original order. The procedure can stop at the end of the source, an exact landing on the last word, or an advance beyond the end. A longer output that merely begins with a desired selection is recorded separately.
* Among the 50 sets of 8–32 numbers, 44 matched only the first two and six only the first. No full prefix and no natural match in either arm. See [each failure with the next required step](reverse-results/ties.csv). The only consecutive pair of ones is in [BB00381 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=10&lang=original), [word 367 of this record](capacity/only-ones.csv). Even a uniformly random reordering within each source would give only about 1.84 × 10⁻¹² [expected complete prefixes](capacity/opportunity.csv) summed over the edits. That is an expectation in a hypothetical model. A miss here is unsurprising.
* The [independent audit](audit-plan.md) reloaded the pinned tar archives. It repeated the normalization, matches, longest prefixes, ties and all 58 starts that leave room for five words. It also checked the four illustrative numbers. A separate [one-error test](audit/one-counts.csv) covered an insertion, a deletion or a substitution. None explains a miss under the primary rule. The [distance calculation](distance-plan.md) found a minimum of **five** source changes and a median of eleven, even allowing indels. The lowest fractional change was 6/11. Two matched controls came as close as five changes. This is [distance between numerical lists](distance/nearest.csv). One editorial change to a word boundary can have a more complex effect.
* A different spelling and a different *way of counting* are separate issues. In the word-length comparison only, [238 edit spans and 241 control spans](audit/one.csv) are one change away, many overlapping in the same alphabetic material. We checked [the available witnesses](witness-plan.md) separately. No alternate form of those four sources recovered a selected eight-or-more-word edit under whole-word abjad. The [printed alphabet](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=325) gives د where the inventory has و. Counting all 28 letters individually would allow nine jumps in §3. This sensitivity is a reason to specify the edition.

## When we leave the words open

The main selection bias was keeping long intact phrases. Remove that constraint entirely. Under the literal rule, exactly **one** start in all 12,311 other records reaches eight positions in this paragraph. It is the alphabet in [BB00005 ¶1426](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1426&lang=original), word 5. The inventory groups give 3, 3, 6, 5, 6, 7, 8, 9 and select 3, 6, 12, 17, 23, 30, 38, 47. The [all-sections study](fragments.md) applies this argument to every possible selection in the book.

[All 58 starts](capacity/five-or-more.csv) reaching five words give 54 different strings. We checked them, including [two ways of continuing](short-plan.md). One tempting five-word fragment comes from [BH00027 ¶117, word 7](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=117&lang=original), with 11, 6, 20, 6, 9 selecting 11, 17, 37, 43, 52. The fragment و الأمر عنده لیثبت الألطاف could read “…and the matter rests with him that he may establish favors.” The next section gives one word, قمیصی, and the next gives المقتدر ولوا. No sustained thought. [58 of 60 step orders and 104 of 120 word orders](short/ranks.csv) score at least as well. Compare the letter list at [INBA 42, pp. 197–98](https://www.datocms-assets.com/74307/1659043386-inba_v042.pdf#page=200). Alternative divisions after the five preserve the first fragment and change what follows. [Each reading](witness/readings.csv) · [Positions by paragraph](short/paragraphs.csv) · [Without a reset](short/continuous.csv).

The limit is specific to these instructions, spellings and target lengths. The [six words about Moses](moses.md) came from a different, much longer paragraph. The [alternate representations](comparisons.md) test what happens when adjacent words cost less to describe.
