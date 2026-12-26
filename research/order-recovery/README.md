# Could we have found the missing Tablet by looking between the other two?

**We would have looked in the wrong place.** In one letter (BH00107), three passages match separate items addressed to three men. This was the sole qualifying three-item example outside the material that suggested the test. The rule was fixed in advance. The middle item was hidden from both ranking methods.

| Order in the letter | Recipient in the catalogue | First page in INBA 23 | Record |
|---:|---|---|---|
| 1 | Mírzá Muḥammad Khán | [6, right leaf](https://afnanlibrary.org/d/inba_v023/?page=22) | BH04450 |
| 2 | Riḍá Khán | [13, bottom of the left leaf](https://afnanlibrary.org/d/inba_v023/?page=25) | BH05289 |
| 3 | Muḥammad-‘Alí Khán | [7, left leaf](https://afnanlibrary.org/d/inba_v023/?page=22) | BH04091 |

The nearest three eligible items started on pages 5, 5 and 8. Requiring an intervening page left no candidate between pages 6 and 7. The two visible items are consecutive by page, yet the middle one in the report turns up six pages after both. The image links use the scan number carrying the handwritten page, which in two cases differs by one from the inventory link.

## Method

[Protocol](plan.md) · [Extracted blocks](search/blocks.csv) · [Groups and direction](search/groups.csv) · [All predictions](hidden/trials.csv)

Claude Code proposed hiding an entire block to see if order could recover its words. The search located works inside other documents independently of introduction and closing markers. Of 3,739 works with page references, 3,552 were long enough. The algorithm checked 8,006 possible hosts and found 55 qualifying inclusions before assigning volumes. Only two families outside the discovery material linked multiple items in a volume. One provided three. The other, BH00092, provided two, on pages 288 and 239 of volume 15. Its candidate with no listed location there produced no matching guess. The related volume 26 is counted separately.

The ranker sees no names or wording. The target is chosen by a fixed rule. It receives pages, the ordinal position of the omitted entry and anonymous identifiers. The manuscript orders for the discovery set were summarized before the scoring script was executed. For the new material, the report-level counts and presence of a mixed order were visible before scoring. This is a reproducible masking exercise on catalogued material. It is not an independently sealed trial.

In the earlier material two families allowed a trial. Both methods retrieved the [same item on p. 77](https://afnanlibrary.org/d/inba_v019/?page=41) in BH00009. Both missed the other. No trial yielded a win specific to either method. The comparison is **underpowered**. It supplies no support for using order to reconstruct missing language. It also shows why the reversed pairs in the diagram do not establish a rule. Even in the discovery material longer runs are mixed.

## Reproduce

Use the prepared directory including `catalog.csv` in the [manuscript instructions](../epistle-context/README.md#reproduce). Keep the output directories fresh.

```sh
python3 -B find.py "$R" "$WORK/whole"
python3 -B score.py "$R" "$WORK/whole" "$WORK/hidden"
```

The alignment record supplies the ground truth of the masked exercise. The candidate lists come from full inventory citations. They may omit a separate item lacking a record. Untested page-level ties, partial extracts, differences between page numbers and image numbers, and changes in the binding can all affect a lookup.
