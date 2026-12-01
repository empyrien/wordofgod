# Reading the geometry of the Báb’s Star Tablet

**The region predicts the word to look for.** Place the manuscript upright and compare the Báb’s sparsely written prayer-for-protection pentacle with the dense Star Tablet in the British Library. Aqiqi and Lawson identify the same six names in the same six chambers. The name Muḥammad occupies the interior pentagon in both. Fáṭimah and ʿAlí occur in the left and right arms. The prayer in its authorized English edition appears as continuous prose, with a note about its pentacle form. Its chamber arrangement and six name labels can be recovered from the facsimile. [British Library catalogue, Or 6887](https://searcharchives.bl.uk/catalog/032-003946251) · [Prayer manuscript scan](https://bahai-library.com/bab_prayer_protection_pentacle) · [Photographic comparison, pp. 16–17](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf#page=16) · [Authorized English prayer and note](https://reference.bahai.org/en/t/c/BP/bp-112.html)

| Chamber, viewed upright | Name | Written name used for scoring | Eastern abjad sum | Name positions marked on the dense tablet |
|---|---|---|---:|---:|
| Head | Alláh | الله | 66 | 2 |
| Central pentagon | Muḥammad | محمد | 92 | 3 |
| Left arm | Fáṭimah | فاطمة | 135 | 3 |
| Right arm | ʿAlí | علي | 110 | 3 |
| Lower left | Ḥusayn | حسين | 128 | 4 |
| Lower right | Ḥasan | حسن | 118 | 4 |

The six marked counts total **19**. These are the authors’ designated name positions. Ordinary occurrences of the word for God in the running prayer are a different count. We independently counted the gold marker locations on their published plate, giving 2, 3, 3, 3, 4 and 4. Their identifications of the words beneath those markers supply the readings. The second witness was identified by the published scholars in their comparison, so 6/6 corresponding chambers is an observed agreement between two selected objects. It does not estimate how often the arrangement recurs in other pentacles. [Annotated manuscript, p. 17](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf#page=17)

![Schematic of six chambers and five strokes](chambers.svg)

**A mirror test gives a positive and a negative result.** A five-pointed star has no diametrically opposite pair of outer tips. Reflection in the vertical axis yields two natural pairs. The frequencies of designated names match across both pairs (3 and 3, then 4 and 4). The abjad values of those names differ across both pairs (135 against 110, then 128 against 118). In the second pair the extra written yāʾ in Ḥusayn accounts for all ten points. This is a descriptive check made after examining the reported arrangement. It applies to the written labels, with tāʾ marbūṭa scored as 5, and gives no result about all the words filling each chamber.

**A refrain traces the five long strokes.** Starting from the head and following the drawn pentagram to lower left, right arm, left arm, lower right, and back to the head, Aqiqi and Lawson give 20, 17, 12, 19 and 27 occurrences of a refrain about divine sovereignty. The five numbers sum to 95, or five nineteens. Only one stroke has exactly 19 repetitions. The mirrored strokes differ (20 and 27, then 17 and 19). [Published frame count and Arabic refrain, p. 4](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf#page=4)

**Direct check on the unmarked photograph.** We tested the published count for the near-horizontal stroke because the source photograph permits inspection without rotation. We used the repeated final word, *al-ẓahhār* (الظهّار), as the counting marker. Reading along that written stroke and splitting the photograph into three consecutive strips, we found 4, 4 and 4 markers. The other four stroke counts in this report come from the published reading. This inspection confirms the count of 12 for one stroke. It provides no independent paleographic count of 95 for the full frame. [Unannotated photograph, p. 2](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf#page=2) · [British Library photograph](https://commons.wikimedia.org/wiki/File:Bab-Star-Tablet-Haykal.jpg) · [Momen’s British Library discussion](https://bahai-library.com/momen_star_tablet_bab)

[Examine the horizontal stroke on the published, unannotated photograph (plate 1, PDF p. 2).](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf#page=2)

### Reproducing the inspection

Download [Aqiqi and Lawson’s PDF](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf), then run `python3 check_star.py FILE.pdf --image horizontal-stroke.png` using pypdf and Pillow 10.1 or later. The script checks the file hash. It extracts the 1655 × 2475 pixel photograph on PDF page 2. The annotated horizontal strip uses manually identified word locations, with x-positions increasing from the viewer’s left. The numbering on our strip locates the words along the sheet. Arabic reads right to left. To recount blind, examine the same photograph before reading the overlaid markers.

For the chamber check, the script extracts the authors’ 451 × 665 pixel annotated image on PDF page 17. It counts four-connected gold-colored regions with at least five pixels, keeping the two clipped gold markers at the left edge. All five tested color thresholds produced the same 19 components and the same six chamber counts. Their centroids are in `chamber_marks.csv` in pixels from the image’s top-left corner. The table’s abjad sums are recalculated in the same script from the six written names.
