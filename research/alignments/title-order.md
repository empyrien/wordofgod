# Can we get the order without seeing the quotation?

[The six names](six-titles.md) · [The numerical comparisons](title-tests.md) · [Manuscripts](title-copies.md) · [Replay](replay.md)

**Follow-up.** [Gate nine and the turn of the year](gate-month.md) recover the quoted order given a starting direction. The new rule also uses the known example.

**Five of the names are already in order in a different prayer of the Báb.** The sixth occurs twice there, on either side of the others. We can write down a rule that gives the complete known quotation. Its decisive last step was fitted to the answer. We have no second successful application of the rule.

## Reconstruct the known case

Use the two numbers of each title in the [summary of the Book of Names](../last-gate/key.json). For compactness, the table below numbers the cells consecutively through the units. Address 28 means unit II, gate 9. The passage and every spelling assumption are in the [three readings](title-copies.md).

| Reading in source order | Addresses |
|---|---|
| [The last eleven in the longer list](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=129&lang=original) | **28** · 23 · 29 · 41 · 36 · 16 · 8 · 7 · 9 · 6 · **28** |
| Keep only names with a neighbor in that list | **28** · 29 · 8 · 7 · 9 · 6 · **28** |
| Temporarily set the repeated name aside | 29 · 8 · 7 · 9 · 6 |
| [The standalone shorter prayer](https://portlandiator.github.io/PI_browser/?id=BB00171&paragraph=12&lang=original) | 29 · 23 · 8 · 7 · 9 · **28** · 6 |
| [The quotation](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668668/1#128315354) | 29 · 8 · 7 · 9 · **28** · 6 |
| The path along the occupied cells | 29 · **28** · 9 · 8 · 7 · 6 |

Neither a walk nor a fixed numerical step produces the quotation. The path shares its endpoints. Only two of the five steps in quotation order join touching cells. Of all 720 orders, the counts with zero through five such steps are 90, 230, 256, 120, 22 and 2. The five steps between adjacent addresses in the quotation are 340, 360, 2, 19 and 339 modulo 361.

**Where to insert 28?** The beginning and end of the longer series are both أعلى. Keeping either one in its existing position fails. All six insertions give the same total. Requiring the mean to equal the next-to-last word forces the quoted order once the other five are fixed. The arithmetic neither supplies that positional requirement nor explains why that word should occur once. The related short prayer already has those six words in the same order, separated only by أمنع.

### Does the text give any independent help?

- The [summary, ¶20](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=20&lang=original), in a discussion of divine names, has **علو العلي وسمو الاعلي وارتفاع الابھي** in the inventory spelling. This puts أعلى before أبهى. It would allow all five insertions before the final word. Only if we also ask for the two titles to become neighbors in the new list do we obtain the observed ending. The sentence in the summary separates them by another word. Its own numbered index puts أبهى first.
- The nearest chart word before **اسمك** in both shorter readings is again **الأعلى**, five words back. The quotation and standalone text disagree about the number of names despite giving the same cue.
- Looking within six steps in a paragraph and allowing the variant heh, the pair in this direction versus its reverse occurs 1/0 times in the summary, 3/1 in the larger *Book of Names*, 40/8 elsewhere in BB and 328/128 elsewhere in BH after the exclusions. The latter counts represent 23 versus 5 and 287 versus 107 families with a preference, plus ties. Among the remaining five titles, the summary gives **zero of ten** pairs in either direction this close. A common order can explain part of the agreement. The exact adjacent pair in the original spelling is much less frequent. [Counts and locations](results/anchored-end.json.gz)
- In BB00011 ¶129, fire and light occur just before the list. In [BB00171 ¶14](https://portlandiator.github.io/PI_browser/?id=BB00171&paragraph=14&lang=original), the request to turn fire to light comes two paragraphs after it. The exact words النار then نورا, at most five steps apart, occur eleven times in BB, seven times in BH and once in AB. The reverse gave zero. [BH00696 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00696&paragraph=4&lang=original), which has one of the other mean-matching headings, mentions Abraham in this connection. We noticed this last overlap only after searching. The language supplies a thematic parallel. There is no instruction here to change a letter of a name.

## What happened away from these works?

### First attempt, a fixed permutation

Take the final ten titles in the long list. The short prayer selects positions **2, 1, 6, 7, 8, 10, 9**. The quotation selects **2, 6, 7, 8, 10, 9**. In [this test](title-order-plan.md) the ten are numbered from one. This choice of ten is specific to the known case. Records, families and known answer sets are held out as specified in the plan.

| Other sources | Different endings of ten | Any eligible ten-word windows | Potential target windows of six | Of seven |
|---|---:|---:|---:|---:|
| BB | 28 | 222 | 504 | 400 |
| BH | 5 | 16 | 454 | 148 |
| AB | 2 | 3 | 134 | 45 |
| Qur’án | 0 | 0 | 5 | 3 |

In all directions, including within inventories, there were **zero** exact matches, zero one-word substitutions and zero other orders of the same set. The three titles **الأبدع الأظهر الأقدر** in the gap also fail to predict the opening of [BH01036](https://portlandiator.github.io/PI_browser/?id=BH01036&paragraph=1&lang=original). Its third word here is **الأطهر**. The latter trio is followed by **العلي الأعلى**. Neither the PI reading nor the variant الأنور is followed by that pair anywhere in the test. [Ordered windows](results/title-order.json.gz)

### Second attempt, no fixed number of titles or positions

Scan each paragraph for uninterrupted runs of words with unique chart addresses, at least three different titles. On the **set** of the names in each run, enumerate all connected subsets of size at least three. Test if a member has the value of the mean. Only the two prayers and the quotation have such a subset. In BB00011 the component of six is the largest even before considering numerical values. The other four places are isolated. Reading الأنور for الأقدر replaces address 16 with 11, while الأطهر would give 132. Neither change affects the six. The disputed interlinear word is outside the final eleven.

| Inventory | Runs by distinct wording | Occurrences | Other eligible runs after exclusions | With a connected group of three or more among the other runs | With any repeated word among the others |
|---|---:|---:|---:|---:|---:|
| BB | 23 | 24 | 21 | 4 | 0 |
| BH | 199 | 797 | 196 | 1 | 0 |
| AB | 3 | 3 | 3 | 0 | 0 |
| Qur’án | 0 | 0 | 0 | 0 | 0 |

There is **no second eligible test** of a rule requiring the first and last titles of such a run to agree. Seven shorter connected groups from those other runs produced no shorter whole run for an independent check of order. [Repetition plan](repeat-plan.md) · [Results](results/repeat-titles.json.gz)

The long and short prayers both include the same six. In 9,999 shuffles of chart addresses within unit and word length, 152 gave a group of size six or more in the longer list and nine in the shorter. In the longer list six shuffles gave **some** connected subset of three or more satisfying the mean, none the particular six. With chart positions fixed, 514 of 9,999 reassigned alphabets gave some such subset, eleven the observed one. These are comparisons conditional on the known vocabulary and the noticed features. The two prayers cannot be counted as two independent successes. The real name order might itself reflect clusters of related vocabulary.

### Third attempt, allow words in between

[Use successive appearances](anchored-end-plan.md) of the same exact title in a paragraph. Keep the component containing it, with at least three different titles. Require the mean to equal the repeated title. Leave other titles in order and insert the repeated title once, next to last. Record all alternative insertions. The spelling sensitivity folds ھ and ہ to ه, ے to ي and ۃ to ة. This leaves all the earlier suffix counts and maximal chart run counts unchanged.

| Other distinct intervals | BB | BH | AB |
|---|---:|---:|---:|
| At most 19 words including both ends | 47 | 20 | 10 |
| Three or more different chart words in those intervals | 2 | 1 | 2 |
| Endpoint belongs to a connected group of at least three in those intervals | 0 | 0 | 0 |
| At most 19 **chart words**, allowing intervening prose | 66 | 60 | 38 |
| Three or more different chart words under this relaxation | 11 | 17 | 18 |
| Connected group of three or more containing the endpoint | 2 | 0 | 0 |
| Mean agreement | 0 | 0 | 0 |

The two remaining endpoints failed by **+84** in [BB00058 ¶16](https://portlandiator.github.io/PI_browser/?id=BB00058&paragraph=16&lang=original) and **−290** in [BB00040 ¶48](https://portlandiator.github.io/PI_browser/?id=BB00040&paragraph=48&lang=original), measured as total less size times endpoint. Neither suggests a one-point correction. The Qur’án comparison had no intervals. No new output reached the order test. In the already known case only placing the repeated name fifth gives a whole six-word match. Relaxing contiguity to 19 tokens also admits putting it first, because الأعلى is already in the lead.

## Did either simpler feature travel?

The [two principal comparisons](title-order-plan.md) use 9,999 common randomized assignments plus the observed one. The already named records and families were excluded. The analyses were planned after exploring the related material.

1. **The mean elsewhere.** Across 8,090 BB and BH sets with a specified penultimate word, lengths 3–19 excluding six, four hit, against 3.4 on average under grouped reassignment of the letter values. Upper tail .4383. Three were triples and one a four-word series. Rearranging which word goes next to last within each actual set gives upper tail .768. Stopping at الله gave four of 7,038 and upper tail .3039 under reassignment. The remaining 246 six-word cases under the original boundaries had no hits.
2. **The chart elsewhere.** Among 59 different unordered neighboring pairs in the remaining maximal BH article lists with unique addresses, five touch on the chart. The average under within-unit, same-length shuffles was 3.54. Upper tail .2521. Counting one vote per ordered list gives 35 touching steps in 237, of which **29 are the same pair**, II.4 أمنع and II.5 أقدس. Changing the order within each list gives 27.3 on average. Removing every title from the three examples leaves two of seventeen pairs, upper tail .288. In BB, the secondary comparison gave four of 23 distinct pairs, unadjusted .0313. Removing any one of those four raises the tail to at least .1031. Removing the example words gives one of eight, .3273.

Both planned comparisons give **.5042** after Holm adjustment. This controls the two tests specified together. It cannot account for exploratory choices throughout the project. The useful result is a reproducible relation between visible texts, with a very limited test of whether it can predict anything further. The [language criterion](../../READING.md) still requires coherent words and continuation under a fixed procedure.
