# When the next word changes

The [leading passage](README.md#try-the-rule) uses 24 words after markers worth 186. We checked the [inventory original](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=83&lang=original) against the [Bahá’í Reference Library text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583992792/1) and the [two](https://afnanlibrary.org/inba-volume-35/) [copies](https://afnanlibrary.org/inba-volume-73/) listed below. These checks are about the stability of a reading. They do not decide which spelling is original.

## The difference that is actually on the page

In a clause about making the truth known to all, the verb after معلوم differs.

| At selection 5 | Reading | Approximate sense |
|---|---|---|
| [INBA 35, p. 224, left, lower lines](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=115) | معلوم **شود** | become known |
| [INBA 73, p. 249, right, near the bottom](https://www.datocms-assets.com/74307/1659041563-inba_v073.pdf#page=128) | معلوم **گردد** | become known |

The second spelling resembles کردد in this hand. Both forms do similar work in the sentence. If an independent instruction were to rely on the exact verb, choosing a source would matter. The first version gives شد شود at sites 4–5. Changing the second verb to گردد does not bring the two into a connected clause.

## The difference that disappears on inspection

At site 8 one typed companion has **واضح و معلوم است**. Here the rule would select است, “is”. The other has **معلوم و واضح است**, yielding و, “and”. On [the actual page of INBA 35, p. 232, left](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=119), compare [INBA 73, p. 261, right](https://www.datocms-assets.com/74307/1659041563-inba_v073.pdf#page=134). A fresh Claude Code session read each photograph separately, without the two offered readings. My first inspection took the typed order for the first copy too readily. Enlarging the handwritten line shows معلوم followed by two wāws in succession, the conjunction and the opening of واضح. **Both pages support و** as the immediate follower.

## A small mark changes where we read

The reference text in the project spelling has صافيهٴ, “pure”, qualifying hearts. Both typed companions have صافيه. The following word means “luminous”. A Persian linking vowel may be understood even when no mark appears. The project takes the high hamza (U+0674) as one in this calculation.

| Form after normalization | Sum | What happens next |
|---|---|---|
| صافيهٴ | 90 + 1 + 80 + 10 + 5 + 1 = **187** | Continue to the next occurrence of فوق |
| صافيه | 90 + 1 + 80 + 10 + 5 = **186** | Insert منيره at position 21 and move the remaining words one place |

[INBA 35, p. 251, right, near the top](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=129) appears to have a small sign over the ending. [INBA 73, p. 292, right, line 2](https://www.datocms-assets.com/74307/1659041563-inba_v073.pdf#page=150) appears to leave it bare. Independent Claude Code readings agreed. The photographs do not tell us how an earlier reader would count this mark.

| Under the fixed 24-word rule | Last eight in order |
|---|---|
| Inventory | شود مقامات رتبهٴ شمس شمس رب كل ان |
| Same word stream, ignoring only the high hamza in computing values | شود مقامات رتبهٴ شمس منيره شمس رب كل |

This deliberately leaves the displayed spelling untouched. In the second line ان has moved to place 25. The additional word does not resolve the difficulties in the opening.

## What was compared

* The two main digital sources contain 26,378 and 26,379 normalized words after excluding a 24-word service notice in the reference file. They differ in a verbal spelling at position 7,530 and the separation of اثني عشر at 14,529. [All 46 occurrences of 186](data/sarraj-places.csv) have matching markers and followers. The selected run occupies occurrences 10–33. From marker through final follower the coordinates are 8,659–18,948 and 8,659–18,949 respectively. Their close textual agreement could reflect common ancestry.
* We counted all occurrences from the corresponding مقامه through the same فوق ان in [typed 35, pp. 219–252](https://www.datocms-assets.com/74307/1662926653-inba_typed_035.docx) and [typed 73, pp. 242–294](https://www.datocms-assets.com/74307/1662999338-inba_typed-bwc-073.doc). Both yield **25**. The latter prints 343 between 242 and 244. The script retains that entire page as [243, scan 125](https://www.datocms-assets.com/74307/1659041563-inba_v073.pdf#page=125). There are no qualifying markers on that page. We compare local wording, without imposing the reference edition’s paragraph breaks on other works.
* [Every pair in the stretch](data/sarraj.csv), including three further differences. In slot 3, the separate object particle را is joined in one typed volume. Written spacing is an uncertain guide here ([35](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=114), [73](https://www.datocms-assets.com/74307/1659041563-inba_v073.pdf#page=126)). At 9 an Arabic quotation gives two typed spellings for the end of النسمة, with the same value and follower لو ([35](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=122), [73](https://www.datocms-assets.com/74307/1659041563-inba_v073.pdf#page=138)). At 19 both typed files lack a linking mark on رتبه ([35](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=128), [73](https://www.datocms-assets.com/74307/1659041563-inba_v073.pdf#page=149)). These displayed readings preserve the project’s distinctions. The photographs were checked at these six sites, not at all 46.
* Across all BH representatives the mark occurs in **19,411 tokens**. Giving it value zero retains the same first sixteen positions in 2,842 of 3,014 openings and the same full 24 in 2,796. It loses 218 full windows and gains 296. All five leaders retain their openings. Sarráj alone changes its extension. [Whole collection](data/marks.csv) · [Leaders](data/marks-leaders.csv) · [Rules written after noticing the variant](marks-plan.md)

## Repeat

After the [replay and mark check](README.md#reproducing-the-study), use the [official DOCX](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583992792/583992792.docx) and the linked typed files. Convert 73 from DOC to DOCX as in the [volume comparison](../witness-additions/README.md). The program checks the extracted paragraph content of both typed witnesses. Changes in conversion can matter. Positions in the two typed companions are relative to the indicated page ranges, after stripping page labels. Blocks for the reference file are DOCX paragraph numbers, including empty paragraphs.

```sh
python3 -B sarraj.py "$RAW" "$OFFICIAL_DOCX" "$TYPED_35_DOCX" "$TYPED_73_DOCX" "$NEW"
```
