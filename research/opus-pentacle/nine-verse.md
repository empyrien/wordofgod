# Nine twice, three different readings

The [forecast](nine-verse-plan.md) of **1,281** fails. One historical reader treats two nines as six letters, a separate word as a number, then adds one. A copy of the verse has only **one** nine. In a Tablet of Bahá’u’lláh two adjacent nines have different jobs in a sentence. I found no indication that the bilingual example is a general rule for reading either one.

## What Mázandarání’s page does

Look halfway down [p. 164 of Ẓuhúr al-Ḥaqq, II](https://www.h-net.org/~bahai/arabic/vol4/2tzh/2tzh164.gif). The parentheses extend across a line break. Compare [p. 188 of the later typesetting](https://www.h-net.org/~bahai/arabic/vol4/2tzh/TZHv2txt.pdf#page=188). The letters and figures correspond to

| Reading step | Contribution | Running total |
|---|---:|---:|
| ت س ع | 400 + 60 + 70 | 530 |
| ت س ع | 400 + 60 + 70 | 1,060 |
| Add two hundred | 200 | 1,260 |
| Add one | 1 | **1,261** |

The last **+1** and 1,261 are visible. Perhaps the reader took الف as *alif* (one) instead of *alf* (one thousand). That explanation is an inference. The parenthesis supplies neither a general instruction for switching methods nor a claim of authorship of the interpretation by the Báb. The typesetting appears to give تسعة تسع, although the calculation uses only three letters in both positions. Even **1,260**, obtained by stopping early, would disagree with the written result.

This is evidence **for a historical interpretation**. I do not know that this reading was intended in the poem. In the surrounding Persian the Báb introduces a report involving two people, two towns of Ádhirbáyján, and a dream, and qualifies the wording as heard. The sources below read twenty years earlier where the PI has a garbled expression and a gap nearby. The neighbouring Indian verses and the comments on rāʾ and ghayn belong to **a different quotation**. The text describes the indications as being for weak hearts. I did not identify a named author or a securely earlier copy of the second poem.

## Which words are there?

Concentrate on the number of occurrences and the placement of و. For legibility these are abbreviated readings, without reconstructing diacritics.

| Witness | Short reading | Implication |
|---|---|---|
| [BB00079 ¶43](https://portlandiator.github.io/PI_browser/?id=BB00079&paragraph=43&lang=original) | تسع تسع ومائتين بعد الف | Basis of my 9 × 9 + 200 + 1,000 proposal. No calculation supplied. |
| [INBA 64 p. 124, PDF 127, line 7](https://www.datocms-assets.com/74307/1659042201-inba_v064.pdf#page=127) | تسع و ماتین بعد الف | I can see only one nine. That would break both two-nine calculations. |
| [Ocean of Lights, PDF 12](https://oceanoflights.org/file/Bab-BKW-23-3.pdf#page=12) | تسع وتسع ماتین بعد الالف | Two nines with a conjunction **between** them. |
| [ʿAhd-i Aʿlá, p. 303](http://bluefin.live/wp-content/uploads/2021/03/AHDA.pdf#page=317), near foot | تسع و تسع مأتین بعد الف | As [predicted](nine-copies.md) from the edition that credits this source. HTTP copy, not independent verification. |
| [Ẓuhúr al-Ḥaqq](https://www.h-net.org/~bahai/arabic/vol4/2tzh/2tzh.htm), II, 164 | Two nines, then the sum above | I predicted one. The original image and the 2009 typesetting give **one** historical attestation of the calculation. |

The [three supplementary excerpt checks](nine-history-plan.md) yield no other calculation of this verse. [Asrár al-Áthár, IV, pp. 368–369](https://bahai-library.com/bahailib/430.pdf#page=186) and [HNU pp. 239–241](https://bahai-library.com/bahailib/167.pdf#page=243) have other excerpts. The PI link RHQM1.709 points past the 327 images of [the first file](https://bahai-library.com/bahailib/652.pdf). [Printed p. 709 is in the next volume, PDF 49 at left](https://bahai-library.com/bahailib/653.pdf#page=49). It has historical material about Quddús and Amír Khán. Score this citation as unresolved, not a third successful prediction of absence.

### The Tablet

The separate [forecast about BH00060 ¶14](nine-verse-plan.md) is supported at the level of **syntax**, not by a visible punctuation mark. Read the [official passage](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583992646/1) from از جمله تازه and compare [INBA 38 p. 150, PDF 152, lines 8–10](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=152). In the reported proposition,

> مقصود حضرت اعلی از سنۀ تسع تسع بعد از ظهور من یظهر است

the first nine belongs to the term "year nine" whose meaning is disputed. The second begins the proposed interpretation of that term. Bahá’u’lláh **rejects** the reported claim. It would reverse the sense of this passage to adopt it as His instruction. Neither source assigns 81 here.

## How far can the operation travel?

[The initial search](verse_date.py) covered **23,230** digital works (22,952 family labels, 9,434,264 normalized positions including digits). These comprise 651 BB, 11,661 BH, 10,908 AB and ten comparison books IT. The labels are inventory assignments. Colophons, reported speech and editorial matter are still included.

- The [exact anchors and spelling variants](history-anchor.csv) yield six overlapping matches in BB00079 ¶43 and six accidental partial endings elsewhere, all from the broad ending expression. No second match for the date, تجد امرا امره, or لا في السلف. [No other adjacent pair of fragments](history-joint.csv) completed an anchor. This extra boundary check takes up to 20 words either side, including masked breaks. It makes no claim of textual continuity.
- The [longest beginnings](history-nearest.csv) among other works reach 8/13 joined letters for the date, 6/11 for the verb phrase, 7/9 for the rhyme and 7/10 for اولاد الخلف. Work scores are the longest common **prefix** at any starting point, at least five letters. All ties with the twentieth score stay. This is a conservative spelling screen, not an exhaustive search of variant verse. None of the matches or their 50-word neighbourhoods supports an explicit subtraction. A plain هو in هو على ما سمعت is a pronoun. The inventory supplies no nearby اغفر for that line. The local windows stop at gaps and paragraph boundaries. The wider ones retain other fragments of the same work for inspection only.
- Of [82 strings beginning بعد الف or بعد الالف](history-base.csv), **19** end with a complete word [الف or الالف](date-bare.csv). Among the [three repeats](history-repeat.csv) the prayer controls IT06 and IT09 involve بعد الفراغ and بعد الفجر. They are rejected on reading. The [only complete repeated name before a separate hundred](history-tight.csv) is the original. There are zero transfer opportunities under this rule. The [20 arithmetic combinations](history-forecast.csv) for it include 1,209, 1,218, 1,260, 1,261 and 1,281. The separately anticipated 1,263, 1,269 and 1,270 do not have explicit support for this verse either.
- Two independent *positions* in the inventory of Bahá’u’lláh actually give **two hundred and sixty after a thousand**, using ordinary number words. See [BH00127 ¶4](https://www.bahai.org/r/663346011) and [ALIB 18, p. 20, PDF 10 at upper left](http://bluefin.live/wp-content/uploads/2023/05/ALIB.folder18.pdf#page=10), then [BH00516 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00516&paragraph=7&lang=original) and [pp. 133–134, PDF 66, left, line 8](http://bluefin.live/wp-content/uploads/2023/05/ALIB.folder18.pdf#page=66). Both refer to similar objections, with related wording. Neither quotes the dream. BB00030 ¶20 places the sixty before the thousand and the two hundred after it.
- At BB00011 ¶210 the number before the phrase is 315. At AB00023 ¶27 it is 500. IT02 ¶4618 has 82. Other unpaired instances involve the letter alif, a thousand, or neither sequence of smaller numbers. See all [19 rows](date-bare.csv), including the words on both sides. A reference to letters **after alif** does not by itself supply a rule for a date **after a thousand**.
- The [secondary pass](date_audit.py) recovers one particularly useful apparent exception missed through the contracted spelling ثلث. [BB00023 ¶167](https://portlandiator.github.io/PI_browser/?id=BB00023&paragraph=167&lang=original) reads three **and three hundred**. Counting it as three twice plus one hundred would split the second numeral in the wrong place. [Three other leaves resolve this with a real check on the dates](copy-weekdays.md). Even if we forced the letter rule on those two threes, it would give 1,030 + 1,030 + 100 + 1 = 2,161, missing the documented 1,303. No substitution makes this a hit.

### Reproduction

Run these from this folder, with `ROOT` the parent of the verified `collection` and `prayers` folders. Each script also accepts no arguments to run its invented controls. For the exact names and limits read their source, [the verse forecast](nine-verse-plan.md), [second forecast](nine-copies.md), [historical rule](nine-history-plan.md) and [correction](date-audit-plan.md). All per-work records remain in [the census](history-census.csv).

```sh
python3 -B verse_date.py "$ROOT" "$OUT"
python3 -B date_audit.py "$ROOT" "$OUT"
```

The tests do not resolve the textual history. An independent manuscript, the provenance of the history’s inserted calculations, and a contemporary explanation of the quoted dream would be more useful than trying extra arithmetic until a familiar year appears.
