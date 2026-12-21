# The dove, a change in the refrain, and the number 500

[Bahá’u’lláh, Sermon of Salutations, ¶22](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=22&lang=original) · [Princeton, two lines](https://iiif-cloud.princeton.edu/iiif/2/3e%2F58%2F88%2F3e5888f003904dd2bb9b3d31bb4f7348%2Fintermediate_file/660,1642,684,245/1368,/0/default.jpg) · [The Báb, a striking parallel](https://iiif-cloud.princeton.edu/iiif/2/c0%2F2c%2Fa8%2Fc02ca8c42b6c46b4b9b2f4be48a78c16%2Fintermediate_file/1416,191,298,123/1090,/0/default.jpg) · [Textual evidence](letter-witnesses.md) · [Tests of the two extra words](added-words.md) · [Reproduce](tha-reproduce.md)

**The first irregular clause names a letter.** In the Partial Inventory transcription, that name gives the number of written letters in all the preceding regular clauses. Its consonant gives the difference in length between the two parts. The two extra words also give the same number by a particular calculation. The arithmetic is exact in this version. There are serious questions about spelling, the way we found it, and whether it carries any information about word order.

## How to find it on the page

At the start of paragraph 22 read each clause from ألا إنّ through a six-letter word beginning است. There are 23 successive clauses of this shape. The space between the two fixed parts normally holds just two words.

| Row | Opening | Two central words | Extra words | Closing | Written letters |
|---|---|---|---|---|---:|
| 1 | الا انّ | براق الأحدیّة | — | قد استرفف | 24 |
| 2 | الا انّ | سمآء الصّمدیّة | — | قد استرفع | 24 |
| … | | | | | |
| 21 | الا انّ | قمر اللّقآء | — | قد استشقق | 22 |
| 22 | الا انّ | افئدة العارفین | — | قد استفرغ | 26 |
| 23 | الا انّ | عیون الواثقین | — | قد استدمع | 25 |
| 24 | الا انّ | حمامة الثّآء | بآیات الحزن | قد استنقر | 33 |

The final clause has eight words. It closes the series under this rule. The paragraph itself continues with كذلك. The [inventory PDF](https://github.com/portlandiator/PI_browser/blob/c6ce6b98de1e26023a5470980303ed132289d5c9/pdf_volumes%20-%20copy/volume_28%20Baha%27u%27llah%2C-Early-Baghdad-period-%28to-1856%29.pdf) prints the passage on PDF page 22, printed page 9. The counted text runs from paragraph words 1–138, then 139–146. The name is word 142 and the two additional words are 143–144. There is no need to choose individual words for their values to find these boundaries.

## Count it three ways

1. **Written name.** The regular block has **533** letters. Read الثّآء as الثاء, counting the hamza as a written letter worth one. The values from the right are 1 + 30 + 500 + 1 + 1 = **533**. The project used [this table](../equal-names/partners.py) before finding the passage. Compare [an example of a hamza valued at one](https://bahai-library.com/mustafa_bahaullah_announcement_quran&chapter=13).
2. **Named consonant.** The eight-word clause has **33** letters. Subtraction gives 533 − 33 = **500**, the [value of ث](https://bahai-library.com/wttp/PDF/01%20A%20Guide%20to%20Pronunciation.pdf#page=4). Once the first equality holds, this just requires the last clause to have the value of the four other letters ا ل ا ء. Eleven of the 28 spellings in the control list have this same remainder.
3. **Extra words.** بآيات الحزن, approximately “with verses of sorrow,” has five written letters in each word. The first is worth 2 + 1 + 10 + 1 + 400 = 414 and the second 1 + 30 + 8 + 7 + 50 = 96. Subtract the number of letters from their sum. **510 − 10 = 500**. This adjustment is a research hypothesis. No instruction to apply it here has been established.

This last relation is also easy to express without the difference. The ordinary six words of the last clause have 23 letters. The value of the two extra words plus those 23 letters equals the length of the regular block. Thus 510 + 23 = 533. These equations share their inputs. Multiplying separate probabilities would count the same evidence repeatedly.

## Which part survives scrambling?

Shuffle the 23 regular clauses and every number above stays the same. Reverse the two extra words or scramble their letters and their score stays the same too. In fact each letter contributes its ordinary value minus one, so adding or removing an alif changes the sum and the length equally. That explains why two grammatical forms, الحزن and الأحزان, can have identical adjusted values in context.

The change in the refrain picks out the words before arithmetic begins. The calculation could at most corroborate a choice. It does not tell a reader which word comes first. The [fixed-position comparisons](added-words.md) found no second immediate example and the [reading trial](diagonal.md) found no sustained new sentence.

## The most informative parallel

The [Báb, BB00038 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=8&lang=original) has **الثاء بآيات الثناء**. The spelling of the final word “praise” can be made by inserting ن into the name of the letter. See [Princeton MS 3, f. 193v](https://iiif-cloud.princeton.edu/iiif/2/c0%2F2c%2Fa8%2Fc02ca8c42b6c46b4b9b2f4be48a78c16%2Fintermediate_file/full/full/0/default.jpg), first line on the right. The [prayer cycle](../letter-streams/six.md) gives this example a specific context. In Bahá’u’lláh the next noun is instead **الحزن**, “sorrow.” The two instances are the only definite letter-name spellings immediately before بايات followed by a word beginning ال in the four normalized collections. A broader search finds other letter names before بايات.

This is a verbal parallel worth investigating. The two words in the Báb’s passage have adjusted value **986**, so the numerical rule fails on its closest verbal comparison. Another text by Bahá’u’lláh has the dove, the singing, and “verses of sorrows” together, without the named letter. [See the three wordings](added-words.md#what-else-could-be-read).

## How unusual is this?

The order of discovery matters. The [interval search](distance-read-plan.md) led here without naming this sermon as its goal. The [clause boundaries](diagonal-plan.md) came before the numerical observation. The phrase itself had been seen in an [earlier study](geometry.md). Both lengths and the letter name were in view when the connection was noticed. The [first numerical plan](tha-plan.md) records that history. [Later tests](letter-boundaries-plan.md) changed the comparisons while keeping the original observation visible.

| Question | Result including the original |
|---|---|
| Move the enlarged ending to each of the 24 rows with the same number as target | Six positions fit. |
| Substitute each of 28 full names in the actual position | Only الثاء fits both equations. |
| Same 138 + 8 words, same name position, inside any work | One joint result in 3,089 eligible places. |
| Same limits, entirely inside a paragraph | The same result in 77 places. |
| Use other multiples of six from 36 words up | Still only this site. Allow any starting word and 26 sites in works now fit. |
| Start at the paragraph boundary and stop at eight words around a definite name | One in 2,853 complete cases. Continuing all the way to paragraph end loses it. |
| Derive the ending from a repeated opening and closing sound or word | One in 2,004 qualifying intervals. Only 15 definite name positions in seven families. |
| Allow other repeated patterns and insertions | The same physical words twice under overlapping alignments. No second text. |

One tempting figure is **1 in 865**. Only one position in the work-wide comparison could match both equalities under any replacement. Only one of the 865 eligible name tokens in the Bahá’u’lláh stream was الثاء. Uniform reassignment gives the stated fraction. Restrict the exchange to the same paragraph-contained design and it becomes **1 in 9**. Exchange labels only within the same book and it becomes **1 in 1**, since the sermon has one eligible position. These are answers to three different artificial experiments. None gives the odds of the observation arising by chance over the research history.

**Assessment.** The clause structure and the digital arithmetic can be reproduced. The handwriting leaves several spellings unsettled. No independent repetition for a rule of this specificity has emerged. The comparison earns a place in the research record as a question for textual scholarship. It does not warrant a claim of a decipherment, intent or historical priority.
