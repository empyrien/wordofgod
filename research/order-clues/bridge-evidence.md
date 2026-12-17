# Checking the cross-Tablet links

17 December 2026 · [Read the examples](bridge.md) · [Study plan](bridge-plan.md) · [Reading standard](../../READING.md)

## What the numbers count

[PI Browser revision c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) supplies the original-language texts and catalogue IDs. Take one representative per [known family](../text-families/README.md). We use “Tablet” informally. The 11,414 eligible BH records include prayers, compilations and quotations, and some contain secretarial language. A different record does not guarantee independent composition. The whole corpus has previous research exposure. The choices made during capacity screening are listed in the [first plan](bridge-plan.md).

Use [the written alphabet](../equal-names/partners.py) and [the preceding normalization](refrain.py). Include the article, join standalone و to the next word, fold variant alifs and final ى, count written ئ as 10 and ؤ as 6. The baseline ignores shadda. No translation or English gloss entered selection. Positions begin at one in the whole joined work.

The [list of candidate epithets](bridge-titles.txt) was selected from an alphabetical list of 231 forms before opening the successor words. We retained 191. Of these, 186 actually occurred in qualifying strings. The list provides a practical filter, with ambiguous words, omissions and possible false positives. Use every maximal run of at least two listed words after هو, لهو, انت or لانت. That gives 41,126 slots in 16,202 runs. Blanking one slot at a time yields 8,503 different expressions, or frames. Require different works, distinct spellings and an otherwise identical frame.

## Are more title pairs equal than expected?

Of 47 pairs of attested title spellings with equal totals across records, 19 can fill the same slot. Here is the comparison over **all** pairs that fit a shared slot, without weighting frequent forms more heavily. Each tail includes the observed assignment and ties among 9,999 comparison assignments.

| Comparison | Possible pairs | Equal | Mean with shuffled letter weights | Upper tail | Mean with reassigned titles | Upper tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 4,487 | 19 | 15.22 | .1340 | 12.79 | .0200 |
| Remove the known pair | 4,486 | 18 | 15.15 | .2033 | 12.78 | .0450 |
| Final title only | 2,076 | 10 | 6.45 | .0737 | 6.13 | .0567 |
| Within the first half | 2,899 | 11 | 7.58 | .0968 | 8.25 | .1553 |
| Within the second half | 3,049 | 9 | 5.46 | .1005 | 8.82 | .5345 |
| Pairs present within both halves | 1,979 | 6 | 2.75 | .0616 | 5.55 | .4963 |

The first control keeps ا and ل fixed and permutes the other weights within units, tens and hundreds. It preserves equality for anagrams and equivalent spellings. The second keeps the vocabulary and the true weights fixed, exchanging title identities in the observed graph within length and frequency bands. Of 186 labels, 175 can move. This second control can separate anagrams and disrupt familiar collocations. The two comparisons ask different questions. The precondition for an enrichment claim was agreement of both tests at .05, also after exclusion. The halves use the prior hash split, here including BH00181 by its hash. These are robustness checks in one corpus. [All pairs, frame texts and scores](bridge-scores.json) · [Trials](bridge-trials.json.gz)

### Is there a three-way match?

One [follow-up](bridge-triple-plan.md) was motivated by a particular long phrase. We checked all 585 frames with at least one eligible triple drawn from three distinct works and using at least two different letter count vectors. Only **هو الفرد الواحد المقتدر العزيز** had a three-way equality. Its 27 occurrences admit **14** different next titles. Six use one of three forms worth 172. The other 21 include [الودود](https://www.bahai.org/r/557338943) and [المختار](https://www.bahai.org/r/271058973).

| Reading after the five shared words | Occurrences | Written | Counting the marked double consonant | Check |
| --- | ---: | ---: | ---: | --- |
| الأعلم | 1 | 172 | 172 | [BH09698 ¶40](https://www.bahai.org/r/454126753) |
| العلّام | 1 | 172 | 202 | [BH00744 ¶4](https://www.bahai.org/r/571360251) |
| المنّان | 4 | 172 | 222 | [BH02003 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02003&paragraph=2&lang=original) and [INBA 41 p. 196, lines 2–3](https://www.datocms-assets.com/74307/1659043431-inba_v041.pdf#page=198) |

The first two are anagrams after normalization. The third equality is the previously known comparison. The manuscript confirms the third word, with the letter doubling convention evaluated on the inventory spelling. In the broad key comparison, the upper tail for a triple somewhere was .3207, and for a qualifying frame with at least five other words it was .0791. Both are descriptive after inspection. In no observed triple did the number exhaust the options.

### What survives a different spelling convention?

Eight of the 19 pairs share a letter count vector under the tested alphabet. For example, الرقيب and القريب both give 343. We recomputed every original location pair by adding an extra consonant **only where a shadda was written in the inventory**. Four spelling pairs retained equality at least once, with one of the four varying by location. This does not identify an original convention or count newly eligible pairs. The use of such marks differs across transcriptions.

The pinned official collection of 876 additional Tablets reproduces three of the 19 pairs in a matching frame. A particularly clear example unaffected by the shadda check is [هو الباقی الأعلی](https://www.bahai.org/r/334656074) alongside [هو الباقی الکافی](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/489638649/1#323103980). The two endings both give **142**. The succeeding words in the official texts are قلم and ذکری. These are parallel openings. The numerical match leaves their continuations different. Failure to appear in this smaller collection is not evidence against a reading. [Full spelling and edition audit](bridge-audit.json)

## What is the next word?

For each source slot, rank all targets by the number of identical words immediately **before** the pronoun, moving left until a mismatch or a work boundary. No successor content enters ranking. Only a single best location counts for the route. An additional check records agreement on a single next word among tied locations.

| Required availability after both runs | Source slots with an alternative | Only one target at first | Unique after preceding context |
| --- | ---: | ---: | ---: |
| No restriction | 602 | 140 | 250 |
| At least one word | 522 | 122 | 225 |
| At least sixteen words | 501 | 114 | 211 |

Of 522, another three had tied locations with the same successor. None gave an additional correct forecast. The 225 unique calls used just 60 distinct target locations. Four had no eligible different-value control. For that benchmark apply the same left match to other endings with different values. For the other benchmark use the modal continuation across all same-frame replacements. Both resolve frequency ties lexically. The following counts use the same source locations across each row.

| Source positions | Number | Equal-value link | Different-value context | Most frequent continuation |
| --- | ---: | ---: | ---: | ---: |
| All comparable calls | 221 | 10 | 16 | 23 |
| First per work | 205 | 8 | 14 | 21 |
| First per work excluding the known pair | 120 | 4 | 9 | 16 |
| Initially ambiguous, unique after ranking | 103 | 5 | 7 | 8 |

On first calls there were 5 wins and 11 losses against the context rule, 4 wins and 17 losses against the modal rule. One-sided exact tails for improvement are .962 and .999 respectively. Both would have needed .025. The score measures recovery of **visible** prose. The 10 successes used only five distinct target locations. Seven stopped at one word, two gave ان يا in opposite directions between the same two works and one gave the familiar four-word declaration quoted in the [overview](bridge.md).

The simple rhyme diagnostic compared the last two letters before the pronoun, stepping over انه, وانه, انك or وانك, with the final title. For the 96 unique calls involving the familiar 172 pair, the cue matched the source ending four times and the linked ending zero times. This broader, differently selected sample is not a replication of the narrower [rhyme experiment](cadence.md). [Predictions and word hashes](bridge-forecasts.json.gz) · [Counts and comparisons](bridge-scores.json)

### Where the routes stopped

Using the next run after each destination, 83 of 225 routes reached the end of a work and 142 lacked a unique next step. Allowing a skip to the next usable run gave 224 one-word paths. The one exception went from [BH04327 ¶2](https://portlandiator.github.io/PI_browser/?id=BH04327&paragraph=2&lang=original) to [BH00130 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00130&paragraph=4&lang=original), then from [¶38](https://portlandiator.github.io/PI_browser/?id=BH00130&paragraph=38&lang=original) to [BH00125 ¶17](https://portlandiator.github.io/PI_browser/?id=BH00125&paragraph=17&lang=original). The output من ان is too short for the eight-word test.

The [fixed-pair follow-up](bridge-order-plan.md) retained all matching locations, even ambiguous ones, and allowed reading either side separately in increasing order in both works.

| Rule | Work pairs | Individual matches | Work pairs with two different substitutions | Longest usable sequence |
| --- | ---: | ---: | ---: | ---: |
| All other titles identical | 5,491 | 5,895 | 0 | 2 |
| Only pronoun, number of titles and position fixed | 32,110 | 33,434 | 39 | 2 |

In the strict comparison, 5,281 work pairs share the familiar 172 substitution, accounting for 5,684 matches. Of 396 work pairs with multiple links, only ten permitted two successive steps with words available afterwards. All ten use only the 172 pair. In the wider comparison, 18 work pairs allowed ordered use of two different substitutions. Among all maximum-length pairs, shared seven-word sequences numbered 0–16 per pair. [Ordered paths](bridge-order.json) · [Overlap and reversal calls](bridge-reversal.json)

The two Tablets in the [reversal](bridge.md) share zero seven-word sequences. BH00102 is catalogued at British Library Or 15690.002 and Or 15728.126b. Its cited [excerpts on pp. 55–56](https://adibmasumian.files.wordpress.com/2021/02/frh.pdf#page=53) and [p. 320](https://adibmasumian.files.wordpress.com/2021/02/frh.pdf#page=318) do not establish both endings. BH01124 is listed at Or 15731.494. These four inventory readings still need direct collation. The [switch test](bridge-reversal-plan.md) omitted three known records and then all 41 works in maximum paths. For plain “He” followed by “Thou” it scored 0/3 under both exclusions. In reverse it scored 1/5 then 1/4. The emphatic versions had no eligible records. Other leading titles gave 1/7 then 1/4 in the first direction and 0/5 then 0/4 in reverse. No direction met the minimum ten works.

## Could the extraction nevertheless be read?

We selected 24 nonoverlapping sets of three works by hash from 207 linked calls with 16 words and an alternative. For each, the linked reading used successive offsets after the title string, taking odd positions from the other work and even ones from the source. The other-value reading replaced only the destination. Ties between control locations used a stable hash. All 72 works were distinct. Four sheets separated the four versions of each case. Two fresh blinded AI sessions read each sheet independently. These judgments come from one model family, without independent human adjudication.

| Shared span of six or more in the first eight | Out of 24 |
| --- | ---: |
| Equal-value link | 1 |
| Same words in a different order | 1 |
| Different-value link | 0 |
| Consecutive source words | 22 |

Before checking meanings, paired tails for the span test alone were .75 against the reordering and .50 against the other value. The two length passes occurred on **different** items. The reordered item 16 had a plausible seven-word fragment about speaking orally. Its last word led nowhere in the next block. For linked item 20 both readers accepted positions 1–7, with incompatible or uncertain interpretations. The span has three positions supplied exclusively by BH03219 and four by BH00042 and does not occur intact anywhere among the BH representatives. This is insufficient for a reading. [Sheet hashes and positions](bridge-packets.json) · [Votes](bridge-votes.json) · [Scores](bridge-grade.json)

The [extension plan](bridge-continuation-plan.md) retained the doubtful reading and reordered control, mixing them with 22 others, one per set. Two new readers examined 16 words together. Their common connected span had to cover at least positions 5–12. Six of six ordinary passages passed and zero of six in each other group. The linked item’s common span was only 8–9. One reader proposed a longer reading beginning at 8, the other saw no construction beyond 9. These scores cannot rescue or replace the original comparison. [Continuation sheet](bridge-extension.json) · [Judgments](bridge-extension-votes.json) · [Scores](bridge-extension-score.json)

In [BH00042 ¶¶17–18](https://portlandiator.github.io/PI_browser/?id=BH00042&paragraph=17&lang=original) the closing word المؤیّد has a written shadda. Its extra ي would make 101, breaking equality with المجزی at 91. [Printed p. 361, lines 3–5](https://bahai-library.com/bahailib/567.pdf#page=400) supports the phrase and transition to the Persian question about wisdom. The inventory's نفهمیده‌ایم and the print's apparent نفهمیده‌ام are at offset 14 in this source. That offset comes from the **other** Tablet under the frozen alternating rule. [BH03219 ¶¶2–3](https://portlandiator.github.io/PI_browser/?id=BH03219&paragraph=2&lang=original) is catalogued at British Library Or 15710.271b and Or 15719.088d. No scan was verified for this side. The displayed strings are proposed extractions, not quotations of a new passage.

## Reproduce

Run from this directory using Python 3.9.6, NumPy 1.26.4 and SciPy 1.13.1 with assertions enabled. Set the collection directory to the pinned revision above. Use a private directory for source and unmasked data. Only the official additional Tablets XHTML file from [the manifest](reading_inputs.py) is required besides the inventory.

~~~sh
collection=/path/to/PI_browser/data/collection
out=$(mktemp -d)
curl -fsSL https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml -o "$out/brl.xhtml"
python3 bridge_verify.py "$collection" "$out/brl.xhtml"
~~~

The [verifier](bridge_verify.py) rebuilds the input from the checked archives, validates the pinned edition, compares 15 outputs after any decompression, and checks each strict substitution and the maximum path lengths separately. It reuses votes, with no attempt to regenerate AI judgments or image readings. If the online collection changes, supply the version matching [the pinned digest](official_openings.py) or record a new edition separately. [Additional scan checksums](bridge-sources.json)

To inspect the words privately, run these after the masked review. The last command writes a continuation sheet containing the previously reserved words.

~~~sh
python3 stage.py "$collection" "$out/original.tsv"
python3 bridge.py "$out/original.tsv" "$out" "$out/masked"
python3 bridge_read.py "$out/original.tsv" . --show
python3 bridge_extend.py "$out/original.tsv" "$out" "$out/masked"
~~~

The [run ledger](bridge-ledger.json.gz) stores each run as a record ID and inclusive start and end, both one-based. Run IDs index that list starting at zero. The link entries give the source run ID, offset from the pronoun, number of possible targets, number of common preceding words, tied best destination IDs and ranked control IDs for unique cases. Offset 1 is the first title. The word directly following a run is at its inclusive end plus one. [Strict](bridge-order-strict.json.gz) and [ordinal](bridge-order-ordinal.json.gz) files preserve each work pair, every eligible edge with its substitutions, the maximum usable length, number of tied longest routes and the unique route if available. [Code for all matching and sampling](bridge.py) · [Numerical controls](bridge_scores.py) · [Spelling and source checks](bridge_audit.py)
