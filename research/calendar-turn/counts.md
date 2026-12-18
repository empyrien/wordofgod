# What else would have produced the same answer?

[Question and conclusion](README.md) · [Photographed pages](pages.md) · [Repeat the tests](review.md)

## The exact branch and the old evidence

The question is directional. After **الأجمل**, compare the very next word to **الأعلى** (move down) and **الأعظم** (next month). A separate broader check takes only the first uniquely addressed title within 19 normalized words in the same paragraph. A wrong title stops the search. A standalone و does not count as a word for the immediate comparison but consumes one position in the wider window. Only an initial conjunction on a definite title is stripped. Each result is for the PI snapshot, with the [previously defined families](../alignments/gate_month.py) held out. BB and BH are catalogue assignments. These paragraphs were already searched.

* **BB.** Of 13 triggers, 12 have an immediate next word. Two continue الأعظم الأنور. Neither of the two goes down the gate. The wider comparison has 10 usable continuations, five to الأعظم, four of those continuing الأنور, and none to الأعلى. All six contexts with الأجلّ among the previous two content tokens have a next title, three following the calendar for both steps. With الأجلّ immediately preceding, **both** [BB00411 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00411&paragraph=7&lang=original) and [BB00601 ¶1](https://portlandiator.github.io/PI_browser/?id=BB00601&paragraph=1&lang=original) take the calendar branch. They share wording and need not be independent.
* **BH.** Three cues in two texts. [BH04731 ¶1](https://portlandiator.github.io/PI_browser/?id=BH04731&paragraph=1&lang=original) gives no following indexed title. [BH03273 ¶1](https://portlandiator.github.io/PI_browser/?id=BH03273&paragraph=1&lang=original) repeats the cue, with no further title. Neither forecast succeeds. None has the stronger preceding context.
* **Known source families.** The two successful downward transitions are the prayer and its quotation. [BB00011 ¶129](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=129&lang=original) even has the same immediately preceding الأجلّ, then الأجمل, but puts **الأبهى before الأعلى**. Thus three different continuations follow an apparently identical cue.

### Where can both movements be proposed?

Based on the [19 descriptions in BB00011 ¶302](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=302&lang=original), 14 start at unique cells. Only 13 have an unambiguous target one row below. The table uses normalized PI forms. Counts are **total cues / next indexed title in range / next month / down one unit**. The full immediate panel and source-family controls are in [outcomes.json.gz](outcomes.json.gz). No pair of competing predictions in this table is identical.

| Month | Cue | Next month | Down | BB | BH |
|---|---|---|---|---|---|
| 1 | الابهي | الاجل | الاعدل | 117/47/7/0 | 4039/336/0/0 |
| 3 | الاجمل | الاعظم | الاعلي | 13/10/5/0 | 3/1/0/0 |
| 4 | الاعظم | الانور | الارفع | 228/90/4/1 | 5479/1577/3/2 |
| 5 | الانور | الواسعة | الاكرم | 31/20/0/1 | 141/69/0/0 |
| 8 | الاكمل | الاكبر | الارقب | 7/5/2/0 | 8/0/0/0 |
| 9 | الاكبر | الاعز | الابنئ | 869/112/1/0 | 991/190/3/0 |
| 10 | الاعز | الاقدم | الاكثر | 18/12/0/0 | 263/238/5/0 |
| 11 | الاقدم | الانفذ | الاجود | 23/12/0/0 | 334/247/0/0 |
| 12 | الانفذ | المستطيلة | الاشكر | 3/2/0/0 | 0/0/0/0 |
| 16 | الاشرف | الادوم | الارتق | 8/6/1/0 | 15/7/0/0 |
| 17 | الادوم | الافخر | الارصد | 14/6/0/0 | 0/0/0/0 |
| 18 | الافخر | الاعلي | الاكفل | 4/1/0/0 | 0/0/0/0 |
| 19 | الاعلي | الابهي | الاخبر | 314/104/44/0 | 8772/1192/469/0 |

Months 5 and 12 have calendar targets outside the unique chart and cannot score that branch on the broader title-only question. Months 7 and 13 themselves have no unique start for a down step. The prayer’s terms are used in their own order. No external calendar was used to rearrange months 12 and 13.

## Newly screened typescripts

[Plan](plan.md) · [Left context rules](screening.md) · [Saved mask](screen.json.gz) · [First candidates](freeze.md) · [Results](outcomes.json.gz)

All 27 files in [the manifest](sources.json) were loaded. The single definite الأجمل was in INBA 31 line 139 token 45, the same quotation as BH00033 ¶79. All four ten-word chunks ending there and all eight shorter character fragments matched old material. It continues with both forecast words. It adds zero independent examples. An additional search for ب, ك or ل with article or a joined هو before the title found zero variants. This is a search for particular written forms, with no expectation that every edited spelling or inflection is covered.

| Trigger | Raw | At line end | Deduplicated | New 12 words | Stricter preceding 40 | First continuation in strict set |
|---|---:|---:|---:|---:|---:|---|
| الأجمل | 1 | 0 | 1 | 0 | 0 | None |
| جمال or الجمال | 1,207 | 101 | 994 | 556 | 53 | INBA 18, 2044.16, احديت |
| الأعظم | 1,355 | 178 | 1,133 | 645 | 29 | INBA 7, 17.4, الأقدم |

After جمال neither علاء nor عظمة is the next word in the 53. Only six have any month noun in the 19-word window, still with neither forecast. None has جلال among the prior two content words. The first is in index material. After الأعظم neither الأنور nor الأرفع is next in the 29. Sixteen have any indexed title in range and neither rival occurs first in that window. The first control opens a text with **بسم ربنا الأقدس الأعظم الأقدم العلي الأبهى**. These are screening counts, including editorial material. They cannot be treated as independent authorial passages. Two joined bare وجمال triggers omitted from the initial mask in INBA 83, lines 595 and 2728, also give neither continuation. They are [reported separately](extra.json.gz).

In the earlier comparison the first available month noun following جمال in range is علاء in **0/189 BB** and **0/525 BH** cases. The rival عظمة occurs 80 and 25 times. With جلال immediately before جمال, four of eight available BB window answers and none of three BH answers give عظمة. [BB00404 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00404&paragraph=3&lang=original) supplies the one BB example of the three consecutive month nouns through جمال, then continues عظمة نور. These are comparisons with common vocabulary, not authenticated calendar lists.

## Ordinary language after the blind hit

[Plan written after reading the page](formula-plan.md) · [Coordinates and completions](formulas.json.gz)

How often is الأبهى the completion among BH records outside the excluded families? The following counts refer to the first eligible completion. For the one-intervening-word comparisons, a paragraph ending with that intervening word counts as a nonmatch.

| Prompt | الأبهى | All |
|---|---:|---:|
| المقام الأعلى والأفق | 2 | 3 |
| الأعلى followed by الأفق with optional و | 8 | 9 |
| الأعلى then any definite word with و | 21 | 426 |
| الأعلى then any one content word | 52 | 8,016 |
| الأفق immediately followed by an indexed title | 152 | 1,719 |
| الأعلى then the next indexed title within 19 | 469 | 1,192 |

The nine horizon examples come from nine earlier catalogue families. The two complete phrase parallels are [BH01164 ¶4](https://portlandiator.github.io/PI_browser/?id=BH01164&paragraph=4&lang=original) and [BH04601 ¶2](https://portlandiator.github.io/PI_browser/?id=BH04601&paragraph=2&lang=original). The alternative الأسمى occurs in [BH07585 ¶3](https://portlandiator.github.io/PI_browser/?id=BH07585&paragraph=3&lang=original). Neither old staging nor new typescripts reproduce the longer phrase beginning قصدت. The narrower 8/9 control uses a word seen **after** the trigger. Using the trigger alone, the most frequent answer accounts for 469 of 1,192 cases, under 50%. Exact frequency tables account for all the earlier cases. No significance inference was drawn from these overlapping comparisons.

## Does the position supply the signal?

[Slot plan](slot-checks.md) · [Coordinates, alternatives and counts](slots.json.gz) · [Unit comparison](additional.md)

Take the first 19 uniquely indexed definite titles in each family representative with at least four. Keep repetitions. At most 18 source positions can be tested. Skip a movement only if its proposed target lacks a unique cell. The adjacency restriction retains only adjacent pairs in the same paragraph with standalone conjunctions ignored. It never renumbers the occurrences.

| Earlier catalogue | Works | Third slot | Slots 3, 7, 13 | Other slots | Boundary, adjacent only | Other, adjacent only |
|---|---:|---:|---:|---:|---:|---:|
| BB | 171 | 0/164 | 0/272 | 3/1,035 | 0/43 | 2/177 |
| BH | 2,041 | 0/2,038 | 0/2,803 | 2/9,433 | 0/231 | 2/2,031 |

All **816** triples of positions tie or exceed the proposed triple by summed conditional rates in each of these four comparisons. Every boundary count is zero. There is little power to distinguish very rare alternatives. The calendar by itself scores 71/635 BB and 647/9,519 BH on all applicable slots. Changing to a downward step when the **title** maps to month 3 gives 66/635 and 647/9,519. Switching by **position** gives 49/768 and 493/9,906, with different coverage. Moving right one gate gives 99/1,273 and 134/12,267. Comparing by **unit heading** instead gives 0/271 and 0/847 downward hits in rows 3, 7 and 13 versus 3/1,036 and 2/11,389 elsewhere.

**Restarts matter.** In maximal uninterrupted runs of four or more titles there are 12 BB and 83 BH distinct types. At position three there are 0/12 and 1/83 downward steps. Removing repeated titles gives 0/11 and 1/83. Counting every occurrence gives 0/12 and 1/147. The reverse direction succeeds at slot three once in BH. Shuffling the words within each run gives an expected 0.064 and 0.183 downward hits at slot three, summing the probability of a directed pair of distinct tokens over run types. These are descriptive comparisons on previously examined texts.

The sole forward BH hit is [BH00996 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00996&paragraph=2&lang=original), seen on [p. 223](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=249) while locating the end of BH11692. The invocation has 24, 12, **10, 29**, 6. The [first paragraph](https://portlandiator.github.io/PI_browser/?id=BH00996&paragraph=1&lang=original) already contains الأعلى. The step is therefore **fourth** from the beginning in the staged text. The source title الأعظم maps to month 4. Restarting at the invocation changes the rule and this passage was known before the run count.

In the 27 volumes, 42 occurrences give 29 run types. The third step is downward in 0/41 eligible occurrences and 0/28 eligible types. The sole downward step anywhere is the familiar quotation at slot four. The only run type absent from the earlier set of maximal runs is INBA 42, 738.3–8, addresses 41, 23, 24, 29, 10, 186. The 29 → 10 step goes **up**. Its status as a different run type does not establish a new underlying text.
