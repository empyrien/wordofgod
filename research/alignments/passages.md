# When two catalogues contain the same words

**A passage found under the Báb can contain a quotation from Bahá’u’lláh.** Before treating a second occurrence as confirmation, check who is speaking. In one case the printed page settles that question directly.

[All matched intervals](results/parallels.tsv) · [203 paragraphs to check before splitting the collections](results/overlap.tsv) · [Individual blocks](results/citations.json) · [Variant wording](results/variant-gaps.json)

## The page that makes the problem visible

In the [inventory record for the Báb’s letter concerning Mullá Ḥusayn](https://portlandiator.github.io/PI_browser/?id=BB00322&paragraph=6&lang=original), ¶6 introduces words from the Tablets of Abhá and ¶8 introduces another passage. Paragraph 9 shares **65 words in three exact blocks** with [Bahá’u’lláh’s Tablet of Vafá, ¶13](https://portlandiator.github.io/PI_browser/?id=BH00354&paragraph=13&lang=original). The [printed history, vol. III, p. 142, lower half](https://bahai-library.com/bahailib/497.pdf#page=154) shows the transition into the editor’s remarks and quotations. The number in the inventory publication field points to the start of the extract. The page that matters here is PDF image 154. Compare the [original-language Reference Library passage](https://www.bahai.org/r/636622686).

This is a source boundary issue. The words are in a historical work quoting both authors. One cannot infer that the Báb’s letter quotes a later Tablet from a match inside this file.

## What the search actually recovered

We used distinctive [matched pieces](geometry.md) in 12,309 records. Remove pieces containing a run of five words also in the specified Qur’anic text. Require at least three pieces and 19 exact shared words, with no gap of more than 76 joined words on either side. Keep the order within each piece. Try both forward and backward orders of pieces. Closely related inventory families are reported separately. [Rule fixed before measuring](citation-plan.md) · [Code](citations.py)

| Question | Answer for uncontested pieces |
|---|---|
| How many sequences run in the same order across the two labels? | 70 from 49 pairs of records, plus four within families |
| How many run in reverse order? | Zero |
| How often is a speech or attribution cue among the 38 preceding words on the BH side? | 63 of 70 |
| Do distinct letter histograms between matched pieces give equal values? | 0 of 182 gaps, or 0 of 168 distinct comparisons. The latter average .53 under 9,999 matched alphabets. |
| How often do the next six, twelve or nineteen words agree? | 2, 0, 0 respectively. The two are continuations of 7 and 11 words already within repeating quotations. |
| What if one isolated run of at least nineteen words counts? | Another 31 runs outside shared families, six reaching six more words, none reaching twelve. |

The longest case led back to [the Persian Bayán](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1078&lang=original) without using the passage reference. The [receiving work explicitly specifies VI.8](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=146&lang=original). The final screen gives 253 words in 26 blocks, spanning BB ¶¶1078–1083 and BH ¶¶147–150. Before the Qur’anic filter there were 28 blocks in the longer alignment. A reference to reading a unit every nineteen days is in that material. A direct citation explains the order.

### All seven cases that missed the automatic introduction test

The cue list was deliberately short. Missing a label in the immediate vicinity does not establish a hidden connection.

| Records | Matched words | What to check |
|---|---:|---|
| [BB00554](https://portlandiator.github.io/PI_browser/?id=BB00554&paragraph=1&lang=original) and [BH00011 ¶60](https://portlandiator.github.io/PI_browser/?id=BH00011&paragraph=60&lang=original) | 120 | Prayer after قل in the *Tablet of the Sun of Truth*. Compare [Selections from the Writings of the Báb](https://www.bahai.org/r/596577237). Both catalogue records already point to [one translation](https://www.bahai.org/r/361415737). Shared wording is established. The direction of borrowing and attribution require further evidence. |
| [BB00381 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=2&lang=original) and [BH04458](https://portlandiator.github.io/PI_browser/?id=BH04458&paragraph=1&lang=original) | 114 | The prayer that prompted the [comparison of circles](circles.md). A previous [discussion of attribution](https://bahai-library.com/bahaullah_daira_haykal) is explicit. |
| [BB00002 ¶69](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=69&lang=original) and [BH00135 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00135&paragraph=2&lang=original) | 83 | Commentary on a known passage. [Previous witness comparison](../text-families/witnesses.md) |
| [BB00078 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00078&paragraph=12&lang=original) and [BH00004 ¶709](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=709&lang=original) | 75 | [*Kitáb-i-Badí‘*, p. 179](https://bahai-library.com/bahailib/343.pdf#page=189) introduces the words with a form of “as He has said”, then gives the Persian explanation. |
| BB00322 ¶9 and BH00354 ¶13 | 65 | The editor’s explicit attribution described above |
| [BB00012 ¶157](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=157&lang=original) and [BH00002 ¶260](https://www.bahai.org/r/321027406) | 45 | *Kitáb-i-Íqán* identifies a commentary on Há. The inventory source is indexed as *Ṣaḥífiy-i-Ja‘faríyyih*. The identification of the works is a distinct question. |
| [BB00095 ¶22](https://portlandiator.github.io/PI_browser/?id=BB00095&paragraph=22&lang=original) and [BH00006 ¶117](https://www.bahai.org/r/201101287) | 29 | The preceding Persian expressly introduces a prayer. |

For the other seven of the ten largest chains, the receiver supplies explicit cues. Besides VI.8, compare BB00078 against BH00217 ¶15, BH00004 ¶411 and BH00074 ¶15, BB00005 against BH00004 ¶491, BB00002 against BH00004 ¶438 and BB00506 against BH00005 ¶228. Some matches end inside the cited text. Only the ¶411 and ¶709 examples give six or more further identical words after the retained chain. All six isolated extensions also come from BB00078 ¶11. Repeated material shared across many records can extend past a selected distinctive block without providing new language.

## The 360 and 361 test

In 35 gaps one to five points apart, a recurring difference was **كلشئ** against **كل شيء**. The first has ك 20 + ل 30 + ش 300 + ئ 10 = **360** by the project's seated-hamza convention. The second has ي 10 followed by ء 1, giving **361**. Spaces add nothing. Five entire gaps have this pair of totals. A sixth has the same change plus بامره. This question was [fixed after seeing the spelling difference](one-letter-plan.md).

**Predict from the record’s other paragraphs.** Remove all 203 paragraphs touched by any listed interval. Count only the two literal endings and allow the declared single-letter prefixes on كل. Use the commoner spelling in each record to predict the held passages. There were four decisive majorities and one abstention. Each majority matched the held spelling.

| PI ID | Other short spellings | Other long spellings | Held paragraphs and actual form |
|---|---:|---:|---|
| BB00078 | 13 | 0 | 12, 15 and 16 · short |
| BB00551 | 8 | 0 | 22 · short |
| BH00004 | 0 | 98 | 413 and 709 · long |
| BH00217 | 0 | 3 | 14 and 15 · long |
| BH00373 | 0 | 0 | 7 · long. The separate noun alone has one long occurrence. |

The inventory uses both forms in both author classes, with additional spellings recorded separately. At the two selected endings alone BB has 2,854 short and 3,644 long. BH has 70 and 3,081. The [library’s Báb selections](https://www.bahai.org/fa/library/authoritative-texts/the-bab/selections-writings-bab) have 120 long and zero short on that definition. File, publication and author are confounded.

### An exact context check

Use the same five words on each side of the phrase inside one paragraph. Match only this expression across its two spellings. Exclude all instances of a context in a record when forecasting its form. Among 94 contexts shared by two or more records, 12 cross the two author labels. Excluding same-family matches leaves eleven, eight short to long only, two agreeing only, and one with both outcomes. Only **two** survive when all five motivating records are excluded and same-family pairs are removed. One agrees and one differs. With the marked paragraphs set aside, 12 of 16 individual occurrences among cross-author contexts had a majority forecast and all twelve were right, with four abstentions. For three words on each side the corresponding figures are 30 right and six abstentions. Related documents and recurring phrases prevent an independent-trials inference. [All contexts and source positions](results/spellings.json)

**Textual check.** [BB00078 ¶16](https://portlandiator.github.io/PI_browser/?id=BB00078&paragraph=16&lang=original) has repeated short forms. [Another edition of the Báb’s letter to Mullá Báqir](https://oceanoflights.org/bab-camb-21-035-044-ar/) gives the full spelling by يعرف, as does [the quotation in the *Kitáb-i-Badí‘*, printed p. 103](https://bahai-library.com/bahailib/343.pdf#page=113). Compare [Bayanic prayer 102, lines 3–6](https://bayanic.com/lib/scan/sacred/Point/Pray/pray102.jpg) and [*Kashf al-Ghiṭá’*, appendix p. 6, left page](https://www.h-net.org/~bahai/areprint/kashf/Kashf_al-Ghita.pdf#page=281). The phrase is legible, but the position and interpretation of the small final mark are too uncertain to impose one of the two digital encodings on the handwriting. An earlier [separate alignment](../text-families/witnesses.md) already documents the reading الحد حيث in place of الحديث and variants of بعرفنها. The [printed quotation, p. 102](https://bahai-library.com/bahailib/343.pdf#page=112) uses the longer form بعرفانها.

For diagnosis, replacing only شئ with شيء makes eight comparisons identical in letter counts. Adding the alif to بعرفنها makes three more identical. **None** of the remaining different letter histograms attains numerical equality. The preserved unmodified gaps are the primary result. The evidence here favors ordinary transmission and digital spelling habits. This leaves intact [explicit discussions of 19 and 361](../machine/switches.md) in their own contexts.

## How to use the warning list

[parallels.tsv](results/parallels.tsv) gives every exact interval under the two related analyses, including the single-block screen and already related families. Each start and end gives the paragraph and joined word, one-based inclusive. [overlap.tsv](results/overlap.tsv) lists whole paragraphs touched. Use it conservatively to prevent a quotation from being both answer and test material, or use the exact intervals to study transmission. It is a lower bound on shared material. It is **not** a list of erroneous records or a new attribution catalogue. The verifier checks 786 block entries and 11,527 paired word positions, including repeated measurements. [Audit code](parallel.py) · [Spelling analysis](spellings.py)
