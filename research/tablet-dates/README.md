# When was this tablet revealed? What the wording can say

The catalogue of the Partial Inventory gives a plain date to 4,256 tablets of Bahá'u'lláh, nearly all from 1290 to 1309 AH (1873 to 1892). It leaves 2,985 typed texts with no date at all. This study learns how the wording changes over the dated years, tests that on tablets it has not seen, and then asks what it can say about the undated ones.

**Result: half of the time, the wording dates a tablet to within 1.6 years. Going by the recipient, the place, the length or the language is no better than a constant guess, which misses by more than four. The wording roughly separates the early 1290s, the late 1290s and the years after 1302. It cannot tell 1303 from 1307. That is enough to put a loose interval, 8 years wide at most, on 615 of the 2,985 undated tablets. No undated tablet was found that states its own year.**

- **Held-out test.** Median error 1.60 years for 2,147 tablets, with every tablet of the same month, text family, manuscript volume or printed volume left out of the fit. The best other clue, a constant guess, misses by 4.25.
- **Honest margin.** The 80% interval held the catalogue's date for 87% of the held-out tablets, and for 85.5% of those that meet the rule for publishing (95% interval 79% to 91%, resampling blocks).
- **Blind at the ends.** No tablet of 1290, 1308 or 1309 fell inside its interval. A known case shows it. The Book of the Covenant (BH00003), which the catalogue places in 1308–1309, gets 1300 to 1307. That is wrong.
- **Queried dates.** The interval holds 80.6% of the 2,683 dates that the catalogue marks with “?”.
- **By-product.** A few catalogue dates disagree with the year written in the tablet itself. They are [listed below](#years-written-in-the-text).

The [plan](plan.md) was committed on its own, as `bba1fedd`, before any held-out text was scored. Plan, code, readings and this page are the work of a language model, Claude Opus 5.6. No person has checked them.

## The test

| Clue | Median error, years | Mean error | Within 1 year | Within 2 | Within 3 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Wording** | **1.60** | **2.02** | **34%** | **60%** | **78%** |
| Constant guess | 4.25 | 4.52 | 13% | 26% | 39% |
| Recipient's other tablets | 4.49 | 4.70 | 12% | 25% | 37% |
| Place | 5.20 | 5.14 | 12% | 25% | 34% |
| Length and language | 4.40 | 4.81 | 13% | 26% | 35% |
| These four together | 4.40 | 4.82 | 10% | 22% | 34% |

The wording beats the constant guess by 2.5 years in mean error (95% interval 1.8 to 3.2, from resampling whole blocks). With the dates dealt out again among the training blocks 999 times, the best of the 999 had a median error of 2.55 (p = .001, the lowest that 999 deals can give). All three conditions for success in the plan were met.

**What was held out.** Dates come in batches: 203 records share “1290-05”. Tablets of one batch or one volume share a copyist, a typist and often a subject. So tablets with the same month or the same text family were joined into 205 blocks, and whole blocks went to one half or the other: 2,099 tablets in 104 blocks to learn from, 2,147 in 101 blocks to test on. When a tablet is dated, all training tablets in any of its manuscript or printed volumes are also left out, for that tablet alone. The catalogue's own “Volume” field was not used. It is the cataloguer's arrangement by date.

| How the test tablets are kept apart | Median error | Mean error |
| --- | ---: | ---: |
| Naive: single tablets dealt at random | 1.53 | 1.89 |
| Whole blocks apart | 1.49 | 1.84 |
| **Blocks, manuscript volumes and printed volumes apart** | **1.60** | **2.02** |
| The same, and nothing within 12 months (looked at afterwards) | 1.94 | 2.53 |

I expected the naive score to flatter the method by .2 to .5 years. It did so by only .07. The first two rows use different test tablets, so their order means nothing.

**Is it the typists?** It does not look like it. Spelling was folded before the fit, and leaving it as typed changes nothing (1.62). Without the first 12 words, where the opening formula stands, the error is 1.64. With only the 300 commonest words it is 2.17. Learned from tablets in British Library volumes and tested on tablets in none of them, it is 2.04, against 6.00 for a constant guess. The other way round it is 1.86, against 4.09.

**A clue that does better.** Dated neighbours in the same manuscript volume, from other batches, give a median error of .52 years. Several volumes were clearly copied in rough order of date. This uses the manuscript and not the wording, and it was planned as a reference only.

## Where it fails

| Catalogue year | Held-out tablets | Median estimate | Inside the 80% interval |
| --- | ---: | ---: | ---: |
| 1290 | 41 | 1293.4 | 0% |
| 1291 | 135 | 1294.7 | 36% |
| 1292 | 129 | 1296.1 | 92% |
| 1296 | 93 | 1297.7 | 99% |
| 1298 | 285 | 1298.7 | 93% |
| 1300 | 131 | 1300.3 | 92% |
| 1303 | 99 | 1303.1 | 100% |
| 1305 | 123 | 1304.0 | 98% |
| 1307 | 82 | 1304.6 | 66% |
| 1308–1309 | 35 | 1305.7 | 0% |

Everything is pulled toward the middle. Over all years the estimate and the true date correlate at .87. Among tablets of 1302 to 1307 alone they correlate at only .30.

Averaged by block instead of by tablet, the interval holds 73% (67% for publishable tablets). Large batches are covered better than small ones.

## Before 1291?

The model knows only 1290 to 1309. An older tablet would be put in the 1290s by mistake. So a second model first asks whether the words read like 1290 and earlier or like 1291 and later. It was tested on held-out tablets that the catalogue places early.

| The catalogue says | Tablets | Wrongly read as 1291 or later | Rightly read as earlier | Undecided |
| --- | ---: | ---: | ---: | ---: |
| Baghdad | 136 | 0% | 88% | 13% |
| Adrianople | 389 | 0.8% | 92% | 7% |
| Early 'Akká | 177 | 7.3% | 68% | 25% |
| “1290 or earlier” | 443 | 1.8% | 71% | 27% |

Of 2,106 tablets dated 1291 or later, 94% read as later and 0.1% as earlier.

The Baghdad, Adrianople and 'Akká labels are partly scholars' own inferences, and some may rest on style. Agreement with them is weaker evidence than it looks. “1290 or earlier” seems to rest on dated manuscripts, and the result there is as good.

## Outside checks

**Dates with a question mark.** The interval holds the scholars' date for 2,163 of 2,683 (80.6%). Its median width is 6.9 years. A constant interval of 14.7 years holds 65%. The median error is 1.64 years, against 4.79. The weak spot is “1307 ?”: 45% of 603. Everything else together reaches 91%. Tablets marked “1307 ?” score just like those plainly dated 1307 (median 1304.5 and 1304.6), so this is the model's weakness at the late end. It is no evidence against those dates. Many “?” dates seem to be inferred from neighbours in the manuscript, so this is a check against scholars' judgement, not against fact.

**A dated event.** The King of Martyrs was killed in Iṣfahán in Rabí' I 1296 (March 1879). Among plainly dated tablets his title, «سلطان الشّهدآء», first appears in 1296. Three undated tablets with a published interval speak of him or his family, and all three intervals begin after his death. Two more have the title. [BH01708 ¶8](https://portlandiator.github.io/PI_browser/?id=BH01708&paragraph=8&lang=original) speaks of a visit to his grave, but its interval was too wide to publish. In BH00795 ¶5 the words mean another man, who died in Iraq. His title is itself one of the words the model reads, so this is a check of good sense more than a proof.

### Years written in the text

A [fixed rule](stated.py) finds years written in a tablet and decides whether the year is the tablet's own: signed by the secretary, closing the text, or in its heading. On held-out tablets it agrees with the catalogue in 239 of 240 cases.

- **Undated tablets: none states its own year.** Two contain a year at all. [BH11650 ¶4](https://portlandiator.github.io/PI_browser/?id=BH11650&paragraph=4&lang=original) has a note that money was received «فی شهر ذی‌الحجّة الحرام سنة ١٢٩٨», in Dhu'l-Ḥijja 1298. [BH02278 ¶4](https://portlandiator.github.io/PI_browser/?id=BH02278&paragraph=4&lang=original) mentions «سنۀ ١٢٦٠», the year of the Báb's declaration.
- **Queried dates: 31 tablets state their own year, and 29 agree with the catalogue's year.** The interval from wording, which never sees a figure or month name, holds the stated year in 24 of the 30 that state one year only.
- [`stated.csv`](stated.csv) lists all 40 places with the exact words, paragraph and position.

These records disagree with their own text. The catalogue may follow another copy, so each needs a look at the manuscript.

| Record | Catalogue | The text | Interval from wording |
| --- | --- | --- | --- |
| [BH00250 ¶33](https://portlandiator.github.io/PI_browser/?id=BH00250&paragraph=33&lang=original) | 1298 ? | «خ ادم فی ١٧ شعبان سنه ٩٠», 17 Sha'bán [12]90. ¶39 has 27 Shavvál 90 | 1290.4 to 1296.6 |
| [BH00014 ¶156](https://portlandiator.github.io/PI_browser/?id=BH00014&paragraph=156&lang=original) | 1300-05-02 ? | «خ‌ادم فی٢ جمادی‌الأولی سنة [١٣٠٢», the year supplied by the editor | 1302.3 to 1307.4 |
| [BH00304 ¶25](https://portlandiator.github.io/PI_browser/?id=BH00304&paragraph=25&lang=original) | 1301-12-24 ? | «خ‌ادم فی ٢٩ ذی الحجّة الحرام سنة ١٣٠٢» | 1301.5 to 1307.0 |
| [BH00362 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00362&paragraph=26&lang=original) | 1307-04-05 | «خ‌ادم فی ١٥ شهر شعبان المعظّم سنة ١٣٠٦» | 1302.6 to 1307.8 |
| [BH03510 ¶7](https://portlandiator.github.io/PI_browser/?id=BH03510&paragraph=7&lang=original) | 1293-05 | «٢٤ صفر ١٢٩٥», the last words | 1291.7 to 1301.6 |

In the first two the wording sides with the text against the catalogue. The rule itself misses BH00250, because the secretary's name is typed with a space. I read it by eye. In nine more queried records the year agrees but the text gives another day or month: BH00079, BH00170, BH00255, BH00282, BH00538, BH00913, BH00978, BH01033 and BH01226.

## The undated tablets

| | Tablets |
| --- | ---: |
| Undated, with a typed text | 2,985 |
| Withheld: the catalogue already places them before 1290 | 1,411 |
| Withheld: fewer than 70 words | 420 |
| Withheld: the words read as 1290 or earlier | 119 |
| Withheld: undecided whether before 1291 | 179 |
| Withheld: wording too unlike the dated tablets | 64 |
| Withheld: interval wider than 8 years | 177 |
| **Interval published, estimated from wording** | **615** |
| of these *narrower*, at most 6 years | 339 |
| of these *wide*, 6 to 8 years | 276 |
| Date stated in the text | 0 |

Each withheld tablet is counted under the first rule it fails. [`predictions.csv`](predictions.csv) has the 615 and [`withheld.csv`](withheld.csv) the rest with the reason. Years are decimal AH years, so 1299.7 is about eight months into 1299.

Of the 1,411 that the catalogue places before 1290, 30 read as 1291 or later (2.1%). That is exactly the error rate of the test, so it is no sign of wrong labels.

Five published rows that can be checked against something else:

| Tablet | Interval | In CE, about | What is known |
| --- | --- | --- | --- |
| [BH01365 ¶5](https://portlandiator.github.io/PI_browser/?id=BH01365&paragraph=5&lang=original) | 1296.7–1302.7 | 1879–1885 | «اهل بیت سلطان‌الشّهدآء», the family of the King of Martyrs. After March 1879. Fits |
| [BH00542 ¶8](https://portlandiator.github.io/PI_browser/?id=BH00542&paragraph=8&lang=original) | 1297.4–1302.3 | 1880–1885 | «اخت سلطان‌الشّهدآء», his sister, with a blessing on both. Fits |
| [BH00743 ¶6](https://portlandiator.github.io/PI_browser/?id=BH00743&paragraph=6&lang=original) | 1303.9–1307.9 | 1886–1890 | «قبل از شهادت ظاهره», on his outward martyrdom as past. Fits |
| [BH01106](https://portlandiator.github.io/PI_browser/?id=BH01106&paragraph=1&lang=original) | 1297.9–1304.1 | 1880–1886 | Visitation tablet for Ásíyih Khánum, who died in 1886. Only the last year or so of the interval is possible |
| [BH00003](https://portlandiator.github.io/PI_browser/?id=BH00003&paragraph=1&lang=original) | 1300.4–1307.0 | 1883–1889 | Book of the Covenant, placed by the catalogue in 1308–1309. **A miss** |

The two dates of death are from general knowledge and were not looked up for this study. The missed row stays in the file, since the fixed rule published it.

**Good for:** sorting undated tablets into early 1290s, about 1300 and later; ordering a reading list; noticing a catalogue date that sits far from the wording.

**Not good for:** a year, let alone a month; telling apart tablets after 1302; anything from 1308 or 1309, which will be dated too early; settling an argument about one tablet. An interval of 8 years out of 20 is loose, and about one in five should miss by design.

## The words behind it

The share of tablets that contain each expression, in the development half and then the held-out half. The words were chosen because they move the same way in both, so the table describes and does not test. Each month's batch counts as at most 8 tablets. The 120 strongest are in [`trends.csv`](trends.csv). Translations are mine.

| Expression | 1290–94 | 1295–99 | 1300–04 | 1305–09 |
| --- | ---: | ---: | ---: | ---: |
| «انّه لهو», “verily He is indeed” | 46, 38% | 51, 43% | 13, 16% | 2, 1% |
| «انّه هو», “verily He is” | 3, 2% | 8, 16% | 22, 21% | 45, 48% |
| «توجّهوا», “turn ye” | 12, 11% | 7, 7% | 0, 1% | 0, 0% |
| «انّما البهاء», “the glory be only …”, in closings | 18, 21% | 0, 0% | 0, 0% | 0, 0% |
| «لدی العرش», “before the Throne” | 18, 21% | 13, 14% | 5, 5% | 2, 1% |
| «خواهد بود», “will be” | 16, 17% | 26, 20% | 8, 6% | 3, 2% |
| «قل الهی», “Say: My God”, opening a prayer to recite | 0, 0% | 0, 0% | 12, 8% | 20, 26% |
| «امام وجه», “before the face of” | 0, 0% | 2, 5% | 10, 9% | 26, 26% |
| «للّه الحمد», “to God be praise” | 5, 2% | 7, 7% | 27, 24% | 28, 37% |
| «حزب اللّه», “the party of God” | 0, 0% | 0, 0% | 14, 7% | 10, 9% |

The clearest change is one of emphasis. The emphatic لهو stands in about half the tablets before 1300 and almost none after 1304, while the plain هو takes its place. These are habits of phrase, and many of the tablets are letters in the secretary's voice. The table does not say whose habit changed.

## Limits

- **The answer key is the catalogue.** A batch date may be the date of a dispatch or a copy and not of each tablet. The model learns the catalogue's dates, right or wrong.
- **Undated tablets are not like dated ones.** They are shorter, and they lack a date for some reason. The coverage found in the test may not carry over. Held-out tablets cut to their first 80 words had a median error of 2.24 years, and 83% stayed inside.
- **The final intervals use both halves.** The test measured intervals learned from one half only.
- **Close neighbours in time.** Blocks a few weeks apart can still belong together. With everything within 3 months left out, the error rises from 1.60 to 1.66.
- **Folding and masking are imperfect.** Month names, year words and most number words are removed. An event tied to a date can still give it away.
- **Typed texts only.** No manuscript was opened.
- **One model family.** Ridge regression on words and pairs of words. Another might do better at the ends.
- **The arithmetic was checked, the design was not.** For six held-out tablets a separate solver in plain Python gives the same scores as the fast code. Relearning the word weights and the mean date without the left-out tablets moved those six by at most .16 years ([`check.py`](check.py)).

## What to check next

1. The manuscripts of BH00250 (INBA 8, p. 496), BH00304 (INBA 28, p. 203) and BH00014 (INBA 15, p. 67) for the dates above.
2. Dates from neighbours in the manuscript volume. In the test they were three times as close as the wording, but they reach few undated tablets. An unplanned count ([`neighbours.py`](neighbours.py)) finds 42 with at least three dated neighbours close in time, in manuscripts that run in order of date. 17 of these also have an interval from wording. The cataloguers may already have used this clue for the rest.
3. A test on tablets of 1308 and 1309 that are dated from outside, since the model fails there.

## Rerun

Python 3.9 or later and a C compiler (`cc`), no packages. `COLLECTION` is the pinned folder described in the [source guide](../partial-inventory/README.md). Run in this order.

```sh
python3 -B common.py COLLECTION      # the halves, split.csv
python3 -B test.py COLLECTION dev    # dev.json, half a minute
python3 -B test.py COLLECTION test   # test.json and test.csv, a minute and a half
python3 -B apply.py COLLECTION       # the outside checks and the undated tablets, 3 minutes
python3 -B after.py COLLECTION       # after.json and trends.csv, 2 minutes
python3 -B check.py COLLECTION       # independent checks, several minutes
python3 -B neighbours.py COLLECTION  # the count of dated neighbours
```

[`test.csv`](test.csv) has every held-out tablet with its estimate, [`queried.csv`](queried.csv) the queried ones, [`outside.json`](outside.json) and [`applied.json`](applied.json) the totals.
