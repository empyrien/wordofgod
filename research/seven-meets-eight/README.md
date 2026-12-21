# Four runs in nineteen figures

[Interactive table](figures.html) · [Photographs and disagreements](witnesses.md) · [All comparisons and arithmetic](arithmetic.md) · [The letter to Quddús](quddus.md)

**The printed table contains just four runs in which the same number appears in three consecutive figures. They start at 1, 2, 4 and 8.** The same starts appear when we cover the numerals and instead add up the letters of the names in the two digital texts. The starts double. The repeated totals themselves do not.

![The four three-row runs, with their words and the arithmetic of the final one](four-runs.svg)

The Báb’s [table in the *Panj Sha’n*](https://oceanoflights.org/bab-japa-11-16-fa/) has nineteen figures and eleven positions or lines within each. In the manuscript, the figures are rows. To reproduce the count, write down the set of numbers in each row. Find what rows 1, 2 and 3 share. Advance to 2, 3 and 4. Continue up to 17, 18 and 19. Keep every number you find. No choice of reading direction or path within a row is required.

## What interested us

The illustration shows three different things.

1. **Multiplication accounts for the first three runs.** [Bahá’u’lláh describes](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=28&lang=original) forming the later figures from the first. Each of these runs has a middle position on line six, whose base is 48. Extending that rule to the eighth figure would need two bases the table does not have.
2. **The fourth run is different.** The outer two products give 320. In the middle, 9 × 36 gives 324. Yet the written number is **320**, and the written word قيدور also gives **100 + 10 + 4 + 6 + 200 = 320**. A [previously observed difference](../machine/stock.md) of four along this line explains the equality. It is the single smallest change to one product that could complete any three-row run here. [See why](arithmetic.md).
3. **The names vary.** A single total can unite different words. In the last run مرعي is followed twice by قيدور. These three readings have good support on [Princeton 2, f.58v](https://iiif-cloud.princeton.edu/iiif/2/31%2Fda%2Fcc%2F31dacc94b6fd47818de129c01d9a87ba%2Fintermediate_file/full/full/0/default.jpg) and [p. 433](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj436.jpg). For two of the earlier positions, both Princeton copies appear to disagree with the digital wording. Trying those two alternatives breaks the first two runs **on letters alone**. The exact fourfold pattern is firmer for the published table than for the manuscript tradition.

## Could the rest of the table recover the missing four?

We removed all twelve cells in the diagram from the evidence of repeated names. We kept the eleven starting values. Other identical names still force the adjustment of −4 in all thirteen best fits of the previously used model. They leave open **when** it begins. Only five of those fits recover exactly the four runs. Two additional checks, the [older inheritance amounts](../machine/fifth.md) and the reading **284** at 8.5, narrow the thirteen to three. All three give 320 at 9.5. With the entire first ten figures removed, even −4 is no longer forced. [All six comparisons](arithmetic.md#cover-the-twelve-cells)

The original question was [why 224 occurs twice](https://github.com/empyrien/wordofgod/blob/ccd6d378220390959c1d4675f2477ff0c0195787/research/seven-meets-eight/plan.md). It is the one shared value at the boundary between figures 7 and 8. Both 7 × 32 and 8 × 28 give 224. We confirmed the same number in a [letter to Quddús](quddus.md), with no direction to use this table. Examining the other boundaries exposed the four runs.

**Assessment.** A reproducible property of a known table. The fourth run is a useful way to see the effect of a small, sustained change in the numbers. We have no basis to assign a probability of intention, establish priority, or claim a further sentence. No fifth run begins at 16. The [Báb’s next words](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1528&lang=original) turn to the relation between a book and its letters, opening formula and point. [Bahá’u’lláh’s explanation](../constraints/commentary.md) acknowledges excesses and shortfalls and cautions against unwarranted inferences. Neither passage known to us specifies this progression as a rule.

## Check it locally

[Input instructions](../the-four-birds/reproduction.md) · [Names and numerals](cells.csv) · [Twelve positions](doubling-cells.csv) · [Repetition evidence](fifth-line.csv) · [Matched tests](verify.py)

With Python 3.12 and the [inventory collection](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1509&lang=original) at revision `c6ce6b98de1e26023a5470980303ed132289d5c9`, from this folder run

```sh
python3 -B verify.py /path/to/PI_browser/data/collection
```

This checks the 18 generated data files in a temporary directory and the embedded guide data. It uses the previously preserved [interleaved table](../abjad-weights/table.json), [name results](../abjad-weights/name-results.json) and [repeated-name comparison](../machine/stock-links.json). See [the spelling rules](../abjad-weights/name-protocol.md). We remove a vocative from the first row, keep the last two-part expression together and leave six missing inventory cells empty. Written digits and name values are never forced to agree.

Save [figures.html](figures.html) and open it in a browser. It works offline. Try **Products**, then **Adjust line 5**. In **Letter sums**, switch on the two manuscript variants. To run the optional browser tests with Playwright and its Chromium installed (or CHROMIUM_BIN set to a compatible local executable), use `node check-viewer.cjs`. The browser checks four widths, the 209 displayed cells, the two variant words, the missing six, keyboard navigation and all 73 offsets with and without the change on line 7.
