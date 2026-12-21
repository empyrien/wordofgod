# How unusual is the 260 example?

[Read the passage](tears.md) · [Initial forecast](ninety-plus-plan.md) · [Follow-up after seeing two pairs](tears-plan.md) · [After reading the prayer](generosity-plan.md) · [Sensitivity to word length and range](robust-plan.md)

**The prayer deserves attention as a literary example. It does not pass a new-work test.** Which combinations were counted matters more than the simulation error. No statistical result below has been corrected for the whole research programme. The window, the endpoints and the minimum word length were not all specified before seeing the text. None of these rates is a probability of divine intent, coincidence in this particular work or absence of a further teaching.

## From a particular word to two phrases

* In 11,661 BH records the normalized search for مكر including a possible conjunction and article finds **225** sites. The exact written form alone occurs **211** times. The primary prediction of ملك قدوس within 100 or even 250 of that word is absent. This holds also for the reversed order. The only adjacent form in the BH panel is الملك القدوس in three records. Two transmit the same address to the Tsar. The third is an invocation at [BH03245 ¶1](https://portlandiator.github.io/PI_browser/?id=BH03245&paragraph=1&lang=original).
* Allow any pair of consecutive words with a combined value of 260, both words fully within 20 places of مكر. The [first search](triangle-totals.csv), dropping an initial article, gives **six** pairs in five records. The only pair to repeat is محبوب عالميان and its order stays fixed. There is no reversed-pair replication. Four other target totals from 250 through 270 give **more** pairs (251, 258, 259, 265). The first broad substring screen admitted مكرّر and similar unrelated forms. The [restricted lexical repetition](tears-narrow.csv) returns ten 260 links over 446 lexical candidates, retaining the two in the prayer. Neither filter constitutes a root analysis.
* The [literal repetition](balance260-centers.csv) keeps the article. Of **5,564** eligible BH tokens totalling 260, only two have two non-overlapping 260 pairs in that window. One repeats يلقي على twice, before كمر in [BH06226 ¶2](https://portlandiator.github.io/PI_browser/?id=BH06226&paragraph=2&lang=original). In Arabic context كمر is part of “like the passing of lightning”. The other is the prayer. When the article is removed, [BH05419 ¶3](https://portlandiator.github.io/PI_browser/?id=BH05419&paragraph=3&lang=original) also qualifies for four different words. حسين قبل stops short of علي in an address, نطق الاسم is after الكرم, and both pairs do not follow the anchor. It fails the proposed order.
* For **all** totals, 241 of 3,063,971 literal eligible BH positions have such a pair of pairs with four distinct words. The two pairs need not be related grammatically. Of [4,343 close sums](phrases-near.csv) with no anchor requirement and with the pairs two to eight positions apart, there are 3,705 distinct ordered four-word groups. Some recur across many records. Keeping both phrases together but reversing their order is far more common than reversing all four words.

The primary calculations on paired words count tokens made of at least three recognized letters, count written letters once and assign isolated hamza one. An unknown character disqualifies a word. Short tokens still occupy their places in the stream. The article convention drops initial ال, وال or فال. It does not strip a possessive ending, guess at a root or identify morphological boundaries.

### What if only the target moved?

Keep every two-word sum fixed. Allocate the actual number of exact مكر labels without replacement over all token positions in each record. A possible anchor must sit outside both pairs. If h of N positions qualify and k labels are distributed, the no-hit probability for this work is C(N−h,k) / C(N,k). Multiply the no-hit probabilities over all works. This conditional comparison keeps the candidate phrases and the presence of مكر in the same work. It deliberately asks only about proximity.

| Event somewhere in BH | With the observed words in place | Conditional rate of at least one |
|---|---:|---:|
| مكر near two disjoint 260 pairs using four different words | 1 | 18.67% |
| Both pairs after مكر and both second words ending in ي | 1 | 8.15% |
| Any 260 word near two disjoint 260 pairs with four different words | 1 | 54.20% |

In the first row just three records could yield a hit. There are 33 eligible positions out of 82,792 in BH00004 with eight anchors, 30/4,829 in BH00079 with two and 32/184 in BH04748 with one. In the second row all 15 opportunities lie in the prayer. This is an exact conditional calculation. See [work-level counts](balance260-null.csv) and [results](balance260.json).

## Keeping letters, changing their values

The next question uses **every three-letter starting form with distinct letters** in the full BH panel. The last form must be a nontrivial reordering of it. Keep at most 40 positions including the two ends. Between them, two adjacent pairs of different words must each add up to the starting word. The four intervening words must all be different, contain at least three letters each and fit wholly within the first 20 after the initial word. Distinct letters ensure there is only one ordering label per endpoint pair.

The 40-position limit and rotation are follow-ups to one observed case. In the [article convention](scramble.csv) 4,305 endpoint pairs could fit at least one four-word group, of which 4,287 could do so in the first 20. Moving the first letter to the end gives 931 and 925 respectively. In the [combined search](scramble-targets.csv) there are 6,681 eligible opportunities for the shorter phase after deduplicating identical transformations of the same positions. We included exact forms, dropping the article, and a separate broad rule for an attached conjunction and article. Keeping the precise written endpoints on both sides yields **zero** full results. Removing the article from الكرم yields **one**, the exposed example. Even the other panels (earlier commentary, devotions, the Báb, ‘Abdu’l-Bahá, Shaykhí works, the Qur’án, reference volumes, typed copies and updated records) give **zero** qualifying cases of any nontrivial order in this particular screen. Some of these sources overlap.

For each draw assign one new alphabet across the **entire** BH panel, preserving order, lexical repetitions, letter frequencies, all spans and the actual anagram pairs. Use all five nontrivial arrangements and all three endpoint conventions together. The same draw applies to all tests within a column. Hold ء fixed at 1. A decimal band means 1–9, 10–90, 100–900 or 1,000 in ordinary abjad.

| Changed values | At least one hit, inner pairs within 20 | At least one hit, pairs anywhere inside the 40 |
|---|---:|---:|
| Permute all 28 values | 227 / 19,999 (1.14%) | 452 / 19,999 (2.26%) |
| Within bands | 413 (2.07%) | 834 (4.17%) |
| Within bands, keep مكر | 562 (2.81%) | 1,099 (5.50%) |
| Within bands, keep every letter of ملك قدوس and مكر | 753 (3.77%) | 1,720 (8.60%) |

The last row preserves the motivating Báb equation for **bare** forms. The article is on both sides of the written equation and cancels. Holding the letters of the bare equation fixed also fixes ل, but not ا. These comparisons control the number of places examined in a fixed search. They do not account for choosing this search after viewing the text.

### A strong sensitivity check

Take the first 9,999 of the last row's alphabets. Hold the endpoint permutations, document boundaries and letter assignments the same. Count an event anywhere in the panel. [All choices](ranges.csv) · [All observed positions](ranges-hits.csv)

| Eligible text, within 40 | Forward, paired words within 20 | Within 20 of either end |
|---|---:|---:|
| At least three letters each | 359 / 9,999 (3.59%) | 600 (6.00%) |
| Also allow one- and two-letter words | 4,728 (47.28%) | 5,578 (55.79%) |

Permitting short words but allowing just the article convention yields 3,172 / 9,999 forward. Widening the interval to 100, still requiring three letters but permitting the inner pairs anywhere, yields 5,789 / 9,999. Many loose matches contain particles or cut across phrases. The short-word rule changes what the reader could plausibly call an object. Its large effect is why **a single reported percentage would mislead**. Inspect the [222 example](palindromes.md) arising from these very controls.

## Does grammar distinguish it?

[Verb screen](tears-verbs.csv) · [Generic frames](phrases-parallel.csv) · [Reshuffling](phrases.json)

* In BH, 107 lexical occurrences of second-person “see/hear” or the reverse within eight tokens gave 62 with two disjoint pairs and four different words immediately following the verbs. Eleven pass the length and alphabet filter. One is equal, the example that suggested the test. Including short words gives 1/38. Across persons and languages in BH the corresponding counts are 1/28 and 1/121. Across all panels, 1/137 passes the stricter comparison. These are candidate word forms, not 137 confirmed parallel clauses. In particular ترى can have other subjects.
* The more generic filter looks for a possible verb with two following words, then و separate or attached and another possible verb with two following words. It finds 1/1,574 with equal totals, including 1/60 where both second words end in ي. Permuting whole second phrases across these positions 9,999 times gives at least one match 7,325 times in the full set, 654 in the subset. Permuting single tokens within length and final-letter groups yields 7,534 and 436. All reshuffles require four different words for a match. The final ي can have several functions.
* Among the eleven second-person examples, none has another eligible example within the same record. A within-work shuffle cannot move the relevant phrases at all. Across these eleven, 942/9,999 whole-phrase and 3,032/9,999 matched-token shuffles give a hit. These conditional tests are small and contain the source of the hypothesis.
* There is a different sense pair in [BH00039 ¶14](https://portlandiator.github.io/PI_browser/?id=BH00039&paragraph=14&lang=original) and [BH03316 ¶5](https://portlandiator.github.io/PI_browser/?id=BH03316&paragraph=5&lang=original). زفرات قلبي and عبرات عيني occur in opposite orders. Their totals are 830 and 813. The difference 17 was noticed on reading them. There is no nearby prescribed equality or direction in those two sums.

### What actually reverses in other works?

For each of the 3,705 distinct four-word groups above, ask whether a different BH record contains that wording in the following order, allowing a gap between the first pair and second pair. Counts are unique *source groups*, not corpora of independent witnesses. [All orders](ranges-orders.csv) · [The original pairs across records](phrases-repeat.csv.gz)

| Target order | Within 8 positions | Within 40 | Within 250 |
|---|---:|---:|---:|
| 1234, unchanged | 287 | 556 | 841 |
| 3412, exchange the pairs | 130 | 387 | 715 |
| 2341, first to last | 2 | 3 | 6 |
| 4231, exchange ends | 0 | 1 | 4 |
| 4321, reverse all | 0 | 3 | 6 |

The exposed four words give no case of any of these in another BH record at 250. At unlimited separation 1,069 groups have a pair exchange, including **24** where both second words end in ي. The Tablet of the Maiden is among them. The ordinary preservation of phrase order is a substantial competing explanation for the preference for whole-pair exchanges.
