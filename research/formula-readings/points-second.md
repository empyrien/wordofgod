# What the dots actually show

**The printed page preserves the four counts. It does not mark four sets of vowels.** The [second line on p. 409 of the Báb’s *Panj Sha’n*](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj412.jpg) names the places and gives a field of dots beside each label. The dots for hundreds break onto three lines, in groups of 11, 11 and 5. There is no visible division into nine triplets. This distinction matters if the arrangement, rather than the count, is supposed to tell us which word to take next.

| Place, from right | Visible separate dots | Reading of the number | Cumulative sum |
|---|---:|---:|---:|
| Units | 9 | 9 | 9 |
| Tens | 18 | 18 | 27 |
| Hundreds | 27 | 27 | 54 |
| Thousands | 4 | 4 | **58** |

The image therefore supports the count in the [earlier reconstruction](../nine-subtotals/README.md#the-earlier-two-lines-and-the-square) and the explanation in [Bahá’u’lláh’s Persian, BH00132 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original). **محبوب** has the same value, 40 + 8 + 2 + 6 + 2. This is a check on a known reading.

## How secure is a count of such small marks?

The [plan](points-second-plan.md) recorded two hypotheses before this count. The labels were already visible. A separate Claude Code reader could count only the group of four with confidence by eye. The [program](point_count.py) treats a connected group of dark pixels as one mark. The four manually chosen rectangles include the spaces for points, excluding the labels. A stray pixel at (330, 510) in the units field connects to ink beyond its boundary at the reference cutoff. Exclude each group that extends outside its field. Use a grayscale value below the specified cutoff, and connect pixels by sides alone or by sides and corners.

* The four totals hold for both choices at every tested threshold from **140 to 220** in steps of ten. The [measurements](data/point-marks.csv) give the positions at 170. At 80, faint marks disappear and only 22 of the 27 hundreds are counted. The [full series](data/point-counts.csv) includes those failures. These are sensitivity checks on one reproduction.
* In the [Afnan facsimile, INBA 64, p. 88](https://www.datocms-assets.com/74307/1659042201-inba_v064.pdf#page=91), there is a break in the text with a marginal mark. No corresponding array is visible on the inspected scans 89–97. The [typed reconstruction](../abjad-weights/letter-table.md) cannot establish where a scribe placed the points.
* The [early Arabic text and its addition in the margin](https://www.datocms-assets.com/74307/1659043536-inba_v033.pdf#page=7) led to competing readings of the word for ranks or movements. A new reading of the rotated margin gives **مراتب**, with the low dot of the final bāʾ. A reader of the whole page instead proposed **حركات**. In the body alone another proposed **حرات**, uncertain. Keep the uncertainty in the body separate from the margin. The [printed excerpt](endpoints-print.md) skips this Arabic part but preserves the later Persian explanation.

## Could a different copy count 55?

We asked for five successive numbers from the second column of [Princeton, Third Series 3, f. 134v](https://iiif-cloud.princeton.edu/iiif/2/b0%2F7a%2F5f%2Fb07a5fb456b74fc3bb9407a06d9d1b19%2Fintermediate_file/full/full/0/default.jpg). A count of only one for the thousand would start **55, 110, 165, 220, 275**. The count with four starts **58, 116, 174, 232, 290**. Only one row is present. Two fresh Claude Code readings, one using a tighter detail, both give **58** and favor **محبوب**. They are readings of the same photograph. Earlier readers [disagreed about the name](../nine-subtotals/headings.md), and adjacent entries also present difficulties. The five-number test is **unavailable**. We found no warrant to substitute 55, to read vowel marks or to introduce a switch in reading direction.

To repeat the count on the linked image, use Python 3 with Pillow. The program verifies the file digest and pixel dimensions.

```sh
python3 -B point_count.py "$PANJ412_JPG" "$OUT"
```
