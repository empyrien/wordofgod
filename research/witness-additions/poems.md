# What fits between two refrains?

Three pieces of intelligible Arabic appear when two incomplete electronic texts of the *Tablet of the Immortal Youth* (BH00729) are compared. **All three are already in the published Arabic.** They give us a test with a verifiable answer. They also show why a collection can have the expected count and still mislead us about the words or their order.

The [initial plan](poem-plan.md) records two sites noticed in the transcription of INBA 36. Both were checked on the pages before looking in the printed text. The comparison in the other direction, the statistical choices and the third site below are follow-ups after seeing the printed text.

## A single repeated phrase gives a ruler

In [*Days of Remembrance* 27](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/days-remembrance/5#980486880) each of the first 34 Arabic sections has one **فیا بشری**. The next section changes form. Use the words from one occurrence up to the next, cutting immediately after the marker at the first end and before the next marker at the far end. This puts the last part of one section and the beginning of the next in the same interval. For comparison, see the [published translation](https://www.bahai.org/library/authoritative-texts/bahaullah/days-remembrance/5).

| Where to look in the Arabic | What the shorter text joins | What can be checked between the markers | Printed pages |
|---|---|---|---|
| 8 to 9 | The electronic inventory ¶9 goes from the Point and the sciences to the ending about unveiling. | Knowledge, the Rider, Salsabíl and the cry of those behind the veil of power. The companion supplies this 71-letter interval with three edits. | [93](https://reference.bahai.org/fa/t/c/AT/at-93.html) |
| 14 to 15 | The typed companion to 36 runs from the Maid's appearance to the ending of 15. | The ending about beauty and the next appearance. The inventory supplies this 58-letter interval with one edit. It is visible on [handwritten p. 465, lines 3–4](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=466). | [94](https://reference.bahai.org/fa/t/c/AT/at-94.html) |
| 32 to 33 | The inventory ¶32 joins the rising of those in heaven to the ending about a glance. | The trumpet, then the turn to those on earth. **All 59 normalized letters** agree in the companion and the published text. | [97](https://reference.bahai.org/fa/t/c/AT/at-97.html) |

The following is a structural sketch. Read each row from left to right. A dot stands for a missing interval. Each bar represents a repetition of the same exclamation.

```text
                                    8 to 9            14 to 15           32 to 33
inventory                          |   ·   |         | beauty |         |    ·    |
companion to INBA 36               | know. |         |   ·    |         | trumpet |
handwritten 36 and published text  | know. |         | beauty |         | trumpet |
```

The labels identify the passage about knowledge, the one about beauty and the one about the trumpet. The two checks in the plan passed. Both images show the longer reading, on [464 below the break](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=465) and [465 near the foot](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=466). I counted 11 and 23 refrains on those pages. Two further printed checks give the same 34, with the same three sites. [*Ayyám-i-Tis‘ih* 92–97](https://reference.bahai.org/fa/t/c/AT/at-92.html) has 2, 7, 7, 7, 8 and 3. [*Áthár-i-Qalam-i-A‘lá*, no. 414, printed pages 841–844 of the combined volume](https://bahai-library.com/bahailib/567.pdf#page=880) has 8, 9, 10 and 7. Use the item number to locate it. The electronic catalogue's p. 203 does not take you to the right place in that PDF. I did not verify the London manuscript entries. The editions may be related.

## Could two imperfect copies alone locate these three seams?

Yes, retrospectively. [The program](poems.py) compares two electronic texts before using any words from the published edition to check the answer. This exercise was developed on the case itself. Success here alone cannot establish how well it generalizes.

1. Count the marker after normalizing letters. A strict search counts **32 in each**. In the companion the two spellings نیا بشری and فیا بمشری take the count to 34. In the same transcription the section about the ring inscription occurs twice. Intervals 5 and 6 differ by one letter. The handwriting on p. 464 shows it once. Set aside the second of two consecutive intervals at most one edit apart for this comparison. This leaves **32 and 33**.
2. Compare every interval with every interval in the other copy. Include the initial and final tails. Require a unique closest match in **both** directions and at most 30% letter edits divided by the longer length. Keep source order and refuse to fit two unmatched runs into the same space. There are 32 shared units including the two ends. One unit belongs only to the inventory and two only to the companion. The joined list has 35 units bounded by **34 markers**. The mapping is unchanged at thresholds of 20, 25, 30, 33⅓, 40 and 50 percent.
3. As a check, try every ordered placement of each shorter list in the published one. Minimize total letter edits across matched units. With the tails fixed, the best placements cost 13 versus 42 edits for the next closest of 528 choices, and 141 versus 171 for the next closest of 33. Releasing the tails gives the same answer. Every position agrees with the two-source comparison. [All intervals](poems/refrains.csv) · [Details](poems/results.json)

This recovers where the pieces belong. It does not restore every letter. A jump between repetitions is a plausible explanation for the shorter readings. The break within repeated wording often cannot be placed at a unique letter. These are comparison coordinates. They do not establish where in transmission a change happened, who was responsible or which reading came first.

## The Persian test and a failed forecast

The [official poem](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/3) *Rashḥ-i-‘Amá* (BH03230) has twenty couplets. Here is the order using those numbers.

| Copy | Order | Count |
|---|---|---|
| [INBA 30, pp. 165–167](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=86) | 1–4, 6–20 | 19 |
| [INBA 36, pp. 460–461](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=461) | 1–4, 6–8, 10–20, then **9** | 19 |
| [*Má’idiy-i-Ásmání* 4, pp. 184–186](https://reference.bahai.org/fa/t/b/MAS4/mas4-184.html) | 1–4, 6–20 | 19 |

My first impression was wrong. The fifth line on the first page of the poem in 36 is hard to read at its beginning. Its remaining words and its second half point to **6**. In [30, right page, fourth line](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=87) the same line is clearer. Both lack **5**. In 36 the two centered halves of the Kawthar verse follow 20 on [the next page](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=462). In 30 they occur between 8 and 10. All 38 typed couplets have the assigned number as their unique closest match by letter edits among the twenty. The published forecast of 6 present and 9 after 8 passed. A joint absence of 6 and movement of 9 across both copies failed.

Variant texts have [long been discussed by Stephen Lambden](https://hurqalya.ucmerced.edu/node/79). His [work in progress on 36](https://hurqalya.ucmerced.edu/node/390/) displays the Kawthar verse in the body and explicitly describes an ongoing collation. Check the images when studying the written sequence. Placement at the bottom of a page could be a late supply of a missed line. No reading instruction is inferred.

I repeated [the existing calendar test](../calendar-poem/README.md) without rotating, reversing, changing spellings by hand or moving the cuts after 3, 7 and 13. For each order I used the typed companion, including its errors, and then held wording fixed with the corresponding nineteen published couplets. The last two comparisons isolate order from spelling and wording. None scores a single assigned month at its own position. Among 816 possible triples of breaks, the number at least as strong as the proposed three on the word-set comparison is 329 (typed 30), 563 (typed 36), 590 (published wording in 30 order) and 352 (published wording in 36 order). All raw one-sided values exceed .40. These related readings provide sensitivity checks. They are not independent trials.

[Position by position](poems/verses.csv) · [Complete results](poems/results.json) · [Reproduction instructions](README.md#replay)
