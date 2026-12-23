# How much text would the jump on p. 47 represent?

[What connects the catalogue records](tail.md) · [first plan](catchword-plan.md) · [second opening](inside-page-plan.md) · [check using known intervals](page-check-plan.md) · [localization plan](spacing-plan.md)

**It is not possible to infer a secure number of leaves from our word counts.** The local densities suggest about a dozen pages of writing, conditionally. Our calibration failed in two of three intervals of known length. Pages with omissions, different amounts of writing and long additions in the margins break this way of estimating a physical loss. No number here establishes what happened to a binding or to an earlier copy.

## Even the local run contains more than one short text

1. On [INBA 98, handwritten p. 45, lines 6–7](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=47) the argument ending **لا يخفى من احد** goes directly to **فاقسمك يا ايها الطالب**. I found no long addition in the margins to fill this interval. In [BB00045](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=43&lang=original) the intervening passage begins at ¶43 word 10, contains فورب السماء, and ends at ¶44 with بروح المناجات. I count 158 normalized words, 699 letters. The six preceding words in the long version are **اعظم من ان يصل بروح المناجات**. No exact احد there. A copying jump prompted by that ending is unsupported.
2. The outer and inner phrases occur in the expected order in [Princeton 2, f. 51r](https://iiif-cloud.princeton.edu/iiif/2/96%2F5f%2Fe7%2F965fe7894dd94cd19f088d2655be1492%2Fintermediate_file/full/full/0/default.jpg) and [Berlin 3655, image 206](https://content.staatsbibliothek-berlin.de/dc/1737970457-0206/full/full/0/default.jpg) to [207](https://content.staatsbibliothek-berlin.de/dc/1737970457-0207/full/full/0/default.jpg). My forecast for [the Ocean of Lights edition of 98, PDF p. 26](https://oceanoflights.org/file/Bab-INBA-098.pdf#page=26) was **wrong**. Its reading is long too. A modern text carrying the name of a manuscript can include material absent from the page.
3. A further divergence is visible at p. 45 line 14. There is little between the wording with ظن السوء and وانا ذا in the scan and very little in the PI. Compare the extra argument in [the printed pp. 22–23](https://oceanoflights.org/file/Bab-INBA-098.pdf#page=26), including the series of objections followed by **فقد ادّب الله عباده**, and the long continuation across [Princeton 2, next opening](https://iiif-cloud.princeton.edu/iiif/2/58%2F74%2F88%2F587488af76264e31ae1c7b3e702607de%2Fintermediate_file/full/full/0/default.jpg) and [Berlin, through image 210](https://content.staatsbibliothek-berlin.de/dc/1737970457-0210/full/full/0/default.jpg). The exact wording varies. This observation arose after reading the witnesses. It was not forecast. There is also a difference between **بما يعلمون** in the PI and what looks like **بما لا يعلمون** in 98. The small negative matters.
4. Near the end of 98 p. 47, the side note supplies words of the surrounding argument from ¶53, not a description of a missing folio. The body stops at وما أضاء. The new p. 48 has **احد من دون مولاه**. [Princeton 2, f. 52v](https://iiif-cloud.princeton.edu/iiif/2/2b%2Fc9%2Fa6%2F2bc9a67a42b74c55bd0f13b3b1faa292%2Fintermediate_file/full/full/0/default.jpg) and [Berlin 3655, f. 105r](https://content.staatsbibliothek-berlin.de/dc/1737970457-0213/full/full/0/default.jpg) instead continue the first work with **نهار** and a further ending. The right-hand source at BB00012 ¶40 has **مملوك احد احدا من دون مولاه**. I used both possible cuts in computing the extent. The irregular lower mark on p. 47 is a distinct [reading question](edges-plan.md).

An editor already noticed the larger discontinuity. [Foad Seddigh's account](https://irfancolloquia.org/pdf/lights20_seddigh_risaliy_jafariyyih.pdf#page=25) and the [edited volume](https://oceanoflights.org/file/Bab-INBA-098.pdf#page=28) matter here. Neither the discrepancy nor the subsequent repair should be presented as new.

## Prediction from nearby lines

Use only the 16 body lines per page in [the measurement log](trial/edges/lengths.csv). Exclude the side note on 47. Compare [all even counts 2–24](trial/edges/space.json), including 16. The commentary endings were counted separately, 451 letters in Princeton and 454 in Berlin. They are not two stretches to add together. In total the two cuts and two endings imply 10,738–10,744 letters.

| Measure | Minimum estimated pages | At mean density | Maximum | Even counts inside |
|---|---:|---:|---:|---|
| Words, as spaced in each respective source | 12.33 | 13.88 | 15.23 | 14 |
| Combine free-standing wāw | 11.13 | 12.53 | 13.74 | 12 |
| Separate written conjunctions in the sample, keep PI spacing | 10.68 | 12.41 | 13.34 | 12 |
| Letters | 11.90 | 12.57 | 13.63 | 12 |
| Letters excluding the heading from local density | 11.96 | 12.58 | 13.63 | 12 |

The letters per page were **864, 828, 788, 902, 898, 849** for pp. 45 to 50. The individual word divisions are judgments. The separated count changes only the divisions indicated in the line log. No score was gained by selecting a division after measuring the gap.

## How a known twelve pages fooled the estimate

Use the first line of the named pages, excluding the final line anchor from each count. The [page table](trial/pages/pages.csv) includes the 37 indexed starts, with the actual manuscript to consult alongside it. In particular at p. 83 the manuscript appears to begin **معاذ** where the indexed text has **معاله**. Following words fix the place. These are reconstructions against one catalogue transcription, not diplomatic copies of every line.

| First lines | Letters | Page estimate by letters | Permitted evens by letters | By written words | By joined words |
|---|---:|---:|---|---|---|
| 71 to 83 | 10,451 | 12.23 | 12 | 12, 14 | 12 |
| 83 to 95 | 13,293 | 15.55 | 16 | 16, 18 | 14, 16 |
| 95 to 107 | 11,141 | 13.03 | 14 | 14 | 12 |

The second prediction about *location* did better. Only 89 → 90 exceeded 1,353 indexed letters and none was below 394. No such crossing occurred in 95 → 107. I counted 16 main lines throughout. The other 35 intervals ranged from 769 to 1,010 letters. The exceptional 3,696 are principally associated with [a poem in the margins](margin-poem.md), not a line-count change. Incorporating the three observed twelve-page averages into the original letter-density range would now allow **10 or 12**, from about 9.69 to 13.63. Intervals are not confidence bounds.

## Another copy

[INBA 60](https://www.datocms-assets.com/74307/1659042283-inba_v060.pdf#page=59) provides a comparison. Its beginning runs from a heading on written p. 57 lines 3–5 into the text at line 6. The point corresponding approximately to the beginning of p. 48 is at p. 71 line 11. Allow within-line uncertainty as well as these choices of beginning. At 18 lines per page the lead-in spans about 14.22–14.50 pages in this copy. This does not include the first work's closing words.

| Twelve-page intervals in 98 | Corresponding positions in 60 | Separation in 60 | Implied gap in 98, including the earlier ending |
|---|---|---:|---:|
| 71–83 | 100.2 → 114.7 | 14.28 | 12.60 |
| 83–95 | 114.7 → 132.14 | 18.39 | 9.90 |
| 95–107 | 132.14 → 148.11 | 15.83 | 11.41 |

The mean ratio gives **11.30** (11.13–11.49 under line uncertainty), against a forecast above 12 but below 14. Pooling lengths gives 11.19. Both miss. None exceeds 16. The second copy helps locate the text but does not recover a precise number of lost pages. [Inputs and all interval calculations](trial/pages/page-check.json).

Run `python3 -B lengths.py COLLECTION NEW_FILE.json` and `python3 -B page_check.py COLLECTION NEW_FOLDER` in this folder with the public archives. The observed line lengths and selected anchors are inputs. The code reproduces the counts, not a human inspection of the photographs.
