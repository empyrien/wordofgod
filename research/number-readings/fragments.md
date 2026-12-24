# All possible shortenings in the 190 numbered sections

**Two eight-word fragments passed the first masked screen. Neither gave a word in the next section.** Their sources are a written alphabet and a list of letter names. Both readings change under plausible textual conventions. The [longer follow-up](twelve.md) keeps the same counting rule.

[Plan](sections-plan.md) · [Counts by section](sections/extent.csv) · [Every site](sections/paths.csv) · [Programs and local readings](reproduce.md)

## Why a complete search is possible

Each list of increasing positions has exactly one list of positive distances beginning at zero. Adding the distances reconstructs the positions. Thus scanning from every possible source word also finds **every selection that could match**, however surprising its words. This includes readings unlike the [fifty deliberately shortened versions](literal.md). It avoids having to decide ahead of time what a meaningful new sentence should say.

For each numbered section of the Kitáb-i-Aqdas, try all 6,145,662 source positions outside its family. Count the complete word values in their given order. No switch, offset or crossing the end of an input work. Keep at least eight words, the shortest edited exercise. Save every maximal selection and all its initial stretches of length eight or more. Consume an advance past the paragraph end before starting from zero in the following section. A second, separate calculation lets the words continue through a boundary.

| Returned words | 8 | 9 | 10 | 11 | 12 | 13 | ≥14 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Occurrences | 412 | 172 | 83 | 33 | 11 | 1 | 0 |

Of 1,167,675,780 possible source-start and section pairs, **712** reach eight words. They give 710 different maximal readings and 1,196 occurrences when shorter prefixes through each maximum are included. The 67 source starts in 29 records reach 96 sections. A jump outside the section leaves **at most five** words by the same rule in the next one. Six more were required. This failure can be seen before reading any output. It limits what this particular boundary test can tell us.

To fit 14 full instructions, the [least distance](sections/minimum.csv) is 235 for a BH source and 257 for a BB source. The longest destination is only 178 words. The one thirteen-word route uses [BH01964 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01964&paragraph=3&lang=original) and §36. A check of [all 67 source locations](origins/sites.csv) places 509 of the 712 routes in alphabets, named letters or initials, 122 in formulae and series and 81 in more ordinary prose. Those are editorial classifications. [Rules](origins-plan.md) · [Subtotals](origins/totals.csv)

## Reading the results with the labels hidden

The score for neighboring words did not favor the best example under the real procedure. Repeating the same competition for the best passage 999 times per comparison gave [ranks](sections/ranks.csv) of 598, 588 and 497 out of 1,000 for reordered steps, steps with the first and all ones held in place, and reordered words. Low ranks would have favored the original. The three searches keep the total distance and the number of words.

The [separate reading plan](sweep-plan.md) covered 1,516 numbered items. Codex screened the whole list without the labels. [Decisions committed first](https://github.com/empyrien/wordofgod/commit/665c80cb) · [Revealed labels](sweep.csv)

| Origin | Connected | Unclear | No |
|---|---:|---:|---:|
| 710 selections | 2 | 12 | 696 |
| 710 reorderings of the same words | 0 | 9 | 701 |
| 96 uninterrupted extracts | 94 | 1 | 1 |

Even assuming independent, exchangeable pairs, two favorable differences would both fall on a specified side a quarter of the time. These pairs reuse material, and familiar wording may be recognizable. This count gives no persuasive statistical evidence.

The [follow-up](fragments-plan.md) mixed 13 selected cases, nine shuffles, two textual variants and eight ordinary excerpts. One further uncertain case, item 1030, had already gone to the [six-case panel](section-review/spans.csv). Three new AI readings per item gave at least two affirmative answers to **four of the 13 selections and four of the nine shuffles**. All eight ordinary extracts received three affirmative answers. These were deliberately enriched for likely readings. They cannot estimate overall response rates. [Votes](fragment-review/summary.csv) · [Responses](fragmentcards-answers/)

## See what changes

These are experimental selections. The English suggestions illustrate possible senses and open edges. They carry no textual or religious authority.

### 1. The alphabet and §14

[BB00005 ¶1426, word 8](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1426&lang=original) gives ه و ز ح ط ي ك ل. The steps are **5, 6, 7, 8, 9, 10, 20, 30**, reaching **5, 11, 18, 26, 35, 45, 65, 95**.

> فی المقام و الاجلال سبحان الرّحیم ذی الموهبة

All three readers could make sense of it. Roughly, “…in station and majesty. Glory be to the Merciful, the giver of bounty.” A pause separates an open phrase from a familiar praise formula. [An image of the alphabet](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj412.jpg) and [another source, p. 7](https://oceanoflights.org/file/Bab-BKW-19.pdf#page=7) support this part of the list. The [description of the letters](https://oceanoflights.org/bab-japa-11-16-fa/) gives no direction to use these particular jumps.

In [the Reference Library at §14](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#681538402), the expression for eighteen joins two words that the inventory separates, at 60 and 61. The same last two positions now give الملک الّتی. None of the three readers accepted the altered phrase as a whole. With the inventory text, 40 reaches 135, beyond the 107 words. The next value, 50, passes all 46 words of §15. Reading straight through instead begins الأشراق و فی الی, which does not resolve the problem.

Of 40,320 arrangements of the steps, 2,926 score at least as well. Of 40,320 orders of the selected words, 581 do. These are comparisons made after seeing the case. Reproduce with `show_words.py "$D/raw" section 42`.

### 2. A list of names and §173

[BH01964 ¶3, word 5](https://portlandiator.github.io/PI_browser/?id=BH01964&paragraph=3&lang=original) begins this selection with the conjunction after the first letter name. و حاء و زاء و واو و هاء yields 6, 10, 6, 9, 6, 13, 6, 7 and positions 6, 16, 22, 31, 37, 50, 56, 63.

> فی الفضل و البیان اقبل ربّه فی کلّ

Two of three accepted a fragment along the lines of “…in bounty and utterance, his Lord came forward in every …”. [§173](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#192637862) retains the selected forms. The next section gives no words. Without resetting, the next words اذا اذکر التّجرید do not supply an evident noun for the open construction.

The named letters on [NLAI BH4, p. 98, lines 4–5](http://bluefin.live/wp-content/uploads/2023/05/NLAI.BH4_.pdf#page=98) lack clearly visible final hamzas in three places. The alternative 6, 9, 6, 8, 6, 13, 6, 6 yields فی سمآء السّموات و طوبی ید نبّاضاً به. Zero of three accepted it. A small mark matters. On the initial reading, 149/1,680 step orders and 362/20,160 word orders score as highly. The site ID is 655.

### Other possible fragments

| Site | What seemed possible | Limitation |
|---|---|---|
| 191, §40 | Two votes for a reading about days and the Almighty | [BH00331](https://www.bahai.org/r/391626983) supplies the steps. Joining the conjunction in ونفسی in the destination changes seven selections. |
| 488, §129 | Two votes for an open construction with a quotation | Starts two words later than the §173 source. Omitting final hamzas changes the output here too. |
| 559, §148 | Two favorable readings in the earlier six-case panel | The same two readers also accepted the paired shuffle. The screen rejected both. Joining the two parts of nineteen changes the last three positions’ words. The next section gives only two. |

[Other readings and continuations](fragments/sections.csv) · [Unbroken sequences](fragments/continuous.csv) · [All order counts](fragments/orders.csv) · [Prior wording](fragments/overlap.csv)

## Repeat in the published edition

Both versions give **10,307** words overall. Twenty section lengths change. With the Library divisions we get 708 routes, 706 different outputs. Five sites disappear and one enters. Of the 705 routes retaining the same positions, 332 retain the exact words and 508 the normalized wording. The maxima remain 13 in the original section and five in the next. Splitting every nonjoining separator produces a further comparison, recorded separately.

A [second masked set](editions-plan.md) tested 200 distinct outputs specific to the Library version, the 200 reordered versions and 32 intact passages. No clear reading emerged in either set of 200. Two original-order and one shuffled case remained unclear. 31 ordinary passages were accepted. [Counts](editions/counts.csv) · [Decisions](edition-marks.csv) · [Key](edition-reads.csv) · [Code](editions.py)

An unchanged rule can be informative even when a typographic change disrupts it. To carry a claim about intention, an investigator would first need independent grounds for the chosen division and source order and a longer example that continues.
