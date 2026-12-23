# The repeat test kept 31 correct assignments and one error

**31 of 69 openings got their own ending, one got another Tablet’s ending, and 37 got no answer.** The rule made 32 decisions. It did well at choosing among supplied continuations, **provided that the real one was in the set**. The extra restriction on grammatical agreement discarded three correct decisions and kept the mistake.

## What was held back

The [first run](absent.md) supplied the hypothesis. I knew the list of candidate identifiers and the earlier answers. I [fixed the next tests](extension-plan.md) before counting or assigning the remaining eligible cases, with the original filters still in force. The [selection program](extension.py) reproduced the first 24 groups byte for byte. The next 23 exhausted the eligible pool. No family, seven-word stretch of a displayed passage or exact twelve-word stretch in the underlying records was reused across groups. That reduces duplication. It does not make the Tablets historically independent.

Each of the 23 groups contains three precisely located passages of Bahá’u’lláh with a shared seven-word center. Six groups are catalogued Arabic and 17 mixed. None from the Báb qualified. All 69 recorded sequences occur among the [12,312 records checked](trial/again/three-attested.json). None of 138 different switched sequences was found whole. See the [group decisions](trial/again/three/selection.json), [words and sources](trial/again/three/cases.json) and [second source check](trial/again/origins-second.json).

The two candidates on each display were reversed for the second reader. No reader saw more than one display for the same group. All 74 Claude Code subagents returned with Opus 5.6 verified, maximum effort requested, no reader tools and no missing panels. There were 414 comparison judgments in 54 sessions and 154 recall judgments in 20 sessions. [First returns and dispatch](trial/again/offer-reads) were committed before scoring. Separate sessions can still share source memories, biases and characteristic interpretations.

## Choices made without using the source key

To be accepted, the same ending must win against **each of two rivals**, with agreement in both orientations each time. The four votes must each give an intelligible reading and a specific link, citing a matching word and position in both the opening and ending. If an ending wins twice for different openings, discard both claims. No duplicate winner arose here, so this run cannot isolate the contribution of the last step.

| Locked rule | Right | Wrong | Open | Groups with a decision | Decided | Right among decisions |
|---|---:|---:|---:|---:|---:|---:|
| Beat both rivals, remove duplicate winners | 31 | 1 | 37 | 16 of 23 | 46.4% | 96.9% |
| Also require at least one vote citing something other than agreement | 28 | 1 | 40 | 15 of 23 | 42.0% | 96.6% |
| First rule without flagged groups | 25 | 1 | 31 | 14 of 19 | 45.6% | 96.2% |
| Extra restriction without flagged groups | 23 | 1 | 33 | 13 of 19 | 42.1% | 95.8% |

Both main rows cleared the stated working cutoffs of 12 choices, eight groups, 25% coverage, 90% precision. Three decisions were supported by four agreement votes. All three were correct. In contrast to the earlier two errors, the new error rests entirely on reference. Labeling a relation “grammatical” or “semantic” does not determine whether it identifies the original.

**What chance comparison means.** Hold the decisions fixed and give each group all six possible source labelings. For the first rule 111,974,400 of 789,730,223,053,602,816 labelings do as well or better. For the second it is 671,846,400. The Holm-adjusted upper tails are **2.84 × 10⁻¹⁰** and **8.51 × 10⁻¹⁰**. Both reflect substantial information about which words go together. Entirely ordinary grammar, topic, style, memorization and authorship can all provide that information. These are not probabilities that a new sentence is authentic. Requiring the right words to be somewhere on the menu is a strong assumption.

Four groups had some reported recognition, including two with exact recall. The 16 familiar controls all elicited the next eight words correctly. In the 138 study attempts there were three such matches, at two distinct openings. No rival produced a four-word match. We cannot infer unfamiliarity from a refusal to guess.

## What went wrong

In [group `fbf6d684`](trial/again/three/cases.json), the shared words **جمیع بر اعراض و اعتراض قیام نمودند** concern turning away and objecting. The three recorded joins are as follows. The middle is omitted in this display only.

| PI position at the start of the shared words | Earlier cue | Actual continuation |
|---|---|---|
| [BH05027 ¶2 word 30](https://portlandiator.github.io/PI_browser/?id=BH05027&paragraph=2&lang=original) | آفتاب حقیقت | بلکه بر اطفای آن نور احدیّه |
| [BH05320 ¶3 word 31](https://portlandiator.github.io/PI_browser/?id=BH05320&paragraph=3&lang=original) | آن نیّر افق بیان | مگر نفوس معدودۀ مذکوره |
| [BH08657 ¶3 word 19](https://portlandiator.github.io/PI_browser/?id=BH08657&paragraph=3&lang=original) | مطلع نور | الّا من شآء اللّه ربّک |

All four readers assigned the **first ending** to the **third opening**. The demonstrative “that light” in the first ending has a ready antecedent in the third opening. It also has one in its own passage, where the previous image is of the sun of truth. See [D002](trial/again/offer-reads/o09p3.csv), [D001](trial/again/offer-reads/o16p2.csv), [D005](trial/again/offer-reads/o04p3.csv) and [D004](trial/again/offer-reads/o14p2.csv). These are source positions in the PI. I have not independently verified BL Or 15730.153b or Or 15715.265b, the two listed copies behind the error.

## When the original is absent

Of 138 two-ending comparisons containing the recorded answer, the two readers both chose it on 78, jointly chose a wrong ending once, split on 19 and were both uncertain on 40. Of 69 comparisons containing only borrowed endings, **24 produced an agreed wrong choice**, 17 split, 26 were uncertain and two rejected both. Only one of these 24 choices survived a contest with the real ending. All 69 recorded and **109 of 138** switched passages were rated readable in all four judgments.

The [original stringent score](absent-plan.md) also penalizes agreed errors on the single comparisons. It yielded two recoveries, four open and **17 with an error**, net −15, upper tail 0.00334 against arbitrary labels. No complete three-opening recovery avoided every such error. The two recoveries relied on two successful openings apiece. **The original practical criterion failed again**, despite performance above arbitrary labeling. A significant result can coexist with too many false positives to trust the procedure. The evidence concerns choices among known words. It has yet to address a search where every candidate ending for an opening could be wrong.

## Verification

[Primary and memory scores](trial/again/offers-final.json), [independent offer scores](trial/again/offers-second.json), [rival checks](trial/again/rivals.json), [all choice and label counts](trial/again/decisions.json), [independent check](trial/again/cross-check.json). Follow the commands in [extension.py](extension.py) and then [extension_check.py](extension_check.py). The last check reads the archived ballots again. It counts the four supports directly and multiplies exact integer polynomials for zero to three noncompeting assignments per group. Its answers agree with the explicit permutation method. It shares the independent ballot parser with [verify_offers.py](verify_offers.py).
