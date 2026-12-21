# Do arithmetic and repeated wording point to a continuous thought?

16 December 2026 · [Rules fixed before extraction](https://github.com/empyrien/wordofgod/blob/7a5d7d542a0cbf10923a49b49b8aaeed77451089/research/order-clues/crossing-plan.md) · [Openings frozen before reading](https://github.com/empyrien/wordofgod/commit/90695a8a9a10655a9a658a91980b5ba574f04002) · [Reproduce](#reproduce-the-study) · [Summary data](crossing-summary.json)

**The two rules often picked the same words. They did so about as often with shuffled letter values. None of the 74 readings across a paragraph break sustained a six-word thought for both readers.** The most revealing case was a return to the [Sermon of Salutations](tha.md). It shows how a striking image can arise and how a single spelling can undo it.

The examples below are computer selections in normalized spelling. The glosses describe possible readings of those selections. Do not quote them as passages from the Writings.

## How to find a word without guessing its meaning

Imagine the same word introducing a different noun several times. A reader can underline all those nouns without knowing any numbers. Independently a second reader can keep a running sum of letter values without knowing where words repeat.

1. Within each paragraph, mark a word if its immediate predecessor occurs with at least two different successors. Mark all such occurrences. A common preposition can qualify.
2. Starting from zero, add the ordinary written [abjad values](../equal-names/partners.py) of **every** word, including words ignored by the first rule. Mark the word where the running sum is exactly divisible by 19. Restart at each numbered paragraph.
3. Read only positions marked twice, in their original order. At each eligible boundary take the last four before and first four after. No jumping forward to a more promising paragraph.

We chose 19 and the operation. The [earlier comparisons](checkpoint.md) motivated the experiment, without furnishing an instruction to use these rules. The two procedures are blind to one another. Their outputs can still correlate because repeated words have repeated values.

## A picture in three words

In [BH00181 ¶22](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=22&lang=original) the structural rule recognizes the words after “dove”, “qad”, “inna” and “tree” at the four positions below. Each preceding word also occurs before something else in this paragraph.

| Position | Previous word | Joint choice | Running total | Multiple of 19 |
|---:|---|---|---:|---:|
| 52 | حمامة | المحبور | 13,243 | 697 |
| 60 | قد | استزين | 15,903 | 837 |
| 105 | ان | طاووس | 27,360 | 1,440 |
| 166 | شجرة | الحزن | 44,954 | 2,366 |

Both masked readers could construe **استزين طاووس الحزن** roughly as “the peacock of sorrow was adorned.” The verb belongs to the clause about a rooster. The peacock comes from a different clause. Sorrow comes from the later tree image, **not** from the two extra words in clause 24. Neither the triple nor the noun pair appeared as contiguous tokens in the three normalized collections under either spelling of peacock checked.

| Paragraph | Four successive joint choices |
|---|---|
| 22, last four | <span dir="rtl" lang="ar">المحبور استزين طاووس الحزن</span> |
| 23, first four | <span dir="rtl" lang="ar">خلقه قبل ان في</span> |

One reader took the next word as a possible specification of the subject and continued tentatively to word 7. The other stopped at word 4. In the source the next word belongs to a longer expression about creation. Both readers could also construe a short clause at the far end of the separate ¶23–24 test. Again the two sides did not join. The sermon first qualified by capacity, then ranked second in Arabic by a tie-break on catalogue ID. All three opening word-pair weights were zero. Its rank provides no positive linguistic evidence.

### Two checks on that image

* **Change one letter.** On the [Princeton opening, f. 67r, left side, seventh line](https://iiif-cloud.princeton.edu/iiif/2/3e%2F58%2F88%2F3e5888f003904dd2bb9b3d31bb4f7348%2Fintermediate_file/full/full/0/default.jpg), the peacock appears to have one wāw, طاوس. See the [earlier spelling notes](letter-witnesses.md) and [following leaf](https://iiif-cloud.princeton.edu/iiif/2/fd%2F62%2Fbf%2Ffd62bf545537497b8cb6c706eb363851%2Fintermediate_file/full/1270,/0/default.jpg). Taking away one wāw subtracts six from every later running total. The four positions become 52, 60 and 117. The last now reads “sun.” That one change loses both the peacock and sorrow. Other doubtful spellings are recorded separately in the [variant ledger](crossing-sermon.json). We cannot assign this manuscript an exact total on that basis.
* **Keep the clauses intact.** After seeing this result we [specified](crossing-complete-plan.md) a shuffle of the first 23 clauses, leaving the rest of the paragraph fixed. In 10,000 trials, 4,796 still yielded at least four joint choices. Of those, 1,008 (21%) ended with a verb from slot six, a noun from slot three and the same “sorrow.” For example one shuffle produced <span dir="rtl" lang="ar">استدمع طاووس الحزن</span>, with an image of tears. Only three reproduced the exact observed triple. We had no advance reason to ask for that particular triple. The small count is not a significance test. This comparison measures a grammatical arrangement, without assuming that every example makes sense.

## Did the letter values matter?

We held every word, repetition and paragraph in place. In each of 999 trials we reassigned the 28 base letter values, preserving the equivalences used for other characters. For each paragraph the reference overlap is the product of the two mark counts divided by the word count. We compared the **sum of the excesses** with the same sum for every shuffled alphabet. This reference corrects for how many marks each rule makes. The shuffled alphabets test how specific the excess is to the actual values.

| Set | Paragraphs | Word positions | Structure | Arithmetic | Both | Reference | Shuffled keys at least as high | Upper-tail p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Original alphabet](crossing-counts.json) | 64,238 | 2,943,625 | 586,034 | 151,667 | 30,633 | 30,472.58 | [396 of 999](crossing-keys.json) | .397 |
| [High hamza extension](high-hamza/crossing-counts.json) | 11,483 | 937,467 | 211,321 | 48,617 | 11,001 | 10,994.49 | [533 of 999](high-hamza/crossing-keys.json) | .534 |

The second row covers disjoint paragraphs. The initial table omitted U+0674, common in Persian. We [fixed a follow-up](crossing-high-plan.md) counting this mark as one and keeping it visible to the structural rule. Giving it zero instead yields 11,087 hits against 10,982.50 expected. No reading was chosen under zero. Six paragraphs still contain unknown characters. The stricter two-word structural cue in the first run gave 2,856 joint positions against 2,833.38 expected. We did not search those for a better sentence.

## Did the words make sense together?

The [standing protocol](../../READING.md) leaves the subject and vocabulary open. A fragment could pass. The two readers had to identify at least six of the **same consecutive words**, with three or more on either side and a compatible grammatical reading across positions 4–5. The table reports the initial common-span check. Failure there rules out a pass. A long shared span alone cannot settle interpretation.

| Packet | Original order | Same words scrambled | Ordinary uninterrupted text |
|---|---:|---:|---:|
| [Seven ranked openings](crossing-votes.json) | 0/7 | 0/7 | 5/7 |
| [Remaining eligible pairs](crossing-all-votes.json) | 0/45 | 1/45 | 10/12 |
| [Recovered Persian material](high-hamza/crossing-votes.json) | 0/22 | 0/22 | 5/6 |
| **Descriptive total** | **0/74** | **1/74** | **20/25** |

There were 74 distinct outputs across 58 catalogue families. Several boundaries share a paragraph. No complete half had the same four source coordinates twice. We tested every qualifying boundary within each set, including mixed and uncertain languages in the extensions. We did not mix the two sets across a boundary. The 74 examples are not 74 independent replications. The original seven and the subsequent extensions have different evidential status.

A near miss should count for something if ordinary accidents do worse. At **five or more** shared consecutive words, 3 of 74 original and 7 of 74 scrambled orders qualified. The sole scrambled six-word success (61342f93) was an incomplete conditional with an uncertain referent. Both readers noted difficulties. A fixed alternative choosing remainder 1 instead of 0 went through the same ranking. None of its ten selected readings or their exchanges passed. The genuine controls came from uninterrupted paragraph openings. They test sensitivity to prose, without duplicating the difficulty of bridging separate paragraphs.

### The three five-word fragments

* [BH00029 ¶8–9](https://portlandiator.github.io/PI_browser/?id=BH00029&paragraph=8&lang=original), item 8629b859, positions 4–8. Both readers found a tentative Persian thought about hearing something being circulated. Only one word came from the opening side. The object remained incomplete. On [printed pp. 316–317](https://bahai-library.com/bahailib/431.pdf#page=172), the transition to “five years” occurs mid-line on the left page. Joining the two words shifts subsequent positions but preserves the selected words. Carrying just the sum across leaves only two joint choices on the second side. Also treating the two parts as one structural unit leaves three. The high-mark value of zero also loses the fragment. These are isolated sensitivity checks, not full transcriptions of the edition.
* [BH00339 ¶11–12](https://portlandiator.github.io/PI_browser/?id=BH00339&paragraph=11&lang=original), item 3e7ab3c8, positions 3–7. A tentative reading about a view appearing afterwards breaks at a repeated verbal form. Two words at the centre, ظاهر شد, already occur together. The [printed excerpt on pp. 269–270](https://bahai-library.com/bahailib/286.pdf#page=285) begins the quotation at حين where the inventory includes a preceding conjunction. Removing only that conjunction leaves two joint choices in ¶12. The quotation may simply start later. It gives no warrant for changing the inventory text. The [other excerpt](https://reference.bahai.org/fa/t/b/MAS8/mas8-37.html) did not supply a continuous parallel for this boundary.
* [BH00490 ¶4–5](https://portlandiator.github.io/PI_browser/?id=BH00490&paragraph=4&lang=original), item 8913b350, positions 4–8. A possible change from Arabic into Persian leaves a relative clause without a predicate. The final علي can also be a preposition and occurs in that role in the source. Only one word preceded the break. The inventory cites BLIB Or 15732.192. We did not verify an independent image for these lines.

### Selection, independence and limits

For the primary batch, eligibility used only the source-language screen and the number of available marks on the second side. The four-word openings were ranked by adjacent pairs learned from other authors in the inventory. The following words never entered the ranking. Many rare pairs have a neutral weight. The alternative arithmetic rules had the same chance to select their best openings. Of 19 remainders, zero ranked 14th on subsequent word-pair score and 8th on excess overlap. The recovered set ranked 12th and 8th respectively. These comparisons are descriptive. The second batch covered all 45 remaining pairs without a linguistic filter. The additional 22 included three ranked Persian openings and 19 others.

Separate sessions of the same AI model read randomly ordered sheets without keys, scores, proposed subject or sources. A reader never saw both orders of a case. These are correlated machine judgments. A human Persian or Arabic specialist might disagree. The source is a digital inventory, with attribution, omissions and editorial segmentation to check in each work. Previous studies used the same collection. Neither this test nor the controls can determine whether some other method works.

## Reproduce the study

Use the [pinned collection and input instructions](intact-reproduce.md). Only the first two TSV files are needed. Run from this directory with Python 3.9.6, NumPy 1.26.4 and SciPy 1.13.1, with assertions enabled. Use an output directory outside the checkout.

~~~sh
out=$(mktemp -d)
python3 stage.py "$collection" "$out/original.tsv"
python3 commentary.py "$collection" "$out/commentary.tsv"
python3 crossing_verify.py "$out/original.tsv" "$out/commentary.tsv"
python3 crossing_audit.py "$out/original.tsv" --show > "$out/readings.tsv"
~~~

The [verifier](crossing_verify.py) rebuilds the maps, trials, selections, packet hashes, location checks and sensitivity results. It checks the saved judgments mechanically. It cannot reproduce human interpretation or AI decisions. The local TSV gives every sequence submitted to readers with its treatment, ID, source positions and common span. Use it only after blinded review. For the separate unlabelled sheets use [the packet builder](crossing_read.py), [extension](crossing_full.py) and [high-mark runner](crossing_high.py), as invoked by the verifier.

The compressed maps [first](crossing-marks.json.gz) and [extension](high-hamza/crossing-marks.json.gz) store PIN, paragraph, length, language tag, structural positions, stricter positions and numerical positions, all one-based. Intersect columns five and seven for all joint marks. [Selections](crossing-selection.json) include every boundary for every remainder. The scores for the ranked groups, sequence hashes and locations are recorded across the [first packet](crossing-packets.json), [all remaining pairs](crossing-all-packets.json) and [Persian packet](high-hamza/crossing-packets.json). The letter assignment trials use the observed trial plus 999 permutations. Quantitative comparisons use the recorded protocol. The [comparison sources](crossing-sources.json) record the images and editions consulted.
