# Há’ at the end of the names

In Bahá’u’lláh’s *Súriy-i-Aṣḥáb* the instruction **ثمّ ذكّر الهاء في آخر الأسماء** asks that Há’ be mentioned last among the names. Then the sound of the name comes at the end of clause after clause. Compare [BH00076 §28](https://portlandiator.github.io/PI_browser/?id=BH00076&paragraph=28&lang=original), the [Arabic print, p. 350](https://bahai-library.com/bahailib/566.pdf#page=354) and [Juan Cole’s provisional translation](https://bahai-library.com/bahaullah_suriy_ashab). Other addresses occur later. The identity of the person designated by the letter need not be settled to hear the effect.

The letter name **هاء** echoes in **ها**, the ordinary feminine singular suffix, without the final glottal stop. The opening examples refer to the dove’s melodies and the tree’s shadows. The pronoun changes its reference as the images change. The six editorial paragraphs §§28–33 ending this way were already known when the [manuscript test](ha-plan.md) was proposed.

## The little ovals in INBA 83

On [p. 34](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=36) a ring follows a word ending in ر on line 17 before ثمّ. There is no separate heading. The forecast required no ها among the previous ten marked stops and at least ten consecutive examples after the address. Both conditions hold. The first five read **نغماتها، ظلالها، جوارها، بضيائها، نفحاتها** in the print and the clearer of two readings of the same copy. Some letters of the first and third were less clear to the other reader.

Count detached ovals from the first full line on each page, excluding catchwords. A repeated line number means two signs.

| Handwritten page | Lines ending a marked unit in ها | Count |
|---|---|---:|
| [34](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=36) | 18, 19 | 2 |
| [35](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=37) | 1, 2, 3, 5, 6, 7, 8, 10, 11, 13, 14, 16, 19 | 13 |
| [36](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=38) | 2, 5, 5, 7, 9, 10, 11, 13, 13, 15, 15, 16, 19 | 13 |
| [37](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=39) | 1, 2, 5 | 3 |

That gives **31 likely stops**. A possible mark at بميثاقها on p. 35 line 17 would make 32. On p. 36 line 15 the copy marks طفحاتها twice where §33 has it once. On p. 37 حرارتها and انوارها lack clear separate marks. The last marked ولمعانها falls in §34. The counts describe one copy. They cannot establish who supplied the punctuation.

The terminal words make sense in their clauses. Their immediate predecessors begin من، في، في، أضاء، من in §28. Neither sequence yielded a sustained separate sentence. See the [other tests of word selection](channels.md).

## Where the sound changes

On p. 37 line 6 **على تصريف أخرى** introduces a change of form. A small ring follows أخرى, then لتشهد and a stop in ن. Compare the discussion of changing modes in [Seddigh, p. 102](https://oceanoflights.org/file/Publications-02A_20_06.pdf#page=23). In [§43](https://portlandiator.github.io/PI_browser/?id=BH00076&paragraph=43&lang=original) **تارة أخرى** precedes ليتذكر and a change to اب. Readers disagree about a ring after أخرى there.

The [original forecast of nineteen](plan.md) fails. Starting at **وإذا أتممنا اللوح** after the statement about nineteen rivers, [pp. 40–43](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=42) give **30** marked endings in اب, distributed 2, 13, 13 and 2. Four are probable raised ovals over final ب at the margin, including the last مستطاب. Even the 26 inline signs exceed nineteen. Compare [print, pp. 356–357](https://bahai-library.com/bahailib/566.pdf#page=360).

A [further forecast](another-plan.md) used **في قميص أخرى**, “in another garment”, where the neighboring paragraph endings were already familiar. On [p. 33 line 7](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=35) there is no clear ring after أخرى and وإنه follows, so both predictions failed. Only the rhyme prediction held. None of the preceding three stops ends in ر and two of the next three do, after an initial الخالقين. Compare [print, p. 348](https://bahai-library.com/bahailib/566.pdf#page=352). Other uses vary too. [P. 28 line 4](https://www.datocms-assets.com/74307/1659547939-inba_v083.pdf#page=30) has مرة أخرى باسمه without a ring there. On p. 40 line 7 الأخرى has a ring followed by فسبحان.

## Does either cue work elsewhere?

Both tests exclude BH00076. They use editorial paragraph ends in other records, a weaker measure than the manuscript signs.

* **Named letters.** After [explicit letter names](usage/ha.csv) with a cue such as حرف or يا, look for the last two written letters of the name after removing final hamza. Keep false positives. In Bahá’u’lláh’s collection the mean count per 100 words goes from 1.129 before to 1.043 after (76 records, p = .6621). Across three paragraph ends it goes from .149 to .180 (67 records, p = .359). The [test](usage/ha-transfer.csv) averages within records and reverses signs by record 9,999 times. Neither result meets .005. Both comparisons decline in the Báb’s collection.
* **“Another.”** For [أخرى and its specified variants](usage/another.csv), require a different majority final letter across three paragraph ends on either side. The [results](usage/changes.csv) give 45 changes in 356 eligible occurrences for Bahá’u’lláh and 11 in 195 for the Báb. Averaging by record and comparing with 9,999 circular shifts within records gives p = .731 and .848 respectively.

The correspondence between the name and the rhyme is striking here. Neither test supports a general rule for predicting how other passages will end.

## Replay

Use Python 3.12 with NumPy, RAW pointing to the [prepared inventory](../witness-additions/README.md#replay) and OUT to a fresh directory. From this folder run

```sh
python3 -B ha.py "$RAW" "$OUT"
python3 -B another.py "$RAW" "$OUT"
```

Compare the four linked CSV files under [usage](usage/). The line counts above require the page images.
