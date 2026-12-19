# A real turn in Arabic, with a real limit

**The best short predictor of a mirror is a word in the sentence.** Start at يحيي ويميت, “He gives life and causes death.” If the next word is ثم, “then,” the frequent continuation is يميت ويحيي, the same verbs in the opposite order. A simple example is in [Bahá’u’lláh’s Tablet of the Spirit, ¶29](https://portlandiator.github.io/PI_browser/?id=BH00032&paragraph=29&lang=original), [INBA 83, p. 82](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=84).

| After يحيي ويميت | The Báb | Bahá’u’lláh |
|---|---:|---:|
| ثم, then | 175/189 | **19/26** |
| و, and | 4/120 | 1/7 |
| Neither | 0/10 | 0/5 |

Each fraction requires the next **two actual verbs**, reversed, with their conjunction. The 26 BH starts occur in 25 records and the 19 completions in 18. The 189 BB starts fall in 33 records and 28 previously grouped text families. A second-person version in the Báb gives 126/133 after ثم. [Every start](turn-verbs.csv) · [Spacing](turn-spaces.csv) · [Other word pairs](connector.json).

**How we found it.** We saw most of the positive endings before [asking for all the failures](then-plan.md). The one-sided fixed-margin comparison of 19/26 and 1/7 gives 0.00844 if chosen in advance and treated as independent. Those assumptions do not hold. Repeated language, multiple questions and choosing the connector from successful cases all matter. Training on the Báb alone with the [short context model](misses-plan.md) predicted the same ending in all 26 instances. Only three used a nonempty previous context. It did no better than always choosing that ending. [Predictions](predictions.csv).

Outside this family the comparison of pairs of three-letter or longer words, A and B followed by ثم, gave **0 immediate B and A continuations in 1,731 other distinct-member BH starts**. Older prayer and commentary collections have the same mirrored formula with و. No universal power to reverse can be assigned to ثم. This is a useful model of conventional language.

## Seven exceptions, retained as failures

We [expected](misses-plan.md) at least four to end with اليه ترجعون. **None did.** After seeing two words we [committed the continuations separately](variants-plan.md).

| Records | What follows ثم | Check |
|---|---|---|
| BH00071, BH05074 | يبعث من يشاء | “Whomever He wills.” Neither continued with “in the graves” as predicted. |
| BH00339, BH02048 | يبعث كيف يشاء | Both give the expected يشاء. |
| BH09892, BH11278 | يحيي بفضله كيف يشاء | The prediction ويميت بعدله failed. |
| [BH07160 ¶2](https://portlandiator.github.io/PI_browser/?id=BH07160&paragraph=2&lang=original) | ثم يميت ويحيي | A second ثم. The last verb was predicted correctly. The repeated word is preserved in the updated archive and remains unresolved without another witness. |

Allowing the extra ثم makes 20/26. This changes the rule and does not replace the original count. The PI catalogue refers to British Library Or 15696, 127c. The repeated word might belong to the text.

## Copies of the words

These are readings of corresponding passages. Normalization removes diacritics and standardizes several forms of yāʾ. Sources need not be independent or autograph. I read the scans for order and connector, without trying to establish a critical text.

| BH passage or passages | Corresponding wording |
|---|---|
| BH00032, BH00227 | [INBA 83, p. 82](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=84), [p. 92, near bottom](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=94) |
| BH00134 twice | [INBA 36, p. 199](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=200), [p. 208, lower part](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=209) and [City of Unity](https://www.bahai.org/r/383564643) |
| BH00745 | [INBA 71, p. 109, lower half](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=112) |
| BH01109 | [INBA 97, p. 126, left, line 7](https://www.datocms-assets.com/74307/1659040808-inba_v097.pdf#page=65) |
| BH04029, BH09893 | [INBA 51, p. 33, line 6](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=36), [p. 529, bottom](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=532) |
| BH07713, BH09416 | [INBA 36, p. 112, last line](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=113) continuing [overleaf](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=114), [p. 98, lower part](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=99) |
| BH08879, BH10606 | [Printed no. 424, p. 858](https://bahai-library.com/bahailib/567.pdf#page=897), [no. 1](https://bahai-library.com/bahailib/567.pdf#page=40) and [no. 303](https://bahai-library.com/bahailib/567.pdf#page=623). The last two print the same text. |
| BH00052, BH01180 | [Súriy-i-Qamíṣ](https://www.bahai.org/r/409395419) and [the second Tablet](https://www.bahai.org/r/936527526) in the Reference Library |

That covers 14 of the 19. BH00714, BH03186, BH07699, BH08880 and BH10600 remain transcription-only here. Six Reference Library starts overlap PI, including two exceptions. [Alignment](official.csv) · [Typed volumes](copies.csv) · [Archive comparison](delta.json).

For the Báb compare [BB00044 ¶3, top of p. 106](https://bayanic.com/lib/scan/sacred/Point/Pray/pray106.jpg), [BB00053 ¶29, Princeton 2, right page, lines 3–4](https://iiif-cloud.princeton.edu/iiif/2/4a%2Fc7%2F44%2F4ac744a86e514d849181e9771a17be94%2Fintermediate_file/full/full/0/default.jpg) and [BB00335 ¶1, Princeton 3, left page, f. 79r](https://iiif-cloud.princeton.edu/iiif/2/ed%2Fe3%2Fb1%2Fede3b166344443d893c4b8b7473a235b%2Fintermediate_file/full/full/0/default.jpg). The last addresses “Thou.” In [Five Modes, PDF p. 241, upper lines](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=241) both outer words read تحيي, as predicted where PI BB00005 ¶1019 has تحير twice. That variant is evidence for the reading. It does not change the PI counts.

## Other plausible signals

* **Before and after.** [INBA 23](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=57) and BH06624 ¶2 put the four verbs with و after من قبل ومن بعد. The second use of that time phrase in the same paragraph does not introduce the verbs. The other BH instance with the preceding creation-and-command phrase, BH04164, continues ولكن. [Forecast](before-plan.md) · [Cases](temporal.csv).
* **Who speaks?** In [the Báb’s Light Verse commentary](https://oceanoflights.org/bab-camb-21-155-171-ar/), [Princeton 7, right](https://iiif-cloud.princeton.edu/iiif/2/60%2F40%2F39%2F6040399f6dab4e11b62b4a9b4c3b8387%2Fintermediate_file/full/full/0/default.jpg), ¶¶3–4 give two turns, first “He,” then “Thou.” The second proceeds to those in the graves. Only the exposed example gives both that and the expected power formula in the BB second-person screen. The corresponding third-person continuation about the Living One and dominion occurs at two BH sites already seen. [Plans](shared-plan.md) · [Person test](address-plan.md) · [Continuations](life.csv).
* **Grammar.** Starting from the first two words, four of 49 strict BH past-tense openings and five of 26 noun openings take the predicted pair and suffixes. In the successful past-tense cases death precedes life. In the successful noun cases the Giver of Life comes first. All nine endings were already exposed. The Báb also has the opposite noun order, for example BB00003 ¶5162. [Test](syntax-plan.md) · [Every opening](beginnings.csv). A split among complete lists is a poor prediction of what comes after any beginning.

See also [what happens if we let any repeated list qualify](lists.md). None of the repeated expressions provides a rule for assembling further Arabic across passages.
