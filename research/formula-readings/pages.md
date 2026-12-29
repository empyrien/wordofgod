# Comparing the spacing of Tablet openings

**Page lengths alone can give a strikingly wrong answer.** After we hid every work's name, two pairs of volumes passed the stricter test. In one, 194 of 202 identified positions agreed. In the other, **zero of 59** agreed. In both books in that second pair the long Tablets tend to come first. Sorting unrelated works by length can make two books resemble each other.

The strongest use of the method so far has been to tell us **where to compare actual handwriting**. That comparison located a [longer reading of eleven Arabic words](readers.md) and led to a [prayer located from a 74-letter introduction](prompts.md). Both readings were already in other sources.

## What the reader was allowed to see

For 39 volumes of Bahá’u’lláh’s Writings use the [index of openings](../tablet-order/sequence.md). Take differences in page numbers from one opening to the next, including zeroes and openings without a title. Keep the positions, withhold the identities and compare the 741 possible pairs. No movement of individual Tablets or adjustment of scale is permitted. The [first rule](page-plan.md) used each gap on its own. It retained no pair after comparison with the best alignment anywhere in each of two sets of 999 shuffled collections. Short gaps often coincide by chance. The highest scoring pair had an average of over half a point per comparison even if its gaps were chosen at random.

We then [changed the measurement](page-three-plan.md) to the distance from each opening to the **fourth** opening, moving along one position each time. Rounding at the intermediate pages cancels. The two tests mix pairs of consecutive gaps either across a volume or locally within groups of twenty, then repeat the whole search. The local test better preserves changes in length along a volume. Both must reach .005. The author of the analysis had seen these volumes before. Names were withheld from the matching program and the proposed runs were saved before comparing them to the names.

| Volumes | Proposed positions | Same ID | Different ID | Blank on at least one side | Longest correct run | Whole-volume / local tails |
|---|---:|---:|---:|---:|---:|---|
| 15, 26 | 214 | 194 | 8 | 12 | 38 | .001 / .001 |
| 34, 48 | 62 | 0 | 59 | 3 | 0 | .001 / .001 |
| 36, 71 | 25 | 20 | 5 | 0 | 20 | .001 / .258 |
| 19, 32 | 131 | 99 | 17 | 15 | 30 | .429 / 1.000 |

The first two are the only passing pairs. The last two are known comparison pairs included to show what the test misses. The [Afnan Library’s description of 71](https://afnanlibrary.org/inba-volume-71/) already relates pages 155–334 to the beginning of volume 36. Its [description of 32](https://afnanlibrary.org/inba-volume-32/) also relates that volume to the first part of 19. These are working leads for checking the extent of agreement. They are not new findings of kinship.

[Single gaps](data/page-spans.csv) · [Spans of three](data/page-three-spans.csv) · [Identity check](data/page-verified.csv) · [Every paired position](data/page-detail.csv) · [Word counts](data/page-counts.csv)

## What happens where the fit breaks?

* **34 and 48.** [Within the proposed runs](data/page-taper.csv) the rank correlations of word count with position were −.975 and −.982. Average lengths in the first versus last twelve positions were 1,048 versus 317 and 630 versus 146. The controls move pairs of neighbours and can disturb a steady descent even within twenty positions. This provides a concrete explanation for the false match. A very small tail area under these controls cannot establish shared content.
* **15 and 26.** The index locates [BH02388](https://portlandiator.github.io/PI_browser/?id=BH02388&lang=original) at p. 177 of 15. We [predicted different places in the sequence](page-shift-plan.md). That was wrong. Compare [15, p. 187, left](https://www.datocms-assets.com/74307/1659043742-inba_v015.pdf#page=95) with [26, p. 187](https://www.datocms-assets.com/74307/1659038242-inba_v026.pdf#page=93). Both have تلک آیات القدس after BH05778. The whole-text match to the typed versions spans pp. 187–188 at 99.0% and 98.5%. This placement explains the first six disagreements. The last two are the [already checked reversal of BH03851 and BH10227](../alignments/geometry.md). The recorded scores above have been left intact. Volume 51 also has BH02388, without the complete neighbourhood.
* **36 and 71.** After twenty matches, the index in 71 gives an extra work. We predicted that 36 would lack it. This was also wrong. Read [36, p. 61, about line 13 and the next page](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=62) with [71, p. 220, about line 16 and the next page](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=223). Both pass from the end of BH01726 to a Persian commencement with حمد محبوب لن يعرفي, a closing salutation, an address to Siyyid Ja‘far, then هذا لوح نزل بالحق (BH01824). A masked reading by Claude Code also localized those transitions. The overlines in the first hand occur over Arabic within Persian. We saw no clear sign that the passage was cancelled. The 806 folded letters of [BH04009](https://portlandiator.github.io/PI_browser/?id=BH04009&lang=original) scored 97.4% in 71 and just 78.5% in 36. The difficult beginning matters. The inventory at the checked revision lists only 71. This is a proposed additional reference in a related manuscript.

## Six further checks

After those failures we fixed [six locations and expectations](page-hidden-plan.md). Each mechanical comparison uses the complete inventory text against the closest substring of the typed pages, with the same number of points lost per letter inserted, omitted or replaced. A candidate had to reach 80% of the query length after deductions. We keep the hand and the typed score separate.

| Work | Proposed location | Expected | Score | What the pages show |
|---|---|---|---:|---|
| BH01447 | [32, pp. 27–31](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=17) | Present | 81.6% | Present from p. 28. This project had [already encountered it](../alignments/refrains.md). |
| BH09524 | [32, pp. 53–55](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=30) | Present | 78.4% | Present on p. 54, with [additional words](readers.md). |
| BH09338 | [32, pp. 166–169](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=87) | Present | 88.8% | Present at p. 168. |
| BH09863 | [32, pp. 175–177](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=91) | Present | 31.7% | A different prayer. Even the cited [source in 19](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=100) has that different text. [Identify it](prompts.md). |
| BH01410 | [36, pp. 157–159](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=160) | Absent | 28.9% | The Persian ending of BH01531 goes to the next address. Compare [71, p. 330](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=333). |
| BH08903 | Same interval | Absent | 28.9% | The second prayer in [71, p. 332](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=335) is also absent before BH01904 in 36. |

**Four of six** matched the mechanical expectations. Reading the pages supports **five of six**, including both expected absences. The differences near the end of the corresponding runs matter when using the catalogue description. These are related locations selected for their disagreements, with some prior knowledge. There is no population accuracy estimate here. The full search recovers BH09863 in 27, 51 and 84.

[All sixteen local comparisons](data/page-targets.csv) · [Checks in 53 transcribed volumes](data/page-whole.csv) · [Source inventory at the checked revision](https://github.com/portlandiator/PI_browser/tree/3d000ce1471d5a85b8904fcece5e9aa2d7994618)

## Replay

Use Python 3.12, NumPy and a C++17 compiler. The first three runs use only the repository. For the rest, set `RAW` to the prepared inventory including catalog.csv and `PREP` to the 53-volume prep folder from the [witness study](../witness-additions/README.md). Use a private output folder. The manifest must still point to the local DOCX files. No scans, full texts or model credentials are needed in the repository.

```sh
D=research/formula-readings
BIN=$(mktemp -d)
OUT=$(mktemp -d)
c++ -std=c++17 -O3 "$D/page_null.cpp" -o "$BIN/page_null"
c++ -std=c++17 -O3 "$D/page_seek.cpp" -o "$BIN/page_seek"
python3 -B "$D/page_gaps.py" "$BIN/page_null" "$OUT"
python3 -B "$D/page_gaps.py" "$BIN/page_null" "$OUT" 3
python3 -B "$D/page_ids.py" "$OUT"
python3 -B "$D/page_words.py" "$RAW" "$PREP" "$BIN/page_seek" "$OUT"
```
