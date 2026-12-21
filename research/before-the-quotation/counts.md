# Quotation context counts

The five-word screen gave seven positive comparisons after Holm adjustment. The two Bible comparisons for the Báb and the SK panel had too few items in their matched groups. The Bible comparison for the SA panel had five eligible sides and no shared forms on them.

## Coverage

| Citing panel | Works | Paragraphs | Words |
|---|---:|---:|---:|
| The Báb (BB) | 617 | 27,642 | 1,490,020 |
| Bahá’u’lláh (BH) | 11,417 | 75,732 | 3,881,339 |
| ‘Abdu’l-Bahá (AB) | 10,908 | 41,688 | 1,867,763 |
| SA | 150 | 8,862 | 1,951,789 |
| SK | 149 | 13,580 | 2,392,778 |

Citing paragraphs come from the Partial Inventory and 299 earlier editions, using the same reader as the written-number study. [Inventory snapshot](../partial-inventory/snapshot.json) · [Earlier editions](../points-and-direction/school-sources.json) · [Paragraph reader](../third-word/passages.py)

The eBible.org archive identifies itself as a public-domain Van Dyck text and has 66 books, 1,189 chapters and 31,104 numbered verses with 433,830 words after normalization. Only numbered verse lines enter the counts. The Qur’an file has 114 sūrahs, 6,236 numbered verses and 77,429 words. Both reference inputs are checked against their SHA-256 hashes. [Arabic Van Dyck USFM](https://ebible.org/Scriptures/arb-vd_usfm.zip) · [quran-json 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json)

## Primary comparison

| Reference | Panel | Distinct verses | Nonempty omitted sides | Tested sides | Mean weight | Expected weight | Observed / expected hit rate | Raw *p* | Holm *p* |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bible | BB | 6 | 11 | 0 | — | — | — | 1 | 1 |
| Bible | BH | 54 | 66 | 62 | 9.636 | 0.367 | 0.484 / 0.051 | 0.0001 | 0.001 |
| Bible | AB | 37 | 42 | 32 | 11.220 | 0.386 | 0.438 / 0.042 | 0.0001 | 0.001 |
| Bible | SA | 7 | 13 | 5 | 0.000 | 0.259 | 0.000 / 0.050 | 1 | 1 |
| Bible | SK | 7 | 12 | 0 | — | — | — | 1 | 1 |
| Qur’an | BB | 864 | 1,075 | 1,069 | 7.537 | 0.133 | 0.406 / 0.023 | 0.0001 | 0.001 |
| Qur’an | BH | 335 | 441 | 423 | 4.582 | 0.113 | 0.291 / 0.019 | 0.0001 | 0.001 |
| Qur’an | AB | 301 | 382 | 360 | 3.878 | 0.082 | 0.275 / 0.015 | 0.0001 | 0.001 |
| Qur’an | SA | 1,206 | 1,374 | 1,374 | 5.226 | 0.115 | 0.350 / 0.020 | 0.0001 | 0.001 |
| Qur’an | SK | 1,291 | 1,497 | 1,496 | 6.492 | 0.117 | 0.364 / 0.020 | 0.0001 | 0.001 |

The positive five-word results also have higher mean weights in the original direction than on the opposite side or at a distance. They stay positive after dropping the work with the highest sum of observed local weights. For example, in the Bible/BH panel, the equal-width paired means are 9.185 locally and 0.642 on the opposite side across 66 sides, and 9.392 locally and 0.201 at a distance across 65 sides. Removing BH00012 leaves 52 tested sides and a difference of 8.115 from their expected weight. The machine results give both paired means and separate off-diagonal expectations for each window.

These comparisons establish proximity and direction for the lexical effect under the counting rule. A variant of one word can interrupt literal matching in a continuous quotation. For example, the EXO 3:15 match in BH00193 ¶29 stops before Van Dyck اسحاق and the tablet’s اسحق. The following words resume the same verse and score as nearby reuse. The normalization can also give several readings to a single token and can mistake pieces of a word for attached particles or possessives. The presence rate and the unstripped comparison provide checks that rely less on the count of those readings. Three- and four-word seeds admit many more accidental matches, especially in the Bible panels. The shorter-seed and spelling comparisons in the output are descriptive sensitivities.

## Selection and measurement

1. Apply the inventory’s Arabic and Persian letter normalization, including folding the alif and yā variants, and remove vocalization and tatwīl. Remove the Qur’anic small wāw and yā signs before normalizing. Join detached **و** and **ف** to following words inside each paragraph or source verse.
2. Index runs of three, four and five consecutive tokens entirely inside each reference verse. An anchor must identify a unique token position in its reference. A repeated phrase in the same verse is ambiguous too. Extend the anchor literally in both directions inside the verse and citing paragraph. Record overlapping spans from any seed length and retain each eligible alignment for the prescribed tie-break. An ambiguous shorter anchor can lie within an alignment independently found by a unique longer anchor.
3. At a source-verse edge, check the end of the preceding verse or start of the following verse against the adjacent citing words. At least three exact words are needed to extend the protected quotation. Continue through further adjacent verses if a neighboring verse is matched in full. Check across Bible chapters within a book and within each Qur’anic sūrah. The matched continuation moves the edge of the context window and contributes to the readings suppressed as part of the quotation. A short or nonliteral passage across a verse boundary can remain in the context. Alignments can overlap, and an isolated exact run gives no grounds to call the surrounding words an independent utterance.
4. Exclude Isaiah 46 and 52 from the Bible results and exclude BH00243, BH00033, BH00505 and BH01217 from both reference tests. Within each reference and panel, keep one alignment per verse. Prefer the longest run within the cited verse, then the greatest number of omitted source words before capping them, then the lexically first work ID and earliest paragraph and token. The candidate export records the number of all alignments for the panel and verse and the number with the same normalized quoted words. Related copies aligned to different verses can still contribute to the results.
5. On each nonempty omitted side, compare the nearest twelve source words with the nearest 24 words on the corresponding side in the same work. The citing window can include adjacent paragraphs. Keep each literal reading and allow removing one initial **و**, **ف**, **ال**, **وال** or **فال** and one of the inherited endings **ك ه ي نا كم هم كن هن ها كما هما**. Count readings with at least three letters after any removal. The two-letter sensitivity admits lengths two and above. The unstripped version retains normalized tokens with at least three letters. Suppress every reading available in the protected quotation, even when that reading appears again in the local context.
6. Count the number of reference verses in which each reading occurs, independently for each reference and normalization. Exclude readings in only one verse and the 100 with greatest verse incidence. Break ties lexically. Record presence when any form matches. For each distinct shared form, add the natural logarithm of `(1 + reference verses) / (1 + verses containing that form)`. A form contributes once per side. A nonempty omitted side with no shared form contributes zero. In the matched comparison each included side has equal weight, whether one or both sides of the citation qualify.

## Matched windows and controls

Match only within the same reference, panel, side and omitted word-count band of 1, 2–3, 4–6 or 7–12. The primary comparison requires full 24-word windows so every donor supplies exactly the original count. It also requires at least five items in a group. The expected weight of each item is its mean against the other windows in that group. The null shuffles windows uniformly within groups, so a shuffle can return a window to its original item. The observed permutation statistic is the overall mean score minus the fixed off-diagonal expectation. There are 9,999 shuffles with seed 4613. The one-sided probability includes equality and uses a plus-one correction. Holm adjustment at 0.05 includes the two sparse tests with assigned probabilities of one.

The shorter-window sensitivity adds windows of 1–23 words when at least five like-sized items remain in the same group. No such groups met the threshold, so the tested counts and probabilities equal the primary comparison. All available shorter windows still enter the descriptive local scores and the paired controls. The opposite-side control uses the nearest words on the opposite side of the same protected citation. The distant control skips 48 words from the original edge before taking a window in the original direction. Paired comparisons shorten both windows to the smaller of the available lengths. Off-diagonal expectations for those controls are computed with other paired items in the same omitted-size band, direction and exact window length, again with at least five items. Those expectations describe the matched subset of the paired comparisons. A zero-length pair contributes nothing to this summary.

The work sensitivity averages the differences first within each work and then equally across works. It uses 9,999 random work-level sign flips to show how sensitive the result is to treating the work as the unit. This comparison relies on sign symmetry and does not establish independence across works. Repeated formulas, collections, parallels and commentary can link observations inside and across panels.

## Audit files

- [Coverage](coverage.json) gives counts before and after selection, shared anchor window counts, and selected alignments with overlaps or adjoining verse continuations.
- [Tests](tests.csv) gives the ten primary tests and the results by seed length and normalization. [Strata](strata.csv) gives sample sizes, directions and means for each comparison group. [Controls](controls.csv) gives matched and paired comparisons and work-level sensitivities. Direction 0 precedes the citation and direction 1 follows it.
- [Candidate locations](candidates.csv.gz) records every unique-anchor alignment, its flags and the thresholds at which it was retained. [Ambiguous anchors](ambiguous.csv.gz) records shared seeds separately, including the first citing location, the number of citing windows and all reference positions. The [scored sides](scored-sides.csv.gz) give each local score, including zeroes and cases outside the primary test. All positions are inclusive and start at one after normalization and joining.
- [Common forms](common-forms.csv) records the 100 exclusions for each reference and normalization. [Ranked witnesses](top.csv) gives up to ten citations per reference for each of BB and BH based on the mean across their nonempty omitted sides, including zeroes where available. A citation can be ranked even when it falls outside a group large enough for permutation. [Known Isaiah passages](known.csv) gives the matching passages in the initiating examples and the three sets of lexical scores.

Run with Python 3.12 and NumPy 2.3.5 from this directory. The four inputs are the pinned Partial Inventory `data/collection` directory, the earlier-edition DOCX directory, the Qur’an JSON and the Van Dyck USFM ZIP, in that order. The first command writes the machine files to the output directory. The second reruns the analysis in a temporary directory, compares each machine file and independently checks the primary adjustments.

```sh
python3 -B study.py "$collection" "$school_docx" "$quran_json" "$bible_usfm_zip" "$output"
python3 -B verify.py "$collection" "$school_docx" "$quran_json" "$bible_usfm_zip"
```
