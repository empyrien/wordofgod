# “And say” at the boundary of a prayer

**A 74-letter introduction located the right prayer out of eighteen possibilities.** It worked in the two related copies we tested. Both show the same event. We had only **one** eligible example after setting aside the two that suggested the idea. The prayer was already known. It is filed both as part of a longer document and in a shorter record that puts the change of speaker in the middle of a paragraph.

## The failed prediction that led here

The [page comparison](pages.md) predicted that BH09863 should be in [INBA 32, p. 176](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=91). The index cited [INBA 19, p. 193](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=100). On both spreads, first follow the passage to Mullá Áqá through the change to Arabic after **و قل**, then look for the new heading to Mírzá Mihdí. His address introduces a second prayer after **قل** on the following page. Both manuscripts go on to the address to Káẓim. The photographed passages explain what looked like an empty place for BH09863.

| Actual candidate from the inventory | Folded letters | Volume 19, pp. 192–194 | Volume 32, pp. 175–177 |
|---|---:|---:|---:|
| [BH00028 ¶¶39–41](https://portlandiator.github.io/PI_browser/?id=BH00028&paragraph=39&lang=original) | 1,008 | 98.7% | 99.2% |
| Its prayer, ¶41 | 397 | 99.5% | 99.0% |
| [BH00009 ¶¶129–131](https://portlandiator.github.io/PI_browser/?id=BH00009&paragraph=129&lang=original) | 541 | 98.2% | 97.4% |
| Its prayer, ¶131 | 363 | 97.5% | 96.7% |
| [The expected BH09863](https://portlandiator.github.io/PI_browser/?id=BH09863&lang=original) | 309 | 31.7% | 31.7% |

The [first excerpt is already indexed](https://portlandiator.github.io/PI_browser/?id=BH00028) at 19 p. 192c and 32 p. 175c. The second is a proposed **additional reference** to part of BH00009. The other excerpt references at 19 p. 104b and 32 p. 96a do not give a close match to these three paragraphs. Nothing implies they should, as the collection contains many other texts. The entire query included the terminal انتهی of the enclosing document. Its absence from a separately copied prayer can lower the score.

We identified these two from words already seen. The [comparison](two-voices-plan.md) tested their extent. In the [53 typed volumes](data/page-replace-whole.csv) the only ≥80% locations for these two excerpts were these in 19 and 32. For BH09863 there are instead strong matches in 27 pp. 460–461, 51 pp. 339–340 and 84 p. 119. [All local scores](data/page-replace.csv) · [Search for duplicates and formulae](data/page-replace-parallels.csv)

## The prospective test

From the index we found six works with an excerpt marked x in both volumes. [The fixed definition](cue-plan.md) finds only three places with a paragraph ending in the instruction “say” and a next paragraph beginning with الهي or اللهم. Two were the examples above. The remaining prompt is in **Arabic** and does not meet the optional Persian word screen. It ends with an instruction to purify the heart and breast and to speak. We searched for this paragraph alone, then [saved the resulting positions](data/page-cue-positions.csv) without scoring a single letter of the following prayer. One position occurred in each book. Repeating the search excluding the later collections gave the same two positions.

The initial rank test had no rivals, so we [specified a separate comparison](cue-rivals-plan.md) before checking what came next. There were 18 eligible paragraphs across Bahá’u’lláh’s Writings that opened in the specified way and were within a quarter of the length. No free choice of a new starting point. Use the expected prayer of [BH00009 ¶34](https://portlandiator.github.io/PI_browser/?id=BH00009&paragraph=34&lang=original) against the **immediately following** text. One edit means adding, deleting or replacing one folded letter. End at the best point within the declared bound.

| What was supplied to the program | [INBA 19, pp. 80–81](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=43) | [INBA 32, pp. 74–75](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=40) |
|---|---:|---:|
| Introduction, 74 letters | 1 edit | 2 edits |
| Expected prayer, 723 letters | 16 edits, 97.8% | 28 edits, 96.1% |
| Best of 17 rivals | 32.1% | 31.9% |
| Expected prayer without the initial two words | 97.8% | 96.1% |
| Rank with or without the initial two | 1 | 1 |

On both spreads the line on the right moves directly from **و قل** to **إلهي إلهي** and the prayer finishes on the left. A separation and the next title appear after the prayer. Compare [BH02527 ¶4](https://portlandiator.github.io/PI_browser/?id=BH02527&paragraph=4&lang=original). The cue and opening there are in **one** paragraph. The inventory gives the earlier starts, pp. 79 and 73. The project already places BH02527 and BH00009 in one family, and the separate short record is not a one-paragraph rival by the stated definition. The two copies and two analyses of the opening are not four independent cases.

[Positions and exclusions](data/page-cues.csv) · [All scores](data/page-cue-rivals.csv) · [Summary](data/page-cue-proof.csv)

## What this can establish

There is a direct textual reason for the transition. An instruction in one voice introduces words to speak in another. Equivalent wording can survive without the same paragraph divisions. The results establish a way of locating known, continuous language. They give no instruction to combine prayers. The one eligible case falls below the planned minimum of five. It justifies testing a wider, explicitly defined class of transitions. A candidate reading should survive comparisons with other whole prayers as well as shuffled words.

## Replay

Use the [same preparation](pages.md#replay). The second command produces the position file. Keep it fixed for the third.

```sh
python3 -B "$D/two_voices.py" "$RAW" "$PREP" "$BIN/page_seek" "$OUT"
python3 -B "$D/cue.py" "$RAW" "$PREP" "$BIN/page_seek" "$OUT"
python3 -B "$D/cue_rivals.py" "$RAW" "$PREP" "$OUT"
```
