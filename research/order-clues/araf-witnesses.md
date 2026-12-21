# Collating X.9, al-Aʿraf

[Finding](four-ranks.md) · [First forecast](four-voices-plan.md) · [Collation plan](two-more-clauses-plan.md) · [Source files and SHA-256](araf-sources.json) · [Alignment code](araf_clauses.py) · [Results](araf-clauses.json) · [All positions in every cut](four-cuts.json.gz)

Use the [inventory, BB00003 ¶4190](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4190&lang=original), whose bracketed heading gives unit 10, gate 9, and the repeated invocation بسم الله الأعرف الأعرف. In [Bayanic C, image 66](https://bayanic.com/lib/scan/sacred/Point/Asma/two/ASMAC-066.jpg), right lines 3–5, the reading of the ninth gate of the tenth unit agrees with the inventory. AI readers differ over the separate month (ninth or tenth). This is the clearest locator. Do not infer a chapter number from the ordinal of a PDF page. The ordinal of the unit in [H, image 259](https://www.h-net.org/~bahai/areprint/bab/G-L/K/asma/KA259.jpg) is compressed. Tentative AI readings include ninth and eighth. We identify the passage by the invocation, surrounding text and next gate, without relying on that reading. The separate supplied heading is absent at the bottom of [INBA 29, printed 360](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=181).

## The first rank

The photographs can be read without accepting any inferred sequence. Mark each قل الله and the word immediately after it. Count each و attached to its following word. The first title in each copy is word 3 of the sequence. Word 3 to word 18 is an interval of 15, with 14 intervening words.

| Source | Titles in order | Title positions | Ends of the clauses |
|---|---|---|---|
| [N, printed 361, right lines 1–3](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=182) | A C D | 3, 18, 33 | عابدون · ساجدون · عاملون |
| [C, right lines 2–7](https://bayanic.com/lib/scan/sacred/Point/Asma/two/ASMAC-067.jpg) | A C B D | 3, 18, 33, 48 | عابدون · قانتون · ذاكرون · عاملون |
| [H, lines 10–14](https://www.h-net.org/~bahai/areprint/bab/G-L/K/asma/KA260.jpg) | A C B E D | 3, 18, 33, 48, 63 | عابدون · قانتون · ذاكرون · ساجدون · عاملون |

A is معروف, B موصوف, C محبوب, D مقصود and E معبود. The letter for a title is unrelated to the label of a manuscript. N is INBA 29. The [Ocean of Lights typeset text, PDF p. 309](https://oceanoflights.org/file/Bab-BKW-08-02.pdf#page=309) identifies its basis as INBA 29 and shows the same three titles. The [inventory ¶4197](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4197&lang=original) agrees. C is the scan labeled ASMAC. H is the manuscript in the H-Bahai scans and the [Internet Archive PDF, pp. 261–267](https://archive.org/download/Kitabul-Asma/kitabiasma_manuscript.pdf#page=261). We count H once. [Lambden](https://hurqalya.ucmerced.edu/node/3681/) suggests a possible origin of this 481-page scan. We have not established its provenance.

### Uncertain words in C

One further AI reading, made with no proposed words or results supplied, returned the same four **titles** and four closing words. It read يصف where an earlier reading had يوصف in I and ارتقاء where an earlier reading had ارتفاعه in IV. In each case the shorter or alternative reading introduces **one** additional word difference in the comparison with H. Both are scored, with the alternatives labelled C_alt. This uncertainty concerns the extra words in the proposed cut, not the presence or order of the titles.

### Normalized reading of H

The lines below group clauses, independent of the manuscript's line endings. The bracketed word is uncertain. The raised عند in the fourth clause is included.

<div dir="rtl" lang="ar">

قل الله معروف عند كل شيء ولا يعرف من شيء إلا الله وكل له عابدون

قل الله محبوب عند كل شيء ولا يحب من شيء إلا الله وكل له قانتون

قل الله موصوف عند كل شيء ولا يوصف من شيء إلا الله وكل له ذاكرون

قل الله معبود عند كل شيء ولا يعبد من شيء إلا الله وكل له ساجدون

قل الله مقصود عند كل شيء ولا يقصد [من] شيء إلا الله وكل له عاملون

</div>

Two masked model sessions saw only the single scan. Both returned these five predicates, verbs and terminal words. One could not see من after يقصد and the other marked it as uncertain. An informed reading includes it. That word is after all five titles. Without the raised عند in the fourth clause, the last title comes one word sooner at 62. Keeping the raised word and separating both conjunctions in each clause gives 3, 20, 37, 54, 71. Those are editorial units, independent of how the scribe distributed the ink.

### Which strings can turn one reading into another?

The program tries all possible single cuts of each stated length, with unit edit cost per joined token. It equalizes شييء and شيء and uses the inventory spelling folds for comparison. The exact first and fourth rank strings, the shortened readings and one optimal edit alignment per cut are in the compressed ledger. Repetition prevents a unique physical location being reconstructed.

| Comparison | Assumptions | Possible first words of the omitted span, one-based | Further edits |
|---|---|---|---|
| H to N, first rank, 30 words | include raised word and من | 24–30 | 1, an extra عند in H after مقصود |
| H to N, first rank, 30 words | include raised word but omit من | 24–30 | 2 |
| H to C, first rank, 15 words | include both | 46–48 | 0 |
| H to C, first rank, 15 words | include raised word but omit من | 46–48 | 1 |
| C to N, first rank, 15 words | normalized text | 24–33 | 2 |
| H to C, fourth rank, 12 words | from معروف through معبود | 8–10 | 0 |
| N to C, fourth rank, 12 words | same bounds | 8–11 | 1, علي versus اعلي |

For example, in H cutting words **30–59** inclusive leaves the first two titles and verbs, then attaches the fourth ending ساجدون to the second clause. Before both word 30 and word 60 are the same six words من شيء الا الله وكل له. This alignment also works at six other starting points within that phrase. Omitting the fourth clause alone gives the shorter C sequence. The positions for rank IV are relative to the first title and exclude the praise *after* the final title, where readings vary. A matching cut shows compatibility. The direction of copying, age of an apparent addition and identity of a putative copyist remain unestablished.

## The other ranks

The closest evidence for the grouping is the repeated invocation and the actual four headings. In the following table the numbers refer to printed pages of N, H-Bahai image numbers and Bayanic C image numbers. All scans are of Arabic. Compare orders by the base of each written form.

| Inventory | N | H | C | Observations |
|---|---|---|---|---|
| II, ¶4208 | [364](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=183) | [263](https://www.h-net.org/~bahai/areprint/bab/G-L/K/asma/KA263.jpg) | [71 right](https://bayanic.com/lib/scan/sacred/Point/Asma/two/ASMAC-071.jpg) | A C B D E, with final alifs. C and H have مثلك before the first title. C gives title positions 5, 13, 19, 25, 33 from فوعزتك with joined conjunctions, intervals 8, 6, 6, 8. |
| III, ¶4212 | [365–366](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=184) | [264](https://www.h-net.org/~bahai/areprint/bab/G-L/K/asma/KA264.jpg) | [72 left](https://bayanic.com/lib/scan/sacred/Point/Asma/two/ASMAC-072.jpg) | A B C E D as possessive abstract nouns. The photographs favor معبوديته, where the inventory reads معبوديه. Both forms are included by the specified suffix rule. |
| IV, ¶4217 | [366](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=184) | [264](https://www.h-net.org/~bahai/areprint/bab/G-L/K/asma/KA264.jpg) | [73 left, top](https://bayanic.com/lib/scan/sacred/Point/Asma/two/ASMAC-073.jpg) | A B C D E in N and H. Only A B E in C. After B, C has the praise corresponding to D in H. |
| IV, ¶4218 | [367](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=185) | [265](https://www.h-net.org/~bahai/areprint/bab/G-L/K/asma/KA265.jpg) | [73 left](https://bayanic.com/lib/scan/sacred/Point/Asma/two/ASMAC-073.jpg) to [74 right](https://bayanic.com/lib/scan/sacred/Point/Asma/two/ASMAC-074.jpg) | A separate positive verb series reads A B C E D in all three. |

In the inventory, the consecutive intervals in II, III, IV are 8, 2, 6 with joined conjunctions, or 10, 3, 7 with detached conjunctions. This is not a universal count across copies. The subsequent positive series of verbs in IV has gaps 9, 9, 9, 11. The [planned primary forecast](next-verbs-plan.md) from IV got one of the three unseen verb slots. The prespecified alternative from III got all three. The different negative verb list in IV includes يسم, and gave zero of three. [Scores](five-calls.json)

## Extent of the search

* The catalogue [BB00003](https://oceanoflights.org/catalog/BB00003_kitab-i-asma/) lists complete copies and excerpts together. [Princeton 30](https://catalog.princeton.edu/catalog/99131595486706421) covers units II–VI. The [previously checked extracts](../last-gate/witnesses.csv) at Princeton do not establish this passage. The [Bayanic A](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA473.jpg) and [F](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-718.jpg) copies end before X.
* [MacEoin's list, p. 188](https://bahai-library.com/pdf/m/maceoin_sources_babi_history_proofed.pdf#page=200) and [Lambden’s introduction](https://hurqalya.ucmerced.edu/node/3681/) identify other holdings. Cambridge Browne F.16 and F.18 warrant direct examination. We did not obtain the relevant folios at Cambridge or the British Library. Paris Arabe 5806 ends too early. The continuation and the [6141](https://gallica.bnf.fr/ark:/12148/btv1b10031479c/f5.image) and [6142](https://gallica.bnf.fr/ark:/12148/btv1b10031480r/f6.image) scans remain unverified. We could not obtain the Istanbul manuscript needed to verify coverage from the [older inventory, p. 2](https://wilmetteinstitute.org/wp-content/uploads/2018/12/Inventory-of-the-Writings-of-the-Bab.pdf#page=2). No reading is assigned to an unexamined witness.
* A search in Arabic, Persian and English did not identify a previous analysis of this exact order and the three shorter or longer readings. Indexes miss handwritten material and unpublished work. No claim of priority follows.

## Replay

Use the pinned [local inventory](reproduction.md) to generate local.tsv. With the working directory set to this study, run the command below. The photographs require visual checking. The ledger derives from the stated readings of them and cannot independently verify handwriting.

```sh
python3 araf_clauses.py /path/to/local.tsv four-cuts.json.gz araf-clauses.json
```
