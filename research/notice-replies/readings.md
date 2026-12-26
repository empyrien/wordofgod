# Can you tell which text comes next?

Two AI readers could almost always put two given beginnings back with two given introductions. Faced with 40 possible continuations, two new readers were often confident about the same wrong one. **The distinction matters for a proposed hidden reading.** We need to know how often we would accept convincing prose when the genuine continuation is absent.

[Return to the three-name result](README.md) · [Explore the diagrams](../epistle-context/map.html#judges) · [Source pages](sources.md)

## The material

We started with [a letter and five requests](../letter-packet/README.md). Only one other inventory record had all five under the vocabulary chosen with the answer in view. There was no second matching request list to test. To ask a more general question, we located shorter works embedded inside longer ones. We then hid the entire corresponding span of the longer work from each ranking method and reader. Some examples are extracts, some quotations and some replies. No assumption of distinct authorship or transmission is needed.

* [The plan](plan.md) separated an [earlier set](../order-recovery/README.md) of 55 inclusions from a search through 7,320 other possible included works of at least 60 tokens without a full-work INBA page citation in the earlier index. Our detection rule requires a close whole-text match and ordered exact runs of 24 letters covering at least 70% of the shorter record, with runs near both ends. Short, fragmented or significantly different versions can be missed.
* [Selection](cases/inclusions.csv) required 60 complete outside words on both sides, removed overlapping spans and retained one case per family of reporting texts. We excluded the discovery family and, on the extension, all previous reporting families. We retained 29 benchmark cases and **40** further cases. Two of the 40 had both a conventional introductory and closing marker close to the boundaries, 23 one marker and 15 neither. Several records have appeared in earlier unrelated tests. The [initial search results](cases/extension.csv) identify locations in existing texts. The 40 selected cases were new to this test.
* A word in this test is a prepared token. Arabic conjunctions can be attached to the following word. Spacing and normalization matter. Only the reporting text outside a concealed interval was available as the query. The separate candidate text, including any differences from the hidden copy, was a possible answer.

## How much can a simple rule do?

For each case the question was whether the 60 words **before** the hidden work ranked its correct answer higher than the 60 words **after** it. The correct identity was supplied only to evaluate the scores. The pool contained 10,860 other distinct textual candidates. A tied rank uses the midpoint. The percentages give the share of competing candidates the answer beat on average, with half credit for ties.

| Rule in 40 new cases | Before | After | Better / worse / tied | One-sided sign p | Unique correct first |
|---|---:|---:|---:|---:|---:|
| 21 petition classes | 54.72% | 52.12% | 16 / 9 / 15 | .11476 | 0 |
| Claude’s grammatical agreement | 60.62% | 49.57% | 20 / 8 / 12 | .01785 | 0 |

[Claude’s 27 expressions](grammar.md) compare gender and number in a description and an address. They were proposed without seeing the examples. Agreement passed the declared .025 directional cut and the .01 reassignment check. In 10,000 reassignments, 11 were at least as high as observed, plus-one p = .00120. The 29 earlier cases showed only 11 wins to 9 losses, 9 ties, p = .412 and a reassignment p = .0337. Restricting the new pool by the answer’s length and script gave 19 wins, 9 losses and 12 ties, p = .04358. That restriction is diagnostic and could not be used to find an unknown answer.

**Reading the closest results matters.** In BH00201 → BH08144 a reference to a group precedes a Persian exhortation. The referent can change, and respectful Persian plural verbs need not address a group. The correct record shared positions 36–51, midpoint 43.5. In BH00310 → BH09314 companions are mentioned before a collective address. The latter shared positions 52–79, midpoint 65.5. For BH00816 → BH06826 the three petition classes of protection, bounty and favour placed the right answer in a tie of 256 for first, still 11 when restricted. No text was uniquely identified. [Ranks](ranks/ranks.csv) · [Features](ranks/features.csv) · [Tests](ranks/summary.json)

## When the answer is guaranteed to be present

We took 60 words immediately before the hidden span and the first 60 of a separately recorded candidate. Separate readers marked 52 and 56 identifying tokens respectively in the 80 excerpts. Another session checked the masks. Distinct words, grammatical number, titles and genre remained informative. We matched pairs of alternatives by script and shared vocabulary and shuffled the positions independently. Two possible assignments existed per pair. Getting one transition right was sufficient to solve the pair.

| What readers saw | First session | Second session | Original criterion |
|---|---:|---:|---|
| 20 pairs, masks visible | A 19/20 | B 20/20 | Both at least 15, A p below .025 |
| Same pairs, 24 words removed on each side and masks deleted | C 16/20 | D 16/20 | Both at least 15 |

The predesignated result for A has probability 21/1,048,576 under fair independent orientation guessing, about .000020. C and D missed the same four pairs. Each has a nominal one-sided p of .00591. Sessions were GPT-6.2 Sol readers, not independent human replications. The tests reused the same examples. The second test also changed the readers, amount of text and form of masking. Do not multiply probabilities or infer a pure effect of distance.

* A simple comparison by number of masks scored 8.5 of 20. Nine of 40 true pairs had equal mask counts. A script-count rule scored 11 and shared word types 13. A and B flagged no visible name, and no paired comparison had a shared unmasked six-word run. C and D both flagged pairs 4 and 7, including residual titles. Each scored 14/18 with both removed. Removing every pair flagged later for a name or shared run in any task left A at 15/16 and B at 16/16.
* After scoring, we coded references to form, genre, greeting, opening or direct address in the written reasons, including mixed explanations. At least 9/20 A reasons and 6/20 B reasons mention such cues under [this classification](diagnostics.py). Reasons are readers’ own short observations and cannot establish what caused the choice. On pair 16 A used collective language to attach a continuation about remembrance and got the pair wrong. B preferred the distinction between a third party and a correspondent and assigned it correctly. Both later readers missed it.
* [Paired protocol](reading-plan.md) · [Locked answers](judgments) · [Shuffles](reading/results.csv) · [Counts](reading/summary.json) · [Pair identities](challenge/pair_key.csv) · [Simple cues](challenge/cues.csv) · [Gap results](challenge/gaps.csv)

## What if the right answer is missing?

We randomly withheld ten true beginnings and replaced them with authentic unrelated alternatives. The other 30 remained. Two new readers were given the 40 introductions and the same 40 possible beginnings, independently shuffled. No visible masking symbols remained. We did not reveal how many answers were missing. Each reader could reuse any option. Each had to choose a best candidate, then separately decide whether to assert it belonged. [Protocol](challenge.md) · [All 80 decisions](challenge/bank.csv) · [Scores](challenge/summary.json)

| Reader | Correct first if available | Accepted correctly | Accepted wrongly | Correct share among accepted | Accepted when absent |
|---|---:|---:|---:|---:|---:|
| E | 6/30 | 4 | 11 | 4/15 = 26.7% | 3/10 |
| F | 6/30 | 4 | 8 | 4/12 = 33.3% | 3/10 |

The stronger test **failed**. Each reader needed six correct first choices, five accepted correctly, at least 80% correct among all accepted, and at most one false acceptance when the true answer was missing. Both met only the first requirement. Excluding any of the three introductions flagged by either reader for a possible name left 4 correct of 14 and 4 of 12 accepted, respectively. The only shared six-word run among the 1,600 offered combinations involved BH00169, already flagged. No wrong alternative matched a complete hidden text or appeared as a whole elsewhere in its assigned long record under the specified 12% rule.

Both readers beat unrestricted label shuffles. Of 99,999 permutations preserving reuse of choices, 10 and 13 tied or exceeded their scores, plus-one p = .00011 and .00014. This weak comparison gives random assignments no help with topic, script or style. In a **post hoc check** we kept just the twelve original pairs for which both answers remained on offer and enumerated all 4,096 label swaps within those pairs. E had 5 correct among 24, F had 4. At least as many occurred in 448 and 768 assignments, p = .109 and .188. This smaller test changes both the comparison and the sample. It gives no reliable evidence that the readers could distinguish close alternatives in a large pool. [Diagnostic code](diagnostics.py)

## Two convincing successes and four shared errors

The readers selected the same first choice 17 times. Four were right and thirteen wrong. Of six identical choices that both actually endorsed, **two were right**. On another introduction both endorsed different answers. One should never substitute agreement for evidence.

| Report | Same accepted choice | What the comparison shows |
|---|---|---|
| [BH00407 ¶14](https://portlandiator.github.io/PI_browser/?id=BH00407&paragraph=14&lang=original) | BH04122 · right | The introduction identifies someone as a son. The Arabic reply honours his father and describes his journey. |
| [BH00703 ¶¶15–16](https://portlandiator.github.io/PI_browser/?id=BH00703&paragraph=15&lang=original) | BH06088 · right | An Arabic passage on steadfastness under suffering is followed by an explicit shift into Persian and a reflection on that endurance. |
| BH00040 | BH02877 · wrong | Two letters both describe a petition being presented and heard. The recorded beginning here is BH09166. |
| BH00374 | BH09314 · wrong | Teaching arrangements sound like an answer to the preceding discussion. The text has BH01405. |
| BH01469 | BH00672 · wrong | The text has BH10366. |
| BH01602 | BH09166 · wrong | The text has BH05695. |

[Both readers, including rejected guesses](challenge/joint.csv) · [Reader E](judgments/E.csv) · [Reader F](judgments/F.csv)

### The reciprocal swap

Both readers also chose BH01405 for BH00310. One endorsed it, one declined. These are precisely the two texts exchanged in the diagram. We [specified the disputed joins](joins-plan.md) before opening those pages for this comparison.

* In [INBA 42, p. 62, lines 4–6](https://afnanlibrary.org/d/inba_v042/?page=64) an Arabic close gives way to a Persian call to spend one’s precious life in service, then to consultation. Compare [BH00310 ¶¶19–20](https://portlandiator.github.io/PI_browser/?id=BH00310&paragraph=19&lang=original), which continues with selecting a teacher.
* In [KB 834, PDF page 14, lines 1–3](https://bahai-library.com/bahailib/834.pdf#page=14) the introduction from the source of authority goes directly into an obligation of the friends. The fuller sense of conduct here follows [BH00374 ¶8](https://portlandiator.github.io/PI_browser/?id=BH00374&paragraph=8&lang=original). Two fresh AI readers saw only the page images. Both could distinguish the openings. Both read the words after “the friends of God” differently from the inventory. That short stretch requires specialist reading. The [quotation closes on scan 19](https://bahai-library.com/bahailib/834.pdf#page=19) and another address to ‘Alí follows. Small strokes above words may be scribal marks. We did not use them as punctuation.

We checked the last 24 complete reporting tokens with the first 24 candidate words, restoring all names. In the hosts themselves 40 of 40 positive controls matched, 39 of 40 independently filed beginnings matched, and none of the 55 distinct alternatives matched. The sole missed real beginning [led to the three relatives](relatives.md). In 49 typed volumes we detected eight of the true joins, the same eight controls, and no alternatives. Sparse coverage makes absence weak evidence. [All joins](joins/joins.csv) · [Transcription positions](joins/locations.csv) · [Full alternative checks](joins/alternatives.csv) · [Reproduction](README.md#reproduce)

No probability here measures the existence of hidden language. These experiments measure how well we can recognize an already attested continuation and how often we can be led astray.
