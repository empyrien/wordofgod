# When a number stands for letters

The same numeral can carry different information. A sum discards letter order. A list of values can preserve order, and a shortened list can preserve it even after losing the decimal places. The question is how much information an additional clue can restore.

## One name, five possible spellings

In [BH00545 ¶16](https://portlandiator.github.io/PI_browser/?id=BH00545&paragraph=16&lang=original), the words عبدنا and لیفرح surround **1454** and a bracketed expansion. The [Bahá’í Reference Library](https://www.bahai.org/r/466660124) spells the name out as مهدی. This case failed the [original masked procedure](README.md). We devised the following reconstruction after seeing the expansion, which includes **104540**.

Read from the right. The shortened form gives the digits 4, 5, 4, 1. The full form tells us which decimal place to use for each.

| Position in the name | Short digit | Full value | Letter |
| ---: | ---: | ---: | --- |
| 1 | 4 | 40 | م |
| 2 | 5 | 5 | ه |
| 3 | 4 | 4 | د |
| 4 | 1 | 10 | ي |

**Mahdí** is the sole match to the full values across 68,988 normalized word types in the reference. Suppressing the zeros leaves five possibilities, تهدا, تهدي, دهما, منما and مهدي. Restricting the search to 3,304 spellings attested in forms of address leaves just **مهدي**. Tightening the requirement to the 30 spellings actually found immediately after عبدنا eliminates even that answer. More constraints help only if the reference collection covers the right usage.

Two other examples retain the beginning of a word.

- [BH00310 ¶19](https://portlandiator.github.io/PI_browser/?id=BH00310&paragraph=19&lang=original) has یو followed by 8060. Read 60 then 80 to get س and ف, completing يوسف, Joseph. The prefix and numerals are visible in [INBA 42, p. 61](https://www.datocms-assets.com/74307/1659043386-inba_v042.pdf#page=63). The numerical form itself is what the scan supports.
- [BH00211 ¶9](https://portlandiator.github.io/PI_browser/?id=BH00211&paragraph=9&lang=original) gives بکا followed by 49 and the supplied ending ظم. Read 9 then 4, allowing units, tens or hundreds. Among the nine possible completions the reference contains only بكاظم, with 900 for ظ and 40 for م. Without the introductory ب the same test gives كاظم, Káẓim.

**Could this procedure recover an unexplained word?** Across 95 eligible instances where digits touched a preceding word and there was no immediate bracketed answer, 91 had no completion and three had several. The only unique result depended on 45 in [BH00115 ¶46](https://portlandiator.github.io/PI_browser/?id=BH00115&paragraph=46&lang=original). In the [Reference Library edition](https://www.bahai.org/r/236961161) 45 is a footnote marker. The proposed reading fails. The test covers this precise formatting and cannot rule out other forms of abbreviation.

[Procedure](partials.md) · [All 95 locations and the five alternatives](partials.json) · [Code](partials.py)

## Can the initials of divine names supply a word?

The Báb gives a worked example in [Persian Bayán V.9, ¶876](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=876&lang=original). The word for **stone** is سنگ. For its letters He gives سبّوح, نور and كريم. The initials read س ن ك. The passage explicitly names the third letter as kāf, corresponding here to Persian gāf. The example is visible on [INBA 62, p. 165](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=169). See also [the preceding explanation](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=874&lang=original) about remembrance.

Another example uses **pen**, قلم. In [BB00468 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00468&paragraph=7&lang=original) the names قدير, لطيف and ملك begin with ق ل م. Both the PI and the [typed INBA 40 text](https://www.datocms-assets.com/74307/1662988736-inba_typed-bwc-040.doc) have لا before the last name where one might expect يا. We have retained that difficulty.

The direction matters. The Báb **starts with an object** and associates each letter with a name. Reversing this to look for an implied object in a prayer is an experimental proposal.

We took every uninterrupted sequence of at least three repeated يا X or بك يا X units in one normalized paragraph, with the same form throughout. We asked whether the initials spell a word among the ten preceding or ten following words, allowing an article on the nearby word. **Zero of 33 Báb sequences and zero of 46 Bahá’u’lláh sequences matched.** The illustrated examples themselves use different constructions and fall outside this strict syntax. The negative result concerns the reverse test alone.

[Initials procedure](initials-plan.md) · [Every sequence](initials.json) · [Code](initials.py)

## A word in the Long Healing Prayer

In the [fourth invocation](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583990308/1#115631135), the names in reading order are **سبحان**, **قدسان**, **مستعان**. Take the first letter of each.

| First | Second | Third | Together |
| --- | --- | --- | --- |
| س | ق | م | سقم |

**سقم means sickness.** [Lexicon entry](https://www.arabic-english-dictionary.com/content/12_s/145_sqm). The letters are real and the sense fits the prayer. We noticed the meaning after inspecting the results. We had not predicted that word or its position.

Three checks limit the interpretation.

1. Of 37 eligible triples, five produce a spelling in the Báb’s vocabulary. Apply the same rearrangement to every triple. The six orders give 5, 6, 4, 6, 2 and 4 matches. The written order comes third by this measure. Only the written order of the fourth triple spells سقم, as expected for three different letters once the target is selected.
2. After noticing the word, we [recorded a prediction](https://github.com/empyrien/wordofgod/commit/55f1972) that it would recur in the [closing petitions](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583990308/1#927992345). It occurs **zero** times in PI paragraphs 46–47, even inside a longer word. No synonym was substituted.
3. If the middle name were missing, requiring ق at the start and the shared ending ان would leave 25 possibilities among 85,578 Báb spellings, including قدسان. Requiring attestation immediately after standalone يا would leave zero.

The example gives a clear way to propose a word. Neither the local repetitions nor the other restrictions verified its intended presence. A stronger test would specify a particular word, a passage and an order from **external evidence before reading the initials**, then verify the result in another witness.

[Follow-up procedure](illness-plan.md) · [All orders, endings and candidates](illness.json) · [Code](illness.py) · [Number and context](README.md) · [Bahá’u’lláh’s explanation of the table](commentary.md)
