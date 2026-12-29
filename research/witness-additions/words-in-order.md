# Is the order doing anything measurable?

**Yes for familiar words near one another in the present Arabic edition. No demonstrated advantage for distinct words with equal numerical value. No continuous new Arabic recovered.** The distinction matters. A numerical rule can appear to produce good connections merely by preserving some of a book's visible literary organization.

## Change only the order

An example anyone can check in [the Arabic](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2) is **حصنی**, “My stronghold,” in 9 and 10. In the published order these sayings touch. In the [two justice-first copies](hidden-words.md), 10 is near the front and 9 near the end. Remove the invocation and keep the **same modern Arabic bodies** everywhere. Only change the order of their labels. This is a test of order, independent of scribal spelling and actual variants. It cannot reconstruct a lost exemplar.

Use the 67 common sayings, excluding 55, 66, 68 and 69. As in the [earlier study](../hidden-words-order/README.md), treat each distinct normalized word of four or more letters as present or absent. Weight rarer words more, using all 71 bodies to fit the weights. The lexical score is cosine similarity. For the numerical comparison, replace each exact match by the distinct word pairs matching in **both length and abjad**, excluding identical or rearranged letters. Keep the same weights and norms. Count exact matches of address separately.

| Arrangement | Joins sharing a qualifying word | Mean word overlap | Mean numerical score | Adjusted p for word overlap |
|---|---:|---:|---:|---:|
| Standard | 24 / 66 | .03060 | .00886 | .00012 |
| INBA 36 | 13 / 66 | .01118 | .00653 | 1 |
| Princeton 22 | 12 / 66 | .00984 | .00653 | 1 |
| Columbia | 14 / 66 | .01471 | .00778 | .607 |

[Protocol](numbered-lines-plan.md) · [Joins](hidden/links.csv) · [All twelve comparisons](hidden/weights.csv). Each order retains its own ends, with 99,999 randomly permuted interiors. Tail probabilities include the observed case. For published lexical overlap there were zero draws as high. Holm adjustment covers all four orders and three measures. No numerical or address test crossed .005. This uses the already studied published arrangement and the same bodies. It is a comparison with alternative witnesses, not an independent replication of the previous published-order observation.

### Directly testing the difference

A significant test for one order and a weak test for another would be insufficient. We [specified a direct comparison](neighbors-plan.md) after seeing the first table. Give each number a replacement body once per draw, and apply that same assignment to **all** orders. That preserves their shared joins and differences. Keep 1, 2 and 71 fixed. Compare the standard score to the **best** alternative on every draw. Then restrict the assignments further to the same address and the same shorter or longer half within each address class by distinct word count. The stricter version fixes 12 of the 67 bodies.

* The observed lexical advantage was .01589. Zero of 99,999 unrestricted and **20 of 99,999 restricted** relabelings equaled or exceeded it. [Adjusted p-values](hidden/contrast.csv) are .00004 and **.00063** across the four follow-ups. Both numerical comparisons have adjusted p above .25.
* Delete any single body and the minimum lexical advantage is .00910. Delete any five consecutive bodies of the restricted published list from all orders and the smallest advantage is .00665, after removing 8–12. Removing the ten most widespread words leaves .01049. [All deletions](hidden/deletions.csv).
* Keep 21 consecutive groups of three in place, reverse the inside of each or leave it alone. Only 22 boundary joins can change. In the published ordering 2,209 scores exceeded the observed one and 12 tied in all 2,097,152 choices, a descriptive tail of .001059. [Exact enumeration](hidden/flips.csv). The overlap measure is symmetric, so this cannot tell which way to read an entire book.
* The older [four-at-a-time test](hidden/quartets.csv) favors the given middle pair over exchanging it in 10 groups, favors exchange in three and ties in four in the published Arabic. The corresponding counts are 3/4/10 in each justice-first witness and 4/4/9 in Columbia. At the [two actual exchanges](hidden/swaps.csv) only one gives a lexical preference, for the sequence in 36. Neither gives a numerical preference.

These are artificial reference distributions, not estimates of the probability of a particular theological explanation. A redactor grouping sayings by theme, repeated formulas or deliberate verbal echoes could give such results. The four orders are not independent. The tests do not establish who made any arrangement, or why.

## Would a reading rule produce language that continues?

The [language experiment](neighbors-plan.md) does not require a predetermined sentence. For each order take the first word of each body, or the last, fifth, ninth, nineteenth, ninety-fifth or 361st. A separate rule takes words immediately following a word of value 19 inside that body. Keep the chosen words in order. No reordering, filling in, dropping awkward words or restarting. [Coordinates](hidden/strand-positions.csv) identify every token.

* Per order the first four rules give 67 words each and the nineteenth gives 32. No body was long enough for 95 or 361. Only **one** word after 19 qualifies here. For that rule at meaningful scale see the [larger test](../after-nineteen/README.md).
* For the 20 assessable readings, require every successive three-word group in a stretch to occur elsewhere within a paragraph. The longest [runs](hidden/strands.csv) are three words with other Bahá’u’lláh material as reference and four with the Báb. **This is a poor exclusion test.** Only 57 of 632 genuine 12-word stretches from the source itself pass against other Bahá’u’lláh material, all from four sayings. Zero pass against the Báb. [Genuine-text controls](hidden/trigram-calibration.csv).
* We therefore [specified another test](fluency-plan.md) before fitting it. Use only comparisons from the ‘Abdu’l-Bahá inventory. Mix evidence from whole spellings and short features of the beginnings, endings and lengths of words. This gives an unseen phrase a chance, with no target wording. At nominal p < .05 the measure recognizes **35/58** genuine first fragments and **6/58** scrambled controls. Median p is .021 and .501 respectively. These are overlapping, imperfect diagnostics. [Calibration](hidden/sentence-controls.csv).
* Compare each whole reading and its best consecutive 12 with 19,999 shuffles of **its own words**, repeating the search for the best window on every shuffle. The strongest whole reading, standard final words, gave unadjusted p .08075. The strongest window was final words in 36, starting at position 12 with 44 words remaining. It gave .01355 before correction and **.542** after accounting for 40 opportunities. The next twelve do not continue a clear statement. No sequence met the statistical threshold. [All outcomes](hidden/fluency.csv).

A failed detector does not exclude every possible message. This experiment gives no reason to privilege any of these fixed extractions. A different rule must justify its start, unit, manuscript and continuation before inspection. The language standard remains intelligible, sustained, unedited Arabic or Persian that survives fair comparisons.
