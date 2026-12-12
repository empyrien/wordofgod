# A word the Báb declines to name

The [Commentary on the Verse of Light, ¶13](https://portlandiator.github.io/PI_browser/?id=BB00046&paragraph=13&lang=original) gives a striking example of an actual constraint on an unprinted word. The Báb compares **الرحيم**, the Merciful, to its shadow. Their difference is five, just as the value of light exceeds that of fire by five. He alludes to [Qur’án 36:60](https://quran.com/36/60) and refrains from naming the other term. We [recorded a proposed answer](plan.md) before looking for a published solution. A reader working independently from the clue gave the same answer.

**الرجيم**, the accursed. Compare the epithet of Satan in [Qur’án 16:98](https://quran.com/16/98). The two words look almost identical. The extra dot under ح changes it to ج.

| Terms without article | First sum | Second sum | Difference |
| --- | ---: | ---: | ---: |
| نور → نار | 256 | 251 | 5 |
| رحيم → رجيم | 258 | 253 | 5 |

The value of باب is five. Adding the shared article to both words changes neither difference. The arithmetic alone leaves eleven forms of value 253 in the [comparison vocabulary](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json), including prefixed forms. Requiring the change of only one letter in رحيم leaves رجيم and رحهم. Only رجيم occurs, four times bare and twice with the article. Adding five instead produces no single-letter substitution. The analogy suggested the one-letter rule. The author need not have specified that rule for a reader to guess the epithet.

## An existing explanation and a fuller citation

**This solution was already published.** See F. Rádmihr, *تفسیر آیۀ نور از آثار حضرت نقطه اولی*, [Safíniy-i-‘Irfán 11, p. 57](https://oceanoflights.org/file/Publications-02_11.pdf#page=57), which also connects the pair to the invocation of protection and the basmala. On fire and light see [the Báb’s Persian explanation](https://portlandiator.github.io/PI_browser/?id=BB00170&paragraph=18&lang=original), [Lambden](https://hurqalya.ucmerced.edu/node/405) and [Saiedi, Gate of the Heart, p. 78](https://chupin.ru/library/NaderSaiedi/Gate_of_the_Heart.pdf#page=84).

[Princeton 7, image 50](https://iiif-cloud.princeton.edu/iiif/2/b0%2Fd9%2F2e%2Fb0d92eedd02842bf95522634ea6312d0%2Fintermediate_file/full/full/0/default.jpg) gives more information than the transcript. In the lower third of the right page the quotation continues to the warning about Satan, where the inventory has الخ after يا بني. The manuscript names the referent within the quotation. It still leaves the epithet for the reader to supply. [Catalogue](https://catalog.princeton.edu/catalog/99131595489006421) · [Manifest](https://figgy.princeton.edu/iiif/lookup/ark:/88435/3197xr17w) · SHA-256 `ff77108a9d3b3170352fef451e5ffff9bbd6b7192c22579405dea3394778afd1`.

The adjacent calculations have different conventions. In ¶14 كن فيكون gives 236, to which four times five adds up to نور. In ¶16, subtracting five from ق gives 95. A mechanical tally of لله gives 65. Counting an additional lām gives 95. Compare [the Bayán discussion](../persian-bayan-vi-7.md) and [the Persian explanation](https://oceanoflights.org/articles-111-fa/). Any new general rule must fix such conventions before the calculation.

## Did the prediction transfer?

Across 651 BB records there were 864 instances of رحيم and two of رجيم under the allowed prefixes. Across 11,661 BH records the counts were 2,001 and 27. There is just one same-paragraph crossing within 40 words. In [BH03895 ¶7](https://portlandiator.github.io/PI_browser/?id=BH03895&paragraph=7&lang=original), words 15 and 29, Bahá’u’lláh warns against the doubts of an accursed devil and closes with divine epithets. Neither a transformation between the words nor the numerical relation is stated. [INBA 51 p. 184](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=187) and [the second scan p. 177](https://bahai-library.com/bahailib/620.pdf#page=177) show the same writing and layout at lines 7–8. Count that evidence once.

The transfer prediction failed. This illustrates how an explicit numerical relation, an analogy and a verbal clue can jointly identify a conventional epithet. It provides no reliable method for predicting a second, unknown passage.

[Search code](shadow.py) · [All competing spellings, counts and sums](checks.json). Use the [pinned texts](../partial-inventory/snapshot.json) and save the linked Qur’án data as quran.json. From the repository root run

```
python3 research/shadow-words/shadow.py ../PI_browser/data/collection quran.json
```
