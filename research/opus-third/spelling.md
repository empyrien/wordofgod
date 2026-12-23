# What survives a two-letter allowance?

[Original plan](span-plan.md) · [execution note](span-log.md) · [supplement on endings](endpoint-plan.md) · [first records](trial/check-span2/summary.json) · [all 43 exact ending positions](trial/boundaries1/all-ends.json)

**No proposed join in the full seven-word study was found, even allowing up to two single-letter edits over the entire central span.** Each search included four matching words before the whole overlap and four after it. Isolated endings, individual words with similar numbers, and longer passages that omit a word in the middle do not meet that condition. The companion studies of particular manuscripts stand separately. No mechanical test can determine what was lost in an unavailable copy.

| Source group | Records | Matching words | Rows within two edits | Original whole exact occurrences |
|---|---:|---:|---:|---:|
| Báb and Bahá’u’lláh | 12,312 | 5,616,109 | 177 | 14 |
| ‘Abdu’l-Bahá | 10,908 | 1,867,537 | 6 | 1 |
| First lines of other catalogue items | 93 | 1,396 | 0 | 0 |
| Súrihs of the Qur’án | 114 | 77,429 | 0 | 0 |
| [Earlier comparison works](../order-clues/prayer-sources.json) | 10 | 1,169,591 | 0 | 0 |
| **Total** | **23,437** | **8,732,062** | **183** | **15** |

These are searchable records, including brief first lines and repeated witnesses. The count is not a count of independent works.

## Why there are hits in this table

The full search reported 24 rows. There are seven proposals, three deliberate negatives, one known case and **thirteen already represented** under the generous definition of prior occurrence. These thirteen were listed but excluded from the test. All 183 returned rows above belong to this last group. The known case e2ff45, built with one family omitted, matched that family under the generous rule only. One excluded case shares its wording. [This is why the audit preserves the role as well as the ID](span-log.md).

The 183 rows count all of the following separately.

* Matching words, including the primary treatment of wāw, concatenated without spaces.
* Normalized written words retaining wāws and using the displayed overlap.
* The same with the second source's rendering of the overlap.

After removing duplicates between views there were **83 distinct spans** (target, record and both endpoints). Under the most favorable view, 22 required zero edits, 16 one and 45 two. A search with no spaces or normalized letters can agree even when the original division into matching words disagrees. The two overlapping renderings of every proposed item agreed when joined after script normalization. Several differed to the eye under the more conservative reader display. No alternate rendering created an independent passage.

## What happened next

For each target and record count each ending once. The ten words following the ending are compared in position with the next ten words in the right source. A position with several possible starts is not several confirmations. Every reported endpoint below had ten words available on both sides. These rows overlap. **Do not sum the rows.**

| Method | Distinct endings | At least first word correct | All ten in order | Total words right in place |
|---|---:|---:|---:|---:|
| Whole exact in original keys | 15 | 14 | 4 | 118 / 150 |
| Through two edits, any of the three views | 59 | 42 | 28 | 409 / 590 |
| More generous word matching with all four right words contiguous | 43 | 40 | 16 | 336 / 430 |
| Of those 43, beyond exact occurrences | 28 | 26 | 12 | 218 / 280 |

The search within two edits touched 10 excluded queries in 26 catalogue records. The third row touched 12 in 27. They share 26 endpoints. Of the 59 in the second row, 29 were in the two source families, 19 in other families already supporting the overlap, and 11 were outside these labels. Of those 11, seven continued for all ten. Of the 43 in the third row, 18 were in source families, 12 in other supporting families and 13 outside. Of those 13, four continued for all ten. The label “outside” does not exclude quotation or two records of the same work. See [the two pairs in one quotation](sun-plan.md). The only whole exact occurrence outside these family labels was AB00021 for b2961f.

The [first audit](span.py) also records the endpoint of the original detector's shortest local window. None of its 75 text and target combinations ended with all four final words **at that exact window endpoint**. That detector can stop at the third word. The [second audit](endpoint.py) therefore enumerates every possible complete four-word right boundary in those same texts. All 15 whole exact occurrences from the separate edit search were recovered with exactly the same continuations. This is a check on a descriptive table, not a change to the original scores.

These ten-word comparisons use a known right-hand source, not a prediction supplied by readers. For the seven proposals there was **no external whole-span match eligible for this test**. For a different question, what could a reader continue from the constructed path alone, see [the case notes](passages.md).

## Reproduce

Run from this directory. With no arguments the two scripts exercise their invented examples. Supply the original verified archives, a working copy of the full trial with the expected study filenames, [Qur’án 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) and the ten files in the [fixed list](../order-clues/prayer-sources.json). Output directories must be new. The exact run digests are in [the summary](trial/check-span2/summary.json).

```
python3 -B span.py
python3 -B endpoint.py
python3 -B span.py COLLECTION SERIES QURAN_JSON PRAYERS OUT_SPAN
python3 -B endpoint.py COLLECTION trial OUT_ENDS
```

`endpoint.py` reads the small published outputs under `trial/check-span2` and `trial/k7`. Inspect the included per-hit words, lengths, leading agreement, source positions and distances rather than treating the best continuation in a repeated work as a new witness.
