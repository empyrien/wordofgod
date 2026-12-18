# Is the paragraph result transferable?

[First test](plan.md) · 18 December 2026

The extra paragraph check in the first panel gave nine equalities against a matched-key mean of 2.84. The second panel had zero. Differences between successive sentences were also interesting enough to investigate, with unadjusted matched ranks .0733 and .0622. None passed the original primary decision. We selected these questions after seeing the results. This is an attempt to break the tie between chance, concentration of the usual numbers and transferable structure.

## Two further sources

Use the 184 numbered pieces of [Prayers and Meditations](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/prayers-meditations) as C, then the 876 item containers of [Additional Tablets](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah) as D. Treat each numbered piece or item as one work for this purpose. An item can contain several texts. The XHTML structures, sample paragraphs and page elements have been seen. Both volumes have been searched before for other purposes. Their cross-work paragraph equality and step counts under this rule have not been inspected. Keep their two results separate.

Remove apparatus, notes, superscript references, headings, centered invocations and poetry. In C a decimal-only paragraph with class ub starts a new piece. In D use the xc dd containers except for child blocks beginning in square brackets. Keep the body classes empty, zd, id, id zd, dd and zd dd. Exclude digits, ellipses and unknown letters. Use the [same original spelling and word division](sentences.py). Limit to paragraphs with at least **12 joined words**, long enough to supply the entire reading test. To reduce recycling, reject a paragraph sharing any 12 consecutive joined words with one retained earlier, including any paragraph from the three first volumes. Also reject a repeated letter histogram. Process once in publication order C then D. Show the effects of these cuts. Preserve every gap when calculating successive changes. Retain references and counts, leaving the underlying texts with the library.

## What is being compared

Use the same two primary quantities in C and D, between distinct item numbers only.

* The number of pairs of whole paragraphs with equal totals.
* The number of pairs of **consecutive** paragraphs with the same absolute change in total, with direction free, as in the original test. Check all matches for continuation. Count an equal adjacent pair once regardless of direction.

The effect can arise because the original values make totals more tightly clustered. Repeat the same comparisons on two scales.

1. **Raw count** against the 9,999 matched alternative alphabets already used. For sensitivity include a stricter set keeping all hundreds and larger values, alif and lám unchanged while permuting within the remaining two decimal places (seed 18122028). This keeps most large weights in place.
2. **Exact equality relative to near equality.** For each key count matches at differences 1 to 25 inclusive between the two totals (or two absolute changes). Half of that count divided by 25 estimates how many matches would occur at a single interior integer. The score is (exact − estimate) divided by the square root of (estimate + 1). This is a way to remove a smooth change in density. Compare that score with the corresponding scores of the same alternative alphabets. It is a randomization rank, with no assumption of a normal distribution. Report the counts at 1 to 5 and extend the same descriptive checks to the motivating samples. A tolerance hit is never an exact hit.

For each panel use Holm correction over the two quantities and two scales in the main matched comparison. A result qualifies as replicated if the same quantity clears .05 on both scales in **both** panels, with a consistent direction when the hundreds are held fixed. Use this criterion even if it leaves the initial nine matches unexplained. Count how often exact equality continues to a second position, or a shared change to a third, with fixed direction and displacement. Inspect all longer runs for near-duplicate wording before attempting a reading. The extra comparisons cannot rescue the first test.

## Witness question

For all nine paragraph pairs in Days and the three sentences in its one triple, look for their Arabic or Persian words independently of their totals in the inventory or another edition. Hold the endpoints fixed by text. Also check the 1–5 neighbors of the initial paragraph comparison under the same rule. Keep the original forms separate from possible alternatives. Agreement of digital editions can be agreement by descent. A changed digital spelling is insufficient to diagnose a transcription error.
