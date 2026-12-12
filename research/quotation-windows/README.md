# What changes when a Qur’ánic passage appears in another setting?

One forecast looked promising until we read the passage. In [Qur’án 76:9](https://quran.com/76/9), those who give food say they seek neither reward nor thanks. In [BH05873 ¶3](https://portlandiator.github.io/PI_browser/?id=BH05873&paragraph=3&lang=original), a writer gives counsel. The verb conveying this change is **نوصيكم**, “we counsel you,” where the verse has **نطعمكم**, “we feed you.” The algorithm correctly anticipated the extra conjunction **و** before the negative particle. It made **no prediction about the verb**. This distinction matters when evaluating success at restoring language.

## Checking that reading

- The inventory lists British Library Or. 15716, folio 132a for BH05873. A manuscript check remains outstanding. There is a close, independently accessible parallel in [Súriy-i-Ṣabr](https://www.bahai.org/r/406658487). The advice of a well-wisher is followed by the denial of a wish for reward or thanks, in the third person.
- The [Kitáb-i-Íqán](https://www.bahai.org/r/359425624) quotes the verse with its feeding verb and goes on to interpret the food. A [further tablet](https://www.bahai.org/r/540097902) uses a related closing after giving drink, and [the tablet to Sarráj](https://www.bahai.org/r/549517797) has a third-person plural object in the closing. These comparisons came after scoring. The verb cannot be chosen simply by identifying the end of the phrase.
- Reworking scripture is a known subject of study. See [Franklin Lewis on scripture and literature](https://bahai-library.com/lewis_scripture_literature), [Stephen Lambden’s notes](https://hurqalya.ucmerced.edu/node/1101) and [earlier examples in the project](../quotation-review.md). No priority claim is made for the parallels.

## The complete test

The [plan](plan.md) split 12,312 records by [groups of related texts](../text-families/README.md). The 6,380 development records include the Báb’s writings. The 5,932 test records are all BH. The [rules](rules.md) fixed the exact comparisons before the test. The full corpus was familiar from other studies. We recorded [1,608 locations](forecasts.json) before [checking the answers](scores.json). For one mask there are two other words on each side. For the other mask there are four words immediately before it. The four visible words must identify a unique source position. Only a change with a unique leading vote and support in two other verses is proposed.

| Mask | Locations before deduplication | First per source position | Changes proposed | Correct change | Source correct | Nearby words correct | Most common change correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Inside | 2,049 | 749 | 72 | 7 | 63 | 48 | 0 |
| Following | 1,923 | 858 | 97 | 4 | 58 | 36 | 0 |

The last four columns count **only positions with a proposed change**. The rule abstained at 677 interior and 761 following positions. Ten of the eleven successful predictions amount to spelling or encoding differences, including a separately represented hamza. Three answer positions occur in both tests, leaving eight distinct hits. Only the conjunction at BH05873 goes beyond spelling. Its frame occurred in training. The raw first-occurrence count of source matches, including abstentions, is 639 of 749 inside and 572 of 858 following.

Restricting attention to words that actually changed under the locator spelling gives 7/9 and 4/39. This filters by the answer and is an unsafe estimate of prediction accuracy. For the planned comparison, keeping only the first issued prediction per group, surah and input word leaves nine and nineteen trials. On discordant answers the proposed change wins 2–6 and 2–10. The respective one-sided sign probabilities are .96484 and .99683. Both are 1 after adjusting for the three comparisons.

## The one eligible gap

In [BH00095 ¶23](https://www.bahai.org/r/935500985), the anchors in [10:36](https://quran.com/10/36) and [10:42](https://quran.com/10/42) leave 18 words between them. In Persian the reader is invited to reflect on the verse. The next quotation is introduced with reference to those deprived of seeing and hearing. The prediction from the intervening verses was **يحيطوا**. Neither this word nor the two controls **فذلكم** and **يتعارفون** occurs in the gap. This was the only eligible interval. All rotations tie. There is too little evidence to evaluate a general rule for ordering such echoes.

## Reproduce

Use Python 3.9 or later from the checkout root. Download the [Arabic Qur’án data, release 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) as quran.json. The locator verifies its SHA-256 and 6,236 verse count. The [earlier exploratory counts](rules.md) predate removal of two miniature reading signs. The final development counts in [the forecasts](forecasts.json) include the cleaning.

```
python3 research/quotation-windows/forecast.py ../PI_browser/data/collection quran.json
python3 research/quotation-windows/score.py ../PI_browser/data/collection quran.json
```

The scripts check the stored files without replacing them. [Locator](windows.py) · [Predictions](forecast.py) · [Scoring](score.py). The one-based row numbers in the checks refer to the forecast list in order. A frame across a paragraph break can qualify. The unique source position is a property of this particular edition, and alone cannot prove an intentional allusion.
