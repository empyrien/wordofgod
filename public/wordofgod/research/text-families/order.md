# Reading the two scans of INBA 3 in order

[Page concordance for the entire work](folios.csv) · [Afnan Library originals](https://afnanlibrary.org/qayyum-al-asma/) · [What the restored order let us compare](endings.md)

A search for a word in the Báb’s *Qayyúmu’l-Asmá’* ran into a jump from chapter 4 to chapter 18 and back to 5. The missing passage is in the original download, after the colophon. The matching page in the rescan is in its expected place.

## Guide for readers

All image numbers count from one, including preliminary leaves. For each page numbered 3–234 the table gives a preferred image in each PDF, an alternate if present, and the first and last **matched** word and paragraph positions within BB00002. A match can start inside a word. A page boundary may split a paragraph. Positions locate passages and should not be used as verbatim transcriptions.

| Logical page | Standard PDF | Rescan PDF | Check |
| --- | --- | --- | --- |
| 4 and 6 | 8 and 10, also 244 and 245 | 5 and 7 | The final copies help where contrast is poor |
| 10 | [239](https://afnanlibrary.org/d/inba_v003/?page=239) | [11](https://afnanlibrary.org/d/inba_v003-rescan-compressed/?page=11) | Image 14 of the standard file repeats 34 |
| 14, 16, 18 | 241, 242, 243 | 15, 17, 19 | Standard images 18, 20, 22 repeat 38, 40, 42 |
| 30 and 31 | 34 and 35 | 32 and 31 | Rescan puts 31 before 30 |
| 32 | 36, also 240 | 33 | Both standard images begin بأمرنا فاتبعوا |
| 56–61 | 62–67 | 57–62 | A pair of pages comes early in the standard scan |
| 62–63 | 60–61 | 63–64 | Read these after standard image 67 |
| All others | Add four | Add one | Use the numbers on the pages to distinguish the two files |

The standard file's pages numbered 235–241 supply the text of 10, 32, 14, 16, 18, 4 and 6 respectively. The number at the top of a photographed page does not by itself identify the passage. There is no evidence here of missing chapters in the work itself.

## Which predictions failed?

The [first prediction](page-plan.md) posited an exchange with a page near image 35. Images 33 and 35 framed the predicted passage exactly, but 34 was a second copy of the same material as 14. The [next check](scan-plan.md) predicted the passage absent from the standard file. Matching it to 239 disproved that as well. The passage there begins with أخذنا على الحق شديدا, includes the fourth and fifth chapters, and ends near the start of ¶77 as expected.

The [six proposed +20 pairs](repair-plan.md) gave four matches. Images 8 and 10 have extra copies at the end, but they do not duplicate 28 and 30. The three predicted exceptions differed. Among all 219 forward offsets of 20 only the four listed above met the second-pass image rule. The photographed words in the paired areas confirm the matches. Evidence that someone supplied additional copies at the end precludes a claim of priority for noticing the underlying problem.

## Verification and reproduction

- [First pass](scans.py) and [image pairs](scans.csv). Render at 1,580 pixels on the long side with Poppler 26.11. Use up to 850 SIFT features, a nearest-neighbor distance ratio below .77 and a common similarity transformation with five-pixel tolerance. Require ten distinct points spanning at least 32% of the smaller relative height coverage and horizontal extent at least 13% of image height in each. Search nearby pages, one distant control per page and then the entire opposite set for unassigned images. There were 223 accepted pairings among 14,934 comparisons. None of the 239 distant controls matched. Image 14 matched 34 and no other standard body page among 237 alternatives.
- [Second pass](repair.py) and [rechecks](repair.csv). Increase the target to 2,200 features. Nine more standard images passed directly. Four could be linked via verified duplicates. Images 8, 10 and 238 still failed the span requirement with 65, 87 and 271 matching points respectively. They were checked visually, including the distinctive triangular end of the text at 238. The table labels these three primary pages as reviewed. Front matter is excluded.
- [Alignment](folios.py). Use the separate typed file and the pinned BB00002. After normalization and removal of spaces, look for exact sequences of 23 letters unique in both texts. Take the longest subsequence in which those starting positions keep increasing in both. All 232 pages had anchors, 306,103 in order out of 306,667. At 35 letters all pages still had anchors and 227 first-paragraph locations stayed the same. These overlap extensively. They measure coverage, with no associated significance test. The text and image comparisons serve different purposes. We did not transcribe every line of the images.

Download the [standard PDF](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf), [rescan](https://www.datocms-assets.com/74307/1729679603-inba_v003-rescan-compressed.pdf) and [typed file](https://www.datocms-assets.com/74307/1662988390-inba-typed-bwc-003.doc) as vol3.pdf, rescan3.pdf and type3.doc. In this directory with NumPy 1.26.4 and opencv-python-headless 4.10.0.84 run the following. The text conversion used the macOS textutil command. Other conversions should preserve the ص page markers. Set COLLECTION to the pinned PI_browser/data/collection directory.

```sh
mkdir -p frames
pdftoppm -scale-to 1580 -gray -f 7 -l 245 vol3.pdf frames/a
pdftoppm -scale-to 1580 -gray -f 1 -l 235 rescan3.pdf frames/b
textutil -convert txt -stdout type3.doc > type3.txt
python3 scans.py frames
python3 repair.py frames
python3 folios.py "$COLLECTION" type3.txt
python3 readings.py "$COLLECTION" type3.txt
```

[Source checksums](sources.csv) identify the files checked. No manuscript images are bundled. The second scan and typescript document the same textual source and do not constitute two independent copies.
