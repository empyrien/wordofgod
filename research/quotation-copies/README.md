# Which copy of the commentary on Joseph do Bahá’u’lláh’s quotations follow?

Bahá’u’lláh and ‘Abdu’l-Bahá quote the Báb’s commentary on the Sura of Joseph, the *Qayyúmu’l-Asmá’*, in many of their writings. An [earlier study](../changed-word-reading/README.md) found that these quotations differ from the manuscript INBA 3 at sixteen places, and that a second typed text, BB00002, has the quotation’s wording at eleven of them. [Frontier 5](../frontiers.md) predicted that two photographed copies, Princeton 41 and the Bayanic scan, would have it too, and that this would show which family of copies the quotations follow. Any test that reads the two authors side by side needs to know which text of the commentary to use.

**Result.** The prediction about the eleven places is right. The conclusion drawn from it is not supported.

- Both photographed copies have the quotation’s wording at all eleven places. INBA 3 stands alone there.
- The eleven places were chosen because INBA 3 differs. When the quoted passages of Princeton 41 are read in full, that copy turns out to have slips of its own. It differs from the quotations at 11 places, against 14 for INBA 3 over the same words. The test asked for at most half as many.
- No copy examined here is shown to be the one the quotations follow. Where they disagree, the quotations usually have the wording that most of the copies share.

The [protocol](protocol.md) fixed the rules before each part. This is a study of how a text was copied. It says nothing for or against a cipher.

## Three texts side by side

The earlier count looked only at places where a quotation differs from INBA 3. [`three_texts.py`](three_texts.py) also counts the places where the quotation agrees with INBA 3 and the second text differs. It looks for quoting passages twice, once starting from each text, and so adds two passages that the earlier search missed (BH00159 ¶17 and BH01154 ¶3, both quoting chapter 58). INBA 3 is the typed transcription, with one word of chapter 30 corrected from the photographs.

| In 18 passages with at least ten compared words | Places |
| --- | --- |
| Quotation and second text agree against INBA 3 | 9 |
| Quotation and INBA 3 agree against the second text | 3 |
| INBA 3 and the second text agree against the quotation | 4 |
| All three differ | 1 |
| The quoting texts disagree with one another | 2 |

The rule asked for at least twice as many places in the first row as in the second, and for more of them in over half of the chapters. Both conditions hold: nine against three, and three chapters of five (28, 54 and 57). This is mild support for a text nearer to the second one. [`places.csv`](places.csv) lists the places and [`passages.csv`](passages.csv) the passages.

Two of the places in the second row, both in chapter 4, were not new to me. An [earlier page](../text-families/witnesses.md), which I had read that day, mentions them.

## The two photographed copies

Four language-model readers, two for each copy, looked up nineteen places: the sixteen of the earlier list and the three where the quotation agrees with INBA 3. They saw the wordings in random order and were not told where any came from ([instructions](reader-instructions.md), [places](reader-places.md)). The two readers of each copy gave the same answer at all nineteen places.

| Chapter | INBA 3 as typed | Second text | Quotation | Princeton 41 | Bayanic scan |
| --- | --- | --- | --- | --- | --- |
| 4 | مرتفعين | مرتفعا | المرتفعين | مرتفعا | مرتفعا |
| 4 | حيتان | حيطان | حيتان | neither: جنتان in the margin | حيتان, over a correction |
| 4 | لصاحبيه | لصاحبه | لصاحبه | **لصاحبه** | **لصاحبه** |
| 4 | إنكما | أيكما | إنكما | إنكما | أيكما |
| 28 | بالحق هنالك | بالحق الأكبر هنالك | بالحق الأكبر هنالك | **as the quotation** | **as the quotation** |
| 28 | سم من الإبرة | سم الإبرة | سم الإبرة | **سم الإبرة** | **سم الإبرة** |
| 28 | على الحق بالحق | بالحق على الحق | بالحق على الحق | **as the quotation** | **as the quotation** |
| 29 | على نفس | على نفس | لنفس | على نفس | على نفس |
| 30 | هذا | هذه | هذه | **هذه** | **هذه** |
| 54 | لما قدر | لما قد قدر | لما قد قدر | **لما قد قدر** | **لما قد قدر** |
| 54 | أبواه | أبويه | أبويه | **أبويه** | **أبويه** |
| 57 | حرفا في | حرفا من | حرفا من | **حرفا من** | **حرفا من** |
| 57 | فوق | فوق | ما فوق | فوق | فوق |
| 57 | السر | الستر | الستر | **الستر** | **الستر** |
| 57 | الأنفس في | في الأنفس | في الأنفس | **في الأنفس** | **في الأنفس** |
| 57 | فيومئذ | فيومئذ | فسوف | فيومئذ | فيومئذ |
| 57 | زمرا | زمرا | رمزا | رمزا | رمزا |
| 58 | بشيء | شيء | بشيء | شيء | شيء |
| 58 | أفديت | فديت | فديت | **فديت** | **فديت** |

The eleven predicted places are in bold. [`readings.csv`](readings.csv) has what each reader saw and where.

- **Prediction 1 holds.** Each copy has the quotation’s wording at eleven of eleven.
- **Prediction 2 fails at one place of four.** Neither copy was expected to have a wording that only the quotation had. In chapter 57, verse 11, both copies have «رمزا» (“as a symbol”), as the *Kitáb-i-Badí‘* quotes it. INBA 3 and the second text have «زمرا» (“in companies”). The two words differ only in which letter carries the dot. I checked all three photographs, and INBA 3 does have its dot on the first letter.
- **The test that could reject the idea did not.** It needed two places, in different chapters, where both copies share with the second text a wording that the quotations lack. There is one under the rule, «شيء» for «بشيء» in chapter 58. The first row of the table comes close to being a second. There the quotation and INBA 3 both have the ending *-ín* and the other three have *-an*. The rule had put that row in another class because the quotation adds the article, so I noticed this only afterwards and do not count it.

The nineteen answers agree too well with the prediction to leave it there. They show that INBA 3 is alone at eleven places. The simplest explanation is that INBA 3, or a copy behind it, changed those words. Three copies that all kept the older wording need not be related to one another, or to the copy Bahá’u’lláh used.

## Princeton 41 read in full

The places above were chosen where two typed texts differ. A slip found only in Princeton 41 could not appear among them. Two further readers therefore transcribed all the quoted stretches of that copy, knowing only the first and last words of each ([instructions](transcription-instructions.md), [transcriptions](transcriptions.json)). [`full_passages.py`](full_passages.py) compares them with the quotations in the same way as the two typed texts.

| Places that differ from the quotations | As run | After checking |
| --- | --- | --- |
| INBA 3 | 14 | 15 |
| Princeton 41 | 11 | 12 |
| Second text | 9 | 9 |

The prediction was that Princeton 41 would have at most half as many as INBA 3. It has more than three quarters as many, and **the prediction fails** on either count.

The second column was added after the first was known. It puts back a sentence of chapter 28 that stands in the margin and that one transcriber left out, corrects one word that both transcribers misread in chapter 28 («رسم» for «سم», where the photograph has a single *rá’*), and includes one to three words that the first count dropped at the edges of three passages. All places are in [`full-passages.csv`](full-passages.csv).

Sorted by which texts differ from the quotation, after checking:

| Text or texts that differ from the quotation | Places |
| --- | --- |
| INBA 3 alone | 9 |
| Princeton 41 alone | 5 |
| Second text alone | 1 |
| Princeton 41 and the second text | 2 |
| INBA 3 and the second text | 1 |
| All three | 5 |
| Divided or not settled | 2 |

The five found only in Princeton 41 are «بماء» for «الماء» in chapter 4, «بريئا» for «مرئيا» in chapter 24, «سكرات» for «سكران» and a missing «قد» in chapter 28, and «حورية» for «لحورية» in chapter 29. At fifteen of the 23 settled places a single copy is out of step and the quotation sides with the other two.

## What to use in a comparison of the two authors

- Do not rely on INBA 3 alone. At nine places in these few passages it has a wording that no other text here supports.
- Do not replace it with Princeton 41 alone either. Use all three and prefer the wording that two of them share. In these passages that rule gives a different wording from the quotation at seven places and no answer at one, against nine for the second text, 12 for Princeton 41 and 15 for INBA 3. It was worked out on the same places and has not been tried on others.
- The Bayanic copy is probably recent. It is written on ruled paper, and at one place both readers describe white correction fluid. It agrees with Princeton 41 at 17 of the 19 places. It should not be counted as a second independent witness until its source is known.
- The second text differs from both photographed copies in chapter 4 («حيطان») and in chapter 57 («زمرا»), so it is not a plain transcript of either.

## Limits

- The passages hold about 400 different words of the commentary. Several places stand in the same sentence. The counts are small, and no p-value is given.
- All readers were the same language model, Claude Opus 5.5. The two transcribers made the same mistake at one word, which shows that agreement between them is not proof. A person who reads Arabic manuscripts should confirm the table.
- The Bayanic images are small (about 860 by 700 pixels for two pages). Both readers were less sure of «لصاحبه» there.
- The quotations are themselves known from typed and printed texts, and their editors may have corrected them against a copy of the commentary. «ما فوق», «فسوف» and «لنفس» have no support in any copy seen here. They may be Bahá’u’lláh’s own wording, a lost copy’s, or a slip in the quoting text.
- A quotation made from memory could produce the same mixed pattern.

## What would settle it

An early dated copy would help more than further counting. The [list of manuscripts](https://hurqalya.ucmerced.edu/node/2721/) names several. The places to look up first are those where the quotation has no support, or only divided support, in the copies seen here: «المرتفعين» (chapter 4), «لنفس» (29), «ما فوق», «فسوف» and «رمزا» (57), and «بشيء» (58). A copy that has most of these would be a real candidate.

## Rerun

Python 3.9 or later, no packages. The inputs are those of the [earlier study](../changed-word-reading/README.md). The photographs are at [Princeton](https://catalog.princeton.edu/catalog/99131595485606421) and [Bayanic](https://bayanic.com/lib/scan/sacred/Point/Qayum/Qayyum102.jpg). They were viewed online and are not copied here.

```sh
python3 three_texts.py inba3.txt quran.json COLLECTION .
python3 make_kit.py reader-places.md key.json
python3 compare.py key.json readings.json readings.csv results.json
python3 full_passages.py inba3.txt COLLECTION passages.csv transcriptions.json full-passages.csv full-passages.json
```
