# Reading the witnesses

[Main question](README.md) · [Study plan before the images](folio-plan.md) · [Source URLs and SHA-256](images.tsv) · [All reading combinations](witness.json.gz)

## NLAI BH1, manuscript 212–221

[Partial Inventory BH11692](https://portlandiator.github.io/PI_browser/?id=BH11692&lang=original) gives approximately 1,500 words, no date or title, and a reference to p. 212. Its opening is absent from the earlier staged texts under the [substring check](extra.py). The catalogue's PDF offset is off by four. The heading appears below the rule on [PDF image 238](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=238). The work continues through the rule at the foot of [image 247](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=247). The file had previously been used for other texts. This work was new to the analysis.

There is Arabic and Persian, reporting as well as apparent quotation. Compare the prayer in the plural just before قصدت with the first-person singular wording there, and the report and address beginning on the following page. I cannot establish who is speaking at the crucial point. Treat this as a prediction in a catalogue witness. An authenticated direct attribution needs further source work. Two separate AI readers were sent the scans without the forecasts. Both read the two titles on 213.12 and the later الأعلى on 215.10. Their agreement is a transcription check using the same image, with no independent human authentication.

Here is the working list of uniquely addressed **definite** titles in page order. Numbers are sequential addresses in the [index](../last-gate/key.json). The first reading is used for the working sequence. The variations below test the effect of uncertain pen strokes, including deliberately generous alternatives. Zero means omit. Coordinates are manuscript page and approximate line from the top. Catchwords, margins, the page number and the text above the opening rule do not count.

| Page | Working reading in order | Sensitivity |
|---|---|---|
| [213](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=239) | 3 الأعظم (10), 12 الأعلى (28), then الأبهى (6) | The first gap is much longer than 19 words. Only والأفق intervenes in the second. |
| [215](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=241) | 8 قلم الأعلى (28), 10 الرفيق الأعلى (28), المنظر الأكبر (186) | Include a possible 28 on line 3, and also allow omission of the reading on line 8. Neither changes the next title after 6. |
| [216](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=242) | No clear addition | Test an extra 28 at line 1. The alternative اللامع does not qualify. |
| [217](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=243) | 1 يا قلم الأعلى (28), 4 الأفق الأعلى (28), 7 العرش الأعظم (10), 8 الفردوس الأعلى (28) | Omit 10 if العظيم. Allow an extra 186 on line 12 in place of the apparent feminine الكبرى. |
| [218](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=244) | Last line الأعظم (10) | Part of the surrounding text is obscured. |
| [219](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=245) | 4 الملأ الأعلى (28), سرادق الأبهى (6) | The last word is disputed. Also score الأكبر (186) and omission. |

The primary reading is **10, 28, 6, 28, 28, 186, 28, 28, 10, 28, 10, 28, 6**. In this reading, the slot-three trial is **6 → 28**. The gate forecast is 25, the calendar forecast 7, and going to the next cell on the row also predicts 7. Neither target occurs anywhere in the working list. Under a shuffle fixing the source in place, the observed 28 has seven of the other twelve tokens. The seventh transition 28 → 28 also fails the downward forecast of 47. No fourteenth reading is available in this version. Across **96** combinations, every third and seventh transition still fails. Only 38 have a thirteenth transition to test, and every one fails it. The variants are strongly dependent, not additional trials. See [code](witness.py) for all source and target coordinates. This cannot bound a completely overlooked title.

As a limited spelling sensitivity on the opening, allowing bare forms picks up إله in لا إله and potentially أظهر on 213.2, an ordinary verb. With both counted, 1, 36, 10, 28 gives 29 as the forecast after 10. Omitting the doubtful verb, 1, 10, 28, 6 gives 47 after 28. Both miss. This checks the early boundary only. I did not establish a full diplomatic transcription of all bare verb forms. No definite الأجمل was identified.

The p. 219 parallel **الملأ الأعلى وأهل سرادق الأبهى** has an earlier counterpart in [BH00243 ¶9](https://portlandiator.github.io/PI_browser/?id=BH00243&paragraph=9&lang=original). Across the five older contexts with the same lead-in, two continue الكبرياء and only one الأبهى. I retain the competing readings here. The phrase **الأفق الأعلى وقطع السبيل** on 217 has a parallel in [BH00522 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00522&paragraph=7&lang=original) and INBA 44 line 2634. Neither check establishes that the surrounding NLAI text was in the old stage.

## Additional catalogue witnesses in the fixed order

* **BH00446.** [ADM2 no. 66, pp. 118–122](https://bahai-library.com/bahailib/558.pdf#page=118) is an excerpt. On [p. 121, lines 10–11](https://bahai-library.com/bahailib/558.pdf#page=121) the context is **باسمك الأعظم وسرّك الأتمّ وصراطك الأقوم**. The middle adjective الأتمّ has no unique index entry. The pair 10 → 5 misses both the calendar forecast الأنور and the gate forecast الأرفع. Too few mapped titles for slot three.
* **BH01935.** [SAM pp. 319–321](https://bahai-library.com/bahailib/673.pdf#page=319), beginning under هو الله الكافي. An occurrence of الأعلى in the words attributed to Pharaoh gives no usable following pair here. Exclude the separate invocation near the end of 321.
* **BH11685.** The heading and introduction of [SFI 4, printed pp. 211–212, PDF 213–214](https://oceanoflights.org/file/Publications-02_04.pdf#page=213) identify a letter from Mírzá Músá, Áqáy-i-Kalím, to Dhabíḥ. I excluded it as independent evidence for Bahá’u’lláh's wording.

## Supplementary year-end cases, after the first result

[Prior conditions](additional.md) · [Offsets and readings](extra.json.gz) · [Short-fragment comparisons](parallels.json.gz)

The conservative screen returned four candidates. It keeps the original two-word line-end guard and the first representative of each eligible left context. Later inspection matters even after both spelling checks.

| Volume, export line and token | Raw next title | Evidence and classification |
|---|---|---|
| 33, 105.2 | الأعلى | [31–32, PDF 33–34](https://www.datocms-assets.com/74307/1659043536-inba_v033.pdf#page=34). The preceding negative and parallel wording support **لسانك إلّا على ذكر الله**. The typescript's الاّعلی looks like a title after folding marks. Reject the trigger. |
| 38, 567.112 | الأولى | Already in [BH00478 ¶15](https://portlandiator.github.io/PI_browser/?id=BH00478&paragraph=15&lang=original), with spacing and other differences. 138 of 311 distinct 16-character pieces match this record. |
| 45, 1479.3 | الأبهى | Already in [BH00053 ¶38](https://portlandiator.github.io/PI_browser/?id=BH00053&paragraph=38&lang=original), 143 of 300 pieces. The parallel [BH00005 ¶193](https://portlandiator.github.io/PI_browser/?id=BH00005&paragraph=193&lang=original) has العلي الأعلى at this point. Only the typescript's hit is scored and it is an old passage. |
| 51, 492.54 | الأعلى | [INBA 51, p. 178, PDF 181](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=181), fifth written line including the superscription. **الأفق الأعلى … قلمي الأعلى**. The next indexed title at token 66 repeats the trigger. This misses الأبهى and الأخبر. |

The [KB 620 image, p. 171](https://bahai-library.com/bahailib/620.pdf#page=171) has the same handwriting, lineation and marginal content as INBA 51, so count them once. The [BH00809](https://portlandiator.github.io/PI_browser/?id=BH00809&lang=original) catalogue lists both as extract locations, though the corresponding sequence was absent from its staged text. The best match anywhere was 20 of 310 short pieces. Attribution here rests on the collection and page reference. No claim of a newly identified Tablet follows. These supplementary comparisons used volumes for which aggregate statistics were already known.
