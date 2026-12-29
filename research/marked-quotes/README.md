# The Báb’s words that name a letter or number, as Bahá’u’lláh takes them up

Earlier studies of [asked sentences](../asked-sentences/README.md) and of [the Báb’s own answers](../bab-answers/README.md) found that a step by letters or numbers comes where the explained words themselves name a letter, a number or a count. The [study of short quotations](../short-quotes/README.md) found no such step in 47 unmarked quotations. Too few of its places were marked to compare, so it proposed a search aimed at marked places. This study is that search.

**Result: no. Where Bahá’u’lláh takes up and explains words of the Báb that name a letter, a number or a count, he applies them as they stand at all 7 places. Neither reader saw a step by letters or numbers.**

- **The planned test is not supported.** 0 of 7 marked places against 0 of 47 unmarked, p = 1. With the 4 marked places of the short-quotation study it is 0 of 11.
- **A letter in these words is a person or a single word.** Twice «حرف» is the Báb’s title for Dayyán, “the third Letter to believe in Him Whom God shall make manifest”. Bahá’u’lláh uses the phrase of the man and does not count any letter. At M017 the kings of the earth could not take from the Báb “a letter”, a single word.
- **The one plain number is a date.** At M029 the Báb tells ‘Aẓím to wait “until nine” («تسعة») have passed from the Bayán, and Bahá’u’lláh adds that this Manifestation appeared in the year nine. That is a number read as a number of years, as in the [study of dates in words](../year-words/README.md). It is no step by letters, and the readers coded it as the words as they stand.
- **Two of the seven are not the Báb’s.** “The ways to God are as many as the breaths of creatures” is a Sufi saying that both writers use, and both readers called it unattributed.

The finding of the earlier studies is a condition and not a tendency. Where a letter step occurs, the text named a letter. But naming a letter or number does not make Bahá’u’lláh read the Báb’s words by letters. A reading rule still has no place to start in the Báb’s words as Bahá’u’lláh quotes them.

## How the places were found

The [protocol](protocol.md) was written before any passage was read, and its hash and those of the script and the reader instructions were kept ([`frozen.sha256`](frozen.sha256)). Before it was written, only counts were seen. Two marker words, «يك» and «عين», were dropped then, because they made up 36 of 69 places and are mostly the article “a” and the word “eye” or “essence”.

[`extract.py`](extract.py) compares all of Bahá’u’lláh’s texts in the pinned collection with all of the Báb’s, as the short-quotation study did. A match is a run of five or more words shared with the Báb that is not in the Qur’an or a formula. Matches of 5 to 40 words in paragraphs no earlier study had sampled count, **with no cue required**. A match is marked if its words contain a figure, a letter name, a word of counting («حرف», «عدد», «حساب» and the like) or an unambiguous number word. Of 6,029 matches, 38 are marked. One for each paragraph of the Báb’s gives 33 places in 22 texts ([`places.csv`](places.csv)).

Two model readers read each place, with the [instructions](reader-instructions.md) of the short-quotation study. They were not told the author, the question or that the places were chosen for letters and numbers.

## What the readers found

| | Places |
| --- | ---: |
| Marked places read | 33 |
| Both readers: the writer’s own flow | 17 |
| Both readers: quoted from the Báb | 8 |
| Both readers: quoted from the Báb, a tradition or someone unnamed | 12 |
| Of these, explained by both | 7 |
| Explained by letters or numbers, by either reader | 0 |
| Agreement (kappa) on quoted / explains / means | .85 / .71 / .74 |

([`result.json`](result.json), every code in [`explained.csv`](explained.csv), the seven in [`answers.csv`](answers.csv))

| Planned test | Result | p | Holm |
| --- | --- | ---: | ---: |
| 1. L from either reader, marked against unmarked | 0 of 7 against 0 of 47 | 1 | 1 |
| 2. L from both readers | 0 of 7 against 0 of 47 | 1 | 1 |

This is a weak test. If Bahá’u’lláh read one marked quotation in three by letters, seven places would all miss about 6 times in 100. The result rules out a rate much above a third (one-sided 95% bound .35, or .24 with the earlier four). It cannot rule out a rare habit.

I read all seven places and the one place given M, and agree with the codes.

## Noticed afterwards

- **M010, [BH01252 ¶5](https://portlandiator.github.io/PI_browser/?id=BH01252&paragraph=5&lang=original), counts letters, but not of the Báb’s words.** The matched words are the Qur’an’s “the heavens and the earth in six days”, which the Báb also cites. Both readers coded it Q, a quotation of the Qur’an, so it is outside the test. In the same paragraph Bahá’u’lláh says that the spoken Wáw is three letters, two Wáws with an Alif between. This is Shaykh Aḥmad’s riddle of the Wáw, which the [study of the parable of the two men](../two-men/README.md) found in six of his texts. Both readers coded the step M and not L. A strict reading would call it L. Either way it is a letter step in a text that names letters itself.
- The marker mostly catches idiom. «بعدد» (“as many as”) and «حرف» as a person or a single word account for six of the seven. A marker that fits Bahá’u’lláh’s letter steps would need to look for the names of letters as letters, and the collection has too few quotations of the Báb with them to test.
- 17 of 33 places were the writer’s own flow by both readers. Without a cue a five-word match is mostly not a quotation, as the short-quotation study found.

## Limits

- **Few places.** All marked matches in the collection under these rules gave only seven explained quotations. The rules cannot give more in this collection.
- **Comparison read earlier.** The 47 unmarked places were coded by four other readers of the same model, in an earlier study. Here both groups gave no L, so this cannot have made a difference.
- **Model readers.** Both readers and the investigator are Claude Opus 5.5. No person has checked the codes.
- **Typed texts only.** No manuscript was opened. Long matches of more than 40 words and paragraphs sampled before are left out.

## What to check next

1. Start from Bahá’u’lláh’s own letter steps, not from the Báb’s words. In the texts where he counts letters, such as BH01252 ¶5 and the other texts with the Wáw riddle, ask whose words he is counting. So far they are the Qur’an’s, a tradition’s or Shaykh Aḥmad’s, and not the Báb’s.
2. The seven places join the lists with known answers in the [short-quotation study](../short-quotes/answers.csv), the [asked sentences](../asked-sentences/answers.csv) and the [Báb’s answers](../bab-answers/answers.csv). A new reading rule should be tried on them first.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md), and `QURAN_JSON` the file used in the [changed-word study](../changed-word-reading/README.md).

```sh
shasum -a 256 -c frozen.sha256
python3 extract.py COLLECTION QURAN_JSON --write FOLDER
python3 score.py
python3 answers.py
```

`extract.py` writes `places.csv` here and the reading sheet to `FOLDER`. The readers’ codes are in [`reader-1.jsonl`](reader-1.jsonl) and [`reader-2.jsonl`](reader-2.jsonl). `score.py` also reads the codes of the short-quotation study.
