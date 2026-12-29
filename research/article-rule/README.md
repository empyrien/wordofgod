# Is a stated number taken without the article?

The [study of counted words](../counted-words/README.md) noticed afterwards that where the Báb gives the number of a word written with «ال», “the”, the number fits the word without it, in eight of nine cases. If that is a rule, a test on a name should use the shorter number first. This study tried to test it on places not used before, including numbers written out in words, which the earlier study did not search.

**Result: the planned test could not be run, because stated numbers of this kind are rare. Every one found fits the word without the article. And the Báb says so himself in one place.**

- **Too few to test.** In about 13,000 windows, in all texts, around «عدد», «حساب» and «اسم», two readers found only two numbers in new places that the text states for a word with the article. Five were needed. Bahá’u’lláh has none in new places.
- **All four stated numbers fit without the article**, the two new ones and two in places cited before: الوجه 14, البهاء 9, البهي 17 and, in Bahá’u’lláh, الهو 11. None fits with it.
- **The Báb names the article when he counts it.** In BB00005 ¶1151 he fixes a number “without your counting the alif and lám”. In three other places he says that he counts them. This was noticed afterwards.
- **Counting coincidences cannot decide this.** In these windows a number near a word fits the shorter value about 12 times as often as the longer one by chance alone. Only numbers that a text states can show which form an author meant.

Nothing here points to a hidden text.

## The planned test

The [protocol](protocol.md) was written and its hashes kept ([`frozen.sha256`](frozen.sha256)) before anything was searched. A script, [`run.py`](run.py), took every word containing «عدد» in all texts of both authors, and the ten words on each side. In that window it read every number, in figures or in Arabic or Persian words, and every word with «ال». A vote is a number that equals a word’s value without the article or with it. Paragraphs that any earlier study of the project links to were left out, so that the main sample is new. So was «الله», whose article cannot be dropped.

| | Windows | With a number | Votes without | Votes with | Chance share for “without” |
| --- | ---: | ---: | ---: | ---: | ---: |
| The Báb, new places | 556 | 185 | 4 | 0 | .93 |
| Bahá’u’lláh, new places | 353 | 101 | 0 | 0 | .95 |
| The Báb, places cited before | 134 | 46 | 4 | 0 | .83 |
| Bahá’u’lláh, places cited before | 58 | 32 | 1 | 0 | .96 |

The test needed five votes for an author, so neither could be tested ([`result.json`](result.json), [`votes.csv`](votes.csv)). The last column is the share that the chance control gives the shorter form. It comes from the same windows with each value moved by 1 to 15. The shorter value is often a small number, and small numbers stand in many windows. So a run of votes without the article is what chance gives, and the planned binomial test could hardly have passed on this collection.

Two readers then read the 11 votes without being told the hypothesis ([`readings.md`](readings.md)). They agreed on 10. Three votes are numbers the text states for the word. The rest are chance: a fine of five beside “the eighth chapter”, a count of camels for alms beside “God”, and so on.

## A second, wider stage

Since stage 1 was too small, the protocol was extended before a second run. [`stage2.py`](stage2.py) added the anchors «حساب» and «اسم», and the readers were to decide which votes were stated. A test against one half needed five stated votes. It found two new votes, and the readers agreed that one is stated ([`stage2-votes.csv`](stage2-votes.csv)). The other is the Persian «نه», “not”, read as “nine”.

| Word | Without “the” | With it | Stated number | Place | Sample |
| --- | ---: | ---: | ---: | --- | --- |
| الوجه | 14 | 45 | 14, “the number of the letters of al-wajh, four and ten” | [BB00008 ¶649](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=649&lang=original) | new |
| البهاء | 9 | 40 | 9, “the name of the unseen is al-Bahá’, because it is nine” | [BB00047 ¶9](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=9&lang=original) | new |
| البهي | 17 | 48 | 17, “and that is the name al-Bahí” | [BB00047 ¶44](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=44&lang=original) | cited before |
| الهو | 11 | 42 | 11, “eleven, the number of al-Huw” | [BH01228 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01228&paragraph=2&lang=original), Bahá’u’lláh | cited before |

So the planned test is **not testable**: two stated votes in new places where five were needed ([`readings.json`](readings.json)). The four stated numbers agree with the rule. None goes against it.

## What the Báb says about the article

Reading the votes, I found that BB00005 ¶1151 has «من غير ان تحسبن الالف واللام», “without your counting the alif and the lám”. I then searched all texts for the article named as letters near a word of counting ([`statements.py`](statements.py), [`statements.json`](statements.json)). This search was written afterwards and is a description.

| Place | What he says | Counts the article? |
| --- | --- | --- |
| [BB00005 ¶1151](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1151&lang=original) | the letters are fixed “in the number of al-Bahháj, without your counting the alif and the lám” | no |
| [BB00005 ¶1421](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1421&lang=original) | “the name al-Mutakabbir, with the alif and the lám”, 693 | yes |
| [BB00005 ¶1424](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1424&lang=original) | “count the name al-Mustaghíth with the alif and the lám”, 2041 | yes |
| [BB00001 ¶1277](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1277&lang=original) | Persian: “if you count the name Mustagháth with alif and lám”, it exceeds by the number of Ḥayy | yes, as one of two ways |

A fifth place, BB00016 ¶13, speaks of the alif and lám as standing over all the names, and is not about counting. Bahá’u’lláh has no such statement in the collection.

So when the Báb counts the article, he says so. Every unmarked statement found so far, here and in the earlier study, leaves it out. Without the article, البهاج is 11, and the paragraph before it, ¶1150, speaks of letters “in eleven degrees”. That link is my reading, made afterwards. Of these four places, only ¶1151 had not been cited by an earlier study. The [study of letter instructions](../letter-instructions/README.md) missed it.

## What this is good for

A planned test on a name should take the number without «ال» first. The Báb’s own words in BB00005 ¶1151 now support that, beside the earlier count. A test should also count the article where the text says so.

A hit for the shorter value is weaker evidence than it looks. The shorter value is smaller, and a small number is more often found by chance. A test should compare each form with its own chance rate, as the control here does.

## Limits

- **The sieve sees only numbers near a few anchor words.** A number stated farther away, or with other words, such as «يعدل», is missed. The figures that scribes wrote over words are not in the typed texts.
- **The number parser is simple.** It reads «نه» as nine and «ست» as six wherever they stand. The readers caught these. It may miss unusual spellings of numbers.
- **Model readers.** Both readers and the investigator are the same model, Claude Opus 5.5. No person has checked the readings.
- **Typed texts only.** No manuscript was opened for this study.

## Correction of 18 December 2026

Until this date the script collected the “places cited before” from whatever the repository held when it was run. Each new study made that list longer, and the first two columns of the table could no longer be reproduced: a rerun gave 550, 341, 140 and 70 windows in place of 556, 353, 134 and 58. The votes did not change. The original list has been recovered from the repository’s history and saved as [`seen-places.csv`](seen-places.csv), and the scripts now read that file. All numbers on this page come out again exactly, and no conclusion is affected. The [protocol’s addendum](protocol.md) tells how the list was recovered and checked.

## What to check next

1. A manuscript of BB00005 ¶1151 for «من غير ان تحسبن الالف واللام», and of ¶1150 for “eleven degrees”.
2. The figures written over words in the Qismatí facsimiles, the fresh sample the earlier study proposed. That remains the best way to reach five stated numbers.
3. Bahá’u’lláh’s commentaries on letters, such as his explanations of «هو», for numbers stated in words. He has one such case here, and it agrees.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 run.py COLLECTION
python3 stage2.py COLLECTION
python3 statements.py COLLECTION
```

`run.py` writes [`result.json`](result.json) and [`votes.csv`](votes.csv). `stage2.py` writes [`stage2-votes.csv`](stage2-votes.csv) and the readers’ sheet [`stage2-items.txt`](stage2-items.txt). The readers’ answers are in [`readings.md`](readings.md) and their totals in [`readings.json`](readings.json). [`seen-places.csv`](seen-places.csv) is the list of places cited before. [`recover_seen.py`](recover_seen.py) built it from exports of two commits and is not needed for a rerun.
