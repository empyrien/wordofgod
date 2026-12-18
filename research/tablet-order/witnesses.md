# Can the names recover a sequence preserved in two copies?

[Overview](README.md) · [Manuscript plan](witness-plan.md) · [Distance plan](spacing-plan.md) · [Edition checks](collation-plan.md) · [Retest](external-plan.md)

We can hide page numbers from an algorithm without knowing the original order of revelation. A sequence copied in two volumes gives us a recoverable target. The copies may share a source. They do not give two independent observations of an author's intentions.

## Which orders recur?

Of 63 INBA volumes cited in the inventory, 51 had eligible entries. An ambiguous entry, partial work or gap interrupts a sequence. We used identical inventory IDs in the same direction. A related text bearing another ID was insufficient. The [Afnan Library description of volume 32](https://afnanlibrary.org/inba-volume-32/) identifies the overlap with 19 through p. 399. The [description of volume 71](https://afnanlibrary.org/inba-volume-71/) identifies a correspondence of pp. 155–334 with 36 pp. 1–160. The last two rows below arose from the search and are follow-ups. The last row uses the shared run, not the entire volumes.

| Volumes | Works in common used | Consecutive in both | With names at both ends of join | Correct by name spellings | Correct allowing equal values | Correct by other words |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 and 32 | 215 | 197 | 186 | 2 | 2 | 2 |
| 36 and 71 | 126 | 118 | 113 | 0 | 1 | 4 |
| 15 and 26 | 203 | 184 | 180 | 1 | 2 | 7 |
| 49 and 92 | 12 | 11 | 11 | 1 | 1 | 2 |

We ranked all other eligible works in the set using twice the number of matching distinct titles divided by the two list sizes combined. Each title could match once. Ties and zero scores were left unanswered. Among the first 299 targets the numerical rule made 225 unique choices, three right. No two successes followed one another. The improvement of one over spelling is typical of 9,999 alternative letter assignments (p = .7389). Comparing only the last two names with the next first two gave one success in 278 with either scoring rule. [All book overlaps](witnesses.json) · [Predictions and ties](recover.json)

For physical checks of other repeated runs, compare the beginnings and ends of a 38-part stretch in [15 pp. 240–269](https://www.datocms-assets.com/74307/1659043742-inba_v015.pdf#page=122) and [26 pp. 242–269](https://www.datocms-assets.com/74307/1659038242-inba_v026.pdf#page=121). This is a spot check. Four works BH10651, BH10570, BH06983 and BH07836 occur in [19 pp. 66–67](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=36), [32 pp. 61–62](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=33) and [38 pp. 76–77](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=78). A separate quartet BH03803, BH01820, BH02965 and BH04171 occurs in [38 pp. 120–124](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=122) and [57 pp. 48–53](https://www.datocms-assets.com/74307/1659042325-inba_v057.pdf#page=50).

## The 272 coincidence

Use a second selector. A repeated name votes if its value is the start-to-start distance across the join. Require a single best destination by number of different voting names. The only correctly recovered successor by word distance in the first 299 was BH00777 → BH04548. It was also the uniquely preferred successor by spelling. Letters gave no correct successor. Distance alone gives p = .4594 for at least one correct word choice. [Full distance results](spacing.json)

The coincidence of **both** selectors is more unusual. We asked about their agreement after seeing that result. Comparing just spelling plus distance in the two main sets gives p = .0122, or .0244 after allowing for letters and words. Allowing any of the three similarities and either unit in all three large sets gives p = .1647. The selectors share a vocabulary and their probabilities cannot be multiplied. The narrow figure is an exploratory description of a selected event. [Alternative comparisons](convergence.json)

The inventory places الامر at ¶12 word 16 and ¶3 word 23 in the two respective works, using joined conjunctions. The distance is 199 + 73 = **272** including the first occurrence and excluding the second. The invocation contributes four words. Inspect [19 pp. 43–45](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=24) and [32 pp. 41–42](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=23).

| Reading convention | Count | Reason for caution |
| --- | ---: | --- |
| Inventory | 272 | Neither selector continues to BH09852. |
| Inventory omitting the invocation here | 268 | This changes the counting convention. |
| Split الذينهم into الذين هم throughout | 274 | Two instances precede the target in BH04548. None follows the departure in BH00777. |
| Typed 19 and 32 with intervening material | 273 and 271 | Each includes a six-word collation note. Subtracting only that note gives 267 and 265. Fused هوالله also affects automatic boundary detection. |
| Separate masked AI readings from the two page images | 273 and 273 | Each counted 198 + 75, with different uncertainties. The first count in 19 was 197 + 75 before treating وعر نفسك as two words. In 32 two unclear slots each counted once and there is a compact الله in the invocation. |

Equal totals from images do not establish identical word boundaries. The readings split the two joined forms and differ at other locations. No change was chosen to make 272 fit. [Division sensitivity](divisions.json) · [Typed intervals](edition-counts.json) · [Trimmed boundaries](body.json)

## A one-word miss that really does improve

There were 7,536 candidate intervals in the four sets. For 5,211 the typed comparison allowed measurement in both files including intervening material. No interval equalled its target in both files by the same unit. Strict filtering to the main text left 636 measurable in both, including **one** shared exact word match. These filters lose substantial coverage.

In [15](https://www.datocms-assets.com/74307/1659043742-inba_v015.pdf#page=2) and [26](https://www.datocms-assets.com/74307/1659038242-inba_v026.pdf#page=2), the first two works BH08334 and BH00177 share العزيز, worth 125. The inventory gives 54 + 70 = 124. Both typed texts have 141 including 16 intervening words. Trim those and both give **125**. They separate موجودي را where the inventory joins موجوديرا. There are also compensating differences in volume 15. This comparison concerns word division and editorial matter. It does not identify an authentic missing word.

Applying that split everywhere gives 54 + 71 = 125 here. But BH02704, BH06143 and BH08021 also qualify. Three of the four destinations match العزيز, one matches الحكيم. The next selection from BH00177 also fails. Another 125 in the inventory, BH06031 → BH06143, gives 125 and 124 after trimming the two typed texts. [Rule fixed for all texts](divisions-plan.md) · [All choices](divisions.json)

## A complete block of twelve prayers

The same twelve occur consecutively in [49 pp. 83b–93](https://www.datocms-assets.com/74307/1659043036-inba_v049.pdf#page=85) and [92 pp. 317–325](https://www.datocms-assets.com/74307/1659040813-inba_v092-dark.pdf#page=158). We inspected the full block in both scans and the [contents of 92, nos. 182–193](https://www.datocms-assets.com/74307/1683734326-ibna-092_table-of-contents.pdf#page=5). Eleven additional works shared in this region do not all follow the same order.

| Work | 49 | 92 | Work | 49 | 92 |
| --- | --- | --- | --- | --- | --- |
| BH03361 | 83b | 317 | BH09388 | 89 | 322a |
| BH04746 | 85 | 318 | BH09397 | 90 | 322b |
| BH09920 | 86 | 319 | BH07669 | 91a, heading on 90 | 323a |
| BH09870 | 87 | 320a | BH10282 | 91b | 323b |
| BH08853 | 88a | 320b | BH10623 | 92a | 324a |
| BH07689 | 88b | 321 | BH08255 | 92b | 324b |

An exact calculation by subsets counted all 12! = 479,001,600 arrangements. Every one scores zero exact name-distance matches, by either letters or words. Repeated spellings score 14 in the manuscript order, against a mean of 15 (p = .704). There are 28 orders scoring 29. Giving extra credit for different spellings of the same numerical value adds zero in the manuscript order, a tie with 399,167,999 alternatives. [Distributions](spacing.json)

One near miss involves الحكيم, worth 109, across the last join. The inventory and typed 92 give 108. The shorter passage in 49 has قد تمت امواج هذا البحر. Volume 92 and the [published prayer](https://www.bahai.org/r/126638006) include the additional phrase امواج البحور وما تمت. The trimmed typed count in 49 is 105. Omitting the invocation in the published comparison gives 104. These variants do not restore 109.

Reading the word before each first title in this known order gives the following assembled row.

<div dir="rtl" lang="ar">الله طلعة الله الله الله باسمك هو الله الله الله الله باسمك</div>

It does not sustain a connected thought. [Both streams](recover.json) · [Masked comparisons](recover-readings.json)

## Follow-up beyond the four sets

We removed known family overlaps and exact full-text duplicates with the four manuscript sets. Gaps remain gaps. The books had already been explored for other questions. The particular combined prediction was fixed before this retest. In the official panel, 42 unlinked records leave some uncertainty about family overlap.

| Collection | Works | Testable joins | Joint selections | With known target | Correct joint | Correct by distance alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Áthár-i-Qalam-i-A‘lá | 756 | 686 | 3 | 3 | 0 | 2 |
| Prayers | 354 | 261 | 2 | 2 | 0 | 1 |
| Additional Tablets | 685 | 547 | 0 | 0 | 0 | 0 |
| INBA | 1,911 | 1,344 | 6 | 4 | 0 | 1 |
| Total | 3,706 | 2,838 | 11 | 9 | **0** | 4 |

There were nine testable joint choices, not 2,838 guesses. Alternatives averaged only 0.17 correct joint choices. The experiment failed to reproduce the coincidence and has limited power for a weak effect. Distance alone gave four against 5.08 expected (p = .7316). Spelling alone gave 37. The joint choices made no six-work path even allowing a different order. [Full retest](external.json) · [Testing a hidden order without requiring agreement with a book](paths.md)
