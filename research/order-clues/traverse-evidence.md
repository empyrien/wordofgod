# Testing cross-Tablet distances

17 December 2026 · [The 361 example](traverse.md) · [Standing reading standard](../../READING.md)

## Which decisions preceded the readings?

The [original plan](https://github.com/empyrien/wordofgod/commit/1872bef54503c148edf5dfe12e47016ce5a16927) follows the [earlier title study](bridge-evidence.md). The source of numbers changes from [the word being retrieved](../word-steps/README.md) to successive words in a different text, or a constant derived from two titles. All seven rules were set before extracting the strings. The [continuation criteria](traverse-extension-plan.md) came after the first scores. The two short follow-ups were added after the eight-word readings, before viewing their tails. The [return](traverse-return-plan.md) and [wider search](traverse-transfer-plan.md) were motivated by the observed results. They are exploratory.

The [Partial Inventory release](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) gives 11,414 BH records after the [family restriction](../text-families/README.md). Records include prayers, quotations, compilations and possible secretarial language. The 191 candidate titles are a proxy for attributes. These are previously studied texts. Distinct IDs do not guarantee independent composition. Use written letters with the article, collapse alif and yā variants, attach standalone و to the following word, count hamza as one and ignore consonant doubling except in the specified 20-step calculation. Keep the original order, openings and paragraph transitions. The [source rules](bridge-plan.md) identify 16,202 qualifying runs.

The [ledger](bridge-ledger.json.gz) at minimum space zero contains 602 possible source slots. Each destination must contain the identical run except for one different title of equal value. Rank by consecutive identical words immediately preceding the run. Retain all 250 unique winners, even where the text runs out. Move forward from the last word of each run, with no wrap or retry. Neither a desired translation nor a predicted topic enters selection. The experiments are constructed hypotheses. No instruction from either author to use these distances is established.

## Does the address or the distance help?

Eight and sixteen count attempts reaching that length. Distinct counts address strings of length eight. Each phase comparison uses one route per eligible destination record with room for 19 more words. Entries in pairs give upper tails for the total adjacency score and the best individual score. The last column gives wins and losses against another title value in the same frame with the same jumps, followed by a one-sided sign tail.

| Distance | Eight | Distinct | Sixteen | Phase records | Shift start | Shuffle jumps | Other title |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| Remaining value after cancellation | 102 | 13 | 97 | 11 | .3380 / .3096 | — | 8–5, .291 |
| Last decimal digit, zero as 10 | 188 | 187 | 166 | 50 | .7058 / .7986 | .687 / .874 | 20–28, .903 |
| Positive remainder 1–19 | 171 | 171 | 156 | 46 | .3900 / .5339 | .158 / .380 | 19–24, .820 |
| Written letter count | 198 | 198 | 168 | 50 | .9105 / .7339 | .907 / .605 | 18–31, .978 |
| Full source word value | 26 | 26 | 0 | 11 | .7602 / .5142 | .772 / .285 | 5–6, .726 |
| Shared title value | 67 | 8 | 5 | 8 | .4520 / .7549 | — | 2–6, .965 |
| Difference after doubling | 83 | 16 | 78 | 14 | .7100 / .8726 | — | 8–6, .395 |

For العلّام and المنّان the shared letter values total 72. The remaining ع ل and ن ن each total 100. Equality after cancellation follows algebraically. The 65 usable readings at step 100 reduce to six distinct paths. Repetition is substantial. Altogether 835 attempts gave **619 distinct eight-position paths across 53 destination records**. A full step varied by source word could reach at most 14 words. A constant 20 uses the difference between the marked forms valued at 202 and 222.

The [scorer](distance_model.py) was fitted to separate AB records and checked against its [frozen calibration](distance-model.json). Shifting uses 9,999 simulated phase assignments, one independent shift 0–19 per chosen record. Reordering the eight instructions 999 times keeps the final position fixed. Count ties and include the observed result. The planned cutoff was .05/29, about .00172. The lowest unadjusted tail was .158. Overlapping shifts, repeated controls and nonuniform language make the probabilities conditional diagnostics.

[All positions before scoring](traverse-locations.json.gz) · [Scored routes](traverse-scored.json.gz) · [Counts, denominators and scores](traverse-summary.json) · [Simulation totals and peaks](traverse-trials.json.gz)

## What the readers heard

Four sheets each contained one version per case. Eight separate GPT-6.2 Sol sessions read two copies of each sheet in isolation, without provenance, scores or assignment labels. Each marked a longest meaningful span, allowing open edges and forbidding replacement, reordering or supplied internal words. The six-word common span is only the first filter. Glosses must also agree. These sessions share a model and are not independent human testimony. Each of seven rules contributed two examples by source hash and two high scores from the remaining records. The sample reuses 17 linked and 20 comparison records across cases.

| Common span of at least six | By hash, of 14 | By score, of 14 |
| --- | ---: | ---: |
| Linked output | 0 | 0 |
| Same words reordered | 0 | 1 |
| Same distances at a different value | 0 | 0 |
| Consecutive words starting at the first landing | 10 | 10 |

The reordered pass, case 28, had different readings of the Persian verb. Neither treatment produced a six-word linked pass. Both linked five-word spans came from hash selection. [Assignments and sheet digests](traverse-packets.json) · [Verbatim AI readings](traverse-votes.json) · [Overlaps and alternatives](traverse-grade.json)

### Can a passage survive the next eight words?

We scored every one of the **516** distinct complete paths in 48 records by its weakest window among 1–8, 5–12 and 9–16. For the 504 paths in 45 records with enough room to shift, compare the single best such score to the best in each simulated search. All paths in one record take the same shift. The overall winner was eligible. In 5,795 of 9,999 controls the best score equaled or exceeded the observed 11,589, for an upper tail of **.5796**. This exploratory search includes the continuation when choosing cases.

We also selected the best continuable near miss from the first reading and the strongest opening per rule with 16 words. We added the strongest complete paths by the three-window criterion, counting duplicate paths once. The resulting 11 full cases include seven selected from first blocks and four additional cases selected on all 16. We added the two truncated five-word cases separately. Six fresh AI sessions read three masked sheets twice in total. Each marked a connected span including both 8 and 9. Requiring both to cover 5–12 yielded **0/11 linked, 0/11 reordered, 8/11 intact**. Neither truncated case passed even through the available end of its central window. Both truncated intact controls passed.

* **Short 6, continuation 8.** From [BH00110 ¶¶44–45](https://portlandiator.github.io/PI_browser/?id=BH00110&paragraph=44&lang=original) to [BH03342 ¶¶4–5](https://portlandiator.github.io/PI_browser/?id=BH03342&paragraph=4&lang=original), the units rule gives الفؤاد كل قوم مالك القدم الاعظم نطق من العشي البهاء اقشعرت الجلود. Both new readers accepted 4–9. Positions 202, 203, 205, 213, 217 and 225 supply those six. The original includes مالك القدم باسمه الاعظم, then later نطق لسان العظمة and في العشي والاشراق. The extract removes باسمه and gives نطق a different apparent subject. The following البهاء breaks the reading. The last two words are already neighbors in the original. The six-word span has no exact contiguous counterpart in the BH sample. The catalogue references British Library Or 15733.152 and Or 15715.147b. We could not verify those manuscript images.
* **Short 17, continuation 9.** [Source](https://portlandiator.github.io/PI_browser/?id=BH00130&paragraph=38&lang=original) and [destination](https://portlandiator.github.io/PI_browser/?id=BH00125&paragraph=33&lang=original). The first readers took ويشاهد الامر الهي از كلشيء as an Arabic verb and object plus a Persian phrase. The next readers differed over از كلشيء روشن, reading comparison versus source. Only positions 7–9 overlapped. The mathematical return at 8 survives that disagreement as an observation.
* **Continuation 10.** The highest sustained score came from [BH03219](https://portlandiator.github.io/PI_browser/?id=BH03219&paragraph=2&lang=original) into [BH00042 ¶18](https://portlandiator.github.io/PI_browser/?id=BH00042&paragraph=18&lang=original). Both readers took positions 1–9 as connected. The first five are consecutive in the original Persian, as are 6–7 and 8–9. The original question concerns wisdom. Skips remove the explicit reference to wisdom in its second occurrence. The [printed edition, p. 361, lines 3–6](https://bahai-library.com/bahailib/567.pdf#page=400) confirms the opening. The earlier [reported variation](bridge-evidence.md) at offset 14 falls outside these selected positions. The reading stops before the threshold.
* **Continuation 5.** One reader took قد ظهر المكنون وطلع عن as an open clause. The other pointed to the case ending of منيرا immediately after عن. The overlap failed. [BH08678 ¶2](https://portlandiator.github.io/PI_browser/?id=BH08678&paragraph=2&lang=original) and [BH02407 ¶1 onward](https://portlandiator.github.io/PI_browser/?id=BH02407&paragraph=1&lang=original).

[All screened windows](traverse-search.json.gz) · [Continuation choices](traverse-extension.json) · [Readings](traverse-extension-votes.json) · [Scores](traverse-extension-grade.json) · [Original spellings, paragraphs and contiguous comparisons](traverse-witness.json)

## What the witnesses support

In [INBA 34 p. 80](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=42), the relevant line is on the left. [INBA 28 p. 453](https://www.datocms-assets.com/74307/1659043758-inba_v028.pdf#page=238) has the destination invocation on the left. The matched words are on the first line on the right at [p. 460](https://www.datocms-assets.com/74307/1659043758-inba_v028.pdf#page=242). These visual checks support the local wording. They do not verify every intervening space or establish how to count a manuscript. [Scan hashes](traverse-sources.json)

[Ocean of Lights](https://oceanoflights.org/bahaullah-st-022-ar/) separates كلّ شيء. Splitting each exact occurrence in both texts tests the effect of that convention. It does not substitute an entire new edition. In the table, “endpoint” means after consuming the source expression, even if it takes two steps.

| Convention | After title | Endpoint | First word of destination expression | Result |
| --- | ---: | ---: | ---: | --- |
| Project convention | 1,401 | 2,727 | 2,727 | كلشيء |
| Split كلشيء | 1,402 | 2,728 | 2,728 | كل followed by شيء, reached in two source steps, the first landing on ذكر |
| Leave standalone و separate | 1,541 | 2,867 | 2,986 | اتبع |
| Both changes | 1,542 | 2,868 | 2,987 | اتبع |

In the baseline a one-word error either way gives علم or في. The spelling sensitivity was tested after spotting the example. No variant was used to rescue a failed reading.

## How surprising is an exact return?

Across the seven methods 13,513 steps had corresponding source words. There were 54 exact word matches. Three fell in continuous parallel wording of length four or more. The positions below are one-based in the normalized works. The shared contexts include neighbors on the original pages, regardless of where the paths jumped.

| Method | Source | Landing | Common word | Parallel length |
| --- | --- | --- | --- | ---: |
| Units, step 1 | BH03636, 5547 | BH00679, 226 | لا | 5 |
| Nineteen, step 14 | BH02988, 49 | BH00125, 1529 | الذي | 5 |
| Full value, step 8 | BH00130, 3306 | BH00125, 2727 | كلشيء | 4 |

The first word follows parallel invocations and both texts proceed directly into لا اله الا هو. Two other matches reuse one destination. Shift positions together by destination over the 13,024 steps with room, or permute each source's used words together with their jumps, sharing priorities across methods. The [first diagnostic](traverse-return.json) asked how often **at least one** such parallel would turn up anywhere. The tails were .42625 and .4471. The [subsequent count comparison](traverse-transfer.json) asked about three. They answer different questions.

| Retrospective criterion | Common shift | Reordered instructions |
| --- | ---: | ---: |
| Three or more in all seven rules | .028875 | .0287 |
| Two or more after dropping the first instruction | .12925 | .1192 |
| One or more in the full-value rule alone | .0500 | .0033 |

The last two columns use exact phase enumeration and 9,999 randomized orders respectively. The order test removes each word together with its jump from its usual position. For the sensitivity row it omits original first instructions from scoring. Neither control accounts for selecting this question after seeing the texts, nor does either model all ordinary grammar. These are exploratory comparisons without a claim of significance.

For the particular 11 available instructions, the first seven are the only subset of the other ten that totals 965. Exactly 7! × 3! = 30,240 of 11! orders put the chosen 361 jump in the observed place, a fraction of 1/1,320. **That fraction describes a puzzle with the winning word, position and eleven instructions supplied in advance.** It is unsuitable as the probability of a discovery in the original search.

### Is there a second example?

After excluding BH00130 and BH00125, tied top choices supply 4,745 possible paths, with 9,121 actual steps. None uses the joined word as an instruction. The one four-word parallel is لا at step 1 of BH03589 → BH00321. This also appears in the subset disjoint from the original links, with 4,446 steps. Its common phrase is لا اله الا انت. There is no second 361 case to assess.

The [wider last-title check](traverse-transfer-plan.md) found 25 possible source occurrences in 23 records outside the two motivating works. Match only the last title and ignore the rest of the frame. Different spellings with equal value gave 36 opportunities. Only four fit, involving three source records and two destinations. None of these had the word available past the title. Identical titles gave 0 matches in 1,296 paths that fit, with 450 having the word available. Unequal values gave 6 in 30,861, with 10,737 having the word available. None of those six reproduces the shared expression. The original hypothesis remains unreplicated.

## Reproduce the study

Use [the pinned PI Browser archives](../partial-inventory/snapshot.json), Python 3.9.6 and NumPy 1.26.4. From this directory run the following.

~~~sh
collection=/path/to/PI_browser/data/collection
python3 traverse_verify.py "$collection"
~~~

The [driver](traverse_verify.py) checks the original archives, rebuilds the earlier matching ledger, recalibrates the scorer, regenerates both sets of masked sheets, reuses the recorded votes and compares 12 generated artifacts after decompression. A separate calculation checks all 1,750 attempts, the inventories of distinct readings and the landmark positions. Manual image readings and AI judgments are preserved observations.

For a fresh review generate the full private packets locally. Keep the answer files apart from readers. The first review can be shown with the last command.

~~~sh
out=$(mktemp -d)
python3 stage.py "$collection" "$out/original.tsv"
python3 commentary.py "$collection" "$out/commentary.tsv"
python3 traverse.py "$out/original.tsv" "$out/commentary.tsv" "$out" "$out/masked"
python3 traverse_extend.py "$out/original.tsv" "$out/commentary.tsv" . "$out/masked"
python3 traverse_read.py "$out/original.tsv" . --show
~~~

In the [location file](traverse-locations.json.gz), h and g are zero-based run indices in the ledger, a the title offset after the pronoun and alt the comparison run. Add each cumulative offset to the inclusive end of the destination run. Every path, including stops, is reconstructible. [Extraction](traverse.py) · [First readings](traverse_read.py) · [Continuation](traverse_extend.py) · [Overlap test](traverse_grade.py) · [Returns](traverse_return.py) · [Transfer](traverse_transfer.py) · [Source checks](traverse_witness.py)
