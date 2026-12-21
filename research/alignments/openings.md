# Two pairs in one clause, two triples in separate invocations

[Research shortlist](../landscape/README.md) · [Read the copies](opening-copies.md) · [Why this was tested](patterns.md) · [Calculations](#how-to-check-it)

> **Scope of the order test.** This study requires the short form first. The Báb also uses [a different order](six-orders.md) in a list which led to the [comparison of six titles](six-titles.md).

**The Báb puts two pairs of words in the same clause. Bahá’u’lláh also names the two pairs together. In separate invocations in His Writings, a third word comes between the members of each pair. The two middle words are made in exactly the same way.**

| Passage | First | Word in the middle | Last |
|---|---:|---:|---:|
| [The Báb, first pair](https://portlandiator.github.io/PI_browser/?id=BB00052&paragraph=11&lang=original) | العليِّ | | الأعلى |
| [Bahá’u’lláh, invocation](https://www.bahai.org/r/810412462) | العلیّ | **العالی** | الأعلی |
| [The Báb, second pair](https://portlandiator.github.io/PI_browser/?id=BB00052&paragraph=11&lang=original) | البهيِّ | | الأبهى |
| [Bahá’u’lláh, invocation](https://www.bahai.org/r/543005617) | البهیّ | **الباهی** | الأبهی |

Empty cells show words absent from the short phrases. There is no visible gap in the Báb’s manuscript. The table places different passages alongside one another. It cannot tell us whether one was composed in response to the other.

## The connection is explicit

The Báb’s [BB00052 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00052&paragraph=11&lang=original), words 6–11, has **اسمك العليِّ الأعلى وذكرك البهيِّ الأبهى**. The two expressions qualify “Thy name” and “Thy remembrance” in a prayer. A [scan of MKI 4494](http://bluefin.live/wp-content/uploads/2024/08/MKI-34-Ae-Arabi-4494.pdf#page=99) shows the line on the left of opening 99. A second catalogued copy diverges after the start. [Evidence and readings](opening-copies.md).

In [BH01828 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01828&paragraph=2&lang=original), Bahá’u’lláh uses **باسم العلیّ الأعلی ثمّ فی مداین الأسمآء باسم البهیّ الأبهی**. The two names occur in the same order. The passage sets the first in the Concourse on high and the second in the cities of names. [Original in the Bahá’í Reference Library](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668339/1#688922633).

This second passage matters more than a small probability computed from random letters. It gives an explicit reason to compare the names. It also means the pairing can be found in Bahá’u’lláh’s Writings alone. An exclusive key supplied by the Báb is unnecessary.

## What could be predicted?

Start from the first row of three in the table. Remove **ال** from each word. Use the same unvowelled spelling throughout, count written letters once, fold hamzated alif into alif, and count final ى or ی as ي in this run. Add an alif immediately after the first letter. Then move it to the front. No other letter changes.

| Base | After insertion | After the move | Values without the article |
|---|---|---|---|
| علي | عالي | اعلي | 110 · 111 · 111 |
| بهي | باهي | ابهي | 17 · 18 · 18 |

The actual test ran **from the first two words to the third**. It did not start from a blank and guess a middle word. The [plan at the time](https://github.com/empyrien/wordofgod/blob/4a9f963/research/alignments/alif-plan.md) was committed locally before the run. Its upload was delayed by a connection problem. The collection had been used in earlier work. This was a new test on familiar material.

* In the six occurrences starting **هو العلي العالي**, the next word is **الاعلي** five times and **القيوم** [once](https://portlandiator.github.io/PI_browser/?id=BH00948&paragraph=2&lang=original). These six had already been seen.
* In Bahá’u’lláh’s text, **only one other case** fit the first two words after **هو**. The rule gave the actual next word, **الأبهی**, in the [Tablet of Divine Unity, BH00512](https://www.bahai.org/r/543005617).
* Without requiring **هو**, a [prayer, BH11652](https://www.bahai.org/r/222954981), gives the same triple after **بسم اللّه**. A third opportunity, **الطهر الطاهر**, continues **العزيز** in [BH00132 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=3&lang=original). Five uses of that last pair in the Báb’s sample also fail. A variant allowing a long ī before the last letter gave zero of three new continuations in Bahá’u’lláh.
* I found the Báb’s paired clause **after** examining the pattern in the invocations. The clause corroborates the association. The test has one successful additional family, repeated in two works. It is too small for a reliable significance claim.

Treating **ال** as 31 gives 141, 142, 142 above and 48, 49, 49 below. The texts give these particular forms in this order. The arithmetic follows from the spelling. In particular, the repeated difference of 93 between the two rows follows from the first column alone. The coincidence that three articles also total 93 was noticed afterwards. Counting the shadda as another yāʾ raises the first terms by ten. Giving the final alif maqṣūra the value of alif reduces the last terms by nine. [All eight conventions](results/alternatives.json.gz) are retained. The displayed equality depends on convention.

## Could other pairs have done this?

The [follow-up plan](joined-plan.md) fixes the reverse question. Take any three letters with first letter other than alif. Search every paragraph for the definite form and the same form with one extra alif at the beginning of the base. For **every** such pair, look for the complete three-word order in the target. No lexical list, word substitution, skipping or new segmentation. The counts include automatic spelling matches, even where the words do not function as names.

| Collection | Short forms, types | Short forms, occurrences | Completed triples, types | Completed triples, occurrences |
|---|---:|---:|---:|---:|
| Báb | 18 | 93 | 0 | 0 |
| Bahá’u’lláh | 6 | 740 | 2 | 7 |
| ‘Abdu’l-Bahá | 4 | 24 | 0 | 0 |
| Qurʾān, within verses | 0 | 0 | 0 | 0 |
| Fourteen original-language Reference Library volumes | 4 | 188 | 2 | 5 |

The Library volumes overlap the inventory. Their five instances correspond to the [Tablet of the Lover and the Beloved](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/days-remembrance/4#769850145), [two](https://www.bahai.org/r/271306135) [other](https://www.bahai.org/r/810412462) openings of the first kind and [two](https://www.bahai.org/r/543005617) [of the second](https://www.bahai.org/r/222954981). The other two in the inventory are [BH06945 ¶2](https://portlandiator.github.io/PI_browser/?id=BH06945&paragraph=2&lang=original) and [BH01099 ¶1](https://portlandiator.github.io/PI_browser/?id=BH01099&paragraph=1&lang=original).

**Why 2 out of 18 needs qualification.** The 18 Báb bases include many types absent from the other collection. In Bahá’u’lláh’s sample the two successful short expressions account for **614 + 119 = 733 of 740** occurrences. In the Báb’s sample the counts are 34 and 2. Just three of the 18 bases end in yāʾ. The third, [الشفي الاشفي in BB00003 ¶1925](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1925&lang=original), suggests الشافي. In the BH text الشافي occurs 76 times but its required end form الاشفي never does. That family has no available test with both endpoints in place.

* There are 44 ways of choosing two different short forms in one paragraph of the Báb, concentrated in six paragraphs. Just **one** has exactly one word between the two pairs, BB00052 ¶11. The word in between is **وذكرك**. This distance was specified after seeing it. [BB00110 ¶9](https://portlandiator.github.io/PI_browser/?id=BB00110&paragraph=9&lang=original) contains a series of seven other pairs. Such clustering makes uniform random draws misleading.
* The two short expressions co-occur in five BH paragraphs, three times with علي first and twice in reverse. They also occur together once in ‘Abdu’l-Bahá. Compare [BH00179 ¶25](https://portlandiator.github.io/PI_browser/?id=BH00179&paragraph=25&lang=original) with [BH01180 ¶10](https://portlandiator.github.io/PI_browser/?id=BH01180&paragraph=10&lang=original). The association survives changes of order.
* Trying the other two alif positions, every other rearrangement of the interior letters, or bare words without the article yields no additional completed family. Among the 18 short bases in the Báb only علي and بهي are separated by 93. These observations all use the same two selected bases.
* **The endpoints do not force the middle word.** [BH11405](https://portlandiator.github.io/PI_browser/?id=BH11405&paragraph=1&lang=original) has المتباهي and [BH01363](https://portlandiator.github.io/PI_browser/?id=BH01363&paragraph=1&lang=original) has الاعلي between البهي and الابهي. After withholding the seven works with complete triples and their families, العالي still occurs 33 times in BH and الباهي zero times. In BB, الباهي occurs eight times. It is the only attested different order of the same four letters with the article in that sample. The spelling choices are strongly constrained.

### All eighteen candidates

These are the bases after stripping the article. The middle column gives the literal prediction, even if an Arabic reader would choose a different form. A hit requires the whole ordered triple in one paragraph.

| Base | Predicted middle | Báb short occurrences | BH completed occurrences |
|---|---|---:|---:|
| علي | العالي | 34 | 5 |
| بهي | الباهي | 2 | 2 |
| ليل | اللايل | 26 | 0 |
| نور | الناور | 6 | 0 |
| فرد | الفارد | 3 | 0 |
| حقق | الحاقق | 3 | 0 |
| سبق | السابق | 3 | 0 |
| طرز | الطارز | 2 | 0 |
| وعر | الواعر | 2 | 0 |
| شرق | الشارق | 2 | 0 |
| برق | البارق | 2 | 0 |
| شفق | الشافق | 2 | 0 |
| شرف | الشارف | 1 | 0 |
| حنن | الحانن | 1 | 0 |
| شفي | الشافي | 1 | 0 |
| سمق | السامق | 1 | 0 |
| خفق | الخافق | 1 | 0 |
| علم | العالم | 1 | 0 |

For the two successful bases, the remaining alif placements (after letter two or three) occur as definite words in BH zero times for علاي, 1,190 times for عليا and zero times for both بهاي and بهيا. The count of العليا includes ordinary uses of the word in all contexts. The test compares spellings, without assuming the forms share a single grammatical role.

### The calendar

The words بهي and ابهي also name years 17 and 18 in [the published calendar table](https://bahai.works/Bah%C3%A1%E2%80%99%C3%AD_World/Volume_5/Bah%C3%A1%E2%80%99%C3%AD_Calendar_and_Festivals). Only that adjacent pair among the eighteen steps fits this three-letter rule. The published list gives the endpoints, with no inserted year. The Báb’s use of derivatives of Bahá’ is well known. [Stephen Lambden discusses examples](https://hurqalya.ucmerced.edu/node/2161/), including the forms in the [Panj Sha’n](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=582&lang=original). This study makes no claim to have been first to notice a parallel.

## Does it continue?

The test kept all five longer invocations of the first kind and the two of the second. Start immediately after the invocation paragraph and line up each pair of works, word for word. Check the first 19 positions, then the next 19. These ten comparisons reuse the same works. They are not 380 independent trials.

| Test | First 19, across ten comparisons | Next 19 | Reference Library, six comparable pairs across both blocks |
|---|---:|---:|---:|
| Difference of exactly +93 in word sums | 1 | 1 | 0 of 228 |
| Equal word sums | 1 | 2 | 1 of 228 |
| Same word length | 36 | 25 | 35 of 228 |
| Same first letter | 15 | 12 | 14 of 228 |
| Same last letter | 8 | 10 | 11 of 228 |

Among all 19 cyclic shifts the original position tied or lost to four other shifts in block one and five in block two for the +93 comparison. Neither offset recurs at the next position. One is at position 10 in BH06945 against BH11652. The other is at 28 in BH00746 against BH00512, where the printed placement of an opening couplet changes the alignment. [Printed and manuscript orders](opening-copies.md).

This gives a way to anticipate one word in a visible three-word expression. **No sequence of new Arabic or Persian text was recovered.** The most useful independent check would be a third distinct family in a newly transcribed work, registered before inspecting its continuation. A recopy of one of the two invocations would check the reading, not add a third family.

## How to check it

[Run instructions](replay.md) · [What counted as an alternative](alternatives-plan.md) · [Prior search of orders](orders.md)

| Step | Program | Positions and counts |
|---|---|---|
| Third word and final boundary | [alif.py](alif.py) | [Alif tests](results/alif.json.gz) |
| Both pairs, all placements, calendar and next 38 words | [joined.py](joined.py) | [Source positions and scores](results/joined.json.gz) |
| Competing spellings and the second edition | [alternatives.py](alternatives.py) | [Counts under other assumptions](results/alternatives.json.gz) |

Run `python3 -B -S quick.py` in this directory for a local check without downloading the texts. The full scripts use the [pinned Partial Inventory](../partial-inventory/README.md), original-language Reference Library volumes listed in [volumes.json](volumes.json), and Tanzil Simple. The sample is incomplete and includes related witnesses. No inference about the full surviving corpus follows from a zero here.
