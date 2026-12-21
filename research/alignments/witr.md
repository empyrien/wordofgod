# The same subtraction in two languages

[Question fixed after finding the pair](witr-plan.md) · [Earlier study of the Arabic address](../copy-orders/README.md) · [Code](witr.py) · [All locations](results/witr.json.gz)

**A Persian passage makes the object of an Arabic subtraction clearer.** Both works give the number of *witr*, mention subtracting dāl, and invoke the number of *kull-i-shayʾ* (all things) in the same paragraph. They do very different things with the surrounding words.

| Source | In reading order, with connecting text omitted | What the passage establishes |
|---|---|---|
| [Book of Names X.4, ¶4093](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4093&lang=original) | عدد الوتر … في ارض الصاد … بعد نقص الدال … عدد كلّ شيىء | The numerical address, the land of Ṣād, the deduction, then a conditional direction to write in one’s own hand. The next gate [refers back to this text](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4120&lang=original). |
| [Work catalogued as Kitābu’l-Ḥuzn, ¶9](https://portlandiator.github.io/PI_browser/?id=BB00242&paragraph=9&lang=original) | بعدد کل شئ … مطابق عدد اسم وتر بنقص عدد دال | After a prayer instruction, a Persian passage mentions arrangement according to the number of all things, then explicitly the number of **the name witr** less the number of **dāl**. There is no intervening Ṣād. |

### Why the second passage helps

In the first passage, Ṣād is closer to the subtraction than *witr* is. Does one subtract from the place or the first number? The other text gives us the same operand and subtraction **without the place**. This is positive evidence for taking *witr* as the starting word. It also gives the form وتر without the article. It does not decide every spelling convention.

| How the reader counts | Calculation | Result | Fits in the existing 1,980 single and paired name strings |
|---|---|---:|---:|
| Count the name وتر and the **letter** د | 6 + 400 + 200 − 4 | **602** | 4 |
| Count the name وتر and the **spelled name** دال | 606 − (4 + 1 + 30) | **571** | 0 |
| Keep the article on الوتر, subtract د | 637 − 4 | **633** | 0 |
| Count the two written Arabic words including both articles | 637 − 66 | **571** | 0 |

The extension from د to دال adds 31, exactly the value of ال. So counting الوتر minus دال also gives 602. Agreement of two sums can be caused by that cancellation. The conventional letter reading was used in the earlier work, before this comparison. Its four candidates are Muḥammad or Nabíl with Taqí in either order. The closed vocabulary is deliberately small. Absence from it does not refute 571. Neither passage prints an answer of 602 or names the same individual in clear text. The letter begins by addressing Jawād. It would be unsafe to equate the addressee with the person in the Persian sentence.

## Verify the copies

- In [INBA 29, written p. 332](https://afnanlibrary.org/d/inba_v029/?page=167), left, first four lines, the Arabic address and instruction sit at the end of the gate. The new gate starts immediately below. See [the earlier reading and other copies](../copy-orders/README.md).
- In [Princeton 3, image 162](https://iiif-cloud.princeton.edu/iiif/2/8a%2Ffe%2Fbb%2F8afebb2de16a4f04a04b1e4fc0ac3889%2Fintermediate_file/full/full/0/default.jpg), the opening covers 156v–157r. Look at the **left** page under 157, lines 5–8 of the main text. The line with ۲۹۸ and رحمن is followed by the Qurʾānic reference, then the number of all things and the deduction. I read the names وتر and دال and the subtraction between them. Some intervening words concerning the person are much less clear to me. The relevant lines form a continuous block, with no visible change of hand or new heading before the subtraction. A fresh opening follows lower down. The heading on the right addresses Jawād. The [inventory title](https://bahai-library.com/inventory/BB00242/) is not itself a signed attribution or a claim that this is the Arabic gate.
- The [Princeton catalogue record](https://catalog.princeton.edu/catalog/99131595489406421) describes this item as an unidentified text with a questioned attribution. The inventory identifies it as an extract. I could not collate a second Persian copy. The local transcript is visibly imperfect in its rendering of the Qurʾānic quotation. No conclusion here requires reconstructing those words.

## Is this just duplicated wording?

The [index](results/witr.json.gz) covers 28,094 Báb paragraphs, 78,882 Bahá’u’lláh paragraphs, and 41,578 ‘Abdu’l-Bahá paragraphs. Across them 72 tokens matched the specified forms of وتر, distributed 55, 16 and 1. **Two** have one of the chosen subtraction expressions within twelve words in the same paragraph. Both of these also have dāl in that span. The phrase for counting all things begins 19 token positions after the target in X.4 and 15 before it in the Persian paragraph. These distances are offsets in normalized text. We had no prior reason to predict either distance. No sampling probability can be assigned to this pair after finding it.

| Comparison | Longest exact run in normalized words |
|---|---|
| Letter, 818 words vs X.4, 2,069 words | Three words. All three ties are short formulas. |
| Letter vs X.5, 1,741 words | Four words, انا الله لا اله. |
| Letter vs any other paragraph in the three collections, without crossing boundaries | Ten words, [Persian Bayān ¶46](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=46&lang=original). There were 1,450 maximal matches of four or more words, counting locations. |
| Letter ¶9 alone vs any other paragraph | Six words, the ending of the Qurʾānic response in [Book of Names ¶4552](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4552&lang=original). |

This rules out a long **verbatim** shared passage in the staged versions. It cannot exclude paraphrase, abridgment or a common earlier source. A distinction between Persian and Arabic plainly lowers the amount of exact shared wording possible.

### The advance checks

1. **298 and Raḥmān.** The Persian passage states the count and name together. رحمن gives 200 + 8 + 40 + 50 = 298. X.4 has the name twice without that numerical direction. X.5 has neither. Only the Persian example has the joint explicit digit and name under this screen. The broader number-of-Raḥmān search found [BB00001 ¶895](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=895&lang=original), [BB00003 ¶¶5310–11](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5310&lang=original), this letter, and a false match of وعده in BH01161. The word screen is sensitive to spelling and tokenization.
2. **Qurʾān 2:156–157.** The Persian transcription garbles part of [2:156](https://quran.com/2/156). In the photograph the citation is recognizable, followed by [2:157](https://quran.com/2/157). Neither gate has the pair. X.5 ¶4099 has only the common ending about the rightly guided. Words for grief occur in all three units, with أسف in X.4 and حزن in the letter. I found no explicit reference in the letter identifying the Arabic gate.
3. **Other addresses.** The counted نازع and فتيق with its increase of three returned the original examples alone. Counted rāʾ followed by bāʾ gave six sites including both known addresses. The reverse appears once as part of a longer list in BB00003 ¶4268. The one surface hit for a spelled 602, BB00035 ¶18, continues to 662. No isolated 602 is verified. Neither the absence of more hits nor a count of raw strings proves exclusivity.
4. **Continuation.** The words immediately following the two dāl expressions are انكنت (written together in the Arabic transcript) and بوده in Persian. Each continues its own local syntax. No instruction selects a cross-text reading order. No additional sentence was recovered.

The repeated operation is the finding. The wider sequence of operations did **not** repeat. The most useful further witness would identify the person or quantity in the Persian phrase independently of its number. For someone reviewing the project, the [earlier name search](../copy-orders/README.md) and the [masked test that brought this pair to light](remainder.md) are both needed.
