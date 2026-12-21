# Can a pair of columns reproduce the reversal by spacing alone?

[Plan](paired-plan.md) · [Code](paired.py) · [All 24 orders by work](paired.json) · [All changed locations, gzip CSV](paired-changes.csv.gz)

The teaching example reverses the assignments of faculties to
devotions, using different wording on the way back. We asked a
separate, stricter question to avoid interpreting any synonyms.
Could two columns of four **identical words** recur at regular
distances, with just one column in reverse order?

At the first occurrence read four words at equal steps d and another
four at the same step, offset by a constant number of places. All
eight must be different. At a second disjoint occurrence in the same
work, keep the order of one column and compare all 24 arrangements
of the other. Allow different steps at the two occurrences. The step
range is 2–16, absolute offsets run from 1 to the smaller of 8 and
d−1. The minimum word length is three letters. The program compares
integer identifiers for complete tokens and checks itself against a
brute-force search including examples of every permutation.

| Pass | Works | Both in order | Any different order | Exactly one reversal |
|---|---:|---:|---:|---:|
| Báb, PI spacing | 651 | 76 | 42 | 0 |
| Bahá’u’lláh, PI spacing | 11,661 | 37 | 0 | 0 |
| Báb, changed conjunctions | 651 | 93 | 47 | 1 |
| Bahá’u’lláh, changed conjunctions | 11,661 | 47 | 5 | 0 |

Counts are records, and columns overlap. The sensitivity pass attaches
standalone و to the next word and removes a single initial wāw before
ال. This is mechanical and can change a word whose wāw is lexical.

## Why five matches reduce to one repeated expression

All five are in the Book of Names. For instance, [¶3689](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3689&lang=original)
and [¶4802](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4802&lang=original)
share an eight-word expression. At step two, starting at the first
word in the shorter span, every other word reads **وما الله باهي ولله**.
The words just to the right are **بينهما بهاء بهي جلال** in reading
order. At step eight in the second location we can read the first
set backwards while keeping the second set in order, now seven
positions earlier. All five candidates use this same second location.
The other four starts are ¶¶3834, 3952, 4025 and 4386.

Here is the problem. The longer span already contains **all eight
words in the original order, contiguously**. The search reuses parts
of the repeated formula at different offsets. No passage examined
instructs the reader to change from 2 to 8 or +1 to −7. These are
not five corroborating samples.

In BH the 12 changed arrangements from five works are all rotations
by one place (six 2341 and six 4123). On aligning the unchanged
column, **every word within the common interval agrees**, over spans
of 7 to 22 words. Moving where the sampling starts inside a repeated
sentence creates these apparent changes. The nested-span and overlap
checks are post hoc diagnostics. The paired-column scan produced
no new sentence to judge for intelligibility.

In the gzip file starts are one-based normalized token numbers within
a work. Offsets are signed relative to the permuted column. Apply the
given pass to the entire work, not separately to each paragraph. Each
of the 57,929 nonidentity comparisons is retained, including dependent
and overlapping examples. The plain JSON gives the work counts, all
reversal cases and all changed BH cases with words. The very numerous
identity alignments are tabulated by work. No uniform 1/24 probability
would be defensible for repeated phrases.
