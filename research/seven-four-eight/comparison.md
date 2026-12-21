# What comes up when we search for the products?

This search retains every numeral hit, including page and reference numbers, isolated parts of larger numbers, monetary amounts and unrelated uses of *ḍaraba*. The raw counts are upper bounds on relevant matches among detected forms. A spelling or a multiplication expressed another way can escape this search.

| Panel | Records | 56 | 224 | 228 | All required terms near the stated total | Operation near all three factors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Báb | 617 | 2 | 3 | 3 | 1 | 1 |
| Bahá’u’lláh | 11,417 | 2 | 0 | 0 | 0 | 0 |
| ‘Abdu’l-Bahá | 10,908 | 2 | 0 | 1 | 0 | 2 |
| Shaykh Aḥmad | 150 | 3 | 0 | 0 | 0 | 3 |
| Siyyid Káẓim | 149 | 4 | 0 | 0 | 0 | 11 |

[20 numeral matches](numbers.csv) · [17 operation matches](other-products.csv) · [All counts](total.json)

**Which hits matter?** Only BB00061 ¶13 has an indicated product in the immediate presence of all the required terms. This was our starting passage. The *Ishrāq* at BB00042 ¶37 gives 56 after multiplication but lacks a literal seven within 128 words. The stations are numbered across the rest of the explanation. It therefore **fails** this short-distance test even though [a fuller reading](../seven-paradises/README.md) explains how 56 can arise.

* Both 56s in Bahá’u’lláh are reference digits in the line and notes of [BH00115](https://portlandiator.github.io/PI_browser/?id=BH00115&paragraph=59&lang=original). The only 228 in ‘Abdu’l-Bahá concerns money. AB00328 ¶6 has real multiplications, including five by nine. The words for seven and eight close by are incidental to this ratio. The two other occurrences of 228 in the Báb accompany the same wording about a Siyyid in Yazd.
* [BB00268 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00268&paragraph=10&lang=original) has 313 and 224 with *hayākil*. See [M. Norozi’s edition and provisional translation, pp. 5–6](https://bahai-library.com/pdf/b/bab_norozi_epistle_quddus.pdf#page=5). It gives no multiplication here. [BB00005 ¶¶1515–1516](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1515&lang=original) is the familiar table of the seventh and eighth figures. Each has 224. The **first** occurrence of 56 in the Báb in file order is part of the second figure of that table. A [separate check](../seven-meets-eight/plan.md) tests the two coordinates and the baseline frequency of coincidences. This is not grounds to emend the Morning Prayer.
* Earlier uses of 56 include inheritance calculations (SA132 ¶25) and four times fourteen (SK102 ¶394). SA058, SK063 and SK145 also illustrate component numbers inside larger phrases. For the operation-centred search, SA002 deals with a sequence to nine, SA036 measurement and SA058 the sides of a numerical figure. SK010 has the thirty names and twelve pillars. Other loose matches include the striking of a comparison or the placing of a wall. The important earlier analogue in SK006 ¶1218 is the treatment of the seven grades in a report to Jābir, detailed [in the study](README.md). Its **ثمانية وعشرون** is *twenty-eight*. A token match for eight here does not demonstrate an eightfold hierarchy.

## Reproduce

Use Python 3.12 and the [two shared input directories](../the-four-birds/reproduction.md). From this folder run `python3 -B verify.py /path/to/PI_browser/data/collection /path/to/docx`. [The verifier](verify.py) checks the boundaries, distinguishes an eight inside 228 from separate evidence for the factor, and regenerates all three files in a temporary directory for byte comparison.

[products.py](products.py) gives the finite lists of number forms and operation words. It normalizes script and digits through the shared reader. Look up to 128 tokens on either side of the **entire** numeral phrase. Require a listed multiplication word plus seven and eight, and additionally four for both three-digit products. For the other-products table start at each multiplication word and look separately for four, seven and eight using the same distance, regardless of product. These loose proximity checks are deliberately permissive. The earlier panels include composite books and quotations. Related records, or different manuscript copies, are not independent statistical trials.
