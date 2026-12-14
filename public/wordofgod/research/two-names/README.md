# The two highest names and a test of word order

14 December 2026 · [361 rows](names.csv) · [First protocol](protocol.md) · [Reserve protocol](reserve.md)

**Two words in the Báb’s Persian passage have the two highest values in a specific position of a 361-entry list. The list did not reliably predict the next two words in Bahá’u’lláh’s Writings.** Two exact continuations in a follow-up were also familiar phrases. Neither test recovered unknown text.

## The comparison in the Báb's Writings

Read [the manuscript, INBA 1 p. 72, lower right page](https://www.datocms-assets.com/74307/1659038320-inba_v001.pdf#page=39), [the printed Book of Five Modes p. 397](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj400.jpg), [the typed version](https://bahai-library.com/inba/_typed_pdf/INBA_typed_01.pdf#page=51) and [BB00005 ¶1392](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1392&lang=original). In a working paraphrase, the Báb names the heaven and earth of names, identifies the highest and next highest, relates their difference to yāʾ, and speaks of love and affection. The wording and spacing of the witnesses vary. No authorized English rendering is claimed here.

A previous project study compared the passage with [BB00016, Summary of the Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=2&lang=original). For zero-based entry i, use PI paragraph 47 + 20 × floor(i/19) + (i mod 19). Take the opening name after قل الله and the noun after فوق كل and any standalone ذا or ذي. Take the last three words as closing epithets, removing a single final ا. The script verifies the entire CSV against the collection. The two figures rank first and second in both the opening and first closing positions. Related words in the same morphological family make those checks dependent. The figures below use the first closing position.

| Rank | Row | First closing epithet | Written-letter abjad |
| --- | --- | --- | --- |
| 1 | [279](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=339&lang=original) | غياث | 1000 + 10 + 1 + 500 = 1511 |
| 2 | [140](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=193&lang=original) | ذخار | 700 + 600 + 1 + 200 = 1501 |
| 3 | [187](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=242&lang=original) | بذاخ | 2 + 700 + 1 + 600 = 1303 |

Compare VIII.7 in [D 361](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-361.jpg) and XV.13 in [E 10](https://bayanic.com/lib/scan/sacred/Point/Asma/four/ASMA-E-010.jpg) of the longer work. These witnesses corroborate forms. They do not constitute an independent experiment. The short list is catalogued at MKI4491.316–341. The complete ranking rests on the inventory transcription. The two high rows also lead the third closing column, but there the totals are 1520 and 1510. A blanket claim that no higher values occur in the Writings would be wrong.

The difference 10 equals ي. In the separate noun position [row 51](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=99&lang=original) gives حب, 8 + 2, and [row 163](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=217&lang=original) gives ود, 6 + 4. They occur in that order in the Persian clause. Standalone hamza counts as one, ة as five, and each written consonant once. Switching hamza to zero adds [row 338](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=401&lang=original). In the earlier investigation the ranking was forecast after locating the matching values. The two nouns were already visible before this list lookup. The list, grammatical positions and convention may all affect interpretation. We have not established authorial intent or priority. For context on the previously known structure see [Stephen Lambden on the Book of Names](https://hurqalya.ucmerced.edu/node/3681).

## Forward prediction

The discovery sample contained 8,179 Bahá’u’lláh catalogue records and 36,744 eligible paragraphs in the [pinned inventory](../partial-inventory/snapshot.json). The [exclusion file](exposed.txt) contains 1,048 IDs from prior project write-ups and the preceding investigation. Some records contain overlapping texts, secretarial material or quotations. Whole-corpus searches had touched this collection. The new test withheld continuations from the predictor. It cannot establish that no one had previously seen a passage.

The first [forecast file on GitHub](https://github.com/empyrien/wordofgod/blob/c046d71415abaec7b84fe69786109d496c434258/research/two-names/predictions.json) preceded scoring. The forward rule used consecutive different opening names or first epithets, their absolute gap, and exactly two noun rows at that value. The next pair joined by wāw had to match in order. A surface match to a name or cue may be a common word or part of one. These are screening windows, not confirmed instructions.

| Test | Exact ordered pairs | Reversed | Detail |
| --- | ---: | ---: | --- |
| A · naming or numerical cue | 0 / 473 | 0 | No full pair even in the wider 35-token check |
| A0 · no such cue | 0 / 2,418 | 0 | Same result under the wider check |
| B · next two entries in a column | 0 / 299 | 0 | 265 lacked the two required grammatical positions |
| C= · equal numerical hints | 0 / 6 | 0 | Target numbers supplied |
| C · different numerical hints | 331 / 1,300 | 211 | Frequency control 336, smaller value first 218 |

The first A prediction, at [BH00023 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00023&paragraph=11&lang=original), was رقيب then اعمار from a gap of 312. The first pair read جاري then مؤيد. The naming cue was broad. For C the decoder received the two target totals in sorted order. It did not know which came first. Of 298 distinct predicted C pairs, only 22 had even one exact match and 32 occurred in reverse. Across pair types, 17 favored the predicted direction and 28 the other. The frequency comparator orders the same two candidates by counts in excluded BH texts, retaining table order on ties. Three expressions accounted for 271 of 331 exact results. These are reconstructions with numerical hints taken from the answers.

## A separate reserve with no numerical hint

The [second forecasts](https://github.com/empyrien/wordofgod/blob/d507ae41df673ce79e28777dca86be87a27d7ab8/research/two-names/reserve-forecasts.json) used new locations in 2,038 eligible records with 9,562 paragraphs. Here we chose four cues from the earlier results, gave each a noun pair, and fixed its order by row number. No information about the following words was supplied. The score requires the article on both nouns, a joining wāw and the exact normalized words immediately after the cue. It is an easier metric than exact written orthography, since script variants and combining marks normalize together and both attached and separate conjunctions count.

| Lead-in | Prediction | Ordered | Reverse | Most frequent training continuation |
| --- | --- | ---: | ---: | ---: |
| الا هو له | العظمة و الكبرياء | 1 / 19 | 0 | 9 |
| الي مقام | القرب و القدس | 1 / 131 | 1 | 6 |
| علي وجهك ابواب | الفضل و العطاء | 0 / 2 | 0 | 0 |
| و الثناء و | البهاء و الذكر | 0 / 26 | 1 | 1 |
| All four | | 2 / 178 | 2 | 16 |

The smaller-value-first rule scored one. Keeping the same noun pair and choosing the order previously more frequent after the cue scored three. The unrestricted baseline predicted the most common three normalized tokens after each cue and scored 16. It could predict other grammatical constructions. The additional automatic cue selector found just one qualifying prefix. Its five locations overlap the manual comparison. It got zero correct, reverse and unrestricted baseline one each. No statistical superiority claim is warranted.

* The primary [BH00029 ¶36](https://portlandiator.github.io/PI_browser/?id=BH00029&paragraph=36&lang=original) failed. The continuation began وطنه. The surrounding words mark a quotation.
* [BH00439 ¶5](https://portlandiator.github.io/PI_browser/?id=BH00439&paragraph=5&lang=original) matches entries 14 and 24. Compare [BH01478 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01478&paragraph=3&lang=original), which reverses them. Both continue with beauty, outside the forecast. In BH01478 the preceding language already repeats the root of holiness. This is a retrospective observation.
* [BH01739 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01739&paragraph=2&lang=original) matches entries 10 and 186. The catalogue incipit itself includes the first predicted noun. Metadata supplied no inputs to the predictor.
* Both successful strings extend to longer matches in the training texts. See [BH08983 ¶2](https://portlandiator.github.io/PI_browser/?id=BH08983&paragraph=2&lang=original) and [BH03186 ¶2](https://portlandiator.github.io/PI_browser/?id=BH03186&paragraph=2&lang=original). Familiar language accounts for these successes. The reported wording comes from transcriptions. We have not collated the British Library originals.

## Reproduction

Use Python 3.9 or later and the [PI Browser collection at this revision](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9). From the repository root run

```sh
python3 research/two-names/predict_pairs.py ../PI_browser/data/collection
python3 research/two-names/score.py ../PI_browser/data/collection
python3 research/two-names/reserve.py ../PI_browser/data/collection
python3 research/two-names/read_reserve.py ../PI_browser/data/collection
```

Each script compares its regenerated bytes with the archived result. [First forecasts](predictions.json) and [scores](outcome.json) link by zero-based array position. Forecast fields are PIN, paragraph, arm, token location, visible inputs, numeric or frame parameters, rows and forecast. Marks give index, observed words, exact, reversed, wider match, smaller first and frequency first. [Reserve forecasts](reserve-forecasts.json) give PIN, paragraph, final token of the cue and zero-based rule index. [Results](reserve-results.json) give the actual normalized continuation at each zero-based case index, aggregate scores, and the longest training overlap on each side of the two successes. Paragraphs and token positions are one-based.
