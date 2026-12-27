# When the next call supplies a name

A number on a line can be meaningful even if the passage that follows it is fully legible. In [INBA 15 p. 10, right page](https://www.datocms-assets.com/74307/1659043742-inba_v015.pdf#page=7), find the small **۱۴** in line three after Ḥájí Muḥammad, in a report about a feast. Read down the same page. The text addresses **Jawád** twice, once at the beginning of a line and once near the middle of a line.

| Place | What the reader sees |
|---|---|
| [Report, BH00177 ¶27](https://portlandiator.github.io/PI_browser/?id=BH00177&paragraph=27&lang=original) | حاجی محمّد ۱۴ |
| [First call, ¶28](https://portlandiator.github.io/PI_browser/?id=BH00177&paragraph=28&lang=original) | یا جواد علیک بهائی |
| Second call, same paragraph | یا جواد افرح بذکری |
| Check | ج 3 + و 6 + ا 1 + د 4 = **14** |

The full word in the report appears in the [Bahá’í Reference Library](https://www.bahai.org/r/424782316). It also appears in brackets in the inventory. [INBA 26 p. 9, left page, penultimate line](https://www.datocms-assets.com/74307/1659038242-inba_v026.pdf#page=6) gives the number too. This is one occurrence with a known explanation. The precise question it prompted was whether someone given a number could **read to the next call and take just that word**, recovering a name without trying many plausible equivalents.

## What happened everywhere else?

[The rule before running it](local-answer-plan.md) · [All 4,785 sites](data/local-answer.csv) · [Shuffled counts](data/local-answer-null.csv) · [Program](local_answer.py)

We hid bracketed text, divided the digits from the words, and allowed exactly one choice. The first separate یا had to appear within the next 150 words. The following word in the same paragraph had to have exactly that sum. We also checked the preceding call separately. We did not try the second or third name if the first one failed. In the example above, the calls begin at words 51 and 103 counted after the figure.

| Pinned text | Digit groups | With next call | Matches | With two correct in succession | Matches going back |
|---|---:|---:|---:|---:|---:|
| Báb | 552 | 49 | 1 | 0 | 1 |
| Bahá’u’lláh | 4,233 | 1,105 | 1 | 1 | 2 |

* The **only** strict forward hit in the BH records was the example that suggested the rule.
* The other forward hit, [BB00108 ¶19](https://portlandiator.github.io/PI_browser/?id=BB00108&paragraph=19&lang=original), has the row label 17. The word after the next يا is [أيّها, ¶26](https://portlandiator.github.io/PI_browser/?id=BB00108&paragraph=26&lang=original). It is a form of address, as in “O …”, and adds to 17. The rule stepped out of the table and into another passage. This fails as a name.
* Of the three backward hits, 90 in [BH00197 ¶31](https://portlandiator.github.io/PI_browser/?id=BH00197&paragraph=31&lang=original) is part of a date, and 36 in [BH00115 ¶163](https://portlandiator.github.io/PI_browser/?id=BH00115&paragraph=163&lang=original) numbers a note. In the [Báb’s table](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1509&lang=original), **جزل** does have the assigned value 40. This is [known](../book-of-talismans.md). The backward search happens to pass over a joined یااله and another numeral. It does not reconstruct the order of the table.

After the predeclared exclusions, 38 BB and 216 BH sites still offered a next call. There was one agreement, the row label just discussed. In 12,543 of 19,999 rearrangements of values within digit length, at least one agreement occurred. The plus-one tail is **0.6272**. No duplicate of a complete retained context had to be removed. Context windows can overlap, multiple calls can concern the same person and the editions are related. The shuffle is a diagnostic only.

One real use of the device survives. One cannot assume that the next call will resolve an unexplained numeral elsewhere. The strict test does not address joined calls or the possibility of parts of a name at several locations. We did not move the word limit after seeing the failures.

## Repeat

Use the [pinned original collection](../partial-inventory/snapshot.json) in COLLECTION. The script checks the archive digests, the word-count limit and the handling of removed notes. Run from the repository root with a private output directory.

~~~sh
D=research/formula-readings
python3 -B "$D/local_answer.py" "$COLLECTION" "$OUT"
~~~

[Whole sums and individual letter values](numbered.md) · [What the numerals look like](raised.md)
