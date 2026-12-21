# Does any permissible square actually fit the pixels?

The [first test](square-plan.md) has not succeeded on the [masked readings](ankara-digits.json). Nobody supplied a complete set of sixteen distinct integer readings. All three read the upper left as 600. On the other fifteen entries one reader favored 4 as the first digit, one tentatively favored 5 and another withheld a decision. Do not recode them as unanimous. The 5 reading, if true, is especially important.

A separate **conditional** test is possible without that first digit. Before enumerating the candidates, fix 600 at that one corner. With the 585–600 hypothesis, enumerate **every** ordinary square with all ten lines at 2,370 and each number used once. Compare these three scores for the 15 remaining cells.

1. Number of exact whole-number agreements with primary readings (unknowns receive no credit).
2. Number of exact agreements on the last two digits of a cell.
3. Total number of separately matched tens and units digits in the three sets of primary calls. No extra credit for a match at a place marked confident. No alternative substitutions.

Retain the entire sets of tied winners. Under each score compare the best available match with maxima after a common random rearrangement of those 15 positions for all readers, keeping the origin and their agreements fixed. Use 49,999 draws, generator PCG64, seed 2370585, plus one in numerator and denominator. Adjust the three comparisons by Holm. These are diagnostic scores after looking at noisy data. The random comparison concerns the arrangement of this ink, given the end number, the candidate family and the readers’ joint opinions. It cannot decide the correct hundreds digit or the intended formula.

Record which entries could be recovered from the other positions alone by leaving one cell out. Look for a source with enough resolution to decide the actual readings. As a rival hypothesis, the [manual attributed here to İdris Çelebi](https://havassite.com/wp-content/uploads/2020/02/kupdf.net_usulul-bast-fi-sirril-evfak-vel-havas-1.pdf#page=351) explicitly connects **784** to the four words and describes a central square for this number alone. That differs from the [three-line proposal](square-plan.md). Other historically documented rules can be checked separately.
