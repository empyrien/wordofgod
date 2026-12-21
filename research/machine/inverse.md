# Reassembling the Báb’s nineteen figures

17 December 2026 · [Original table](https://oceanoflights.org/bab-japa-11-16-fa/) · [Earlier comparison](stock.md) · [What Bahá’u’lláh says](../constraints/commentary.md) · [Reproduction](#reproduction)

**Imagine cutting the table into nineteen strips, covering their figure numbers and every numeral beside the names, then shuffling the strips.** Each strip still holds eleven entries, in their original slots. Preserve only which entries have identical spellings. With the eleven starting values supplied by the Báb’s construction, 17 strips return to their historical positions in every best solution. There are just two possible orders. A clue in the opening instructions settles the last pair.

That is a property of this particular arrangement. We have seen its published order. The result identifies the information the table preserves under a specified arithmetic model. There is no new sentence, established reading path through other Tablets or claim of historical priority.

## How can three appearances of a word decide where three strips belong?

Find **رشد** on three different strips. It occurs in slots 9, 8 and 1. Under ordinary multiplication the slot determines the step. One possible number must belong to all three lists.

| Slot in a strip | Step | Multiples through figure 19 | Where 504 occurs |
| --- | ---: | --- | ---: |
| 9 | 84 | 84, 168, 252, …, 1,596 | 6 × 84 |
| 8 | 72 | 72, 144, 216, …, 1,368 | 7 × 72 |
| 1 | 28 | 28, 56, 84, …, 532 | 18 × 28 |

The smallest positive common multiple is 504. The next, 1,008, is beyond the third list. Thus if these three appearances are to agree, their strips must go at **6, 7 and 18** respectively. No one needed to know the word’s meaning or add its letters. As a check afterward, ر + ش + د gives 200 + 300 + 4.

Other words leave choices. **فرح** occurs in four slots with two possible common multiples, 288 and 576. In the table, positions 3, 4, 6 and 9 give 288. Doubling those positions would collide with placements required by other strips. This is why we solved all the equalities together. [Worked examples and exact checks](inverse-checks.json)

## How much order survives?

Use [the Báb’s digit construction](../fourteen/table.md) and the preserved slot within each strip. The two initial counts are letters and points. For each digit 1–9, sum the digits in all positive numbers formed with that digit and zeros in four decimal places, up to 2,041. The eleven steps are **28, 58, 32, 40, 36, 48, 60, 72, 84, 96, 108**. The solver never receives a word’s letter sum or the adjacent numerals.

For every identical pair, award one point if both entries calculate to the same number. Give the strips different integer positions 1–19. For the second test, let up to two slots change by a constant amount from an unknown position onward. Each change is an integer smaller in magnitude than the step. Maximize the score, then prefer fewer changes. There is no preference for preserving any strip’s position.

| What the solver received, Ocean of Lights | Equal pairs | Best orders | Positions common to all |
| --- | ---: | ---: | ---: |
| Ordinary multiplication | 35/50 | 120 | 14 |
| Earlier shifts supplied, all eight possible starts checked | 43/50 | 2 | 17 |
| **Both shifts unknown**, including their locations | **43/50** | **2** | **17** |
| Then identify the first strip externally | 43/50 | 1 | 19 |

Ordinary multiplication leaves strips 1, 11, 13, 17 and 19 interchangeable. In the joint search the solver recovers **+20 on line 7 from figure 7** and **−4 on line 5 from somewhere in figures 2–9**. Those eight possible starts remain tied in both orders. The name ترف illustrates what changes. The three products at 11.7, 17.4 and 19.5 are 660, 680 and 684. The shifts bring all three to 680. Seven pairs remain unresolved, involving منظر, مستشمخ, مستظهر, بذخان and مستبذخ. We keep all seven in the score.

**Why exactly two?** Figures 1 and 13 are the only strips with no repeated label connecting them to another strip. Interchanging them leaves every equality untouched. The Báb’s [instruction about the first line, ¶1417](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1417&lang=original) refers to the count of al-Waḥíd. Of the two remaining strips, only one starts with وحيد. Counting it without the article gives 28. This is a separate identification step using the opening text and one visible word. The entirely anonymous result stops at 17.

**Controls.** In the [partial PI transcription](fifth.md), six cells of figure 10 are absent. Ordinary multiplication gives 34/49, 840 orders and 12 fixed positions. With changes learned jointly, 42/49 gives precisely the same two orders as in the complete transcription. Counting each repeated spelling once, with all its appearances required to agree, gives 24/29 and 23/28 for the two sources with the earlier shifts supplied, again two orders. Ordinary multiplication under that criterion gives 18/29 and 17/28, with 120 and 720 tied orders. These sources share almost all labels and are not independent replications.

The joint solver also ran a second time with randomized strip identifiers, randomized constraint order and no spelling identifiers. After reversing that relabeling the complete solution sets agreed. Both runs reached an optimal bound, then exhausted all best orders and all their shift parameters. The earlier run used a bound from a known feasible score. The saved program removes even that bound. Two out of 19! permutations is an **order count** conditional on an already examined table, model family and objective. It is not a discovery p-value. A deliberately constructed multiplication table with names chosen for their values can have precisely this sort of redundancy.

[Order plan](inverse-order-plan.md) · [Joint plan](inverse-joint-plan.md) · [Ordinary and fixed changes](inverse-order.json) · [All joint solutions, Ocean](inverse-joint-ocean.json) · [PI](inverse-joint-pi.json)

## The reverse question, with all eleven steps covered

This time keep the strip positions. Withhold the starting values, letter sums and every cell numeral. Fit positive integer steps from 1 to 1,000, with the same change model. The [previous test](stock.md) supplied all eleven starting numbers. Here we ask how many are actually needed.

**One reference number.** With the two affected slots and their earlier start windows supplied, fixing line 1 at 28 forces nine other steps and both changes. Fixing only line 11 at 108 yields the same result. It survives each single-figure omission in both transcriptions with 28 as the reference. Line 2 remains completely free. Forbidding changes also leaves line 5 free from 1 through 1,000. Those fits score 35/50 and 34/49. Starts 2–9 on line 5 give indistinguishable equations because its first repeated label is at 9.

**No individual numbers.** Supply just the stated total **662** of the first figure, [printed p. 410](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj413.jpg), [original transcription](https://oceanoflights.org/bab-japa-11-16-fa/) and [BH00132 ¶28](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=28&lang=original). Release the locations, sizes and signs of the two changes. The ten linked steps are proportional to

~~~text
7    –    8    10    9    12    15    18    21    24    27
~~~

They sum to 151 at this scale. The corresponding changes are −1 and +5. The second line receives the remainder after subtracting a multiple of 151 from 662. **Four** scales tie. The preliminary search saw only two and timed out without certifying them. The exact integer search found all four. A fifth would exceed the total.

| Scale | First step | Second step | Last step | First product above 2,041 | Figure of crossing |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 7 | 511 | 27 | 4 × 511 = 2,044 | 4 |
| 2 | 14 | 360 | 54 | 6 × 360 = 2,160 | 6 |
| 3 | 21 | 209 | 81 | 10 × 209 = 2,090 | 10 |
| **4** | **28** | **58** | **108** | **19 × 108 = 2,052** | **19** |

The planned extra assumption that line 11 is at least as large as every other starting value selects scale 4. It is an inference. There is also a more direct check, suggested by the four alternatives. [Bahá’u’lláh discusses the limiting name and the end at nineteen](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=27&lang=original). Only scale 4 first crosses the value of المستغيث at the nineteenth figure, with or without the changes. The excess equals **eleven**. [He explicitly discusses those eleven](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=31&lang=original). The [table’s last expression](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1527&lang=original) includes هو, worth eleven, giving 2,052 for the whole expression. This tests the consistency of a known explanation. Turning it into a crossing test was our choice.

**Why did line 2 drop out?** Its 19 labels are all unique in the grid. In the recovered scale, every ordinary multiple of 58 contains a factor of 29. No other starting step has that factor, and no figure number reaches 29. Thus ordinary products cannot overlap line 2. Allowing the two shifts makes exactly one overlap possible, 8 × 58 = 13 × 36 − 4 = 464. The two labels there differ, and the digital numeral at 13.5 is 463. [The Princeton readings](stock.md#cells-that-had-no-vote) are uncertain. This is no basis for revising a word. When the actual line 2 labels are uncovered, their sums agree in 12/19 places at scale 4 and 0/19 at each other scale.

**Stress tests.** With 662 and the ranking assumption, the same eleven steps survive 18 of 19 full-figure omissions. The same two changes, ignoring exact starts, survive 17 of 19. Removing figure 11 leaves three equally good change patterns. Removing figure 19 allows different splits of 94 between lines 2 and 5. The start ranges or changes broaden when removing any of 6, 7, 9, 10, 11 and 19. Removing the six supporting names together deletes eight links. The two changes move elsewhere, ten patterns tie and each admits 93 splits of 94. This is a real dependency.

Removing figure 5 leaves the same unique steps, 38/45 and 37/44 pairs. At the fifth figure, lines 11 down through 6 force **540, 480, 420, 360, 300, 240**. The next is **176 or 180**. Four of eight starts give the original 180. The other four miss by four. The [Arabic Bayán X.3](https://oceanoflights.org/bab-bayan-arabic-010-fa/) and [Aqdas ¶20](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#155557124) recount the original shares. These were known before the test. Restricting starts to 6–9 already incorporates the seventh share. It cannot count as a seventh prediction.

[Initial plan](inverse-plan.md) · [Total plan](inverse-total-plan.md) · [Limit check](inverse-boundary-plan.md) · [Ocean](inverse-ocean.json) · [PI](inverse-pi.json) · [All omissions, Ocean](inverse-hold-ocean.json) · [PI](inverse-hold-pi.json)

## Does it help choose words?

There is a distinction between restoring the order of already assembled figures and supplying a new text. In a different prayer the Báb instructs the reader to repeat the first invocation for successive figures. [BB00660 ¶¶1–6](https://portlandiator.github.io/PI_browser/?id=BB00660&paragraph=3&lang=original) gives عملك in the first and علمك in the nineteenth. The forms use the same letters and total 160. Their meanings differ, “Thy deed” and “Thy knowledge.” The instruction, the later repetition and the calendar sequence led us to predict علمك followed by انفذه in the first manuscript slot.

On [INBA 6007C, PDF pp. 45–46, manuscript pp. 90–91](http://bluefin.live/wp-content/uploads/2023/05/INBA.6007C.pdf#page=45), both slots appear to read علمك انفذه. A second reader given just the two crops also read علمك twice. The medial mīm in the first is cramped. The second invocation in PI also repeats نورك where the scan appears to have it once. The first and last PI texts differ in the ending of the epithet after سلطانك. We have left those readings intact. This is a probable local variant, not a critical edition.

The 29 instances of علمك انفذه in 18 BB family representatives compare with one عملك انفذه in the digital text. The literal left test failed in both authors. In the prayer an intervening وكل separates the two requested phrases. Allowing that extra word as a reported variation gives exactly those two slots. العلم الانفذ occurs once in BB00058 ¶16. Neither bare variant before انفذ occurs. In BH there were **zero** corresponding right-hand matches among 771 علمك, 61 عملك, 881 العلم, 259 العمل, 2,268 علم and 2,334 عمل. No transfer score can be assigned to that particular clue.

**A wider test on known wording.** Form 520 distinct pairs by swapping adjacent unlike letters in the table’s single-token labels or علم and عمل. Retain the 42 pairs where both choices are attested in both corpora, bare or with the article. For each occurrence in Bahá’u’lláh’s Writings with three words available on either side in the paragraph, hide the center. Use one vote per Báb family matching the two immediate neighbors and article state. Discard a training example sharing the two farther words on either side. A family supporting both choices abstains. Ties and empty votes abstain. Compare the majority by Báb family count in that article state. This uses normalized Arabic-script tokens, including Persian passages. Spelling alone does not determine the language or sense.

* We obtained 16,906 correct choices in 17,362 attempts out of 46,925 eligible pair-occurrences in 8,497 BH family representatives. The majority had 16,012 correct and 27 ties on those attempts. One token can participate in more than one pair. Fully 13,185 attempts use just the frame لا … الا. Removing it leaves 3,722/4,177 against 2,828/4,177. These figures largely measure ordinary syntax and repeated expressions.
* Only 487/16,929 distinct pair-and-neighbor contexts and 513/16,997 contexts split by actual center received even one prediction. Giving each context equal weight, including partial coverage, yields 91.4% correct among attempted weight. Splitting by center gives 89.0%.
* **Harder diagnostic after inspection.** In 68 contexts both alternatives actually occur in BH. Raw accuracy is 305/430 on 760 eligible occurrences. Give each context and each of its two possible centers equal weight, averaging within a center first. The model earns 25.45 correct out of 51.45 attempted units, **49.5%**. The majority earns 25.00. There is no persuasive way here to decide between genuinely competing words. This comparison is descriptive and uses the observed targets to define the ambiguous subset.

[Measurements, both directions and abstentions](inverse-words.json) · [Exact rules](inverse_words.py). The decisions can be regenerated from the pinned source. The saved digest covers positions, choices and vote counts. No newly extracted passage qualified for blind submission.

## What a separate copy could establish

No additional legible full grid was identified in the inspected page ranges. We screened [INBA 1](https://www.datocms-assets.com/74307/1659038320-inba_v001.pdf) PDF pp. 3–48, [INBA 82](https://www.datocms-assets.com/74307/1659547158-inba_v082.pdf) pp. 4–18 and 68–80, and [INBA 6007C](http://bluefin.live/wp-content/uploads/2023/05/INBA.6007C.pdf) pp. 247–272. Supplementary checks of [Collection 3](https://bayanic.com/lib/scan/sacred/Point/Collection3/Collection_3.pdf) pp. 26–34 and [this edition](https://bahai-library.com/bahailib/525.pdf) p. 3 did not supply it either. The early grid-like contents pages should not be scored as witnesses. The [BnF 6143 scan](https://gallica.bnf.fr/ark:/12148/btv1b100314816) returned HTTP 403 and remains unexamined. See [the existing Princeton witness](../letter-points/witnesses.md).

For a new copy, transcribe the slots before consulting its numbers and mask every ordinal. Retain missing and uncertain readings. The fixed joint test should return the two orders seen here if the same pattern of equal spellings survives. Check the first-name tie breaker separately. Changes in spellings could change the ambiguity, even in a copy preserving the same arithmetic. A completely different passage needs its own justification for the slots and the steps. [Bahá’u’lláh’s discussion](../constraints/commentary.md#what-the-nineteen-mean) gives the calculation a spiritual interpretation and cautions about treating these works as divination.

## Reproduction

From this directory, prepare the two transcriptions and checked.tsv as in [the previous replay](stock.md#reproduction), using PI Browser [revision c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection). Use an isolated Python environment with ortools==9.15.6755 for the four integer programs. The last two scripts use the existing research environment. WORK contains table.html and checked.tsv.

~~~sh
python3 -m venv "$WORK/solver"
"$WORK/solver/bin/python" -m pip install ortools==9.15.6755
for study in inverse.py inverse_hold.py inverse_order.py inverse_joint.py
do
    "$WORK/solver/bin/python" -B "$study"
done
python3 -B inverse_words.py "$WORK/checked.tsv"
python3 -B inverse_checks.py "$WORK/table.html"
git diff --exit-code -- 'inverse-*.json'
~~~

[Inverse fit](inverse.py) · [Omissions](inverse_hold.py) · [Order](inverse_order.py) · [Joint search](inverse_joint.py) · [Checks](inverse_checks.py). The integer cost is three times the number of missed units plus the number of changes when the latter is free. Each line changes at most once. A change on a line with no participating cell cannot improve the objective. The inverse solver groups indistinguishable starts as inclusive intervals. Its records give line, earliest start, latest start, change. Free entries are null, with ranges or sum constraints recorded alongside. In the joint output orders map historical strip ID to assigned position. Each change gives line, start, amount. Figures and slots are one-based. Before recording results we reran all six scripts and compared the nine JSON outputs byte for byte.
