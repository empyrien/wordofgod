# Can the subject predict the Arabic words?

[Follow-up on the tree and fire example](../imagery/README.md) · We tested vocabulary and order separately with fixed numerical rules on different records.

**Once, all three names came out in order. Across the five main readings, the forecaster given the subject recovered 3 of 34 words. The comparison forecaster recovered 8.** A second round with more grammatical information ended in a tie. The subject helped identify a familiar group of people in one passage. These trials give us no reliable way to recover an unknown sequence of words.

[Every forecast beside its answer](forecasts.md) · [First protocol](protocol.md) · [Second protocol](retry.md) · [Reproduction](reproduce.md)

## The passage we got right

The input was **الم**, Alif, Lám, Mím, at the opening of the second chapter of the Qur’án. Both forecasters knew to expect a personal name after each letter. The extra clue described members of a household as understood by readers of the outward sense. The prompt omitted the names, including a name that appears in the introductory sentence itself.

| Letter | First guess with the subject | First guess without it | The Báb’s reading |
| --- | --- | --- | --- |
| Alif · ا | محمد | أحمد | محمد · Muḥammad |
| Lám · ل | علي | علي | علي · ‘Alí |
| Mím · م | فاطمة | محمد | فاطمة · Fáṭimih |

The guesses were [committed before the answers were opened](https://github.com/empyrien/wordofgod/blob/e9c6cb057211b290710a099d9db7768cb068bd6c/research/semantics/theme.txt). Compare [the Báb’s commentary, ¶6](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=6&lang=original) with [INBA 69, p. 159, lines 2–4](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=161). The same reading is discussed by [Todd Lawson in *Tafsīr as Mystical Experience*](https://bluefin.live/wp-content/uploads/2021/03/TAME.pdf#page=78).

The comparison forecaster also had all three names among its three choices at each position. The household clue may have helped rank a familiar family sequence. None of the names begins with its assigned letter. These observations matter when considering how much information came from the letters themselves.

## The complete main comparison

Two readers selected examples and held the answers. Separate forecasters received the letter order and grammatical task. One also received a short English description of the subject drawn from preceding text. All guesses and all scores concern the original Arabic words. We used the existing spelling rules, keeping articles and grammatical endings. No value computed from a concealed word was given as a clue.

| Reading | With subject | Without subject | Correct within three guesses, with / without |
| --- | ---: | ---: | ---: |
| [B1 · The Báb, الم](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=6&lang=original) | 3/3 | 1/3 | 3 / 3 |
| [B2 · The Báb, مسعود](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=71&lang=original) | 0/5 | 0/5 | 0 / 0 |
| [B3 · The Báb, محمد](https://portlandiator.github.io/PI_browser/?id=BB00014&paragraph=119&lang=original) | 0/4 | 1/4 | 1 / 1 |
| [B6 · The Báb, six names in a prayer](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=73&lang=original) | 0/19 | 6/19 | 0 / 10 |
| [H1 · Bahá’u’lláh, الر](https://portlandiator.github.io/PI_browser/?id=BH00631&paragraph=10&lang=original) | 0/3 | 0/3 | 1 / 0 |
| **Words recovered** | **3/34** | **8/34** | **5 / 14** |

Counting each reading equally gives **20.0%** with the subject and **18.0%** without it. One complete success accounts for every first-choice hit in the subject column. Without the long prayer, the counts are 3/15 and 2/15. The direction of the difference depends on how the examples are weighted. We have five selected readings, with only one fresh example from Bahá’u’lláh. No significance claim follows from treating the 34 words as independent trials.

**Why the long prayer matters.** The Báb gives six names in [¶71](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=71&lang=original). On removing a leading definite article from each of the nineteen answer words in ¶73, their initials reproduce فرد حي قيوم حكم عدل قدوس exactly. We checked this after opening the answers. Our thematic list used a possessive ending throughout, expecting the prayer to address God directly in these words. The text uses forms such as الفردانية and الربوبية. An accurate sequence of initials still leaves the form of each word undecided.

**Bahá’u’lláh’s example** associates Alif, Lám and Rá’ with three purposes, expressed in the transcription as لاظهار, لاثبات and لانتشار. Roughly, these concern making His Cause manifest, establishing His decree and spreading what appeared from Him. We had the first expression as a third choice and the second at the wrong position. Neither earns a first-choice hit.

## What happened when grammar was supplied?

We [recorded a second set of guesses](https://github.com/empyrien/wordofgod/commit/f45db6cee994f9b1babbfe4ef5d32f3c6172720b) for two further letter sequences by the Báb. Both forecasters received the same more precise grammatical constraints. Each recovered **2/9** on the first choice and **4/9** within three.

### Two right words in the wrong order

In [BB00247 ¶20](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=20&lang=original), the Báb asks for an alif at the head of each named letter. Six successive words have the same grammatical form. Both forecasters made the same first choices. Observe what happens with the two occurrences of Rá’.

| Place | Letter | First choice | Reading | Result |
| ---: | --- | --- | --- | --- |
| 1 | ر | أرفعيتك | ارحمیّتک | Belongs at 3 |
| 2 | ع | أعظميتك | اعظمیّتک | Exact |
| 3 | ر | أرحميتك | ارفعیّتک | Belongs at 1 |
| 4 | د | أدوميتك | ادومیّتک | Exact |
| 5 | ق | أقدسيتك | اقومیّتک | Miss |
| 6 | ب | أبهيتك | ابهائیّتک | Miss |

Counting unordered first choices would give four words. The test required the correct position, so only two count. A separate [frequency comparison](usage.json) using other works by the Báb also got two right, at positions 2 and 3, whether we restricted it to prayer vocabulary or used the entire eligible collection.

### Three right terms in the wrong place

For [BB00344 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00344&paragraph=3&lang=original), the subject clue was the profession of divine unity and its three fundamental letters. The first choices with that clue missed **every direct gloss**.

| Letter | Forecast | Direct gloss in the text |
| --- | --- | --- |
| ا | التوحيد · divine unity | الشجرة · the tree |
| ل | النبوة · prophethood | الربط · the link |
| ه | الولاية · guardianship | النار · the fire |

The predicted terms do occur later in that paragraph, in the predicted order, at normalized word positions **75, 80 and 87**. The direct glosses occupy positions **16, 20 and 24**. We noticed the later agreement after looking. It earns no credit. The first term was already implicit in the subject.

Look back one paragraph. The Báb has just described a tree, the fire from it and the connection between them. The general subject suggested theological concepts. The immediate image supplies the vocabulary of the direct explanation. The same passage goes on to name Muḥammad, ‘Alí and Fáṭimih. It gives no basis for making the two three-letter inputs interchangeable.

[Manuscript, INBA 67, p. 138](https://www.datocms-assets.com/74307/1659042201-inba_v067.pdf#page=141) · [p. 139, opening seven lines](https://www.datocms-assets.com/74307/1659042201-inba_v067.pdf#page=142) · [Stephen Lambden’s discussion and provisional translation](https://hurqalya.ucmerced.edu/node/1011/)

## Additional checks and limitations

| Set | First choices with / without subject | Reason for reporting separately |
| --- | --- | --- |
| B4–B5, S1–S4 · عبد | 14/18 vs 6/18 | The thematic forecaster recognized an earlier traditional reading. Six versions share material. |
| H2–H4 · الم | 1/9 vs 0/9 | Three readings in Bahá’u’lláh’s previously consulted commentary. Two received identical prompts. |
| S5–S7 · worlds and stages | 0/23 vs 0/23 | Three parts of one discussion. The subject forecaster had two correct within three choices. |
| S8 · successive objects of praise | 0/29 vs 0/29 | Each object supplied a local clue. Omitting the two flagged positions gives 0/27 on both sides. |
| R3 · four expressions | 1/4 vs 1/4 | Both recovered only the given word for earth without its article. The [speaker reports being instructed to write](https://portlandiator.github.io/PI_browser/?id=BH00380&paragraph=7&lang=original). Attribution of the wording needs care. |

Two more forecasters tried 28 of the S8 positions, trading places so that each saw 14 correct subjects and 14 displaced subjects. **Both conditions scored zero**, including after omitting the uncertain label. The guesses often treated the supplied letter as the initial. Many actual words begin with Mím. A comparison in which both arms fail cannot settle how informative the local object would be with a better grammatical rule.

This experiment tests recovery of already written interpretations. The selecting readers knew the answers, the prompts were curated and the forecasting models could have encountered published passages during training. The small set of independent works, the grammatical assumptions and the familiarity of several sequences limit what can be learned. The results do not establish an additional message. They suggest a narrower question for fresh texts. Does the immediately preceding image predict the words assigned to the letters better than a broad statement of the subject?

[Sources and reproduction](reproduce.md) · [All 126 positions](forecasts.md) · [Earlier source study](../order/guidance.md) · [Methods register](../methods.md)
