# When an earlier verse supplies an answer

**A known quotation can settle a local choice, but the test barely ever made one.** Among 8,456 new eligible pairs, a verse identified a recorded continuation twice. Both passages identify themselves as quotations or give their meaning. Neither yields unknown language. With no examples from the Báb and only two from Bahá’u’lláh, the sample fell short of the minimum 12 including four per author.

## The case that suggested the test

In one of [64 pairs](read-alone.md), neither switch was accepted by both readers. I recognized elements of [45:36](https://quran.com/45/36) and [45:37](https://quran.com/45/37). This suggested a check with an earlier source. It did not supply a fresh prediction on those readings.

| A beginning before the same seven words | The recorded ending |
|---|---|
| [BB00041 ¶17](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=17&lang=original) · فللّه الحمد | و الكبريإ فى السّموات و الارض |
| [BB00350 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00350&paragraph=8&lang=original) · سجد اللّه | فانه هو نور باذن ربه |

The common seven are رب السموات و رب الارض رب العالمين in displayed spelling. In the first paragraph the speaker refers to God's own description and then gives words recognizable as the close of the sūrah. In the second, **كل من دخل فى الباب** offers a possible human antecedent for the ensuing singular pronouns. The word **ربه** admits an interpretation with someone distinct from his Lord. This describes a possible connection, without deciding the referent. [BYC Tablets 77, around lines 9–10](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba77.jpg) supports the wording about light. [QISM 18](https://www.h-net.org/~bahai/areprint/bab/M-R/qismati/as27.jpg) is harder to follow. I could not independently verify every word there or in BN 6518.

The first match failed on the exact words predicted. The Qur’án reference begins the next verse with **وله** where the index has **و**. Its base letters for السموت and العلمين also differ from the indexed spelling. [BYC Tablets 23, last main line](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba23.jpg) supports the longer وله, including [four masked readings](near-ink.md). That observation came after seeing the verses. [Timing and initial miss](prior-verse-read.md). Nothing was restored in the test.

## Fixed search

Follow the [plan](prior-verse-plan.md). Compare the two words on either side of the shared seven, as well as the seven, under all four possible joins. Search the resulting eleven words in one sūrah at a time, requiring a word boundary at both ends. Interior spacing can change, so a written و can correspond to the first letter of a longer word. Cross a verse boundary if needed. Make a choice only if one pairing has a match and the other has none. Keep the written order unchanged. One matching arm can therefore decide a pair.

* On the old 64 there were **zero** complete matches and zero one-letter near matches in 254 distinct queries. Removing all simple alifs as a sensitivity gave only two **middles**, 030d68e59 at 45:36 and 094d80526 at [2:23](https://quran.com/2/23). Neither recovered a complete join.
* The new pool used 12,026 records after exclusions. Of 99,059 seven-word stretches occurring exactly twice, 156 eligible pairs were from the Báb and 8,300 from Bahá’u’lláh. Nine middles matched in ordinary normalization and fourteen with alif removed. Searching a middle alone cannot distinguish the sides.
* Each spelling method selected the same two joins and abstained on 8,454 pairs. No switched or conflicting match. Both survived the family and shared-word exclusions. **2/2**, against an equal-choice reference, gives a two-sided exact sign probability of **0.50**. These were selected for having an informative match. There is no basis here to estimate general accuracy from those two successes. The other spelling is a sensitivity on the same material.

| Recorded span | Alternative | Precedent |
|---|---|---|
| [BH00176 ¶25](https://portlandiator.github.io/PI_browser/?id=BH00176&paragraph=25&lang=original), middle at word 74 | [BH00775 ¶8](https://portlandiator.github.io/PI_browser/?id=BH00775&paragraph=8&lang=original), word 109 | [11:38–39](https://quran.com/11/38-39), from كما تسخرون to ويحل عليه. The passage explicitly invokes the Furqán. The middle alone ends with و and therefore misses a verse-word boundary. |
| [BH00002 ¶112](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=112&lang=original), middle at word 52 | [BH02632 ¶3](https://portlandiator.github.io/PI_browser/?id=BH02632&paragraph=3&lang=original), word 11 | [7:146](https://quran.com/7/146), from سبيل الرشد to الغي يتخذوه. In the [*Kitáb-i-Íqán*](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan/5) the Persian explanation follows the Arabic. |

[Every pair](trial/verse/all.csv) · [Words and verse positions](trial/verse/matches.json) · [Counts](trial/verse/counts.json) · [Reproduction hashes](trial/verse/raw-hashes.json)

Use the verified Partial Inventory, [quran-json 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) and two unused output directories. The second implementation indexes the questions and traverses the reference. It checks 34,080 spans plus 8,520 middles per spelling, as well as every near match in the earlier exact search.

```sh
python3 -B prior_verse.py COLLECTION QURAN_JSON trial NEW_FULL
python3 -B check_verse.py QURAN_JSON trial NEW_FULL NEW_TABLES
diff -r trial/verse NEW_TABLES
```
