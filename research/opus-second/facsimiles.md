# One dot changes which continuation the program prefers

The rare reading in the reference data is **visible in a photograph**. Two other photographs appear to show a different reading. That single difference changes the sign of the continuation score at a later passage in another book. It neither resolves the older wording nor establishes a message in the later one.

## Which dot?

In [BH02713 ¶3](https://portlandiator.github.io/PI_browser/?id=BH02713&paragraph=3&lang=original), words 35–36 are **علّام الغیوب**. The conventional epithet, “Knower of the unseen,” also occurs in [Qur’án 5.109](https://quran.com/5/109). The search changed the first letter to make **غلام** (“youth” or “servant”). The next source word الغيوب completed the pair. This is the boundary in F11. The model readers recognized the familiar epithet. One said explicitly that the sense depended on reading the first word with ʿayn, the letter the program had just replaced.

Where did the score for this change come from? Only one of the 8,041 searched families supplied the new pair. Its one occurrence lies in the Báb’s *Kitáb al-Asmá’*, [BB00003 ¶1037](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1037&lang=original), words 20–21, after the heading III.19 ادفع. The catalogue types غلام الغیوب. Its surrounding words make the location unambiguous. Look for يعلم ما كسبت in the preceding clause and يبشركم الله in the next.

| Image of the Báb’s text | Where to look | Point over the first letter | Apparent reading, without vowels |
|---|---|---|---|
| [Princeton 30, image 138](https://iiif-cloud.princeton.edu/iiif/2/9a%2F82%2Fc5%2F9a82c5f37a054d22a1dd0129671bf402%2Fintermediate_file/full/full/0/default.jpg) | Left page, line 5 | Visible | غلام الغيوب |
| [Bayanic A, image 305](https://www.bayanic.com/lib/scan/sacred/Point/Asma/ASMA305.jpg) | Right page, line 7 | No point visible | علام الغيوب |
| [Bayanic F, image 400](https://www.bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-400.jpg) | Line 8 | No point visible | علام الغيوب |

In the Princeton image a single round point sits directly over the first letter. The following word الغيوب has its own point further left. On A305 and F400 the high point to the left belongs to that following word. Comparison with the ʿayn in يعلم is helpful.

A fresh Claude Opus 5.6 session, shown only [nine numbered details](readings/image-plan.md), agreed on all three targets and all six local comparisons. Its [responses](readings/image-response.tsv) name the visible features. The supervisor chose the regions with the words in view. The reader had no access to those judgments or keys. The [regions](readings/regions.csv) and [checksums](readings/leaves.csv) identify what was examined. Independent human collation, dating, authorship of individual hands and relationships among the witnesses remain open. A majority of photographs cannot establish an original reading. An omitted dot is possible. These scans of the Báb’s work are **not copies of Bahá’u’lláh’s Tablet**.

## What does it change?

The [first check](readings/youth-plan.md) omitted one additional family at a time from the reference statistics. BH02713’s own family was always excluded. Of 8,040 possible omissions, **only the family containing the Book of Names** reversed the sign of the score gained by the fixed eight-word continuation. Removing a book also removes thousands of other observations. We therefore [specified a narrower check](readings/dot-plan.md) before computing it.

We gave the reference word the other photographed spelling at just that position and rebuilt the word and pair counts from scratch. The program still starts with the same text of Bahá’u’lláh, the same candidate letters and the same threshold of 22. No source files were altered. Scores below are in points, rounded to three decimals.

| Reference used for F11 | First part | Same eight words | Best available next eight | First word of best continuation |
|---|---:|---:|---:|---|
| Frozen transcription | 23.378 | +2.549 | +2.549 | الغيوب |
| Entire additional family omitted | 22.731 | −3.375 | −1.068 | العيوب |
| Just the one alternative spelling | 22.691 | −3.451 | −1.144 | العيوب |

With the alternative spelling, the **first part still qualifies**. No replacement word loses eligibility. What changes is the connection across the boundary. The number of other families containing غلام الغيوب falls from one to zero. The contribution of that transition falls from the ceiling of +3 to the floor of −3. The optimizer now prefers العيوب (“faults”), still with a negative total for the next eight. This is a sensitivity check of a selected reading. The original reader scores and decisions stand.

All three pre-stated directional checks in the narrower comparison held. F07 kept its negative continuation gain and F14 its positive one. The [raw comparison](readings/dot/summary.json), [all contributions](readings/dot/detail.csv), [changed counts](readings/dot/support-delta.csv), [whole-family results](readings/influence/summary.json) and [all 24,120 additional omissions](readings/influence/leave-one.csv) are available. One influential family out of 8,040 is a description of dependence, **not a probability of chance**. We identified the example after seeing the results.

## Two other transitions

- The preceding pair الحق غلام did have [a second example](readings/influence/rare.csv). In [BH00049 ¶9](https://portlandiator.github.io/PI_browser/?id=BH00049&paragraph=9&lang=original), from the *Lawḥ-i-Náṣir*, الحقّ ends an oath and غلام begins a reference to the Youth. Compare [the published text](https://www.bahai.org/r/549787954) and [Gleanings LIII](https://reference.bahai.org/en/t/b/GWB/gwb-53.html). Adjacency there does not attest the following word الغيوب.
- Removing BH00310 was the **only** additional family omission that put the first part below 22. It lowered the first score to 19.240. The main loss came from [نرى followed by هو](readings/dot/BH00310.csv), a transition worth +1.136 with this reference and −3 without it. The inventory spells the first of those words نری. [BH00310 ¶23](https://portlandiator.github.io/PI_browser/?id=BH00310&paragraph=23&lang=original) words 90–92 read نری و هو. The program dropped the separate conjunction by design. The [photograph in INBA 42](https://afnanlibrary.org/d/inba_v042/?page=66), manuscript p. 64, line 3, and the [library transcription](https://afnanlibrary.org/inba-volume-42/) both support the longer context نسمع و نری و هو السّمیع البصیر. This looks like ordinary phrase reuse. The gap indicated earlier in the inventory paragraph lies outside the words under comparison.

The two decisive transitions have different explanations. One is sensitive to a point in a single reference spelling. The other joins two clauses that appear together in a photographed passage. Neither supplies independent evidence of a new assertion. A future test should report which exact families support its decisive joins and whether plausible variants change the result.

The [Afnan scan](https://www.datocms-assets.com/74307/1659043386-inba_v042.pdf#page=66) used here had SHA-256 `f88441f36aa74e3e017291b2aec79197043e0291e03505e44c1f49ed24914378`. The [typed volume](https://www.datocms-assets.com/74307/1662926660-inba_typed_042.docx) had `99ea58c0fd89c0a3211116bd78626dd58a46d17cdedf5acc6990219de43a9142`. The image was inspected separately from the typed document.
