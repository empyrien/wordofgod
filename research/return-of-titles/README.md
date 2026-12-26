# Can repeated endings predict which words a copy leaves out?

A [prayer with two very similar endings](../long-additions/README.md) gave us a specific question. Could we mark a place where a reader's eye might pass from one ending to the other, write down exactly how the resulting text would read, then find that shorter reading in a different file?

**Yes, in the companion transcriptions.** The first search found four locations. At all four, the handwritten source preserves material the digital file skips. The second search shows why apparent successes need checking even when the exact surrounding words were specified in advance.

[Prediction](plan.md) · [Frozen list digest and counts](forecast/summary.json) · [Every hit in the first set](joined/hits20.csv) · [File checks](checked/direct.csv) · [Second sample plan](further.md)

## Four places to check against the ink

| Electronic record | Repeated expression | Words skipped in the typed file | Facsimile check |
|---|---|---:|---|
| [BH00512 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00512&paragraph=2&lang=original), Tablet of Unity | جميع آنچه | 24 | INBA 38 from the bottom of [12](https://afnanlibrary.org/d/inba_v038/?page=14) to the top of [13](https://afnanlibrary.org/d/inba_v038/?page=15). Compare [35, p. 58](https://afnanlibrary.org/d/inba_v035/?page=32) and the [Reference Library](https://www.bahai.org/r/543005618). |
| [BH01227 ¶9](https://portlandiator.github.io/PI_browser/?id=BH01227&paragraph=9&lang=original) | ساکن نشده | 27 | [19, p. 263](https://afnanlibrary.org/d/inba_v019/?page=135), lower left. The passage about unrest continues. |
| [AB01362 ¶¶3–6](https://portlandiator.github.io/PI_browser/?id=AB01362&paragraph=3&lang=original), ‘Abdu’l-Bahá | هو الابهی | 15 | [84, p. 482](https://afnanlibrary.org/d/inba_v084/?page=485). A short address to Mírzá Muḥammad between invocations. A division into items can affect what gets transcribed. |
| [BH00133 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00133&paragraph=26&lang=original) | يا أوليائي | 17 | [15, p. 227](https://afnanlibrary.org/d/inba_v015/?page=115). Compare [26, p. 228](https://afnanlibrary.org/d/inba_v026/?page=114). This host was in the earlier search. |

The image readers were AI sessions. They received the images without the proposed missing transcript. The table claims presence of the substance, without certifying each point or spelling. [check.py](check.py) goes back to the original document XML, including text that an ordinary paragraph parser may skip, or the legacy bytes in 84. It handles the explicit page marker in 38. The short readings survive that check. The evidence can locate a difference between a transcription and a copy. It cannot tell us whether a typist, an intermediary source, an editorial choice or a different process caused it.

## What counted

Two equal final words of at least eight normalized letters combined, 12–600 words apart, define a proposed skip. The full 20 words before and 20 after must match after joining normalized letters. We also predicted a skip of the same length beginning ten words earlier. [forecast.py](forecast.py) produced both sets and their digest before [test.py](test.py) compared the files. All seven artificial checks passed.

| First 33 volumes | Predictions | Both sides in at least one shared volume | Exact hits | Locations |
|---|---:|---:|---:|---:|
| Repeated endings | 587,312 | 9,800 | 6 | 4 |
| Shifted | 581,016 | 9,515 | 0 | 0 |
| Endings, excluding 33 earlier hosts | 583,966 | 8,697 | 4 | 3 |
| Shifted, excluding earlier hosts | 577,678 | 8,420 | 0 | 0 |

A pair of cuts can locate the same discontinuity if the surrounding text shares another word. Some 81,057 shifted predictions can even give an equivalent join. Of those, eight had both sides in a common volume in the first comparison. The counts are descriptive. The controls are not exchangeable and the copies have shared histories. There was no need for the planned fallback to shorter contexts. [Full counts](joined/counts20.json)

## Sixteen more volumes

We took every remaining number up to 100 cited for at least ten distinct BH or BB items. All [sixteen files](catalogue25f.tsv) were available. With the first set that gives 49 companion files and 3,060,591 prepared words. Some are repeated copies of a single work. This covers a selection of the archive.

| Author in the inventory | Endings, hits / opportunities with both sides | Shifted, hits / opportunities with both sides | Distinct sites, endings vs shifted | Families |
|---|---:|---:|---:|---:|
| Bahá’u’lláh | 110 / 2,319 | 68 / 2,141 | 64 vs 29 | 1 in each |
| The Báb | 33 / 14,505 | 33 / 14,375 | 14 vs 13 | 5 in each |
| ‘Abdu’l-Bahá | 0 / 13 | 0 / 9 | 0 vs 0 | 0 |

[Counts](further/reverse/counts.csv) · [All locations](further/reverse/hits.csv). All the Bahá’u’lláh hits come from a single prayer, BH01125. Every predicted short join already occurs elsewhere within that same electronic work. The Báb's results supply two works where this simple alternative does not account for every hit.

* **[Commentary on ‘Aṣr](asr.md)**. Seven matches after repeated endings and three after displaced cuts suggested a skip of 342 words. All copies retain the intervening numbered heading. A passage of about 76 words actually recurs. The second occurrence can be located using the series of realms.
* **Book of Names, BB00003**. Two matches and one shifted match suggested a skip of 450 words around [¶5171](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5171&lang=original). [INBA 58, pp. 144–145](https://afnanlibrary.org/d/inba_v058/?page=147) preserves a prayer ending and the next invocation. Parallel language of knowledge and kingship, including different verb readings, permits a misleading alignment. We could not establish that 450 words were omitted.

## Running the opposite comparison again

Looking for text present in a copy but absent at the corresponding place in the record gave **11 rows at nine locations**, nine exact and two allowing a small replacement. Six rows at four locations survived the [rarity and coverage checks](further/comparison/counts.json). [All cases](further/comparison/all.csv)

* **Case 3, [Tablet to Yúsuf](yusuf.md)**. The clearest readable addition was already printed. It is an instruction to speak with wisdom so as not to unsettle people.
* Cases 7–9 are the same passage in the Báb's commentary seen from the opposite direction. Case 5 has 89% coverage in the host. Case 2 interrupts the text in volume 8 near a compound page mark, 2/30. The parser reports only 2. Its place in the work remains uncertain.
* Cases 1 and 10 have local parallels. Case 4 is covered by BB00200, case 6 nearly entirely by BH03672, case 11 by the related BB00536. A paragraph on a page can represent another item copied there.

The [replay](../reading-followup/README.md#replay) checks both searches together. These results justify a source audit whenever word positions matter. They do not establish that all gaps are transcription errors or that an underlying numerical message has been found.
