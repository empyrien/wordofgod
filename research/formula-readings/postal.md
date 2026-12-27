# What travelled in the same mailing?

[The letter itself](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/639609478/1#897361627) answers a question about how these texts fit together. The writer says that several Tablets have been entered in this letter and that a further copy was to be made so each person could receive a separate Tablet. The instruction comes **after four distinct openings**. Later, the writer reports the number sent on this occasion. We can reconstruct the four local units. The report does not give us a complete list of the shipment.

## What can be recovered

I fixed [the four divisions](postal-plan.md) before searching the copies. A second reader, Claude Code, independently made the same divisions from the selected text without seeing the matches. Here ¶ numbers count from the beginning of this individual letter in the Bahá’í Reference Library, including the numerical line.

| Part | Official ¶¶ | Evidence inside the text | Where it occurs in [BH00089](https://portlandiator.github.io/PI_browser/?id=BH00089&paragraph=13&lang=original) | Separate record found |
|---|---|---|---|---|
| A | 7–9 | Muḥammad-Taqí is addressed about a person whose name is deliberately withheld | 13–15 | None |
| B | 10–11 | The person being remembered is named Muḥammad-Taqí | 16–17 | [BH11653](https://portlandiator.github.io/PI_browser/?id=BH11653&lang=original) |
| C | 12–13 | The Pen is asked to mention Zayn al-‘Ábidín | 18–19 | None |
| D | 14–16 | Aḥmad is addressed directly | 20–21 | None |

A and B illustrate why a list of names can mislead. The very same name performs two different grammatical functions. The phrase **و نستر اسمه** in A says the name is being withheld. None of these parallels supplies it. The practical caution in ¶17 explains why names could be omitted.

I searched 23,211 nonempty inventory works and 53 typed companions, retaining all intervals passing 80% agreement in normalized letters, plus the top unsuccessful results. In all four long records, the four pieces occur in **A, B, C, D** order. Removing the opening lines or the final report marker yielded no further separate text. The prayers at the end of A and D also stayed with their surroundings.

| Copy | A | B | C | D | Copying instruction | Mailing note |
|---|---|---|---|---|---|---|
| BH00089, paragraphs | 13–15 | 16–17 | 18–19 | 20–21 | 22 | 33–34 |
| INBA 7, pages | 184–185 | 185–186 | 186 | 186–187 | 187 | 193 |
| INBA 22, pages | 272–273 | 273–274 | 274–275 | 275–276 | 276 | 282–283 |
| INBA 45, pages | 8–9 | 9–11 | 11 | 11–13 | 13 | 21 |

B occupies exactly **585 of 585** normalized letters in the separate entry. The [earlier inventory comparison](../unmarked-copies/evidence/rows.tsv#L74) already recorded the overlap. It is possible to see how such an entry could arise. The [short printing on p. 61](https://adibmasumian.files.wordpress.com/2021/01/yia.pdf#page=57) cites INBA 22 pp. 273–274, the very place where B sits **inside** the full letter. The same book prints the longer context at [pp. 124–125](https://adibmasumian.files.wordpress.com/2021/01/yia.pdf#page=120). Independent circulation of the physical copy commissioned for B is unverified. The remaining three may survive outside the data searched.

## The two numbers at the end

The [official postscript](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/639609478/1#271106897) explains that it was imprudent to send everything at once. It says **عدد واحد ١٩** Tablets, with the remainder to follow. The matching phrase **در این پوسته** means “in this mailing.” The prepared [BH00089 ¶34](https://portlandiator.github.io/PI_browser/?id=BH00089&paragraph=34&lang=original) has an extra **دو**, “two.” That is a discrepancy about the mailing itself. The number of Tablets is secure here. The number of physical packets is not specified by the shorter reading.

| Direct check of the page | Reading around the count | Date evidence |
|---|---|---|
| [INBA 7 p. 193, right, lines 6–9](https://www.datocms-assets.com/74307/1659043782-inba_v007.pdf#page=100) | واحد, nineteen, این پوسته | 19 Jumádá I, year 98 |
| [INBA 22 p. 282, lines 12–13](https://www.datocms-assets.com/74307/1659043085-inba_v022.pdf#page=142) and [p. 283, right, lines 1–3](https://www.datocms-assets.com/74307/1659043085-inba_v022.pdf#page=143) | Same, without دو | 19 Jumádá I, full year 1298 |
| [INBA 45 p. 21, lines 1–5](https://www.datocms-assets.com/74307/1659043314-inba_v045.pdf#page=23) | Same, without دو | Day less secure, 19 or 29 |
| [Printed p. 128](https://adibmasumian.files.wordpress.com/2021/01/yia.pdf#page=124) | Same shorter reading | 19 Jumádá I 1298 |

Both readers checked the manuscript images. Copies can share a source. Agreement here clarifies the variant flagged in [the earlier study of واحد](../machine/switches.md). The coincidence between **the day of the month** and **the number sent** is real in two copies. There is no instruction to use either number to order other texts. Even membership of all four in that particular dispatch is uncertain because the writer explicitly reports holding some back.

## Reproduce

Use the [common inputs](README.md), the [same official source as the heading study](heading.md), and the C++17 executable built from [page_seek.cpp](page_seek.cpp). Keep the complete texts outside the repository.

```sh
python3 -B "$D/postal.py" "$RAW" "$PREP" "$BRL" "$SEEK" "$OUT"
```

[The results](data/postal.csv) retain edit counts, paragraph and page ranges, whole-record checks and competing matches within 1,500 letters. A separate catalogue record, an independent witness and a mailed sheet answer three different questions. For related examples see [the letters with shorter versions](enclosures.md).
