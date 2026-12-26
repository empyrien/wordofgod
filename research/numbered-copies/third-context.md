# Where does the testimony belong?

The last 26 words of [BH07617](https://portlandiator.github.io/PI_browser/?id=BH07617&paragraph=4&lang=original) are the whole of [BH11422](https://portlandiator.github.io/PI_browser/?id=BH11422&lang=original), the third of [three passages on a yellow leaf](three.md). The catalogue's two manuscript references for the longer work both **end before this paragraph**.

| Witness | Last words | Intervening material | Next heading |
|---|---|---|---|
| [INBA 19, pp. 20–21](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=13) | بالله الفرد الخبير, p. 21 line 4 | مقابله شد, “collated” | هو المقدس عن الذكر والبيان |
| [INBA 32, pp. 20–21](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=13) | بالله الفرد الخبير, p. 21 line 2 | Same note and smaller marginal writing | Same heading |

Read from the bottom of the right page to the top of the left. In 19 the catchword وويل is picked up on the next page **inside** this Tablet. In both copies the following text begins ان الاوراق تنطق. Neither shows the testimony beginning قد شهدت at the join. Claude Code, given the two openings and an incipit but no expected ending, returned both stops, their line numbers and the same next heading. The two pages share numbering and sequence. They may descend from one source.

## A prediction that failed

The [plan](third-context-plan.md) asked whether the other two yellow-leaf passages precede this one again. In BH07617 the first 102 words cover 390 normalized letters. Even giving each earlier passage all 390 letters to itself, the first matches only 13 of 231 and the second 14 of 200 in disjoint runs of at least 12. These matches compete for the same area. Neither order works. Omitting the second passage's final القدير as on p. 45 changes its denominator to 194 and leaves the failure intact. [All four comparisons](data/context-orders.csv)

Across **15,859,634** words the first seven words of the testimony match only these two catalogue entries. The last seven, من لدى الله مالك الغيب و الشهود, recur 30 times in BH and eleven times in the typed manuscript collections, counting copies. The full join from the last seven words of the preceding paragraph to the first seven of the testimony occurs only in BH07617. That is an exact letter comparison after folding and joining across spaces. [Counts](data/context-counts.csv) · [All locations](data/context-lines.csv)

We can see what strict matching misses. Aligning the entire 99-letter testimony to the closest passage in each typed volume takes two edits in INBA 84 and fifty in each of 19 and 32. Conversely, the 390-letter text before it takes seven edits in each of 19 and 32 and 257 in 84. The [page references in this calculation](data/context-near.csv) are from the transcriptions, which can lag the physical page numbers.

## Provenance and limits

The raw BH07617 file already includes paragraph 4 in both the [working revision](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) and [later revision](https://github.com/portlandiator/PI_browser/tree/3d000ce1471d5a85b8904fcece5e9aa2d7994618/data/collection). The files are byte-identical. Our family grouping already puts both entries together. An uncited source or editorial decision could explain the difference. We do not know which, and make no change to either transcription. The digital join is unsafe as independent evidence for arranging the three passages.

Run [third_context.py](third_context.py) from the repository root with the [same inputs as the comparison of short citations](../nineteen-rivers/short-promise.md). The last two arguments are optional and verify the original file inside both collections.

```sh
python3 -B research/numbered-copies/third_context.py "$RAW" "$PREP" "$OLDER" "$OUT" .work/quran.json "$PINNED" "$NEWER"
```

The columns `any1` and `any2` give separate maxima. The selected split maximizes the weaker normalized fraction across every possible letter boundary. The algorithm keeps runs in textual order within each passage. If no split gives a positive fraction to both, the earliest of the tied boundaries is zero.
