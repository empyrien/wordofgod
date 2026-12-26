# How many votes should three copies have?

On [p. 31](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=34) and [p. 91](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=94), the visitor to the House appears in nearly the same words. On [p. 160](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=163) the opening adds كتاب, the verb before البيت reads زرت and the title after المقام includes المحمود. The other two have what appears to be فازت and lack both extra words. A separate Claude Code reading found the same three differences.

A tempting explanation is that the first two stretches of INBA 84 share a source. The [catalogue](https://afnanlibrary.org/inba-volume-84/) describes a change of hand before p. 118 and on p. 174. The 73 aligned blocks occur on pp. 1–57 (I), 58–117 (II) and 119–237 (III). We tried two [tests fixed in advance](branches-plan.md).

## The first two copies did not agree most often on large differences

We removed the prior examples 615 and 663–665. The excluded composite 679 was never in the triple set. For the remaining 69 triples, the closest two typed texts by relative letter distance are I and II in 29, I and III in 11, II and III in 27, with two ties. This comparison is exploratory. We already knew many of the distances.

For the new comparison, find runs of letters that occur exactly once in each copy in the same order. Between consecutive landmarks take an interior where two copies agree and one differs by four to sixty edits. Strip common beginnings and endings. Keep at most 100 remaining letters per reading. Count the most frequent agreeing pair in each block with ties separate.

| Length of each landmark | I + II | I + III | II + III | Tie | No eligible difference |
|---|---:|---:|---:|---:|---:|
| **12** | **6** | **7** | **14** | **2** | **40** |
| 8 | 7 | 7 | 13 | 4 | 38 |
| 19 | 6 | 6 | 11 | 3 | 43 |

For the main comparison, the three counts are 4 / 4 / 11 before the change on p. 174 and 2 / 3 / 3 from there on, using the starting page of III. These results fail the predicted lead for I + II. [All blocks](data/branches-blocks.csv) · [All interiors including smaller differences](data/branches-sites.csv)

## At five sites the first two copies really are shorter

A typed difference might be absent from the actual copies. We checked the [fixed nine](data/branches-choices.csv), the six largest qualifying agreements of I and II and the three largest rivals after choosing one difference per block. Claude Code read shuffled photographs given just the flanks. No proposed answer, group membership or typed interior was supplied. Page labels can be visible. Codex checked the photographic details again. The [page and line log](data/branches-read.csv) gives the presentation order and uncertainties. The unit numbers below identify earlier matches to the third stretch.

| Unit | I / II / III, manuscript pages | What the photographs show |
|---|---|---|
| 644 | 17 / 75 / [141](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=144) | III alone has **و اخلاق** after اعمال طیبه. |
| 672 | 37 / 97 / [167](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=170) | III alone has **أنت الله** before لا إله إلا أنت. |
| 691 | 50 / 110 / [182](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=185) | All have در جمیع. The transcription drops these words from III. |
| 658 | [27](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=30) / [87](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=90) / [155](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=158) | III alone has **في** before ضلال مبين. The suffix on رحمة in I and II is less certain. |
| 693 | 53 / 113 / [185](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=188) | III alone has **اللهم** after سبحانك. |
| 636 | 12 / 69 / [134](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=137) | III alone has **حين** after في كل. An alif by يدعو is less clear. |
| 638 | 13 / [71](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=74) / 136 | The biggest difference, 46 edits in II, disappears. The passage on recognition and knowledge is there. |
| 680 | 45 / [105](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=108) / 177 | All have the words العليم نسئله تعالى أن يمدك. The typed version of II differs. |
| 630 | [8](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=11) / 65 / 128 | I lacks **گواهی** and **ماه**. The small conjunction in I is harder to read. |

Five of six I + II contrasts and one of three rival contrasts survive as differences of words. Four were required to justify a sensitivity check. This is a test of **which words** appear. It does not establish every dot or letter. Some differences concern the transcription of the divine name, and in 658 even the third transcription has a wrong letter.

On these five occasions, treating I and II as one source turns five majorities in favour of the shorter wording into five ties. In 630, I and II disagree, leaving III with the longer version also seen in II. Both wordings remain evidence. The sample was chosen for large differences and tells us very little about lineages across the volume. An addition in III could look just like an omission from both others. To distinguish these possibilities we [looked for evidence in a different volume](outside.md).

For replay use the [same preparation](copies.md#replay) and run `python3 -B research/ordered-followers/branches.py "$SCAN/prep" "$OUT"`. The three automatic tables contain no image judgments. Positions `c1` to `c3` are zero-based letters within the joined text. The [typed words](copies.md) can cross a landmark. For the photographs add three to each manuscript page to reach its [PDF page](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf).
