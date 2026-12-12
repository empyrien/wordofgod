# Reproduction and evidence boundaries

Use the pinned [PI_browser snapshot](../partial-inventory/snapshot.json) and [Qurʾān 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json). From the project root with Python 3.9 or later, run the following. The first two commands compare their outputs with the saved JSON. Only an explicit --write regenerates them. The last command prints the alternative scores for a previously investigated table.

```
python3 research/friday-counts/counts.py quran.json --collection ../PI_browser/data/collection
python3 research/friday-counts/align.py ../PI_browser/data/collection quran.json
python3 research/friday-counts/replicate.py
```

- [counts.py](counts.py) uses the [quotation tokenizer](../quotation-windows/windows.py) and checks the Qurʾān file hash. It joins isolated conjunctions, removes short-vowel signs and miniature letters, folds alif variants and ى, and retains written full-size letters. No extra letter is supplied for shadda. The main table counts ة as 5, independent ء as 1, ئ as 10 and ؤ as 6. Alternatives count all three hamza forms as one or as zero after normalization. [All calculations](values.json).
- [transfer.py](transfer.py) retains paragraph breaks. Digit strings are taken directly from the original. A number in prose, page number and editorial gloss have the same status until verified against an image. The 20-token windows and chapter total checks are separate. The order scores use the [related-text groups](../text-families/README.md), inventory number, paragraph and token in that order. Six endings tie for the most common pair. Lexical order resolves that tie. [Scored cases](transfer.json).
- [align.py](align.py) checks the manually identified Qurʾānic positions and subsequent pronouns against the text. References in the alignment are one-based. The paragraph 33 substitution is local to the comparison. It changes no data. The alignment records identification of the passage, without certifying a word-for-word quotation. The list of references was entered after reading the source. [Rows and extra spellings](align.json).
- [Source locations and fingerprints](witnesses.csv). For the optional ʿArafa text check, save just the five public HTML pages under the filenames starting iq and old. Append --pages followed by that directory to the align.py command. HTML wrappers and checksums can change. The two pages from the Tehran edition give 19 + 14 exact declarations. The other edition gives 6 + 14 + 10, with three repairs checked separately. The comparison keeps the left-hand anchor for the composite span Q 23.116 to 28.70. This convention counts one shared formula. Review both sides of the join on the page. Catalogue records and scans may have common sources. No complete manuscript or prayer has been copied into the project.

## A replication that must not be scored as new

The passage on eleven lines immediately before the two sermons in the [Seven Proofs](https://oceanoflights.org/file/Bab-BKW-05-1.pdf#page=29) led back to [Bahá’u’lláh’s explanation](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original). After recording [the calculation](eleven.md), a check of the register identified the [existing study of this table](../fourteen/table.md) and [earlier analysis of the explanation](../constraints/commentary.md). The proposed blind status is withdrawn. The seven inner values, their 662 checksum and the entire table had already been examined. No names from that table are reserved.

The [new implementation](replicate.py) gives the same eleven values, including the decrease from 40 to 36. Exactly 178 limits from 2,022 to 2,199 produce them. It compares with [the earlier cell readings](../fourteen/table.json), whose orientation calls each of the nineteen figures a row. That interchanges the labels in the exploratory plan. None of the controls is a new test sample.

| Rule | Printed numeral matched, of 209 | Value of name matched | Both |
| --- | ---: | ---: | ---: |
| Deduct eleven in last position | 132 | 118 | 108 |
| Plain products | 133 | 119 | 109 |
| Add one per step | 10 | 11 | 10 |
| Successively multiply by the next ordinal | 20 | 21 | 19 |
| Cap at 2,041 | 132 | 118 | 108 |
| Use 2,001 when constructing the bases | 115 | 101 | 92 |
| Count matching integers, without digit sums | 31 | 25 | 23 |

The forecast of a deduction in the written grid fails. The printed final entry **هو المستغيث** contains the missing eleven. The other differences include a known persistent excess of twenty starting at the seventh figure. A fully specified calculation can still fail to predict particular words. The Báb’s precise title for the work and the history of this version merit further study. [Lambden’s bibliography](https://hurqalya.ucmerced.edu/node/422/) discusses overlapping titles. Do not identify the nineteen separately addressed letters with the treatise simply by title.

## Connections with the earlier investigation

[Saiedi, Gate of the Heart, pp. 171–172](https://chupin.ru/library/NaderSaiedi/Gate_of_the_Heart.pdf#page=176) discusses the five stages in the Friday text and proposes a date around 10 Muḥarram 1266 for a separate recollection in the Book of Names. We located the latter in [BB00003 ¶¶1209–1211](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1209&lang=original), following the [IV.7 heading at ¶1203](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1203&lang=original). The account includes the last name, the Most High, the land of Ṣād, and years marked with hāʾ and wāw. The date depends on an interpretation of the night being commemorated. It cannot be transferred to III.11 or XV.12.

For [al-ʿAdīla](../one-and-he/stages.md), a [catalogue notice p. 130](https://bibliography.mk.iq/files/e3bead8609caed55.pdf#page=131) dates a commentary by ʿAlī b. Khudāwardī al-Tabrīzī to 1246 AH. [Al-Dharīʿa XIII, pp. 257–258](https://download.almohsinlibrary.com/OBooks/OB1673.pdf#page=136) also reports earlier commentary material. Neither catalogue establishes the wording of the prayer. A [modern discussion](https://nosos.net/دعاء-العَدِيلة-مناقشةٌ-في-النصّ-وال/) includes a longer form with a gathering after resurrection. Seek dated copies of the text itself before settling the eleven.

## What remains testable

The strongest direct check is another copy of the tenfold instructions. The inventory identifies Cambridge Browne F.14 ff. 5v–21v and Paris, BnF 6518, starting at 307v. The [Gallica entry](https://gallica.bnf.fr/ark:/12148/btv1b100304611/f311.image) was inaccessible through the manifest request. Check the catalogue shelfmark and actual foliation before counting. Record the reading at Q 20.8 before resolving any other gap. A second copy with the extra instruction would favor the adjacent-pair explanation. A copy without it would still need a check of its relationship to the manuscript shown here. The origin of the 34 in the Friday letter is a separate question. No unambiguous case of new wording or hidden guidance has emerged.
