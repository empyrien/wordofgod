# Two short lists of the 361 names, and a third

The *Kitáb-i-Asmáʾ* gives one name of God to each of its 361 gates. The project has relied on one short index of them, BB00016. This study compares it with **BB00352**, a list of names by month that had not been used here as a witness, and then with the table Browne printed in 1892 from the scribe's index of his two volumes.

## Results

- **The two short lists agree at 345 of 361 places** (95.6%): 332 with the same letters and 13 where only the dots differ. Eight differ by one letter and eight have another name.
- **IV.19 is الأجزل.** At IV.18 and IV.19 BB00016 repeats the words of I.18 and I.19, as if the copyist's eye had slipped to the same gates of unit I. BB00352 has عاون and جازل. BB00003 ¶¶1665–1666 has أجزل and المجزل. Browne prints مجذل, one dot away.
- **The names behind earlier findings are safe.** The seven cells of the [six titles](../alignments/six-titles.md) agree in both lists. So do the places of the [two highest names](../two-names/README.md).

| Forecast, [committed](index-plan.md) in `3e54aaeb` | Result |
|---|---|
| **F1** At least 90% same or dots only | Right, 95.6% |
| **F2** BB00352 has two different names in at least four of six repeats of BB00016 | Right as scored, 4 of 6. One of the four rests on an editor's query in brackets at V.3 |
| **F3** Headings favour BB00352 where the lists have different names | Two headings only, IV.18 and IV.19. Both favour it |
| **F4** The seven cells of the six titles agree | Right |
| **F5** The two highest names keep their places | Right |

## Were all the names different?

Each short list repeats a few names, mostly in different places. That suggested a rule: the original had no repeats, so where the lists differ, take the reading that does not repeat. Six names followed from it, [committed](distinct-plan.md) in `f6b78ccb` before I opened Browne's table.

| Gate | Forecast root | Browne | |
|---|---|---|---|
| V.3 | فصل | فاصل | right |
| XI.18 | جدد | جاود | wrong |
| XIII.3 | سخط | سخاط | right |
| XIV.3 | صبب | صباب | right |
| XVIII.10 | زجو | زجاء | right |
| XIX.2 | دبق | وباق | wrong, a third name |

**Four of six settles nothing.** The plan needed five to support the rule and three to count against it. Guessing between two readings gives four or more about a third of the time. The plan also asked for gate openings. Browne supplies names from a scribe's index, because his copies have no text at any of these six gates. Two of the names, V.3 and XVIII.10, depend on dots in print.

## Every place where the two short lists differ in root

Browne's forms are *mufʿil* in some units and *fiʿāl* in others. The comparison is by root. *Heading* is the name in BB00003 where it survives.

| Gate | BB00016 | BB00352 | Browne | Heading | Browne supports |
|---|---|---|---|---|---|
| II.19 | شادد | شاهد | شديد | اشدد | BB00016 |
| III.7 | واتر | واثر | وتر | اوتر | BB00016 |
| IV.18 | سالط | عاون | معين | اعون | BB00352 |
| IV.19 | عاون | جازل | مجذل | اجزل | neither |
| V.4 | فاوق | فارق | فارق | افرق | BB00352 |
| V.10 | فارح | فارج | مفرج | افرج | BB00352 |
| VI.4 | طارز | طارر | مطرز | اطراز | BB00016 |
| VII.1 | صداق | صادق | صادق |  | BB00352 |
| VII.13 | نافذ | ناقذ | منقذ |  | BB00352 |
| IX.8 | راسل | راصل | مرسل | ارسل | BB00016 |
| X.6 | حايط | حابط | محيط | احيط | BB00016 |
| XI.2 | سارح | سارخ | مسرح | اسرح | BB00016 |
| XI.7 | راغب | راعب | راغب |  | BB00016 |
| XI.18 | جادد | جاود | جاود |  | BB00352 |
| XII.12 | ناتق | ناطق | نطاق |  | BB00352 |
| XII.17 | ازد | زايد | زياد |  | BB00352 |
| XIII.3 | ساخط | ساقط | سخاط |  | BB00016 |
| XIV.3 | سابب | صابب | صباب |  | BB00352 |
| XV.3 | عازل | عارل | عزال |  | BB00016 |
| XVI.4 | مانع | زادد | زداد |  | BB00352 |
| XVI.7 | هازي | هاري | هزاء or مهزئ | اهزء | BB00016 |
| XVI.8 | تارك | نارك | تراك |  | BB00016 |
| XVI.19 | خازي | ساذج | خزاء | | BB00016 |
| XVII.11 | حافف | خافف | حفاف | | BB00016 |
| XVIII.1 | ذارع | وازع | وزاع |  | BB00352 |
| XVIII.8 | فارر | قارر | قرار |  | BB00352 |
| XVIII.10 | راجي | زاجي | زجاء |  | BB00352 |
| XIX.2 | دابق | داين | وباق |  | neither |

Browne sides with each list 13 times and with neither at IV.19 and XIX.2. At IV.19 his form is one dot from BB00352. Neither short list is simply better.

At fifteen or so other gates the two short lists agree and my script does not match Browne's form. Some of these are misprints or irregular forms, such as قاتح for فاتح at IV.2 and قداد for قادر at I.16. Others look like real differences: X.4 آلف against آسف, XII.2 بناء against نابي, XIV.7 بلاد against بالر, XV.5 حذف against خالف, XV.17 نشاء against ناشد and XVIII.19 جبار against حابر. [witnesses.csv](witnesses.csv) has all 361 rows.

## Limits

One reader copied Browne's names from page images, and nobody has checked them. BB00016 and BB00352 are typed texts. I have not seen a manuscript of either. The three lists may share an ancestor, so agreement shows careful copying and not the Báb's own order.

[Comparison script](index.py) · [Rows](index.csv) · [Browne's table](browne.csv) · [Where the missing gates went](missing-gates.md)
