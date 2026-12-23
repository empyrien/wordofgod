# When a single pronoun reaches back across seven words

The beginnings of two passages of Bahá’u’lláh can take the **same seven written words**. One beginning mentions the Mother Book. The other describes the One who conversed with God, *al-Kalím*, hearing a call from the Tree. The next clause on that side says “We sent him to Pharaoh” (working gloss). Who is **him**?

| Before | Shared words in the PI | After |
|---|---|---|
| [BH00093 ¶31](https://www.bahai.org/r/875520348) · أمّ الكتاب, the Mother Book, bears witness | انه لا اله الا انا المنزل القديم | انه لا يحتاج في اثبات امره · He does not need, in establishing His Cause… |
| [BH00601 ¶15](https://www.bahai.org/r/785546333) · الكليم hears the call | انه لا اله الا انا المنزل القديم | انا ارسلناه الي فرعون · We sent him to Pharaoh… |

Both passages are in the Bahá’í Reference Library. The table abbreviates the outer phrases. The middle uses the stripped display spelling of the experiment. The glosses are for orientation only. The seven shared words begin at word 27 and word 79 of the respective PI paragraphs. **Moses** is the natural antecedent in the second passage. The ending itself supplies a clue, Pharaoh. A reader may use general knowledge of the story.

With both beginnings and both endings visible, [one reader](trial/far-reads/w32r1g05.csv) at T003 and [the other](trial/far-reads/w32r2g07.csv) at T008 chose the recorded order independently. When given the Mother Book followed by the ending about Pharaoh **without another option**, [one](trial/solo-reads/d03p1.csv) at S008 read a personified witness into the pronoun. [The other](trial/solo-reads/d08p5.csv) at S006 allowed that possibility or someone mentioned before the extract. Both accepted that construction. Neither reported recognizing the passage. The second exercise therefore shows how an intelligent reader can supply a connection even to an ending taken from another work. It takes only one permissive interpretation to make a proposed join look attractive.

## Does seeing more help?

The [written plan](more-context-plan.md) asked about the effect of **length**. In each case the two passages have the same seven words between different beginnings and endings. Exchange the endings. As a pair the two alternatives retain *exactly the same counts of every phrase of one to eight words*. The first word group that can differ spans both sides of the shared middle and has nine words. See [why this holds](both-sides-plan.md).

From 12,171 remaining records the search found 406 eligible pairs for the Báb and 9,674 for Bahá’u’lláh before thinning. [The assignment](trial/far/assignment.json) took the first 32 per author in the specified hash order, with no reused index family or previous seven. This gives the authors equal weight despite the size difference between their indexed collections. Earlier rules have searched these same works. The first 16 calibration pairs do not enter these 64.

Thirty-two isolated Claude Code Opus 5.6 readers on maximum effort, eight cases each, made 256 decisions. The two readers of each version saw independently disguised labels. They could decline a choice. **Correct** requires two choices for the recorded arrangement. Each pair supplies one comparison. The operating key is which words follow in this edition of the catalogue.

| Words on each side | Báb, correct | Bahá’u’lláh, correct | Pairs correct | Both chose the switch | Split decisions | One or both declined |
|---|---:|---:|---:|---:|---:|---:|
| 10 | 27/32 | 25/32 | 52/64 | 5 | 0 | 7 |
| 32 | 29/32 | 28/32 | 57/64 | 5 | 1 | 1 |

| 10 words ↓ and 32 words → | Both correct | Both switched | Split | Declined |
|---|---:|---:|---:|---:|
| Both correct | 50 | 2 | 0 | 0 |
| Both switched | 3 | 1 | 1 | 0 |
| Split | 0 | 0 | 0 | 0 |
| Declined | 4 | 2 | 0 | 1 |

**The length test missed.** The long score clears the required 48. The gain is only five pairs against a required eight. Of nine changed outcomes seven improved, two worsened. Under symmetric directions for independent changed pairs the exact two-sided probability of an imbalance at least as large is 0.1796875. The plan required 0.01. The Báb contributed two gains and no losses, Bahá’u’lláh five gains and both losses. Excluding any reported recognition at either length leaves 52/59 versus 48/59, six gains and two losses, p = .2890625. That exclusion does not remove unreported memory. Omitting any one reader’s eight pairs gave p between .0703 and .6875. Do not read the correctness of 57/64 as evidence for an effect of length.

At ten words the 128 individual decisions comprised 109 correct, 10 switches, 6 equal and 3 uncertain. At 32 words they comprised 116 correct, 11 switches and one equal. Nobody missed an item. All readers used the same model. Common errors are visible, most clearly in the [seven hard cases](difficult-copies.md).

## What distinguished the choices?

| Mechanical rule | Width | Right | Wrong | Tied |
|---|---:|---:|---:|---:|
| Shared vocabulary, weighted by rarity | 10 | 24 | 12 | 28 |
| Same | 32 | 42 | 22 | 0 |
| Agreement of explicit second-person markers | 10 | 1 | 1 | 62 |
| Same | 32 | 2 | 0 | 62 |

In 17 of the 22 cases where vocabulary favored the wrong arrangement at 32 words, both readers still chose the recorded one. The fixed pronoun list almost always abstained. It could never identify Moses in the example above.

**A lead for a fresh test.** I counted the reasons after I knew the scores. In 19 cases both long readers said their main reason was “grammar.” They chose the recorded pairing in all 19, eight for the Báb and eleven for Bahá’u’lláh. Four others had one such label, also correct. The remaining 41 had 34 correct. At ten words the two-label group got 16 of 17. The error was BB00021 versus BB00023, where both readers relied on verb prefixes in a saying they recognized. At greater length both readers identified the citation and its surrounding commentary. No pair in the 19 had reported recognition at either length.

These are self-reports issued with the answer. They include a rhyme judgment (0031c0cc6) as well as syntax, reference and verbal agreement. The example at the top was selected to explain the result. A subgroup picked after the fact cannot establish a success rate. The challenge is to let readers specify a constraint before seeing what they are to select, then **remove the genuine continuation** in some cases. A method that always selects the more appealing ending can make a confident mistake when neither option belongs.

## Overlap between copies

At 32 words, 17 of 21 pairs with a shared manuscript volume key were correct, as were 35 of 37 where both had lists but no exact volume in common and five of six lacking at least one list. In the separate check on shared publication titles, four of five with a common title were correct. The longest ordered letter overlap outside the common seven was 56.38%, well below [the exploratory 70% flag](double-sources-plan.md) prompted by a different pair. Catalogue keys and letter overlap cannot establish independence. No exclusions were made on these grounds.

[Assignments and prompts](trial/far/) · [Raw answers](trial/far-reads/) · [Count](trial/far-results.json) · [Reasons](trial/reasons.json) · [Shared volumes and leave-one-reader checks](trial/sources-long.json) · [Letter overlap](trial/two-sources.json) · [Independent verification](check_context.py) · [Method](more-context-method.md) · [What happens without the alternatives](read-alone.md)
