# What the readers could see at a page turn

[Catchword forecasts](catchword-plan.md) · [Fifteen source pairs](edges-plan.md) · [All readings](trial/marks/marks.csv) · [The proposed break](page-check.md)

The question is whether the mark at the bottom of handwritten [INBA 98 p. 47](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=49) independently tells a reader to expect **نهار**, as in the parallel copies of the first work, or **احد**, which begins p. 48 in this volume. I had seen the other endings before guessing **نهار**. Both readers who got only an unidentified mark gave *other* answers. One gave **الاولى**, the other **لنا روا**, both at low confidence. Neither supplied **نهار** or bare **نار**, even as a listed alternative. The separate top reader gave **احد من**, high confidence. The prediction about blind reading of the little mark fails.

### Calibration matters

Compare the first **complete** word, retaining prefixes and normalizing only as [specified](edges-plan.md). My guesses compare with my first top readings. The two blind sessions compare with the separately masked tops, never with a best choice from the investigator. The 11 main marks occur below odd pages 33 through 53. The four nearest extra controls were added before the masked study. The early group was protected only before I viewed the corresponding tops. The later pages were already familiar.

| Bottom marks matching following top | Early, 7 | p. 47, 1 | Later, 3 | Extra pairs, 4 |
|---|---:|---:|---:|---:|
| Investigator | 2 | 0 | 2 | — |
| First session | 2 | 0 | 2 | 1 |
| Second session | 1 | 0 | 1 | 0 |

Only one of my two early matches, قال, is also exact before normalization, because of the shadda in انّ. The masked mark readers agreed with the following line for قال and به. They also agreed with one another on wrong or partial readings such as تواريخ, ماتوا and والي. Only the first reader matched كذب. The second gave a partial reading at 35. Their separate top reader matched all eight normalized beginnings from 34 to 48 on review, but the smaller details were difficult. My first top guesses at 44 and 54 disagree with the readings I now favor. The apparent difference between **فتجلى** and **قد تجلى** at 58 remains doubtful. These choices in the recheck column never replace first answers.

There are plausible signs of a catchword convention. These free readings have poor sensitivity to it. A blind failure with this level of calibration cannot establish that the leaf is intact or that the mark means something else. The missing extent, the inconsistent endings and the effect on Q009 depend on [other evidence](tail.md).

### The faint margin of the poem

The [earlier localization](margin-poem.md) was done with parallel copies and a known poem in hand. How much can a fresh reader recover without any of that? Two anonymous sets each contained fifteen details. The five overlaps included positions 4, 5, 16, 17 and 24. The results were poor.

* At 4 both started **ثم** and both supplied **بعد** later. Neither gave the predicted **ثم قالوا** exactly. At 5 neither recovered **ما باهل** exactly. The shared words alone cannot establish either missing verse.
* Neither reading of 16 or 17 supplies the proposed **السطرين، حرف، القريتين، دعاء، ذكر** chain. Across all 30 responses the only complete match to any of those five words was **ذكر** once at 7. Position 24 was easier. Both start **انا العبد الزكي** after folding spelling, but differ at the next words.
* Keep the [position table](trial/marks/poem.csv), the two answer files ([copper](trial/edges/copper.tsv) and [reed](trial/edges/reed.tsv)) and the [page crops manifest](trial/edges/couplets.csv) with the earlier alignment. A correspondence noticed with a printed edition open is much easier than reading the manuscript cold. The paired visual arrangement is worth noting. These trials have not independently recovered the proposed wording of the faint fields.

For the saved responses run `python3 -B mark_scores.py trial NEW` from this directory. See the [replay tables](trial/marks/summary.json). A second session of one model is a consistency check and does not replace reading by a manuscript specialist.
