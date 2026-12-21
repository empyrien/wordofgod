# Pinned PI counts

The search covered 12,312 available originals in PI revision `c6ce6b98de1e26023a5470980303ed132289d5c9`. Every opening and every refrain hit is in the same paragraph, [BB00063 ¶9](https://portlandiator.github.io/PI_browser/?id=BB00063&paragraph=9&lang=original). It is the sole record with repeated hits to either formula.

| PI panel | Records | Paragraphs | Openings | Refrains | Records with a repeated formula |
| --- | ---: | ---: | ---: | ---: | ---: |
| BB | 651 | 28,125 | 7 | 7 | 1 |
| BH | 11,661 | 78,887 | 0 | 0 | 0 |
| BB00003 family, included in BB | 16 | 5,611 | 7 | 7 | 1 |
| BB00003 itself | 1 | 5,377 | 0 | 0 | 0 |

The one run has six regular clauses and one short clause. Its opening positions are 1, 17, 33, 46, 62, 78, 94 and its written word counts are 16, 16, 13, 16, 16, 16, 16. The third noun is **قَدَرة** and its refrain starts at word 40. Inserting three words immediately before that refrain would move its start to 43. The hypothesized **قدر إلا ذات قدره** and the alternative **قدرة إلا ذات قدرته** each have zero hits between the indexed formulae. There is no second exact run with a short clause at a different position. [BB00063 ¶9](https://portlandiator.github.io/PI_browser/?id=BB00063&paragraph=9&lang=original)

Seven nouns follow **من** in two paragraphs. In the other paragraph, the first noun is followed by **الله ما** and the following six by **إلا ما**. The third has **قدر**. Sevenfold **إلا ذات** plus the corresponding possessives occurs zero times. In two other sevenfold exception constructions, **لا** precedes each noun and **إلا** occurs in every slot. [BB00298 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00298&paragraph=8&lang=original) · [BB00082 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00082&paragraph=3&lang=original) · [BB00659 ¶56](https://portlandiator.github.io/PI_browser/?id=BB00659&paragraph=56&lang=original)

The bare-list rule returns two BB lists. The broader noun screen returns 41 overlapping windows across 31 paragraphs in 23 BB records and two overlapping windows in one BH paragraph. Both BH windows overlap the same list introduced by **إلا بمشیّة**. The Book of Names contains four windows, including seven nouns followed by **الدّین** in ¶64 and a series of seven bi-prefixed possessives in ¶4337. These constructions supply evidence for the order and its use in parallel prose. [BB00031 ¶53](https://portlandiator.github.io/PI_browser/?id=BB00031&paragraph=53&lang=original) · [BB00677 ¶73](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=73&lang=original) · [BH00634 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00634&paragraph=11&lang=original) · [BB00003 ¶64](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=64&lang=original) · [BB00003 ¶4337](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4337&lang=original)

## Method

[scan.py](scan.py) uses the pinned inclusion rules and keeps each original record ID, main family, paragraph and one-based word span. Letter and number tokens retain written marks in the short diagnostics. The search folds Arabic marks, alif and yā variants, and Persian kāf. It accepts joined or separate opening wāw and the explicit spellings of **شيء** in the code. An attached wāw counts in the same token as **ما**. A clause pairs an opening with the next refrain if both occur in the same paragraph and no other opening intervenes. Consecutive clauses form a run when their word spans abut. The tables retain the start and length of each observed clause.

The noun controls require all seven slots in any order in an inclusion-minimal span of at most 112 written words within one paragraph. The ceiling comes from seven regular clauses of 16 words. The bare-list screen accepts an optional article and conjunction with no intervening words. The exploratory cluster screen also admits specified forms with attached **ب** and possessives. [controls.csv](controls.csv) gives the positions for identifying corresponding constructions in context. [hits.csv](hits.csv), [repeated.csv](repeated.csv), [clauses.csv](clauses.csv), [runs.csv](runs.csv), and [scan.json](scan.json) give the formulae, repeated records, written diagnostics, run counts and denominators.

Run `python3 -B verify.py /path/to/PI_browser/data/collection` to test the written forms, alternatives and controls and regenerate the six outputs in a temporary directory for byte comparison.
