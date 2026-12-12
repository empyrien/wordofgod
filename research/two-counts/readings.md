# The promise of the ninth year in three witnesses

The [commentary on the Seven Proofs, ¶20](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=20&lang=original) quotes a promise concerning the ninth year. The [following paragraph of the Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5377&lang=original), after [the nine between two names](nine.md), has a similar ending with **eleven years**. Do these refer to the same words?

There is a much closer parallel. [Arabic Bayán VI.15](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=120&lang=original) combines the ninth year with the very same instruction about the difference between Qá’im and Qayyúm that Bahá’u’lláh quotes in the [Kitáb-i-Badíʿ](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=224&lang=original) and the [tablet to Siráj](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=25&lang=original). The connection was already known. A [published Persian citation, PDF p. 31](https://bahai-library.com/bahailib/1219.pdf#page=31) pointed the search to the sixth unit. [‘Abdu’l-Bahá’s account](https://www.bahai.org/fa/library/authoritative-texts/abdul-baha/twelve-table-talks-abdul-baha/twelve-table-talks-abdul-baha.pdf#page=10) discusses the promise too.

## What a strict search missed

The [first forecast](promise.md) predicted the six words انتم في التسع كل خير تدركون in a different record of the Báb. **Zero matches**. In the whole inventory only the starting passage had precisely those six words. Searching either order of the noun group and verb found 18 BB and 12 BH cases, all with the verb last. All 12 BH cases mentioned nine within the preceding twelve words, including all four additional cases flagged for قال or قوله. None of the 18 BB cases did. Only the passage at the end of BB00003 had an explicit period of years. The many occurrences there make the last three words alone weak evidence for identifying a particular quotation.

The following are the BH forms immediately before كل خير تدركون. Positions are inventory paragraphs.

| Preceding words | Locations |
| --- | --- |
| ثم في سنة التسع | BH00004 ¶224, BH00006 ¶25, BH00033 ¶¶44 and 70 |
| و في سنة التسع انتم | BH00005 ¶205, BH00008 ¶35, BH04119 ¶2, BH06517 ¶8, BH11130 ¶40 |
| و في السنة التسع انتم | BH00048 ¶57 |
| انتم في سنة التسع | BH02742 ¶5 |
| انتم في التسع | BH00132 ¶20 |

The 12 passages include repeated quotations. They are evidence of transmission, with no basis for treating them as 12 independent discoveries. [BH00033 ¶70](https://portlandiator.github.io/PI_browser/?id=BH00033&paragraph=70&lang=original) quotes a different promise of meeting God immediately before this one.

## A single article changes retrieval

In the inventory the Arabic Bayán has **كل الخير تدركون**. The expanded search allowed the definite article on the noun. It added just three occurrences, [BB00020 ¶33](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=33&lang=original), **BB00020 ¶120** and [BH03453 ¶4](https://portlandiator.github.io/PI_browser/?id=BH03453&paragraph=4&lang=original). Only the middle one specifies the ninth year. This small change recovers the relevant antecedent without converting the original six-word miss into a hit.

We then [fixed two predictions](article.md) before checking the pages. Here are normalized readings. No separate انتم appears inside these closing seven words in any of the three images. It does occur earlier in the gate.

| Witness | Working reading of the ending | Article forecast |
| --- | --- | --- |
| [INBA 86 p. 28, PDF 31, lines 9–10](https://www.datocms-assets.com/74307/1659041206-inba_v086.pdf#page=31) | ثم فى سنة التسع كل الخير تدركون | Present as predicted |
| [INBA 43 p. 27, PDF 29, line 15](https://www.datocms-assets.com/74307/1659043380-inba_v043.pdf#page=29) | ثم فى سنة التسع كل الخير تدركون | Absent predicted, present observed |
| [Bayanic p. 27, lines 7–8](https://bayanic.com/lib/scan/sacred/Point/ABay/ABA027.jpg) | ثم فى سنة التسع كل خير تدركون | Later check. No article, as in two longer BH quotations |

The unit headings appear at [INBA 86 p. 24](https://www.datocms-assets.com/74307/1659041206-inba_v086.pdf#page=27) and [INBA 43 p. 23](https://www.datocms-assets.com/74307/1659043380-inba_v043.pdf#page=25). Look for الخامس من بعد العشر, then the next gate’s prohibition of travel. Compare the [edition based on INBA 86, printed p. 30](https://oceanoflights.org/file/Bab-BKW-02.pdf#page=31).

A reader without the article predictions agreed on all three article readings. The same reader had trouble separating فى سنة in INBA 86, reading خمسة, and read ستة in the other two images. The readings in the table follow the context and the printed edition for سنة. We retain the uncertainty on those marks. The reader also saw a possible extra ثم before والقيوم in Bayanic. I read the apparent mark there as the end of القائم. The disputed marks precede the decisive article. There is agreement on التسع. The images give no basis for assigning priority to the two spellings or identifying an exemplar used by Bahá’u’lláh.

## What follows

A quotation which failed an exact search is visible in a known source. The phrase about eleven years in BB00003 remains a different context. Searching for an article and personal pronoun as optional variants is a useful control for citation studies. It would be unsafe to change eleven to nine or to argue for a hidden message on the evidence here.

Use [the search program](promise.py), [first positions](promise.json) and [positions allowing the article](article.json) with the [pinned snapshot](../partial-inventory/snapshot.json). Each row gives the record, paragraph and word positions starting at one, order flag, exact six-word flag and a broad flag for possible introductory words. The program prints the preceding twelve words for inspection.

```sh
python3 research/two-counts/promise.py ../PI_browser/data/collection
python3 research/two-counts/promise.py ../PI_browser/data/collection --article
```
