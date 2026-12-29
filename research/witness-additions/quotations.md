# When Bahá’u’lláh names the Hidden Words

**An omission from one copy is poor evidence that a saying was unknown to its author.** A66 is missing from both justice-first Arabic runs. Yet [BH00079 ¶29](https://portlandiator.github.io/PI_browser/?id=BH00079&paragraph=29&lang=original) addresses Zayn and introduces that very passage as previously revealed in the Hidden Words. The whole normalized body matches, 61 letters, with the plural address immediately before it. This is textual evidence in the inventory. The excerpt cited at [p. 184](https://bahai-library.com/bahailib/682.pdf#page=188) of a printed selection covers another portion of this long record. We have not independently checked a manuscript of this paragraph.

## What the correspondence establishes

* [BH00781](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/067081519/1) answers Zayn about the book. Bahá’u’lláh says part was revealed on a single occasion, other passages at different times. Some had been collected, some remained dispersed, and gathering them would be preferable. No ordering rule is given here.
* [BH00159 ¶22](https://portlandiator.github.io/PI_browser/?id=BH00159&paragraph=22&lang=original) describes Arabic and Persian Hidden Words along with other Tablets written on fine paper. Compare [INBA 27, p. 243, foot](https://www.datocms-assets.com/74307/1663714855-inba-v027.pdf#page=122). This bears on circulation and copying.
* In [BH00426 ¶¶12–18](https://portlandiator.github.io/PI_browser/?id=BH00426&paragraph=12&lang=original) the passage addressed to ‘Andalíb gives **P35 → first-line introduction → P37 → P68**, then turns to an explanation. P25 is cited later. Compare [INBA 51 p. 427](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=430) and the [shifted introductions](persian.md). The quotation chain supplies independent context for the introduction. It is a selection and need not reproduce neighbors in an exemplar.
* For an Arabic control, [BH03806 ¶3](https://portlandiator.github.io/PI_browser/?id=BH03806&paragraph=3&lang=original) quotes A55 by title, [printed p. 473](https://bahai-library.com/bahailib/326.pdf#page=481). This is one of the two sayings we could not place in Columbia.

## How secure are the plural identifications?

The [comparison](parts.py) includes a search for the **entire body** of each of A66, A68 and A69. It allows an arbitrary start and end with no exact seed required. Among 53 typed volumes only 30 is within one edit per five letters, at 0/61, 43/282 and 8/82 edits respectively. Across 23,211 populated inventory records the only additional qualifying hit outside the book is A66 in BH00079. [Distances](hidden/plural.csv). This test measures approximate containment, with family membership and authorship assessed separately.

A second test looked for [four short probes](hidden/probes.csv) in each. A66 shares two non-overlapping ones with [BH07222 ¶¶4–5](https://portlandiator.github.io/PI_browser/?id=BH07222&paragraph=4&lang=original). The variant addresses **یا معشر الأرواح** and resembles A66 near both ends. Its middle differs and there is no specific title. It is a verbal relative, unsuitable for silently replacing words. A lone short match in BH02869 is weaker still. No new qualifying pairing for 68 or 69.

## Review by title

The [protocol](return-plan.md) retained ordinary uses, ambiguous titles and quotations alike. The regular expression in [titles.py](titles.py) allows several Arabic and Persian spellings and ignores spaces. There were **64 occurrences**, 31 in BH records, 33 in AB and none in BB. This is a count of search hits, not of independent mentions. Each was screened against 71 Arabic and 82 Persian bodies using up to 130 words on each side. The [initial description](return-plan.md) used the 85 electronic Persian segments before [three headings were separated](numbered-lines-plan.md). [Manual review of all 64](reference-review.csv) · [Coordinates](hidden/references.csv) · [Closest bodies and exact spans](hidden/reference-scores.csv) · [Line terms](hidden/lines.csv).

| Cases | What can and cannot be read from them |
|---|---|
| T026 | [BH00202 ¶39](https://portlandiator.github.io/PI_browser/?id=BH00202&paragraph=39&lang=original) quotes part of A51, then A48. It explicitly breaks off the first citation. |
| T037, T047 | [BH02058](https://portlandiator.github.io/PI_browser/?id=BH02058&paragraph=4&lang=original) and [BH00804](https://portlandiator.github.io/PI_browser/?id=BH00804&paragraph=2&lang=original) resemble A40 in the image of seeking everywhere and finding rest only in submission or mercy. The latter introduces the gist. These are possible paraphrases, not secure extra sayings. |
| T043 | [BH06056 ¶3](https://portlandiator.github.io/PI_browser/?id=BH06056&paragraph=3&lang=original) speaks of hidden words in the form of a cup, water and meaning in each letter. Check [ALIB 18, pp. 485–486](https://bluefin.live/wp-content/uploads/2023/05/ALIB.folder18.pdf#page=240), bottom right to top left. This copy has ordinary running lines. There is no identifiable saying here and the noun phrase may be descriptive. No license to place the book into a cup-shaped grid. |
| T058 | [AB06283 ¶1](https://bahai-library.com/bahailib/326.pdf#page=384) answers a question identified with the sixth. The heading associates this with Arabic and the subject is love. Compare the [diary for 20 March 1913](https://bahai-library.com/sohrab_diary/sohrab_diary_1912-1915_complete_document.pdf#page=281), where the answer lacks the number. Limited evidence for a numbering tradition. |
| T012, T016, T028, T054 | Compare A57, P19, P71 and P77 respectively. An interpretation of a saying is separate from the saying. In a [direct explanation](https://www.bahai.org/fa/library/authoritative-texts/abdul-baha/additional-tablets-talks-abdul-baha/170476564/1#429345145) ‘Abdu’l-Bahá explicitly identifies two letters in P77 as bá and há. This is a known example of a recoverable reference. |

**No case met the criterion for a substantial, previously unidentified saying confirmed by a second source.** The search cannot rule out material circulating under another title or without attribution.

## Following a quotation past the window

In the Tablet to the Sháh ([BH00038 ¶¶40–44](https://portlandiator.github.io/PI_browser/?id=BH00038&paragraph=40&lang=original)) an easily missed series runs **P24 → 25 → 28 → 30**. Compare [A Traveller's Narrative, AB00003 ¶¶135–142](https://portlandiator.github.io/PI_browser/?id=AB00003&paragraph=135&lang=original), [the Persian Epistle to the Son of the Wolf](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/epistle-son-wolf/2), and [its English translation](https://www.bahai.org/library/authoritative-texts/bahaullah/epistle-son-wolf/2). The Epistle names the Tablet to the Sháh. Count **one quotation tradition**. Comparing the Persian directly matters, since the English addresses in the Epistle look like those of the standard book.

The [extended pass](four-plan.md) checks to the end of each containing record. The [36 reported leads](hidden/extended.csv) are candidate locations, not 36 quotations. They include two clusters inside one P21, later quotations after intervening commentary, and overlap between title windows. T001 has a later group with material from P20 and P56–58 in AB00024 ¶¶24–26. T006 reaches the next named P25. The longer pass finds P30 in all three versions of the Sháh series. **It still misses P28.** The longest exact span there is 22 letters, below 24. The best full-body distances for the three quoted paragraphs are 31, 31 and 30 edits in 137 letters, above one fifth. Direct comparison shows a recognizable pair of dawn images. The quoted P28 also ends with a clause found at the end of standard **27**. This is a useful example of why one may miss a genuine quotation and why a boundary matters.

There is a reverse hazard. A hit for P69 inside the T006 window is explained by its similarity to **P35**. The two standard bodies have **74 consecutive normalized letters in common**. The same phrase cannot identify which one was intended without inspecting both flanks.

### Are addresses a reliable label for the quotation tradition?

At P24 two manuscript copies agree with the shorter quoted address and three agree with the current edition. [P25 failed as a predictor](persian.md). For the [next comparison](four-plan.md) we asked whether two other addresses would match the same source as 24. The observed text was already familiar in part. This was a follow-up, not a blind replication.

| Copy grouped by P24 | At 28 | At 30 |
|---|---|---|
| [30, pp. 22–23](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=15) · current | Current | Current |
| [65, p. 132](https://afnanlibrary.org/d/inba_v065/?page=134) · current | Current | [Current](https://afnanlibrary.org/d/inba_v065/?page=136) |
| [Columbia](https://openn.library.upenn.edu/Data/0032/X893_7_B111/data/web/10403_0046_web.jpg) · current | Current | [Current](https://openn.library.upenn.edu/Data/0032/X893_7_B111/data/web/10403_0047_web.jpg) |
| [36, p. 387](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=388) · short | No distinct address placed at the transition | Current |
| [Princeton 23, f. 32v](https://iiif-cloud.princeton.edu/iiif/2/1c%2F9b%2Fc8%2F1c9bc816d22b42b6b7c4119c2e73b4a1%2Fintermediate_file/full/full/0/default.jpg) · short | Current | Not located |

[Reading log](four-readings.csv). Six matches, two disagreements, two unscored. All eight readable addresses agree with the **current** edition. In [Princeton 23 f. 31v](https://iiif-cloud.princeton.edu/iiif/2/97%2Fd5%2Fcc%2F97d5cc8a3910442eaff5e266d87b9e60%2Fintermediate_file/full/full/0/default.jpg) a closer reading withdraws the initial P30 assignment. The end of P65 runs into P62. The corrected list contains 64 bodies. Recheck uncertain readings against the hands. Nothing here demonstrates that the distinctive quoted forms travel together in standalone copies.
