# Which word does the short calendar preserve?

**The middle of the three closing names agrees in 261 of 285 positions.** The count compares two inventory transcriptions at fixed positions. The photographed list has at least one consequential difference from its transcription.

[BB00352](https://bahai-library.com/inventory/BB00352/) groups names by month. The [Summary of the Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=48&lang=original) usually has one opening name and three at the close. In the second entry these are **أوحد** and **وحاد، واحد، وحيد** after dropping the grammatical ending. The short list picks **واحد**. This is form three when counting [all four forms](seven.md).

The [forecast](third-plan.md) followed a look at the opening line. Exclude month I and any month with other than 19 tokens after the two-word header. On those 15 complete months, the opening, first closing, last closing and [Paris column](list/paris.txt) score 0, 0, 1 and 0. Moving the reference back or forward one place gives 0 or 1 for the middle form. Reversing the full list gives 1. Both words agree at nine of twelve available month boundaries. [All comparisons](list/short-totals.csv) · [One row per position and rule](list/short.csv).

## Five forecasts checked against the images

The [electronic comparison](list/forecasts.csv) scored four of five groups exactly. In the photographs three are secure at their assigned positions, one is secure in sequence only and one fails. Line numbers count principal lines from the top.

| Position | Forecast | Reading in the compilation |
|---|---|---|
| IV.18–19 | عاون جازل | [p. 46, lines 4–5](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar046.gif). Both words close IV. They are the 17th and 18th visible names unless the earlier gap counts as a slot. |
| IX.16–X.1 | فالق راتق فاتق سابق سامق | [p. 46, lines 15–16](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar046.gif). All five occur across the heading for X. |
| X.15–16 | كابر باذخ | [p. 46, line 17](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar046.gif). Both occur. The preceding ازل remains in place. |
| XIV.3 | صالب | [p. 47, line 6](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar047.gif). The two lower points support صابب, also the inventory reading. The Summary has سابب. |
| XVI.4 | زادد | [p. 47, line 10](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar047.gif). The printed form supports زادد against مانع in the Summary. |

## The gap at IV.13

Between **حانن** and **باره** the inventory gives **مانن**. The scan shows blank paper. The [measurement plan](blank-plan.md) was made after the space was noticed. In a 45-pixel band the gap spans 51 columns, the widest of [423 qualifying intervals](list/blanks.csv). The next is 50 on line 9 of that page. Requiring two dark pixels to mark a column occupied gives a 51–51 tie. This weak lead cannot tell us what, if anything, was once written there. Excluding IV as well leaves 244/266 and 8/11 boundary pairs in the electronic comparison.

This is also the disputed place near the [possible return to an earlier sequence](return.md). [Browne’s printed index, p. 658](https://bahai-library.com/pdf/b/browne_catalogue_manuscripts_two.pdf#page=23) puts parenthesized **آمن** after ديّان but its Persian note assigns the unwritten gate to IV.13. The [modern index](https://oceanoflights.org/table/bab-kitabi-asma-04-ar/) supplies **أمنن**. These are different forms and kinds of evidence. They cannot fill the blank. The [daily register](daily.md) usually follows the opening column, so it does not independently confirm the wording of this short list.

## What changes with editing?

The 19 electronic rows contain 368 tokens after headers. V and VI have 22 each, XII has 20. Keeping the first 19 in each month after I gives 277/342. Setting aside **جل ذكره** and either **وافي** or **فاصل** in V, three apparent [annotation words](dates.md#two-small-notes) in VI and **مالق** in XII gives 312 or 313/342. Agreement alone is poor grounds to remove an ordinary-sized word in XII. At the [sixteen positions added in the litany comparison](list/increments.csv) the first-19 rule gives 14/16, and restricting to complete months gives 7/9.

Keep the headings in the printed order, VIII Asmá’ then IX Kamál. Compare the same order in [The Bahá’í World III, p. 136](https://file.bahai.media/8/8b/BW_Volume3.pdf#page=149) and its reversal in [volume V](https://bahai.works/Bah%C3%A1%E2%80%99%C3%AD_World/Volume_5/Bah%C3%A1%E2%80%99%C3%AD_Calendar_and_Festivals). Even the 19/19 agreement for month I is electronic. At I.5 [p. 45](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar045.gif) appears to give قادم where the inventory gives قاوم.

Run [third.py](third.py) and [blank.py](blank.py) here with the [prepared inventory](../witness-additions/README.md#replay) in `RAW` and the three linked GIFs saved unchanged as `athar045.gif` through `athar047.gif` in `IMAGES`. The image check uses Pillow and NumPy.

```bash
python3 -B third.py "$RAW" "$OUT"
python3 -B blank.py "$IMAGES" "$OUT"
for f in short short-totals forecasts blanks
do
    cmp "list/$f.csv" "$OUT/$f.csv"
done
```
