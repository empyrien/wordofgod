# Can these two addresses point to a third?

[Search specified before aligning the expression](anchored-plan.md) · [All counts](data/anchor-summary.csv) · [Every eligible site at 26](data/anchor-marks.csv) · [Near misses](data/anchor-near.csv) · [Manuscript check](#two-copies-of-gems-of-divine-mysteries)

**No third example met the arithmetic conditions.** The two cases that suggested the test are real correspondences in one edition. The two cases also explain why counting depends on a spelling decision.

## The starting observation

Both Arabic passages begin ان يا. In three groups of nineteen, each loses eight words. In each one the second removal ends at word 26 and its letters total 836, whether written together or apart. A pair of masked readings accepted the remaining text at two lengths in each case. Neither opening was independent of the search that produced it.

| Address in the inventory | First removal | Second | Third | Total | Words left |
|---|---:|---:|---:|---:|---:|
| [BH00084 ¶23](https://www.bahai.org/r/409395414), from word 58 | 1,463 | 836 | 1,672 | 19 × 209 | 49 |
| [BH00941 ¶8](https://www.bahai.org/r/702134591), from word 1 | 228 | 836 | 380 | 19 × 76 | 49 |

Here and below a word means one inventory token. The opening in the second row tells a servant to mix humbly with the friends and remind them of the Wronged One. Removing من قبل و loses a reference to an earlier answer. Removing الذين هم after عباد still permits a descriptive clause. The third removal drops ان اليه يرجع, leaving an elliptical reference to the command on the Day of Reckoning. Both assessments of the edited text conveyed substantially the original advice. The last phrase lost a statement about return. There is no new instruction.

The procedures differ. In the first passage just one interval in each group qualifies at 19. In the second, two qualify in the third group. We select the one needed for the total. The next group admits **four** removals at 76, with sums 1,444, 2,052, 1,140 and 1,368. There is no defined choice among these. In the first passage the [next number works](numbers.md) across a paragraph boundary and [the Arabic falters](grammar.md).

The common factor U must divide 836. Both outside terms are positive multiples of U, so 836/U is at most 17. With U itself divisible by 19 this leaves U = 76, 209, 418 or 836. The shared expression restricts the arithmetic substantially.

## Free the opening, keep the end point

Find every instance of الذينهم or الذين هم in the first record of every inventory family. For each instance start 25 words before its last part, provided all 57 words are in the same paragraph. Set the two original families aside. No need to start with a vocative. Test all language labels together.

| Filter | Bahá’u’lláh | The Báb | ‘Abdu’l-Bahá |
|---|---:|---:|---:|
| Enough room | 581 | 323 | 3 |
| Only possible cut in block two is the expression | 70 | 28 | 0 |
| Also one possible first cut | 19 | 7 | 0 |
| A positive target for group three | 5 | 1 | 0 |
| One exact way to reach it | 0 | 0 | 0 |

Changing the end point to any of positions 25–33 gave no match in 8,236 overlapping trials including the original 907. No third passage reached language testing. These are counts of windows. Nearby windows share words.

Exchanging joined and separate spelling at the same physical starts leaves **48** and **50** words in the two original examples. Realigning the end to 26 then loses the required first cut in one and runs out of room in the other. The Library actually joins the expression in BH00941. Its spelling in BH00084 is already joined. See [the comparison](copies.md).

## Two misses by ten

For each of the six misses with a positive target we checked all 45 interior intervals. Two were exactly ten too high. Both include في, normally 80 + 10. We saw this after examining the numbers.

| Inventory and location of the 57-word window | Closest interval in group three | Actual | Needed | Next closest sum |
|---|---|---:|---:|---:|
| [BH01091 ¶8](https://portlandiator.github.io/PI_browser/?id=BH01091&paragraph=8&lang=original), work word 494 | تجدهم في | 542 | 532 | 581 |
| [BH00012 ¶92](https://portlandiator.github.io/PI_browser/?id=BH00012&paragraph=92&lang=original), work word 8,384 | في الارض و يحسبون | 1,264 | 1,254 | 1,272 |

As a [sensitivity exercise](data/witness-what-if.csv), discounting the final letter of this preposition everywhere in these windows produces both target sums. It leaves 53 and 49 words respectively. Discounting all final yás already breaks the setup in BH01091. There is no textual basis here for ignoring that letter. Neither case is counted. We could not inspect BLIB Or. 15694 p. 444 or ALIB folder 18 p. 302 for BH01091. That is an open witness check.

## Two copies of Gems of Divine Mysteries

[Inventory source list](https://bahai-library.com/inventory/BH00012/) · [Library, Arabic text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/gems-divine-mysteries/3) · [Check the counts](data/witness-interval.csv)

* [INBA 46, p. 33, PDF 35](https://www.datocms-assets.com/74307/1659043196-inba_v046.pdf#page=35). See the lines around 9–10. The line ending with the reference to causing corruption is followed by the phrase beginning في الأرض. I can see the preposition. The Library and the inventory agree on the surrounding 379 normalized words (8,219–8,597).
* [INBA 66, p. 76, PDF 79](https://www.datocms-assets.com/74307/1659042228-inba_v066.pdf#page=79). See lines 10–11. The text goes from ما القيناك من اسرار البيان directly to بان شمس الحقيقة و النقطة, normalized here. Each landmark occurs once in the inventory text. In that text the first ends at 8,227. The second starts at 8,476. **248 words intervene** there, including our whole window. This is a difference at that junction. It does not tell us whether the material is elsewhere in the copy, why the texts differ or which reading is earlier.

The manuscript pages were read visually. No image or transcription of a complete manuscript is included. These references are for checking, with no claim of priority in observing the difference. The local files used have SHA-256 digests `bf0c30a76b42ecf274264dabd8e6e22cf12bbfdba749e0ab59e0f3d0fe3ef478` (46) and `b0bbd2b2070778e6ddf8f0a7c606e72f884acbc146cffb1f111a14b3a14fddc1` (66). [witness.py](witness.py) checks the two landmarks, the length and the Library digest against the inventory. It cannot verify a visual reading. A second reader should check the pages independently.

The difference matters for projects that use an absolute position within a work. Even a perfectly copied word later in a work could have a different number. It gives no license to move a starting point after seeing an answer.
