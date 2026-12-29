# Short quotations of the Báb in Bahá’u’lláh’s texts

The [study of quoted passages](../bab-quoted/README.md) found Bahá’u’lláh’s quotations of the Báb by ten or more shared words. Shorter ones were left for later, after the [study of the name Joseph](../joseph-name/README.md) found a comment on the commentary on Joseph that had only a few words in common. This study searched for quotations of five to nine words and asked whether Bahá’u’lláh ever explains one by letters or numbers.

**Result: he does not, in 51 short quotations that he explains. He applies the words as they stand at 49 places and gives a word a new sense at two.**

- **No step by letters or numbers.** Neither reader found one at any of the 51 places. An earlier finding was that such steps come only where the words themselves name a letter or a number. This fresh sample agrees with it, but only 4 of the 51 name one, so it cannot show the difference.
- **Most short matches are not quotations.** Where a common word of saying stands before them, both readers took 116 of 150 matches for Bahá’u’lláh’s own wording. Where a title of the Báb, “the Point” or “the Herald”, stands before them, 45 of 98 are quotations.
- **A list of 51 places with a known answer.** [`answers.csv`](answers.csv) gives each short quotation with the Báb’s place, Bahá’u’lláh’s place and whom he applies it to. A future reading rule can be tried on them first.

Nothing here points to a hidden text.

## How the places were found

The [protocol](protocol.md) was written before anything was read, and its hashes kept ([`frozen.sha256`](frozen.sha256)). Stage 2 was added after stage 1 was scored and before it was drawn. The stage-1 part of the protocol is its first 57 lines, whose hash `14059a3b…` was kept before stage 1 was read.

[`extract.py`](extract.py) compares all 11,661 of Bahá’u’lláh’s texts in the collection with all 651 of the Báb’s, under the spelling rule of the [changed-word study](../changed-word-reading/README.md). A match is a run of five or more words shared with the Báb, where the five words are not in the Qur’an, not in more than four of the Báb’s texts and not in more than twelve of Bahá’u’lláh’s. A match of 5 to 9 words is short. Places that the earlier study had sampled, and texts that are mostly copies of the Báb, were left out. That leaves 6,029 short matches.

| | Stage 1 | Stage 2 |
| --- | --- | --- |
| What stands among the 40 words before | a word of saying or sending down, or a title | «نقطه» or «مبشر», the Point or the Herald |
| Matches with that cue | 2,197 | 115 |
| Places, one for each paragraph of the Báb | 150, drawn from 1,333 | 98 |
| Matched words name a letter, a number or a count | 8 | 7 |

Two model readers read each stage, four in all. They were not told the author, the question or what was counted ([instructions](reader-instructions.md)). For each place they said whether the marked words are quoted and from whom, whether the writer explains them, and how: P for the words as they stand, M for a word given another sense, L for letters or numbers.

## What the readers found

| | Stage 1 | Stage 2 |
| --- | ---: | ---: |
| Both readers: the writer’s own flow | 116 | 51 |
| Both readers: quoted from the Báb | 10 | 40 |
| Both readers: quoted from the Báb, a tradition or someone unnamed | 18 | 45 |
| Of these, explained by both | 10 | 41 |
| Explained by letters or numbers | 0 | 0 |
| Explained by a word given another sense | 1 | 1 |
| Agreement (kappa) on quoted / explains / means | .87 / .89 / .89 | .94 / .98 / .98 |

([`result.json`](result.json), [`stage2-result.json`](stage2-result.json), every code in [`explained.csv`](explained.csv) and [`stage2-explained.csv`](stage2-explained.csv))

| Planned test | Result | p |
| --- | --- | ---: |
| 1. Stage 1: unmarked explained quotations given L, summed, at most 1 | 0 of 10 | holds |
| 2. Stage 1: marked against unmarked | no marked place explained | not decided |
| 3. Stage 2: unmarked explained quotations given L, summed, at most 1 | 0 of 37 | holds |
| 4. Stage 2: marked against unmarked | 0 of 4 against 0 of 37 | 1, adjusted 1 |

The prediction held twice. It is a weak test. If he read one unmarked quotation in twenty by letters, stage 2 would still have passed about 44 times in 100. And with so few marked places, the comparison of tests 2 and 4 could not show a difference.

## The two places with another sense

Neither is a step by letters.

- [BH00035 ¶40](https://portlandiator.github.io/PI_browser/?id=BH00035&paragraph=40&lang=original) quotes the Point of the Bayán that the one-year-old embryos of that Manifestation are “stronger than all the Bayán”, and adds «یعنی», “that is”, from the people who cling to the Bayán. The source is [BB00551 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00551&paragraph=8&lang=original).
- [BH05278 ¶2](https://portlandiator.github.io/PI_browser/?id=BH05278&paragraph=2&lang=original) quotes the opening of the dawn prayer, «اللّهمّ انّی اسئلک من بهائک بأبهاه», and says that this is the Greatest Name. Both readers took it for a tradition and not the Báb. The Báb quotes it too, in [BB00181 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00181&paragraph=3&lang=original).

## Whom he applies the words to

Among the 51, both readers give the Manifestation now present or promised at 25 places, believers at 8, opponents at 6, and scripture or law at 3. The two readers part at 4. The *Persian Bayán* (BB00001) supplies 14 places and the *Book of the Five Modes* (BB00005) 7. The commentary on Joseph (BB00002) supplies four. Two of the four are in [BH00135](https://portlandiator.github.io/PI_browser/?id=BH00135&paragraph=22&lang=original), the answer about the parable of the two men, which the [study of that parable](../two-men/README.md) has read. The others are [BH06412 ¶3](https://portlandiator.github.io/PI_browser/?id=BH06412&paragraph=3&lang=original), where the Báb’s words of longing for “a soul slain in His path” are applied to the steadfast believer addressed, and [BH00004 ¶720](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=720&lang=original), where the people of Sinai who die at “a drop of that crimson light” are his opponents. Neither uses letters.

## Noticed afterwards

- The title «نقطه» also catches “the Point of the Qur’an”, Muḥammad. Some of the 51 places of stage 2 that both readers took for the writer’s own flow stand after it, such as R003.
- The low precision of stage 1 matters for other studies. A shared run of five to nine words, even after a word of saying, is far more often common idiom than quotation. A test that counts such runs as the Báb’s words would mostly count Bahá’u’lláh’s own.

## Limits

- **Model readers.** All four readers and the investigator are the same model, Claude Opus 5.5. No person checked the codes. I read nine of the places myself and agree with the codes there.
- **Context of 150 words.** A comment that comes more than 90 words after the quotation is missed.
- **Only runs of five words.** Paraphrase and quotations with changed words are not found. Quotations by title only, with no shared run, are not found either.
- **Typed texts only.** No manuscript was opened.

## What to check next

1. Try any new reading rule on [`answers.csv`](answers.csv) and on the earlier lists of [asked sentences](../asked-sentences/answers.csv) and [the Báb’s answers](../bab-answers/answers.csv) before using it on unexplained text.
2. Places where Bahá’u’lláh quotes words that name a letter or number. There are 15 such matches here, and he explains only four. A search aimed at them, such as all short matches containing «حرف» or a number word, without a cue, would give a better test of the earlier finding.
3. The comments at BH06412 ¶3 and BH00004 ¶720, read with the whole chapter of the commentary on Joseph that they quote.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md), and `QURAN_JSON` the file used in the [changed-word study](../changed-word-reading/README.md).

```sh
python3 extract.py COLLECTION QURAN_JSON --write FOLDER
python3 stage2.py COLLECTION QURAN_JSON --write FOLDER
python3 score.py
python3 score.py stage2
python3 answers.py
```

`extract.py` and `stage2.py` write the reading sheets to `FOLDER`. The readers’ codes are in `reader-1.jsonl`, `reader-2.jsonl`, `stage2-reader-1.jsonl` and `stage2-reader-2.jsonl`.
