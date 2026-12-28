# Can grammar and abjad together carry a thought into a different work?

**28 December 2026 · Exploratory Arabic and Persian readings.** We found fluent prayers and a striking repeated answer. The clearest prayers were nearly as easy to make without numbers. The repeated answer depends on the order of a modern catalogue. Neither produced a sustained new passage. All assembled lines here are experimental. Their English glosses are ours. **Please do not quote a composite line as scripture.**

For the earlier two openings, we found [real differences between copies](witnesses.md). One changes the very words that had sounded promising. A second, larger difference falls beyond what we read. We could examine other occurrences of the second opening's language but could not obtain its two cited manuscripts.

[See the four sources](arabic.md) · [Review the Persian exchanges](persian.md) · [Check the readings](data/checked.csv) · [Reproduce the study](replay.md)

## A prayer in three parts

Keep a request, choose a continuation in a later Tablet, then finish in a third. The Arabic markers mean roughly “I ask Thee”, “that” and “Thou art indeed”. At a join, divide the abjad value of the **last word kept** and the **first word after the next marker** by 19. Take the first later work in catalogue order with equal remainders, then the first eligible occurrence there. Written prefixes count. A doubled consonant written once counts once. Here is one complete [example](data/available.csv), reading `b679c4e2`.

| Source and inclusive word numbers | Unaltered selection | Working sense |
|---|---|---|
| BH00700 ¶11, 463–468 | اسئلک ببحر آیاتک و شمس جودک | I ask Thee by the sea of Thy verses and the sun of Thy bounty |
| BH02854 ¶5, 262–269 | ان تفتح علی وجهی بمفتاح فضلک باب کرمک | to open before me, with the key of Thy grace, the gate of Thy generosity. |
| BH02910 ¶5, 273–277 | انّک انت المقتدر العزیز الفضّال | Thou art indeed the Powerful, the Mighty, the Bountiful. |

* جودک = 33 and تفتح = 888 both leave **14**.
* کرمک = 280 and انت = 451 also leave **14**.

Two masked readers gave this full result and its shorter opening their highest score. The longest continuous match in the inventory is eleven of its nineteen words. Removing the numerical condition gave a different readable prayer asking for steadfastness. That version passed too.

**What did the number select?** In this sample all 115 available closings by Bahá’u’lláh enter at remainder 14. Of those, 114 begin after the marker with the same normalized word, انت. Once the preceding part ends at 14, the numerical test cannot choose between these closings. The 19 exact paths used nine different middle spans and nine different closing spans, only six distinct normalized closing texts. One closing text appeared seven times. [Part inventory](data/links-parts.csv) · [Reuse by position](data/reuse.csv)

## A fair comparison

First we planned to compare the exact rule, a remainder one higher at every join, and catalogue order alone from **the same starts**. We found 399 original units and **zero** starting positions that supplied all three paths. That comparison was impossible. We preserved the [original design](links-plan.md) and [empty result](data/links-census.csv). We then [specified a different, descriptive test](available-plan.md) before reading these 32 assemblies. The two numerical rows for each construction begin at different places.

A pass below means both masked sessions gave 3 at the opening and both gave 3 at full length. These are scores of readability. Specific meaning, repetition and continuity beyond that point are separate checks.

| Construction and selection | Starts | Numerical opening | Numerical at both lengths | Same starts, order alone at both lengths | Continuous prose at both lengths |
|---|---:|---:|---:|---:|---:|
| Petition, exact | 19 | 19 | 19 | 16 | 16 |
| Petition, +1 | 1 | 1 | 1 | 1 | 1 |
| Condition and consequence twice, exact | 7 | 3 | 0 | 0 | 5 |
| Condition and consequence twice, +1 | 5 | 4 | 1 | 0 | 4 |

The 19 exact petitions are all from Bahá’u’lláh. Only three comparisons distinguish the two methods there. Even treating those three as independent coin tosses, getting all three in a specified direction would happen one time in eight. The shared endings weaken an independence assumption. None of 32 shuffled openings passed. Shuffling also destroys the grammar supplied by design, so catalogue order without arithmetic is the more informative comparison. [Individual results](data/transitions.csv) · [Totals](data/totals.csv) · [Duplicate readings by stage](data/same-words.csv)

## The same answer twice

One result from the Báb takes two conditions and gives each the same five-word answer, **فقد ضاد الله في حكمه**. The last word of each condition is also identical. Four different works contribute. The three differences at the joins are **627, 133, 627**, so there are only two distinct numerical relations. One reader heard a development from describing to intending to describe. The other heard repetition. [Read the actual Arabic, the change of speaker and the manuscripts](arabic.md).

After seeing this example, we defined an echo and checked every relevant ordering. It occurred in **520 of 40,320** orders. This is the frequency of an observation chosen after looking. The catalogue order has no established authority for this purpose. [Exact enumeration](data/exact-orders.csv) · [Whole-work shuffles](data/shuffled-books.csv) · [Offsets](data/offsets.csv)

## The next passage

The [continuation rule](echo-plan.md) was fixed after seeing the first example. Run the same steps into a second complete cycle. All **32 of 32 numerical paths ran out of eligible material**, compared with 32 of 32 order-only paths reaching the required length. This is a count of available parts, without judging the second cycles for sense. The example prayer above reached a new request and petition but no closing. [How far each reading got](data/next-cycle.csv)

We also allowed **one change of author** at a dead end. Of nine paths from the Báb, three gained at least one complete pair under the assigned arithmetic. None finished the second cycle. The next-remainder alternative gained a pair in zero, order alone in six. For the four-work echo, the new words complete a sentence whose sense reverses the caution in the source. Both readers marked that connection doubtful. [Plan and prior exposure](handoff-plan.md) · [Every possible entry offset](data/handoff-counts.csv) · [Added passages](data/handoff-additions.csv)

## Persian

A Persian “although … but …” procedure yielded two uninterrupted readings out of five at both lengths. Substituting other endings revealed that one ending went well with **every** beginning. A different experiment linked “to X” and “from X” in the Persian Bayán. It dropped the action behind “does so”. [Why the apparent meaning changed](persian.md) · [All exchanges](data/exchange-reads.csv)

## Three other ways of choosing phrases

[Rules fixed before selection](parallel-plan.md) · [Candidates](data/offers.csv) · [Scores](data/totals.csv)

We used six distinct work families per method. Take 12 words and then 30, or three phrases and then six. All 18 main openings and all 18 extensions fell below joint 3. The alternate selections gave three readable openings and one that held up, a recognizable prayer in BH06296. Continuous passages passed at both lengths in 11 of 18 cases. The test can miss real text when cut at awkward places.

* **Remove recurring phrases.** Delete all three-word runs found in at least four work families, then read the remainder. Compare the same mask moved one position.
* **Follow a less frequent ending.** Split an Arabic paragraph at words with one of its two most frequent final letter pairs. Keep the stretches ending with the second. Compare an equal shift.
* **Count whole phrases.** Between successive detached conjunctions و, keep spans of three to seven words whose total is divisible by nineteen, with the preceding conjunction. Compare remainder one.

## Two other ways of choosing words

[Rules fixed before extraction](scales-plan.md) · [Counts](data/scales-counts.csv) · [Each selected position](data/scales-events.csv)

* **Running totals.** Pair works by length within language, restart both counts at corresponding paragraphs and take Bahá’u’lláh's word whenever the two totals coincide. For consecutive matches in both works, keep only the first. Compare starting the Báb's total at one. There were 603 Arabic and 58 Persian pairs.
* **Equal sides.** Take the word with equal nonempty sums to its left and right between two detached conjunctions. Compare a left sum one larger. The Báb's Persian stream was too short. Five of six streams gave full comparisons.

None of the five first blocks of 12 then 24 words passed in either numerical condition. All five continuous readings did. We also [searched all 183 complete blocks](all-blocks-plan.md). To screen for connected language, count adjacent pairs also occurring in a **separate** collection of ‘Abdu’l‑Bahá's prose, requiring support in both halves. Repeat that entire search on each of 999 within-block shuffles, ties included. The exact maximum was met or exceeded 510 times for 105 blocks. The shifted maximum was met or exceeded 515 times for 78 blocks. The corresponding plus-one estimates are **0.511 and 0.516**. Common conjunctions can raise this score. Of the seven new winners, zero received two top grades, compared with six of seven continuous passages. [Maximum including ties](data/ranks.csv) · [All blocks](data/blocks.csv)

## Limits

We used the [pinned Partial Inventory](../partial-inventory/snapshot.json), which includes 651 BB and 11,661 BH records. Catalogue entries vary in length, completeness, attribution and editorial treatment. The two previous openings were excluded from the new reading samples. Different experiments can use overlapping material. The procedures are proposals by the researchers. No historical source has been established as directing these operations.

Claude Code helped design, read and challenge the experiments. We ran 168 separate masked rating sessions, **546 displayed rows and 1,092 grades**, plus 23 design, context or source sessions. The CLI recorded `claude-opus-5-6` and also reported a model-recognition warning. Both panels used the same requested model and could share mistakes. They are not independent human judges. One photo request failed to deliver its images and was repeated with explicit filenames. The [replay notes](replay.md) distinguish reproducible arithmetic from saved judgments. No result establishes a new teaching or a deliberately encoded instruction.
