# How much can 888 tell us?

[Overview](../README.md) · [Plan](https://github.com/empyrien/wordofgod/blob/b99cfde1ffef4b7bdd60452532b8cdda1607db87/research/when-four-hundred/specificity/plan.md) · [Forecasts recorded before scoring](https://github.com/empyrien/wordofgod/blob/1202ab3c0acab485d6a11425ceb948df0f183392/research/when-four-hundred/specificity/first.md) · [Check the counts](audit.py)

**The number is in the Báb’s table. The word still has to be found.** With 888 taken from the answer, two particles distinguish two forms of “open” in 70/70 cases in one sample of Bahá’u’lláh’s Writings. With the value hidden, a related rule proposed those forms at fifteen additional positions in the strict group. All fifteen words were different from the forecasts. Fourteen have the same two visible words around the blank.

## Read the table first

The Báb has both of these lines on [p. 410 of the *Panj Sha’n*](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj413.jpg). The numbers here run from left to right in the order read from the right in the original. The lines between them contain fives, sixes and sevens.

| Row | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Sum of the written digits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 · د | 4 | 40 | 44 | 400 | 404 | 440 | 444 | 48 |
| 10 · ح | 8 | 80 | **88** | 800 | 808 | 880 | **888** | 96 |

On the first line a step four places forward adds 400 to each of the first three entries. On the second line the same step adds **800**. The second line doubles each entry of the first. The Báb gives instructions for constructing these rows at [¶¶1417–19](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1418&lang=original). See the [reconstruction of all nine digit sums](../../fourteen/table.md).

The words link to the table in one interesting way. **ح = 8, ف = 80, ت = 400**. Adding one ت to 88 gives the total of فتح, 488. Adding a second gives the total of both تفتح and فتحت, 888. But **488 is missing from the line**. We supplied the halfway point. The row does not tell us to bisect 800, which letters to use for the 800 (ض alone would work), how to order them, or at which word to start.

We looked for literal 488 or 888, and for 400 in a paragraph with the specified opening forms. Of 28,125 BB and 79,038 BH paragraphs, one returned a literal 888, [BB00005 ¶1435](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1435&lang=original), the row above. None returned 488. None of 13 matches to 400 shared a paragraph with a searched form. See the [number spellings](explicit.py), [stored hit](number-hits.csv) and [totals](numbers.json). This covers particular Arabic and Persian forms and digit scripts in the two PI snapshots. Scribal forms, editorial choices, other sources, indirect names and OCR can change coverage. BH01982 contributes no paragraph after the prior exclusions.

## Two words that defeat a numerical choice

| Bahá’u’lláh | Words, normalized for display | Abjad of the middle word |
|---|---|---:|
| [BH09754 ¶2.43, vol. 56 p. 143](https://bahai-library.com/pdf/p/phelps_inventory_vol_56_Writings-of-Bahaullah-in-Akka-year-1294-A.H.-%281877%29.pdf#page=160) | بأن **تفتح** بمفتاح | 400 + 80 + 400 + 8 = **888** |
| [BH00236 ¶27.163, INBA 31 p. 194, last line](https://www.datocms-assets.com/74307/1659043611-inba_v031.pdf#page=100) | بأن **زخارف** الملك | 7 + 600 + 1 + 200 + 80 = **888** |

In the first a prayer asks for a door to be opened with a key. In the second, the ornaments of earthly sovereignty are of little account to the loved ones and chosen ones of God. The shared written بأن introduces different constructions. Restoring vowels would distinguish **بأنْ** from **بأنّ**. That information is lost in the normalized words.

At BH09754 the BH-trained forecast did give **تفتح** from فتح, adding 400. It also had the word “key” in view. The comparison trained on ordinary continuations gave يفتح. This was the only successful one-word 888 forecast without an earlier target or starting-word flag. The paragraph had been used earlier, so it is outside the strict set. BH00236 is a counterexample found by looking at values. It was never a blind forecast.

The two forms of “open” account for **342 of 673** occurrences of 888 among the 11,577 BH records in the [earlier value comparison](../records/bounty.md). There are sixteen spellings. The most common are فتحت (226), زخارف (221), تفتح (116) and متواليات (82). No singular sense follows from a number.

## With the value provided

The forecasts are تفتح after written ان, فتحت after قد. The joined alternatives are بان and وان for the first, وقد and فقد for the second. All words worth 888 in each position count. The [Báb’s two prayers](../records/bounty.md) suggested the distinction. It is our proposal.

| Source | After separate particles | First per record | After joined particles | First per record |
|---|---:|---:|---:|---:|
| Bahá’u’lláh, same exclusions as earlier | **70/70** | 69/69 | 31/32 | 31/32 |
| The Báb | 10/13 | 8/11 | 2/2 | 2/2 |
| Shaykh Aḥmad | 2/4 | 2/4 | 0/5 | 0/4 |
| Siyyid Káẓim | 1/4 | 1/4 | 1/3 | 1/3 |
| Five earlier Arabic works | 24/36 | 20/31 | 11/27 | 10/23 |
| ‘Abdu’l-Bahá | 9/9 | 9/9 | — | — |

* **Selection matters.** The 70 are from 63,948 tokens after the separate cues. 60,759 had an assigned sum. Only 54 after ان and 16 after قد were 888. All 32 joined examples are in the ان category. BH05693, the prayer with both openings, contributes to those 32. The other 100 BH records, the Library and the typed volumes are separate in [the full results](values.json). There are repeated quotations, overlapping copies and volumes of the same book. No independent author comparison or chance probability is implied.
* **In the Báb’s own texts**, the three exceptions are [ان فتحت](https://portlandiator.github.io/PI_browser/?id=BB00065&paragraph=16&lang=original), [قد لحضن](https://portlandiator.github.io/PI_browser/?id=BB00009&paragraph=139&lang=original) and [قد ابتليتهم](https://portlandiator.github.io/PI_browser/?id=BB00282&paragraph=6&lang=original) in the working transcriptions. In the older Arabic comparison 29/36 have one of the two forms. The criterion chose the right one in 24 of those 29.
* **Other values.** Of 55 prespecified bases, 45 have at least ten qualifying BH positions with both separate particles represented. Two have a perfect score. The other is حفظ, 988. Given 1,388 the word is تحفظ in 32 cases and حفظت in two. That test also gives 11/11 for BB and 12/13 in the earlier works. The two bases both contain ح and ف. This was noticed after seeing the counts. Of the 55 totals, حجب and وهب share 413 after adding 400, and رفع and عرف share 750. A value does not always specify the base even inside this list.
* **Subtraction.** Given 488 after الذي the answer was فتح in 43/48 BH positions and 2/2 BB. That comparison uses the total of the hidden word too.

[All 888 locations](occurrences.csv.gz) · [All qualifying amounts](same-price.csv.gz) · [Results for every base and panel](base-totals.csv)

## With the value hidden

The [new trial](first.md) used joined particles, with an unrestricted word on the right or two such words. It searched **other** texts for a verb with that continuation after a different, separate particle. The Báb’s 651 records and 4,214 previously studied BH records supplied separate sets of examples. We excluded works named in previous reports from the later test. The ordinary comparator predicts the common word in the BH training texts with the same cue and continuation, backing off first to the separate cue and then to the continuation alone.

| Source for the base and number of following words | Exact, all | First per work | Ordinary, same first positions | Strict, all | Strict, first per work |
|---|---:|---:|---:|---:|---:|
| **Báb, 2** | 12/410 | **11/389** | **162/389** | 0/8 | 0/8 |
| BH, 2 | 22/282 | 21/270 | 118/270 | 0/2 | 0/2 |
| Báb, 1 | 137/1,746 | 114/1,417 | 431/1,417 | 0/35 | 0/32 |
| BH, 1 | 24/1,599 | 17/1,317 | 394/1,317 | 0/34 | 0/30 |

The ordinary comparator also missed the eight strict primary cases. It got eight of the 32 strict first Báb cases at width one. In the full primary sample the Báb’s twelve hits all **move** the ت. The thirteen gains and one loss all miss. Seven joint two-word forecasts in six works agree between the two sources. Their one success, **بأن تقدر لكل شيء**, moves the letter in قدرت. Both spellings total 704. Compare [INBA 19 p. 4](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=4) and [32 p. 5](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=5) at BH09853 ¶2.50. The position had been tested before.

### Fifteen predictions of 888

Only the **BH** source proposed 888 here. With one following word the whole sample gives **6/446**. Five of the six have a nearby gate and already appeared in earlier target lists. With two following words there are 2/13, both already among the six and also obtained by ordinary usage. The two requests have علي وجه or علي وجوه immediately after the verb. Earlier gate searches screen out places such as these from the strict comparison. The strict sample is therefore particularly difficult.

* At [BH08190 ¶7.8, vol. 60 p. 152](https://bahai-library.com/pdf/p/phelps_inventory_vol_60_Writings-of-Bahaullah-in-Akka-year-1297-A.H.-%281880%29-part-I.pdf#page=171), the first **بان … علي** in the strict set has **تؤيّدني**, requesting support in remaining steadfast. Of fourteen with this frame, ten have the letters وفق in succession. Three have a hamza-bearing form of أيد. The remaining word is يكونن. None has تفتح.
* [BH08270 ¶3.14, vol. 61 p. 121](https://bahai-library.com/pdf/p/phelps_inventory_vol_61_Writings-of-Bahaullah-in-Akka-year-1297-A.H.-%281880%29-part-II.pdf#page=136) has **وقد ظهر باسم**. The BH forecast was فتحت. The Báb transfer gave ذكرت. The ordinary answer **ظهر** was right.

The strict result for the one-word 888 forecast is **0/15 for spelling and 0/12 for comparable totals**. The three forms with ؤ are unpriced. In the entire BH one-word arm one other total worked with the wrong word, BH04866 ¶3.19. Both the attempted تاشرق and actual ارض total 1,001. The Persian بان has a different reading here.

### The four signed cases with the Báb as source

| Location | Form used as a starting point | Signed forecast | Answer |
|---|---|---|---|
| [BH01869 ¶6.20](https://portlandiator.github.io/PI_browser/?id=BH01869&paragraph=6&lang=original) | نزل | تنزل (+400) | هذا |
| [BH08270 ¶3.14](https://bahai-library.com/pdf/p/phelps_inventory_vol_61_Writings-of-Bahaullah-in-Akka-year-1297-A.H.-%281880%29-part-II.pdf#page=136) | ذكر | ذكرت (+400) | ظهر |
| [BH05785 ¶3.14](https://portlandiator.github.io/PI_browser/?id=BH05785&paragraph=3&lang=original) | سمعت | سمع (−400) | أعرض |
| [BH03087 ¶6.35, INBA 71 p. 37](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=40) | جعل | تجعل (+400) | تشكر |

These are all four strict signed one-word opportunities. The last example got the first letter right and the rest of the word wrong. All eight strict two-word cases with this source require a move instead of a gain or loss.

### A miss that tells us where to look

At [BH04070 ¶4.45, vol. 48 pp. 236–237](https://bahai-library.com/pdf/p/phelps_inventory_vol_48_Writings-of-Bahaullah-1872-1873-%281289-1290-A.H.%29-part-II.pdf#page=255), the two following words are **لنا ما**. The Báb transfer produced تقدر from قدرت. So did the ordinary word comparison. The text has **نسئل الله بأن يقدّر لنا ما هو خير لنا**. Roughly, “We ask God to ordain for us what is best for us.” At BH09853 the speaker asks **Thee**. Here the speaker asks **God**. The difference between تقدر (704) and يقدر (314) is 390. We have a grammatical explanation worth testing on other passages.

The other strict case where both sources offered two-word guesses, BH02771 ¶7.4, had يوفقك. Neither تخلق nor تاودع worked. All unvocalized glosses are provisional. The Phelps volumes identify their readings as unreviewed. The whole trial has 4,037 rows in 1,534 of the 7,291 eligible works. The same blank can occur more than once. A previous search based on the spelling of a word can disproportionately exclude successes from a later strict set. No strict set is claimed to be independent of all earlier work.

[Guesses](joined-guesses.csv.gz) · [Answer rows](joined-answers.csv.gz) · [Exclusions](joined-sources.json) · [Paired scores and all comparison groups](joined-results.json) · [Reproduction](../reproduction.md)
