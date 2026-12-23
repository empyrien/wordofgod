# Decisions before the data

Written by the study's author on 23 December 2026, before any program had read the collection. [plan.md](plan.md) stays as committed at 6da4e3b. Twelve readers commented on a draft close to it, sixteen auditors on a draft of the programs, and [precedents.md](precedents.md) checks the sources. I weighed all of it as advice and tried each material claim on invented text. No program has met a real one. The supervisor has confirmed that the six reviews listed in the plan came from Opus 5.6.

**In short.** The question and the test stay. The readers and auditors found faults that could have produced a result by themselves, and these are cured. Four safeguards can take a pass away, and none can give one. A pass and a miss both mean less than the plan said.

## Two kinds of run

| Run | Rules | What it may do |
|---|---|---|
| **primary** | guarded, as set out below | Decide, and open the reserve if it passes |
| **comparison plan** | the plan as first written | Nothing. It shows what the amendments change |
| **comparison short** | guarded, but five shared words make a copy, not eight | Nothing. It shows how much copies matter |

Every folder names its run in `seal.json`, every result names it in `run`, and a stage refuses folders of another run. Every score also gives the verdict of the plan's own formula under `as_first_planned`.

## What stays

The texts, the searched part and the reserve. Neighbours within twelve words. Free pairs, with each order in three families. One vote for each combination. 9,999 shuffles of a pair's own orders among its own places. The three conditions for support, and p ≤ .05 in the reserve. Folded prose, planted habits and the sound gate. 96 passages, 24 folded sets, and 65% right on folded sets.

## Amendments in the primary run

**Reading the text**

| Matter | Decision | Why |
|---|---|---|
| Explicit gaps | Nothing is read across … or two dots and more, rows of stars or lines, empty brackets, or brackets with a word such as ناخوانا. A paragraph is cut into stretches there, and places keep their paragraph and word numbers. A pair that touches a gap is dropped. One full stop is no gap. `gaps.csv` lists them all. | Two fragments were read as one passage. |
| انتهى and الخ | Each ends a stretch, and nothing counts as missing after انتهى. Either can be an ordinary word, as in انتهى الكلام. No rule tells, so the text is divided anyway. | This can lose neighbours and cannot make any. |
| Turning round | Each pair is written out with its members exchanged and read again. It counts only if the same pair is found. | لليل، وجه and half-Persian places were found in one order only. |
| ل before a word with ل | لليل is “for a night” or “for the night”. Such a word can be no member, so للنهار والليل is lost as well. | Its article cannot be seen. |
| Joined و, pronouns | Cut if what is left stands in three families. A list protects words such as واحد. Prepositions, ـي and ـني keep the plan's condition. | The plan's rule turned on spelling. |
| Rows of pairs | A definite word straight before or after a member makes the pair uncertain, and so does an overlap. Neither is kept. | “The night and the day the sleeper and the worker” may hold “the sleeping day”. |
| Persian | A word such as را or از within twelve words makes a passage Persian. No pronoun is cut there, and گل is not كل. In both languages bare words pair one to one, and only if the pair stands in three families. | Almost any two bare words agree in form. |
| No half | No pair after بين, ميان, يستوي and the like. | “Between heaven and earth” has no half. |

**The plan's own illustration does not pass.** Written in Arabic without a word between the pairs, all three are uncertain and none is kept. Joined by و, they are a list of six. With a word between them they are found.

**Counting**

| Matter | Decision | Why |
|---|---|---|
| Nearby words | A stretch teaches nothing if a word of either partner stands in it or within ten words beyond, also over the end of a paragraph, behind an uncut و, or as a word that two members share. If text is missing there, it teaches nothing either. | As worded, a passage taught the reverse of its own order. |
| No order in the counts | Words are counted on a second text in which every pair stands in alphabetical order. | A partner could fall just inside or outside the ten words. |
| Left out | The scored family, every family with a copy of either place, and copies of their lines. For folded prose, both sources. | The order must not reach its own evidence. |
| Copies | Two places are one if the pair lies in a shared run of eight words or in the same whole shorter stretch. This governs free pairs, votes, counts and shuffles. Each independent place has one chance of being chosen. If copies disagree on the order, the place has no vote. | One line quoted thirty times would outvote ten independent uses. |
| Direction | Settled in whole numbers. An exact tie has no direction. | Rounded logarithms gave a direction to 3,200 of 31,561 exact ties. |
| What is shuffled | Voting places only, within author, catalogue language and language of the passage. | Refrains would shift the average. |
| Sound | Last letter, last two letters and cadence must also each take no side. Persian letters that sound alike are one. | Rhymes slipped through. |
| Accuracy | Folded words keep the distance they have within one column. Accuracy is weighted to the clearness of real neighbours. Half of the source families choose the cut-off, the others measure it. | Folded cases are clearer than real ones. |
| Cut-off | The plan's rule, counting only votes that can move, among the levels that leave 1,000 of them if there are any. | It could pick a level with too few votes for any result. |
| Planted habits | Orders are exchanged within a pair's own group. The strength is tuned until the gain is what the plan's formula calls 10, 15, 20, 25 or 33%. | The same pull did less or more, depending on the groups. |
| Denominator | The votes that the shuffle can move, fixed by `plant`. The gain over all scored votes is given beside it. | No choice after the score. |

**What the shuffle changes:** which places of a free pair have which order. **What it keeps:** every word and place, the counts, how often each order occurs in each group, and all pairs that have one order only.

## Four safeguards

A pass must survive them all, each at p ≤ .05 where a p applies. Each group needs 100 cases. With fewer, the check “cannot be examined”, and that is no pass either.

| Check | Explanation it addresses |
|---|---|
| Equal weight for places where custom is itself in step and where it is not. Custom is the pair's commoner order with that author, never the order of the place | Some passages keep to custom more than others |
| Each neighbour against the average of its own one to three distant pairs, in other paragraphs of the record and fifty words away. Places that are neighbours in any copy are no controls | A habit of the work or its genre |
| Shuffle within the same written form | Article or pronoun shared by neighbours |
| Same verdict if all disputed copies were in step, or all out | Copyists |

## The verdict, in this order

1. **Inconclusive** if fewer than 1,000 votes can move, the accuracy is below 55% or leads the shuffled mean by less than three points, no planted habit up to one in three is detected by p alone in 80 of 100 trials, the sound count misses .01, or the cutting check fails for Arabic.
2. **Passes in the searched part** if the three conditions and all safeguards hold. Only this, in the primary run and with unchanged programs, unlocks the reserve. The score is worked out again first. Until then no record of the reserve is decoded.
3. **Passes as planned, but a safeguard does not hold.** The reserve stays closed.
4. **Less agreement than shuffled orders** at p ≤ .01. The plan counts this against two columns. It proves no chain.
5. **Less net agreement than a uniform planted habit of one in four** if p is above .01 and fewer than one in twenty of 1,000 planted trials score as low, at the lower 95% limit of the accuracy on folded prose or on real phrases, whichever is lower. With fewer than 100 such phrases, or a limit that leads by less than three points, this cannot be said, and the report says why.
6. Otherwise **inconclusive**.

## What may be said

- **The gain is what we observe.** Beyond each pair's usual order, neighbours agree with the counts so many points more often than shuffled orders.
- **Detection is no pass.** The report shows how often a planted habit is detected by p alone, meets the three conditions, and passes the safeguards too.
- **A miss limits a net effect of this measure**, if all places shared one habit and one accuracy. It says nothing about intention, about how many passages have two fitting readings, or about steps and crossings that cancel.
- **The plan's “habit” is not a measurement.** It assumes that real pairs are sorted as well as folded prose and that none are crossed.
- **A pass is no second text.** Ordinary antithesis also keeps step: “my weakness and Thy strength, my poverty and Thy wealth”. A claim of two texts also needs a gain (p ≤ .05, at least 100) where both columns hold together, and among pairs that both readers call neither opposites, nor ranked, nor echoes.
- **‘Abdu’l-Bahá** does the same if his gain is shown (p ≤ .05) and may be as large.
- **The sources suggest the idea and do not teach it.** Al-Zamakhsharī takes Qur'an 2:274 to cover all times and circumstances. His method at 30:23 is the precedent for the measure.

## Readers

Two judge the cutting, two the kinds of pair, two sort and two recall. They are eight different readers, since the cutters see the written order.

- **Replies.** The first object of the first reply counts, and only for the sheet that asked. An answer with an unknown or repeated number or an unclear value is missing and logged, never repaired. Missing answers count as no gain, or as “no” in the cutting check.
- **Cutting.** Each reader alone must accept 85 pairs in a hundred, with at least 30 shown. How many both accept is given apart. It decides nothing.
- **Braces** show words without vowel signs, joined و, preposition or Persian ezafe, alike for real and folded sets. The key keeps the page and lists every difference. It also shows how well length, alphabet and commonness sort the folded sets. If one of them reaches 65%, the sheets are not sent.
- **Memory.** Up to three places of each passage are asked, on different sheets, with everything else that و joins blanked out. They are fixed beforehand, and only places that the shuffle can turn are asked. If the recallers beat custom (p ≤ .05), the sorting is void. If fewer than 100 places can be asked, or either recaller leaves more than one in ten, the sorting cannot pass. A clean check does not prove that a reader has never learned the text, least of all another copy of the same model.
- **The sorting passes** if each sorter reaches 65% on folded sets, each gains, p ≤ .05 for the two together, and equal weight for and against custom also gives p ≤ .05. It is done whatever the count says, and supports nothing by itself.

## Steps 2 and 3, settled and not begun

The sorting key fixes the 24 passages (five pairs or more, at least two in their usual order and two turned) and the next four pairs, which share no word with the passage and stop at a gap.

- **Step 2** keeps the plan's texts and adds two columns by custom. Twelve readers, each text read twice. Each states one claim that rests on three numbered members, or “none”. A judge who sees both columns in hash order gives the claim to one, to both or to neither. The written columns must beat the alternating mixtures and custom.
- **Step 3** shows a reader one claim only. Only free pairs count. The second column must pass by itself, and claims from another passage are the control.

## What the sixteen audits led to

[claims.py](claims.py) holds their examples as tests, and [trial.py](trial.py) those about folders.

| Claim | Outcome |
|---|---|
| Gaps, لليل, وجه, half-Persian places, rows of pairs, lists with a longer item, آلاف | **Right.** Cured |
| Exact ties, shared words as blockers, ة before a pronoun, custom at a pinned place, author and language from different copies | **Right.** Cured |
| Unequal numbers of distant pairs, real neighbours among them, distances and clearness of folded prose, limits clustered on one source | **Right.** Cured |
| A planted 25% is not the plan's 25%, and places without a vote took no part in planting | **Right.** Tuned, and all places take part. Without that a lone voting place could never be planted. In the primary run every shuffled place votes |
| Folders of other runs, collections or answers accepted, any passing score opens the reserve | **Right for the draft.** Each seal now carries all it rests on. `--changed` excuses a program only |
| Stray, repeated and malformed answers, an unanswered memory check, an eighth pair left visible, marks that tell the order | **Right.** Cured |
| The shuffle counts and the .01 test | **Confirmed sound**, against a full count by hand |
| والدين, “parents” or “and the religion” | **Right, and left.** Joined, the pair is lost in both orders. Apart, it is found in both |
| Protected roots also cover ودين, and بعيد can be read as ب and عيد | **Left.** The first only loses pairs. The second follows the plan |
| Unmarked Persian paragraphs are cut as Arabic | **Left.** The cutters will show how often it matters |
| Scoring should stop at a malformed answer | **Not adopted.** It is missing and logged, so that nobody needs to ask again |

Not adopted from the first twelve comments: keeping Arabic pairs only before a clause opener (it would lose most), dropping the sound gate (it can cost a verdict and cannot create one), asking for four links alike in sound (too few votes, so the group is reported), replacing the rule of the twenty strongest pairs (the planted trials show its cost), and averaging all places of a combination (one place by hash favours no order).

## Limits that survive

- A genre that changes within a record looks like neighbours keeping step.
- The accuracy on real neighbouring pairs cannot be measured. Folded prose and real phrases may both be easier.
- A custom that itself keeps step vanishes in the shuffle.
- Gaps without a sign cannot be seen. Quotations are recognized only if two records share them. ‘Abdu’l-Bahá's quotations from the closed reserve cannot be recognized at all.
- و can mean “while”. No rule here tells.
- A pair that stands in one order only in the reserve cannot move there, so the reserve may be too weak to confirm. The report states its power.
- ‘Abdu’l-Bahá inherited this style and is no outside standard. Typed texts only.
- The measure knows which words keep company. Meaning is left to the readers.

## What invented text showed

| Invented author | Result of the primary rules |
|---|---|
| Follows custom only, 240 worlds | p ≤ .05 in 15 (12 expected), p ≤ .01 in 2 (2.4 expected) |
| Keeps custom together in half the passages, 24 worlds | p ≤ .01 in 4, a false alarm. Equal weight for custom lets none of them through at .01 and one at .05 |
| Whole records lean one way, 24 worlds | p = .0001 in all. The distant pairs stop every one (lowest p .12) |
| Keeps step in a quarter of the passages, 24 worlds | p ≤ .01 in all. One fails the check against distant pairs |

Invented text is cleaner than real text, and these gains are larger than any I expect. It shows that the count and its checks work. Whether real words are cut rightly is for `debug` and the cutters to show.

## Still to do

The program and prompts for steps 2 and 3. If they are due, they belong in a new file, tested on invented text, with the choices above.
