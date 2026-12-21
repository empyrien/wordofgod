# Do the other pairs worth 110 tell us what to read?

**No usable sequence.** Two words in a prayer, الياقوت and الناسوت, prompted a precise question. The changing letters in both words are worth 110. If the same principle extends to the other letters of the tens, could it mark out a series of words? One of the Báb's works supplies two disjoint intervals. No work of Bahá’u’lláh supplies more than one. The [fixed test](plan.md) needs four to read the first eight words.

A separate inquiry into the meaning of *ruby* led to [a particular condolence Tablet](../ruby-and-certainty/README.md). It did not arise from joining these intervals.

## Check every other way to pair the letters

Match the ten letters valued 10 through 100 in five pairs. There are 9 × 7 × 5 × 3 × 1 = 945 divisions. Only one gives 110 throughout. Set aside the original two nouns, their specific four-letter comparison across all vocabulary and the three named families. Find equal-length words differing in just two places, where all four different letters come from those ten. A division succeeds at a site when it pairs the two changing letters within **each** word.

For each band count a distinct unordered word pair only once. The score is the fraction matched within 1–19 positions less the fraction within 20–38. A smaller rank is better. Rank counts all assignments doing at least as well, including ties.

| Collection | Near | Far | Exact difference | Rank / 945 | Keeping the two original pairs, rank / 15 |
|---|---:|---:|---:|---:|---:|
| Báb | 7/553 | 5/278 | −117/21962 | 710 | 9 |
| Bahá’u’lláh | 13/701 | 9/463 | −290/324563 | 550 | 10 |
| Earlier Shaykhí material | 34/1354 | 21/1138 | +5129/770426 | 45 | 3 |
| Five older Arabic works | 61/3413 | 48/2912 | +863/621166 | 279 | 12 |

Both Author scores have the opposite sign to that required. The threshold was positive, top nine in each, and joint best among the restricted fifteen. Even ignoring the comparison band gives ranks 442 and 324. The 7 and 13 different matches represent just four and three combinations of letter pairs. Repeated inflections occur. [All divisions](ranks.csv) · [Counts, ties and sensitivities](scores.json) · [The actual matches](matches.csv)

A mixed component represented by BB00060 contains BH00004 and 26 other records. BH00007 and BH00648 represent the other two excluded families. Dropping the 57 remaining Báb representatives with both original nouns together in any member raises the Báb’s rank to 225. It changes no Bahá’u’lláh representative. Removing all four original letters altogether leaves 27 near and 9 far choices for the Báb, 40 and 20 for Bahá’u’lláh, below the minimum 63 per band. The ranks then are 13 and 10 of 15. These descriptive ranks carry no probability of intention. [Original noun sites](cooccurrences.csv)

## Preserving the order

For qualifying pairs at distance 3–19, take the final two intervening tokens, without overlapping the next interval or leaving the work. Here are all eligible openings.

| Collection | Units with a pair | Intervals | Most in one unit | Four or more | Eight or more |
|---|---:|---:|---:|---:|---:|
| Báb | 4 | 5 | 2 | 0 | 0 |
| Bahá’u’lláh | 20 | 20 | 1 | 0 | 0 |
| Shaykhí | 36 | 47 | 3 | 0 | 0 |
| Earlier Arabic volumes | 109 | 214 | 18 | 12 | 3 |

The last row counts volumes within five works. Page divisions also differ from paragraphs. Treat it as a check on the method. No new sentence was tested in the two primary collections, since neither had enough positions. Joining different works would change the rule. [Coverage](coverage.json) · [Every selected interval](positions.csv)

## A false reading long enough to sound convincing

The [supplementary reading rules](reading-plan.md) were set after counting the eligible volumes and before assembling the Arabic. Eight separate AI readers each saw one version per volume. Two saw each version. They made 96 opening judgments, frozen [before the next block](https://github.com/empyrien/wordofgod/commit/8754b9aa9b8cbeb5545a2104ae554f3f12545a30). Each of the three long volumes had a compatible prose opening. All four arms in those volumes then went back to the same readers under their original labels.

| Both readers independently call every join possible | First eight tokens | Full sixteen, where available |
|---|---:|---:|
| Prescribed last two | 0/12 | 0/3 |
| One word earlier | 2/12 | 0/3 |
| Pairs reordered 3, 1, 4, 2 | 2/12 | 1/3 |
| Continuous words on the page | 8/12 | 1/3 |

The table is an upper bound on compatible interpretations. It counts two scores of at least 2 before comparing what the readers thought the passage said. It includes ordinary titles, instructions about grammar and chains of transmitters. The readers missed four genuine openings and two full continuations. This limits the sensitivity of a negative result.

* **Earlier.** R3-05 and R7-07 disagree about what is lawful and who refrains from pilgrimage. R1-12 and R7-10 agree on a loose conditional explanation, “they believe what presents itself when …”. The latter is made of pieces from four pages of al-Ṭabrisī, volume 8. The last pair له سوء belongs in its source to a clause about the evil of one's deed, with عمله immediately following it. The beginning was on page 35, the end on page 234. There is no second block for that volume.
* **Reordered.** In the same volume R4-02 and R8-11 disagree about what “turns toward him.” In al-Majlisī, volume 102, R1-03 and R6-06 do agree that a title and the name Mírzá Ibráhím fit. The ending ومنهم can introduce a person. Both allowed رايق at the start of the next block to be a name. Check page 223 at words 122–123. In its source the phrase is preceded by نظم ونثر. The word describes the writing. The following biographical material comes from pages 208, 249 and 210. The two readers' preferred attachments of ثقة also differ, although they share a possible alternative. Thus a reorganized sample sustained a plausible reading for sixteen tokens even with the wrong links between people.
* **Continuous prose.** R2-12 and R7-06 agree on a discussion of how to form a plural when the word is an adjective. The continuous sixteen-word control preserved that explanation.

The two readings in each case are separate model assignments. Their judgments can share biases. The numbers of controls are small. The strongest conclusion for the proposed method is the simple scarcity of eligible markers in the intended texts. **Never accept a plausible name alone as proof of a recovered relationship.**

[First readings](first-readings.csv) · [Second readings](second-readings.csv) · [Coordinates and key](reading-key.csv) · [First instructions](instructions.md) · [Continuation instructions](follow-up.md)

## Reproduction

Use Python 3.12 with assertions enabled and the [source directories](../when-four-hundred/reproduction.md#replay-from-original-sources) for the pinned collection at c6ce6b9, the school and the five older texts. Run from this folder.

~~~sh
python3 -B verify.py "$COLLECTION" "$SCHOOL" "$HISTORY"
python3 -B ratings.py
~~~

[scan.py](scan.py) and [scores.py](scores.py) rebuild all outputs in a temporary folder. [alternate.py](alternate.py) separately reconstructs the inventory comparisons. The two agree on 8,128 sites, 25 qualifying disjoint spans and 3,810 assignment scores across the primary and two sensitivity analyses. The 72,840-site file across all collections is reproducible by [digest](sites.sha256). To retain it, run the commands below with an empty scratch directory.

~~~sh
python3 -B scan.py "$COLLECTION" "$SCHOOL" "$HISTORY" "$OUT"
python3 -B scores.py "$OUT"
python3 -B reading.py "$HISTORY" "$OUT/masked" "$OUT/positions.csv"
~~~

[reading.py](reading.py) rebuilds sample texts and masks, including the source pages and positions named above. Only the coordinates and readings are distributed. [ratings.py](ratings.py) recomputes score counts from the archived qualitative judgments. It cannot reproduce a reader's judgment or decide whether two interpretations agree.
