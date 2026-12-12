# When can the next passage be predicted?

The [initial split](split.md) and [rules](rules.md) set aside two portions of the Qayyúmu’l-Asmá’ (QA) and a transfer test on the inventory under Bahá’u’lláh (BH). Earlier work had access to the entire collection. These are new tests on previously available texts. The results led to a [separate study of chapter 101](README.md).

## Predicting the source

The [verse map](map.csv) ignores Joseph, the surah on which the work comments. It selects one ordered series of references from another surah in each chapter. Where a series has three or more verses, predict that the next chapter will have a qualifying series starting within the following 40 Qurʾānic verses. Count a chapter without such a series as a miss. Two more windows of 40 each give comparisons.

| Target | Opportunities | Both qualify | Next 40 | Previous 40 | 41–80 ahead |
|---|---:|---:|---:|---:|---:|
| QA 1–65, development | 21 | 13 | 5 | 0 | 0 |
| QA 66–88 | 17 | 13 | 10 | 0 | 0 |
| QA 89–111 | 14 | 11 | 3 | 1 | 2 |
| BH, adjacent blocks within a record | 11 | 1 | 0 | 0 | 0 |

The strongest stretch outside the example known from scholarship consists of QA 65–69. Each start follows the previous endpoint by at most 40 verses. The successive joins are Q 6.79 to 6.89, 6.153 to 7.8, 7.50 to 7.59 and 7.137 to 7.158. One continuous recital can supply all four transitions. The second test is much weaker. Of 13,510 BH blocks only 16 qualify, with just one consecutive pair, in BH00095. Its sources move from Q 17 back to Q 10. A claim of transfer would go beyond the data.

- **QA 66.** The specific forecast was Q 6.80–119. The first match is at ¶1541, Q 6.89. [INBA image 133](https://afnanlibrary.org/d/inba_v003-rescan-compressed/?page=133) has الحكم والنبوة. The verse has [the Book before judgment and prophethood](https://quran.com/6/89). The predicted interval does not supply the changed words. In fact the letter locator overlaps the beginning of a word it cannot complete.
- **QA 76.** From the earlier sequences Q 18.1–51 in QA 37 and Q 18.60–80 in QA 54, a second forecast required a further three-verse sequence in Q 18.81–110 somewhere after QA 65. QA 73 returns to the earlier story. QA 76 ¶¶1838–40 yields 83, 84 and 90. Compare [INBA image 155](https://afnanlibrary.org/d/inba_v003-rescan-compressed/?page=155), including the question about Dhū’l-Qarnayn and the later reference to the rising of the sun. [Stephen Lambden already discussed this passage and its transformations](https://hurqalya.ucmerced.edu/node/279). The verse range was predictable from the electronic record. The story was already recognized.

[Todd Lawson, pp. 107–108, note 80](https://bahai-library.com/pdf/l/lawson_joycean_modernism.pdf#page=30) describes paraphrase of Q 10–16 in QA 80–91. Several successful transitions occur there. The algorithm ignores Q 12 and can miss genuine sequences. See [all anchors, failed continuations and offsets](traces.json). A detected fragment requires at least 12 folded letters and a unique seed of 11, ignoring spaces and alifs. An anchor can straddle parts of words. Shorter traces do not qualify. Each BH row gives a 900-word block number after the decimal point.

## Predicting two exact words

The harder question was whether the order of those passages identifies *which* two words to put between ambiguous flanks. A separate algorithm masked a third of the words before looking for the source. Each trial required two or more possible written answers. [Sealed choices](forecasts.json) and [observations in identical order](scores.json) preserve misses and controls. The local rule considers context and frequency alone. The near and reverse rules use the same qualifying anchors with different assumptions about direction.

| Test | Pairs | Ordered | Local | Near | Reverse | Ordered alone |
|---|---:|---:|---:|---:|---:|---:|
| QA 66–88 | 32 | 8 | 9 | 9 | 6 | 0 |
| QA 89–111 | 57 | 7 | 7 | 7 | 8 | 0 |
| BH | 49 | 29 | 27 | 29 | 29 | 0 |

At QA 80 ¶1913, trial 14, the ordered reading correctly chose يدعون من over تدعون من. In trial 1 it proposed يعلمها إلا where the local rule correctly gave إله إلا. The BH gains over local were الهدي الا at BH00168 ¶30 and بالحق من in the [Epistle to the Son of the Wolf](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/epistle-son-wolf/3), BH00005 ¶108. Both passages explicitly introduce the source. Both gains were matched by controls. All nine one-sided chapter or family sign tests have adjusted p = 1. The ordered rule has no demonstrated advantage in this setup. It cannot propose a phrase outside its candidate set.

## A second failed word prediction

Five verses of Q 8 occur in the winning series of both 96 and 101. The [paired test](double.md) required at least two whole eight-word continuations from 96 to recur in 101 after the corresponding fragment. Here are all five.

| Q 8 verse | Matching words from the start of the next eight | Matching prefix of the preceding eight in reading order |
|---|---:|---:|
| 45 | 4 | 0 |
| 47 | 4 | 0 |
| 64 | 0 | 2 |
| 65 | 2 | 0 |
| 72 | 8 | 0 |

The sole complete match starts with مع الذكر. Much of what follows is [already in Q 8.72](https://quran.com/8/72). The same offsets in the source and the four other donors at each anchor produced no whole match on either side. Fragment endpoints are themselves selected by differences from the source, so that control is weak. The paired test missed its minimum. The longer stretches [found elsewhere](pairs.json) were selected afterwards.
