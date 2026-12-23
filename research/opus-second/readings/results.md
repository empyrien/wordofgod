# What did the readers understand?

**The real shapes did not produce more intelligible passages than the invented ones.** Two real examples did carry the readers to the right continuation. Both use the very same twelve-word formula. One of their strongest connections depends on a single point in a reference copy of the Báb’s *Book of Names*.

## What could be judged

The [original reading exercise](availability.md) is missing. Two isolated sessions reported that a classifier had stopped their responses. Neither supplied usable judgments. The [separate follow-up](../followup.md) had been chosen and generated before those responses arrived. It asked about all nine qualifying passages attributed to Bahá’u’lláh and the lone restricted passage of the Báb. It was a descriptive check. It has no power to reverse the [numerical results](../report.md).

Six of its 32 sets overlapped the earlier packet by family, bag of words or a run of eight words. They were [withheld without replacement](availability.json). The omitted sets include BH00083 (F03), the Báb’s restricted passage (F19), all three of its invented comparisons and one genuine control. F03 is the same occurrence and output as primary set 03. **The restricted reading remains unassessed.** The other eight sets of real shapes are all from Bahá’u’lláh, each with a length-, language- and author-matched invented comparison. The ninth available invented example lost its match. All nine invented examples come from the three most productive invented maps, six from map 16.

Two fresh Claude Opus 5.6 sessions each saw all 78 items in different masked orders. Neither had tools or access to the experiment. Each item had to convey a thought in the order shown, allowing a fragment with cut edges. No intended meaning was supplied. They recorded a literal account, uncertain joins, familiarity and a score for each. The CLI delivered each initial response in two parts, split within a field. Joining those public answer segments without inserting any characters recovered all 78 intact rows on both sheets. All IDs and text associations were verified.

A third fresh session saw the two English accounts for each selected order, without the keys. It also considered six close alternatives. The original two sessions then made separate choices of continuation, with the option to decline. All returned the requested model. These are separate sessions of **one model**, not independent human expertise. Shared biases and familiarity matter.

## The counts

| Source of the passage | Proposed | Judged | Both scored it ≥3 | Both preferred it to both shuffles and scored it ≥3 | Same assertion and no competing reading | Both chose the right continuation / offered |
|---|---:|---:|---:|---:|---:|---:|
| Real shapes | 10 | 8 | 8 | 6 | 3 | 2 / 2 |
| Invented shapes | 12 | 9 | 9 | 7 | 4 | 1 / 1 |
| Genuine prose | 10 | 9 | 9 | 9 | 9 | 9 / 9 |

The first column of scores alone would accept every example. The shuffles preserve all the words, both edges and some local order. Agreement and a check for equally strong alternative readings matter. Genuine prose cleared the calibration requirement of eight successes out of the ten originally selected. In the eight fully matched sets the invented group also scored **four** on the reading criterion. The ninth invented example F04 did not pass. The two-versus-one result on continuations has particularly little resolving power. Only three generated examples of either kind reached this stage with eight further words. All three were chosen correctly.

[Scores by passage](../positions/sets.csv) · [Matched lengths and changes](../positions/matches.csv) · [Counts](../positions/coverage.csv) · [Masked ID crosswalk](../positions/item-ids.csv) · [Recorded responses](followup/) · [Continuation choices](../positions/later.csv)

## How two real examples share their evidence

The original passages occur in [BH01421 ¶5, words 60–77](https://portlandiator.github.io/PI_browser/?id=BH01421&paragraph=5&lang=original) and [BH02713 ¶3, words 11–35](https://portlandiator.github.io/PI_browser/?id=BH02713&paragraph=3&lang=original). Neither score implies that the proposed words were written by Bahá’u’lláh. The table isolates the same twelve retained positions in each, after normalization and removing separate conjunctions. Bold marks the proposed changes.

| | First clause | Second clause | Third clause |
|---|---|---|---|
| Source wording | لا يعزب عن علمه من شيء | يفعل ما يشاء | يحكم ما يريد |
| Experimental output | لا **يغرب** عن علمه من شيء | **تفعل** ما **تشاء** | **تحكم** ما **يزيد** |

The source speaks of nothing escaping His knowledge and of His doing and decreeing as He wills. The proposed changes switch from “He” to “you” and finish with the awkward idea of judging “what increases.” Both readers recognized the formula and flagged the shift and the ending. Each assigned 3 to each proposal and 2 to each of its two shuffles. The next-best word paths were just over the predeclared one-point ambiguity limit in both cases (1.046584 and 1.046593). Both would replace يغرب with تغرب. Keep the stated limit.

The longest shared stretch in any pair of the eight real proposals is the very stretch that the two continuations share. The inventory has **eight** occurrences of the original formula in eight discovery families. It has none of the full proposed wording, but three four-word windows at the end of the source each recur in more than 240 families. The familiar substitute تفعل ما تشاء تحكم occurs in 66. The end تشاء تحكم ما يزيد is unattested in this panel. None of the 12 positions involves a detached joined conjunction. Both sources have a separate و before يحكم.

| Passage | Words in overlap / whole | Score inside the overlap alone | Other joins, including its edges | Total | Gain on next eight |
|---|---:|---:|---:|---:|---:|
| F07 | 12 / 16 | 22.242 | −0.101 | 22.141 | −11.076 |
| F11 | 12 / 21 | 22.242 | +1.135 | 23.378 | +2.549 |

These are additive contributions within the selected paths. The twelve words alone would fail the start and replacement rules, so this decomposition gives no new qualifying passage. With a threshold of 22, almost all the apparent evidence for two readings is shared. The [pairwise overlaps](phrase/overlaps.csv), [frequencies](phrase/strings.csv), [source locations](phrase/instances.csv) and [position-by-position scores](phrase/tokens.csv) reproduce the comparison. In the invented and genuine groups the longest overlap between tested items was four and two retained words respectively.

## Do the continuations actually work?

- **F07.** The continuation begins with the source’s unchanged three-word clause of praise, with its conjunction. This readily distinguishes it from the competing options. Later the program changes نذكر to بذكر and ندعو to تدعو. The two [first](followup/continuation-1.tsv) and [second](followup/continuation-2.tsv) accounts recognize the join, with difficulty further on. This is weak support for understanding the changed words. The proposed continuation lost eleven points.
- **F11.** The printed expression علّام الغيوب becomes غلام الغيوب across the boundary. One reader’s explanation restores the original epithet to make sense of the phrase. The other suspects a misplaced dot. Both struggle with what follows, including changing كبّر to كنز. Their choices stand. Neither account establishes that the delivered eight words make sense without a repair. The [manuscript comparison and reference experiment](../facsimiles.md) explain where the six-point swing across this join came from.
- **F14, invented map 16.** Both readers gave the proposal 4. The [published prayer](https://www.bahai.org/r/825788693) and [inventory](https://portlandiator.github.io/PI_browser/?id=BH01071&paragraph=9&lang=original) have the same relevant words at the boundary, اسمك الوهّاب. The program changes the possessive ending to اسمه. The readers recognized the epithet after it and a parallel clause continuing with the changed pronouns. The next eight words gained 6.808 points. A made-up letter grouping gave the cleanest continuation among the generated examples.

The remaining real reading, F01 (BH00011 ¶27), stopped before an eligible eight-word continuation. Both readers described doubts about consecutive verbs and agreement. There is no follow-on decision for it. The exact stops for all remaining examples are in the [set table](../positions/sets.csv). Empty judgment fields mean unavailable. Only a row with `next_tested=1` records a continuation choice.

## What sources can decide

The source check found multiple repetitions of the standard formula. A [published parallel](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah.pdf#page=1302) also has the usual third-person wording. In the [inventory](https://bahai-library.com/inventory/BH01421/) the cited excerpt from [MMUH, selection 6](https://bluefin.live/wp-content/uploads/2023/05/mukhtarat-minan-nususul-bahaiyya-fi-bayani-maqam-i-muhammad-rasulullah.pdf#page=5) contains the opening of BH01421. It stops before our words. The [British Library locators](https://bahai-library.com/pdf/p/phelps_bibliography_key_sources.pdf#page=3) are Or 15700.218 and 15711.128 for BH01421, and Or 15690.119, 15695.142 and 15728.041 for [BH02713](https://bahai-library.com/inventory/BH02713/). We have not examined those folios. We make no claim to have confirmed either target against an independent copy.

The [whole-passage search](../positions/whole.csv) identified seven additional matches to the 75 real shape strings. All seven were in BB00003. The [one-word comparison](../positions/close.csv) returned 658 non-overlapping matches to original passages and none to their proposed alternatives, allowing a single insertion, deletion or substitution. The [five-location collation](../spelling.md) preserves the disagreements that could be checked. None of these tests rules out a variant absent from the inventory.

**Conclusion.** The readers distinguished familiar prose from scrambled versions. Their choices sometimes followed recognizable clauses of praise even where the new words did not cohere. The experiment offers no basis for treating either continuation as previously unknown guidance.
