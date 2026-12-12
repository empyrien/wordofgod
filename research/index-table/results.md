# Directions, search controls and replication

[The rules](directions.md) were fixed after locating a previously published example. The screen is descriptive. It cannot establish exhaustiveness, a frequency of concealment or an excess over chance. The scripts record false positives, ordinary syntactic order and the unmodified inventory. The later [chapter](neighbours.md), [circle](rings.md) and [physical division](harvard.md) checks each followed inspection of matches from the previous stage.

## What the search returned

| Filter | BB | BH |
| --- | ---: | ---: |
| Available original documents with a catalogue source | 651 | 11,661 |
| Directions near a book or with an immediate marker | 1,443 | 2,461 |
| Immediate marker plus Qurʾān or Furqān within twelve words | 7 | 1 |
| Matching Qurʾān anchor lengths, including overlaps | 420 | 76 |
| Exact index parallels of 50 or more letters, index itself withheld | 47 | 0 |
| Naṣr or Naẓar with Allāh near a family or naming term | 11 | 43 |

The 3,904 retained sites are in 1,406 records. Among them are 310 with a direct marker. Of the eight narrow matches, BB00002 ¶1416 has a reference to the Remembrance and the book. BB00003 ¶959 introduces a verse. BB00005 ¶¶1074 and 1508 concern the order of terms in prayers and the number of letters in a line. BB00009 ¶¶350 and 394 and BB00091 ¶10 concern verses previously revealed. BH00002 ¶187 narrates what was said next. None explicitly asks for the next word of a specified phrase in another work. The [index case](README.md) itself drops out because the direction is missing. Restoring just the two disputed readings brings it back, in a separate control untouched by the corpus totals. At lengths 1, 2 and 3 the restored passage gives 7, 3 and 0 Qurʾān occurrences, with respectively 4, 3 and 0 different nonempty right neighbours. The issue is selection among alternatives.

The 496 matching lengths come from 383 direction sites. A literal neighbouring word also occurs at 173 of 383 one-word anchors, 9 of 95 two-word anchors and 1 of 18 three-word anchors. These are possible continuations or predecessors somewhere in the Qurʾān. A common phrase can make the result look precise. BB00129 ¶12 and BH00011 ¶55 both yield the unique continuation of Muḥammad, Messenger, with God, while both refer to a period after Muḥammad. Even the apparent two-word personal name علي محمد at [Q 47.2](https://quran.com/47/2) is a preposition followed by a name. Folding final alif maqṣūra into yāʾ has consequences. The exact two-word string فتح الله occurs at [Q 2.76](https://quran.com/2/76) as a verb with its subject. It is not a person’s name. The written forms محمد رضا and أبو الفتح have no exact hits with or without a prefixed wāw. Conversely the reference text has ابرهم and ابرهيم, so the zero for the ordinary modern spelling of Ibráhím says nothing about the presence of Abraham.

The 47 long matches in 21 other works begin against ¶¶3, 11, 13, 14 and 15 of the index. The 54 widened family hits in 48 documents include the index’s own spelling and include name as a generic word. No second genealogical statement meeting the two-clause requirement emerged. [BH00046 ¶36](https://portlandiator.github.io/PI_browser/?id=BH00046&paragraph=36&lang=original) is an instructive control. The writer directly addresses Naṣru’lláh and quotes Q 110, then discusses aid. There is no instruction here to replace the addressee with the following word.

## Checks outside the narrow filter

We also read the short contexts of all 48 marker hits for word, name, letter or surah, with or without a book. The only two records with the particular joined letter sequence for “before a surah” were the [reply to the Mufti](README.md) and BH00885 ¶8, where a time expression precedes a title. The other 3,000-plus loose direction hits were not all interpreted individually.

- [BH00141 ¶20](https://portlandiator.github.io/PI_browser/?id=BH00141&paragraph=20&lang=original) refers to the announcement of good tidings to those who are patient after the opening warning of a test. In [Q 2.155](https://quran.com/2/155) the relevant words start at positions 1 and 10. Eight intervening tokens include hunger. The letter itself discusses famine. This is a meaningful sequential reference without literal adjacency.
- [BB00005 ¶1162](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1162&lang=original) describes a name as veiled by a verb. Across the preceding paragraph boundary the verb كنت precedes the two expressions of eternity and antiquity in their stated order. The derived name الكيان is not the next surface word after الله. A rule confined to adjacent written nouns would fail this example.
- [The Persian directions about a circle](circle.md) survive a comparison with an earlier prescription. Searching just one spelling of “verse of power” gave five hits, three inside a longer term for a banner, one in another phrase of prayer, and one in BH00197. Retaining the small hamza sign on final hāʾ in a separate probe adds BH00831 and BH11677. We did not collapse all forms after inspecting these results.

## Run the checks

Use Python 3.9 or later from the project directory, [the pinned collection](../partial-inventory/snapshot.json) at revision `c6ce6b98de1e26023a5470980303ed132289d5c9` and [Arabic Qurʾān JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json). The existing loaders verify the release hashes. No translation is used for extraction.

```sh
python3 research/index-table/screen.py ../PI_browser/data/collection quran.json
python3 research/index-table/compare.py ../PI_browser/data/collection quran.json
```

Both commands compare in-memory results with the saved bytes. Use `--write` only to regenerate. [screen.py](screen.py) and [screen.json](screen.json) give the primary sweep. In directions and marked_q the fields are record, paragraph, word, sign, intervening marker and nearby book terms with signed offsets. Anchors give the first three fields then length, text, source frequency, distinct nonempty neighbours, whether the literal local neighbour occurs and the list when six or fewer. Index matches give the two paragraph and letter positions and length. Family rows give the phrase and offsets after the three locators. Coordinates are one-based. Normalization ignores vowel marks and further folds spelling variants for the continuous-letter tests. The inventory retains separate conjunctions in the direction scan. Qurʾān indexing joins them. Prefixes, orthography and unrecognized ways of giving directions can all cause misses.

[compare.py](compare.py) and [compare.json](compare.json) give the manual title links and derived sequences, phrase locations, boundaries and verse controls. For each one- to three-word span in the four comparison verses, the fields are position, length, number of occurrences, distinct left neighbours and distinct right neighbours. The verse boundaries are strict. The facsimile sector ends, title associations and readings are human judgements. Recheck them with [the file list and checksums](witnesses.csv). The scans are not bundled.
