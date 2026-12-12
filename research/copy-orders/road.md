# A night remembered in six years

The starting clue was a place named by the letter Ṣād in [IV.7, ¶¶1209–1211](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1209&lang=original). Look at the [Princeton opening, image 164](https://iiif-cloud.princeton.edu/iiif/2/90%2F95%2Feb%2F9095eb3a0f6d40eca35b58d0867412c0%2Fintermediate_file/full/full/0/default.jpg) and the [right page of image 165](https://iiif-cloud.princeton.edu/iiif/2/db%2F87%2F4d%2Fdb874d7f84db44139c3d1d86bcd1efbe%2Fintermediate_file/full/full/0/default.jpg), especially lines 6 and 9–14. Compare the opening at [A 352, left](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA352.jpg), then [A 354](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA354.jpg) and [355, right, first five lines](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA355.jpg). The sequence of the place and two mountains, the count by wāw and the closing two and one are visible across the copies. These are witnesses to the wording of the recollection. Neither provides an independent calendar.

[Saiedi, pp. 171–172](https://chupin.ru/library/NaderSaiedi/Gate_of_the_Heart.pdf#page=176) already proposed 10 Muḥarram 1266 for the last occasion. A reader using the histories without the Book of Names or Saiedi reconstructed the following locations given the proposed recurrence. That checks the feasibility of the hypothesis. It cannot establish that unique date or the identities of companions on a particular night.

| Year on that interpretation | Historical constraint |
| --- | --- |
| 1261 | Medina is plausible. [MacEoin, pp. 48–50 and note 185](https://bahai-library.com/pdf/m/maceoin_sources_babi_history_proofed.pdf#page=60) discusses the pilgrimage chronology. [Nabíl](https://reference.bahai.org/en/t/nz/DB/db-26.html) places Quddús and an attendant on the journey. |
| 1262 | A return to Shíráz fits [Nabíl, pp. 151–154](https://reference.bahai.org/en/t/nz/DB/db-27.html). The uncle’s presence on the journey home does not establish who was present on this night. See also [the discussion of the residence](https://hurqalya.ucmerced.edu/node/422/). |
| 1263 | The land of Ṣād fits Isfahan and the period of seclusion described by [Nabíl, pp. 208–215](https://reference.bahai.org/en/t/nz/DB/db-29.html). Access to the residence differs from presence at a commemoration. |
| 1264 | The first mountain fits Máh-Kú. [Nabíl, pp. 245–246 and 257–258](https://reference.bahai.org/en/t/nz/DB/db-32.html) discusses who could stay. The wording in IV.7 includes the slope and a count by wāw, six. A rule permitting two to remain overnight gives a different denominator. |
| 1265–1266 | Hāʾ and wāw, five and six, fall after the [transfer to Chihríq](https://www.iranicaonline.org/articles/babism-index/babism-i-the-babi-movement/). We have no dated list verifying the two and one for those particular nights. |

The equivalences for the mountains have [published precedent](https://file.bahai.media/archive/d/de/20180901025537%21Baha%27i_News_451.pdf#page=12). Compare the [Persian forms](https://bahai-library.com/bahailib/67.pdf#page=157). Counting Persian ch as jīm, باسط and ماهکو give 72, شديد and چهریق give 318. The spellings ماکو and چیریق give 67 and 323. The difference of five goes in opposite directions. No freedom to switch spellings should be assumed for a prediction.

## Reproduction

Use the public [PI Browser](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9) collection at the [pinned revision](../partial-inventory/snapshot.json). The scripts validate the input archives and compare their output byte for byte with the stored results. Use Python 3.9 and NumPy 1.26.4 as tested. The [Quranic Arabic Corpus](https://corpus.quran.com/), morphology version 0.4, copyright 2011 Kais Dukes, is the source of verse and root positions. Use an unmodified [0.4 file](https://raw.githubusercontent.com/bnjasim/quranic-corpus/master/quranic-corpus-morphology-0.4.txt) including the original line endings. Its SHA-256 is checked in the script. No corpus text file or manuscript is bundled.

```sh
collection=../PI_browser/data/collection
study=research/copy-orders
python3 "$study/orders.py" "$collection"
python3 "$study/lengths.py" "$collection"
python3 "$study/roots.py" "$collection" /path/to/quranic-corpus-morphology-0.4.txt
python3 "$study/context_check.py" "$collection"
```

- [orders.py](orders.py) uses [the earlier 44 components](../blind/predict.py) and [the screened original loader](../attestations/quotations.py). In [orders.json](orders.json) each address has ID, paragraph, normalized character position, matched text, value and candidates for the first word without article, then the proposed value and candidates using the whole instruction. Copying rows have the delivery, preservation and pair flags following the paragraph. Pair rows have the writing, delivery and preservation flags. Flags use literal substring patterns within a paragraph.
- [lengths.py](lengths.py) gives [heading paragraph, unit, gate, cumulative letters, words and elapsed ideal gates, then the three page estimates](lengths.json).
- [roots.py](roots.py) gives the [complete table and scores](roots.json). Rows for each match give unit, gate, endpoint (0 adjacent, 1 same verse, 2 triple), roots and all chapter, verse and word locations. Null ranks include ties and add one to numerator and denominator. Whole-unit reversals are exhaustive.
- [context_check.py](context_check.py) lists [all hits](contexts.json) by phrase. Locations give inventory ID, paragraph, normalized character offset and the current heading in BB00003 if present. Matches may cross paragraph boundaries inside a gate. In the other books each record is a single search unit. The alternate spelling screen is exploratory.
- [Witness list](witnesses.csv) gives checksums of the photographs or entire source PDFs. The narrative and image comparisons are manual. Dates, unique identities, and genealogical independence of copies are not outputs of the scripts.
