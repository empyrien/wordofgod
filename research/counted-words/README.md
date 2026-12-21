# Which words carry a figure?

The [last study](../letter-instructions/README.md) saw small figures written over words in a manuscript, giving their numbers. If that were common, the figures would show which words the Báb, Bahá’u’lláh or a scribe had counted. They could also show where a typed text is wrong. This study compares every figure in the typed texts with the words beside it.

**Result: figures beside words are rarely their numbers, and no test passed.**

- **Bahá’u’lláh’s figures are nearly all dates**, or stand in place of a name. Four of 425 equal a word beside them, where chance gives 1.5.
- **The Báb has few, but he announces them.** Read one by one, 16 figures are stated to be the number of a named word. 13 agree.
- **He leaves out the article.** Nine of the 16 words are written with «ال», “the”. Eight figures fit the word without it, and none fits the word with it. This was noticed afterwards.
- **One typed number is wrong.** A reader is told to recite a verse 1360 times a night. Neither of two photographed copies has the 1. The Name it refers to, رفيع, is 360.

Nothing here points to a hidden text.

## The planned tests

The [protocol](protocol.md) was fixed before any sums were worked out. It takes figures from 20 to 9999 in running text. It leaves out dates, references, tables and the usual figures for Bahá. A hit is a figure that equals the one, two or three words directly before or after it.

| | Places | Hits | Expected by chance | p | Corrected |
| --- | ---: | ---: | ---: | ---: | ---: |
| The Báb | 66 | 2 | 0.6 | .10 | .21 |
| Bahá’u’lláh | 425 | 4 | 1.5 | .050 | .15 |
| Typed words that one changed dot would bring to their figure | 485 | 2 | 4.5 | .95 | .95 |

Bahá’u’lláh’s four hits are accidents when read. In one, the 25 of “25 Muḥarram” equals the word كه, “that”. In two, the figure is a note or verse marker. In the fourth, 100 stands beside “and a hundred”. [`places.csv`](places.csv) has all 491 places.

So figures do not work as a general check on typed words.

## What the Báb’s figures are

**Later source check.** The table preserves the words scored in the original comparison. At BB00032 ¶45 the [later reading](https://github.com/empyrien/wordofgod/blob/dd255f0fefe429df237bab8e73b81fddb3683bf4/research/third-word/README.md) favors الرحمن as the subject of 328. Neither the ordinary written count (329) nor omission of the full article (298) fits it. Wahid Azal suggests omitting the initial alif alone. The [figure 66 visible in the manuscripts at ¶26](https://github.com/empyrien/wordofgod/blob/dd255f0fefe429df237bab8e73b81fddb3683bf4/research/third-word/gaps.md) is absent from the typed input, so it was outside the original sample.

I then read his 66 places. Many are dates, verse markers, page numbers or parts of tables. The figures stated to be a word’s number are these ([`stated.csv`](stated.csv)):

| Word | Without “the” | As written | Figure | Place |
| --- | ---: | ---: | ---: | --- |
| القدر | 304 | 335 | 304 | [BB00032 ¶77](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=77&lang=original) |
| البسم | 102 | 133 | 102 | [BB00032 ¶25](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=25&lang=original) |
| البحر | 210 | 241 | 210 | [BB00047 ¶27](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=27&lang=original) |
| المستغيث | 2010 | 2041 | 2010, typed “10 20” | the same |
| الالف | 111 | 142 | 111 | [BB00047 ¶24](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=24&lang=original) |
| الرب | 202 | 233 | 202 | [BB00067 ¶16](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=16&lang=original) |
| النبيل | 92 | 123 | 92 | [BB00361 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00361&paragraph=3&lang=original) |
| المتكبر | 662 | 693 | 662 | [BB00005 ¶1437](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1437&lang=original) |
| الرفيع | 360 | 391 | 1360 | [BB00436 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00436&paragraph=3&lang=original), see below |
| حق, علي, جعفر, فاطمة, رحمن | | 108, 110, 353, 135, 298 | the same | no article |
| محمد | | 92 | 921 | [BB00067 ¶19](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=19&lang=original). Another typed text has 92 |
| محمد رسول الله | | 454 | 328 | [BB00032 ¶45](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=45&lang=original). Unexplained |

Four of these were [discussed before](../two-counts/README.md): the numbers for القدر, محمد, جعفر and فاطمة.

**The article is not always left out.** In the Book of Five Modes the Báb counts it on purpose. There المتكبر is 693, to match the letters that open the suras, and المستغيث is 2041, the ceiling of the [table](../fourteen/table.md). In the Persian Bayán he gives مستغاث [both ways](../letter-instructions/README.md). So leaving it out is the usual way when he simply states a number, and counting it is a step he takes for a purpose.

**What this is good for.** A planned test on a name should use the number without the article first. Of the [riddles still open](../number-riddles/README.md), several have two possible keys, such as 258 or 289 for الرحيم. This favours the smaller. It solves none of them.

If the planned test is run again without the article, the Báb has 5 hits where chance gives 0.9 (p = .0007), and Bahá’u’lláh 4 where chance gives 1.6 (p = .07). I changed the rule after seeing the places, so this is a description and no confirmation.

## A verse to be recited 1360 times?

In [BB00436 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00436&paragraph=3&lang=original), a letter written in 1263, the Báb gives a verse to be read each night. My translation: “…a remembrance from God, the Exalted, the Lofty (1360 by the number of that Name”. “The Lofty” is الرفيع, and without the article it is 360. I wrote down the prediction that the source has 360, and then looked for photographs.

| | What stands there |
| --- | --- |
| Typed text | 1360 |
| [Facsimile in Qismatí, p. 36](https://www.h-net.org/~bahai/areprint/bab/M-R/qismati/as45.jpg) | The figure is written over the word رفيع. A 3, a digit that readers dispute, and a dot that may be a zero or the dot of ف |
| [Princeton, Third Series 3, f. 141v](https://iiif-cloud.princeton.edu/iiif/2/ab%2Fca%2F04%2Fabca047f84d14c49aa0ab8f45f9cfaae%2Fintermediate_file/1200,150,900,500/full/0/default.jpg) | 36, on the line |

Six model readers who were not told what to expect read the details ([`readings.md`](readings.md)). **None saw a 1.** None gave 6 as a first choice for the second digit either. But the two who had the Princeton page found that it is the same sign as the third digit of the date, and the date is 1263.

So the typed 1 is an error. **The 360 is likely and not proved**, since the zero is uncertain in one copy and absent in the other. A plain 36 is the number of رفيع neither with the article nor without it, while the text itself says that the figure is the Name’s number.

This matters beyond arithmetic, because the sentence is an instruction for prayer. It should be checked in another copy before anyone relies on either number.

## The nineteen temples

In [BB00005 ¶¶1509–1527](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1509&lang=original) the Báb lists names with their numbers. [BB00108](https://portlandiator.github.io/PI_browser/?id=BB00108&paragraph=3&lang=original) has part of the same list, without most of the numbers. It had not been compared before.

- **One name is corrected.** The typed «عفد» is 154 beside the number 174. Changing one dot gives «عقد», 174, and BB00108 has «عقد». It is the only case that could be checked: a single changed dot repairs only two of the 40 faulty names in one way.
- **BB00108 is the poorer text.** Of the 59 names in both, 50 have their number in BB00005 and 32 in BB00108.
- **The typed numbers of rows 11 to 19 run backwards** in the first line of each row. My script missed this at first. Read in the order of the words, 163 of 203 names have their number instead of 135. Anyone who uses this typed table should turn those lines round.

## Limits

- **A small sample for the Báb**, and the statements were picked by one reader, the investigator, who knew the numbers.
- **The typed texts drop figures.** Copies may have many more than these. A figure typed beside a word may have stood over another.
- **Model readers.** Readers and investigator are the same model, Claude Opus 5.5. No person has checked the readings or the translation.
- **Small photographs.** The details are blurred, and the readers say so.

## What to check next

1. A third copy of BB00436 for 360, or a sharper image of the Qismatí page.
2. Photographs of BB00032 ¶45, where محمد رسول الله is given 328. An [earlier study](../two-counts/README.md) names the pages.
3. Other pages of the Qismatí facsimiles for figures written over words. That would be a fresh sample for the rule about the article. Write down the rule first: without «ال».

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 figures.py COLLECTION
python3 temples.py COLLECTION
python3 article.py COLLECTION
python3 stated.py
```

[`result.json`](result.json) has the planned tests, [`article.json`](article.json) the run without the article, and [`temples.json`](temples.json) every cell of the table. [`temples-first.json`](temples-first.json) is the output before the correction. [`frozen.sha256`](frozen.sha256) has the hashes from before the run. `temples.py` was changed afterwards as the [addendum](addendum.md) says. `article.py` and `stated.py` were written afterwards.
