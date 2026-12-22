# How long must a hidden passage be to escape a search of every text?

Suppose a readable passage were hidden in one of the texts of the Báb or Bahá’u’lláh under a simple rule of position: every seventh letter, every thirtieth word, the third word of each paragraph. Would we have found it? This study tried 1,424 such rules on all 12,309 texts in the collection. It first measured what the search can find, by planting real passages and looking for them.

**Result: no hidden passage has been shown. Out of 1.5 billion streams, two stretches passed the threshold. Both follow a formula that a prayer of the Báb repeats in the open, and neither passed the test with two blind readers. The only connected words in them are the formula itself. In an exactly typed text, a passage of 38 to 66 letters, depending on author, language and rule, would have been found 95 times in 100 under each family of letter rules. Word rules need 30 to 60 words, and some need more.**

- **The limits depend on exact copying.** If one letter in a thousand of the text was dropped or added, a passage at wide letter skips would mostly be missed.
- **Most texts are too short for the wider rules.** A passage of 51 letters at every hundredth letter fits in 734 of the 12,309 texts.
- **The readers were language models.** Both were the same model, so they can share a mistake. No person has read the stretches.

## What the search can find

Before any real stream was scored, passages from other texts of the same author were planted at the places each rule selects: 1.2 million trials. The table gives the length from which at least 95 in 100 were found. The texts average 3.7 letters a word, so 51 letters are about 14 words.

| Rule | Bahá’u’lláh, Arabic | Bahá’u’lláh, Persian | The Báb, Arabic | The Báb, Persian | Half are found at |
| --- | ---: | ---: | ---: | ---: | ---: |
| Every k-th letter, k = 2 to 400 | 39 letters | 45 | 59 | 58 | 25 |
| The n-th letter of each paragraph or verse | 40 letters | 48 | 57 | 59 | 25 |
| Steps from a key word, in letters | 38 letters | 45 | 56 | 57 | 25 |
| Growing steps, in letters | 40 letters | 47 | 66 | 59 | 26 |
| Every k-th word, k = 2 to 120 | 28 words | 37 | over 60 (90%) | 56 | 19 |
| The n-th word of each paragraph or verse | 55 words | over 60 (93%) | over 60 (80%) | over 60 (67%) | 31 |
| Steps from a key word, in words | 55 words | over 60 (93%) | over 60 (75%) | over 60 (76%) | 33 |
| Growing steps, in words | 30 words | 37 | over 60 (91%) | over 60 (95%) | 21 |

The longest passages planted had 100 letters or 60 words. Where that was not enough, the share found at 60 words is in brackets. The last column is for all four kinds of passage together. The Báb’s passages are harder to find, probably because the language models have less of his text to learn from.

**With mistakes.** Share found at the longest length, 100 letters or 60 words:

| Rule | Exact | One unit in ten wrong | Slips in copying |
| --- | ---: | ---: | ---: |
| Every k-th letter | 99% | 88% | 35% |
| Every k-th word | 96% | 89% | 31% |
| Paragraphs, letters | 99% | 89% | not tested |
| Paragraphs, words | 84% | 63% | not tested |
| Key word, letters | 99% | 89% | 97% |
| Key word, words | 85% | 64% | 41% |
| Growing steps, letters | 99% | 86% | 52% |
| Growing steps, words | 96% | 89% | 27% |

“Slips” means that one letter in 1,000, or one word in 200, was dropped or added in the whole text. Each slip moves everything after it. At every 2nd to 10th letter 99% are still found, at every 151st to 400th only 12%. The true rate of slips in these typed texts is not known.

**Room.** Number of texts long enough to hold a passage of the length found 95 times in 100 ([`room.json`](room.json)):

| Rule | Texts with room, of 12,309 |
| --- | --- |
| Every k-th letter, 51 letters | k = 2: 12,161. k = 10: 7,879. k = 50: 1,592. k = 100: 734. k = 400: 106 |
| Every k-th word, 56 words | k = 2: 9,173. k = 10: 1,950. k = 40: 382. k = 120: 73 |
| Paragraphs | 183 texts with 53 paragraphs, 145 with 60 |
| Key word, 51 letters or 60 words | باب: 12,199 and 9,874. قيوم: 2,022 and 370 |
| Growing steps, 54 letters or 58 words | 1, 2, 3, …: 2,766 and 559. 19, 38, 57, …: 56 and 10 |

All curves are in [`power.csv`](power.csv) and [`limits.json`](limits.json).

## What turned up

| Group | Streams | Threshold | Highest open score | Open and over the threshold | Refrains and lists over it |
| --- | ---: | ---: | ---: | ---: | --- |
| Every k-th letter | 1,043,410,996 | 27.33 | 20.54 | 0 | none |
| Every k-th word | 85,082,318 | 27.26 | 43.94 | **2** | 870 stretches in 27 texts |
| Paragraphs, letters | 1,033,568 | 24.23 | 14.22 | 0 | none |
| Paragraphs, words | 943,184 | 32.92 | 21.43 | 0 | 96 stretches in 3 texts |
| Key word, letters | 15,003,302 | 26.73 | 22.48 | 0 | none |
| Key word, words | 13,315,338 | 38.77 | 23.64 | 0 | none |
| Growing steps, letters | 284,418,686 | 28.53 | 21.52 | 0 | none |
| Growing steps, words | 82,946,636 | 27.92 | 17.78 | 0 | none |

A stream is one path that a rule can take through a text, in one direction. Two starting places on the same path count once, since the best stretch anywhere on it is taken. “Open” means that the program did not class the stretch as a refrain, an alphabet or a list. Every refrain or list over a threshold is in a text of the Báb. [`stretches.csv`](stretches.csv) has every stretch with a score of 14 or more.

### The two stretches

| | BB00011 | BB00161 |
| --- | --- | --- |
| Rule | Every 7th word, forward | Every 30th word, backward |
| Place | ¶321, words 29 to 239 | From ¶48 back to ¶5 |
| Length | 31 words | 47 words |
| Score | 43.94 | 28.53 |
| Steps at which the word before or after is the same as at the last place | 30 of 30 | 22 of 46 |
| The same, or the word read also stands within six places of the last one | 30 of 30 | 33 of 46 |

- **BB00011.** The paragraph repeats «وحدك لا اله الا انت وانت …», “You alone, there is no god but You, and You are …”. The formula has seven words, and the seventh is a new name of God each time. Every seventh word gives the list of names. The list is what the prayer says openly. Part of it, from «الملك القدوس السلام» to «المتكبر», follows the order of Qur’án 59:23.
- **BB00161.** The prayer repeats a formula of 30 or 31 words. At every 30th word, read backward, the rule first walks through the formula, one word further each time. It crosses other sentences. Then it stays at one place of the formula, where an adjective changes.

The last two rows of the table were worked out after the stretches had been seen. They describe, and they removed nothing. [`candidates.csv`](candidates.csv) has the words as written and the place of each one.

### Real order against copies

The threshold rests on copies of the texts in which phrases change places. In seven of the eight groups the real texts do not clearly stand out ([`after.json`](after.json)). For example, at the score that one text per copy should reach, the real letter skips have 1 text in the four confirmation folds and the copies 1.1.

**Word skips are the exception.** There the real texts have 11 and the copies 1.3. All 11 are texts of the Báb. In 8 of them at least half of the steps fill or walk through a formula, by the measure above. The copies break such formulas, so they are not a fair comparison for litanies. The planned rate of false alarms, .01 for the whole search, does not hold there.

## How it was done

The [plan](plan.md) was committed before any real stream was scored (`ce6142f4`). It has the closed list of rules and the reason for each. Later changes are in its five dated addenda.

- **Score.** Language models learned from other texts ask how much each letter or word looks like running text. The answer is weighed against dull explanations: ordinary phrases at that distance, a refrain read askew, an alphabet, a repeat. No text is scored with a model made from it or its relatives.
- **Development.** One fifth of the texts (2,517) served to build the program. It has no open stretch over a threshold. Both hits are in the other four fifths, which were scored once.
- **Threshold.** From 20 rearranged copies of every text, set so that each of the eight groups gives a false alarm with probability .00125. A stretch must also beat every copy of its own text.
- **Calibration.** Ten further copies gave about as many high scores as predicted in every group. One text passed a threshold in them, BB00016 in paragraphs by words, where .1 was expected in all. Rules nobody would propose, such as every 401st to 799th letter, gave none in the real order ([`calibration.json`](calibration.json)).

**Departures from the plan.**

- Two changes to the score were made after the first freeze (addenda B and C). They rest on null copies only and came before any threshold, control rule or confirmation text.
- The measure of formulas was added after the result.
- The computing took about two and a half hours on a shared machine, a little over the two hours intended. During short tests more than ten threads ran.

## What the limits do not cover

- **Other rules.** Only the listed ones were tried. A rule that starts anew at each page, line or chapter, or that uses two keys, is open. So are hidden texts in a changed alphabet. The [acrostic study](../acrostics/README.md) covers first and last letters of words.
- **Short passages.** A name, or a phrase of ten words, would mostly be missed.
- **Litanies.** A passage in a text that repeats itself could be classed as a refrain and set aside. The planted passages include this loss on average, not for each text.
- **Unusual language.** The planted passages are ordinary prose of the two authors. Verse, lists of names or another writer’s style would be harder to find.
- **The typed texts.** Rules that count letters or words depend on every letter or word before them. Spelling, word division and paragraphs are the typists’. Only 12 texts mark verses.
- **Growing steps** were followed for at most 120 letters or 60 words from each start.
- **Manuscripts.** No page was looked at. Work and wording are by a language model. No person has checked them.

## Blind reading

[`blind-kit.csv`](blind-kit.csv) has 76 strings in random order: the 2 hits, 24 stretches below the threshold, 26 from null copies, 16 planted passages as the program recovered them, and 8 pieces of genuine prose. Two readers (Claude Opus, each in a fresh session) had only the kit and the [instructions](reader-instructions.md). They judged every string from 0 (nothing) to 3 (a connected phrase or sentence). The way of scoring them, [`readers.py`](readers.py), was committed before any answer existed (`f8fcd850`). The answers are in [`reader-a.csv`](reader-a.csv) and [`reader-b.csv`](reader-b.csv), the scores in [`readers.json`](readers.json).

| Kind | Strings | Judged 3 by A / B | Judged 2 by A / B | Pass the plan's rule |
| --- | ---: | ---: | ---: | ---: |
| Genuine prose | 8 | 7 / 8 | 1 / 0 | 6 |
| Planted passages | 16 | 16 / 16 | 0 / 0 | 12 |
| **The two hits** | 2 | 0 / 0 | 1 / 1 | **0** |
| Below the threshold | 24 | 7 / 3 | 9 / 11 | 1 |
| Null copies | 26 | 1 / 2 | 12 / 8 | 0 |

The rule: both readers must write out the same run of four words, or three when they divide letters themselves, and each must judge the string higher than every null stretch of its group.

- **BB00011** was judged 1 by both, as a list of divine names.
- **BB00161** was judged 2 by both. They wrote out the same run, «انك كنت منانا كريما اللهم اني اسيلك بديموميتك التي», “You are bounteous, generous. O God, I ask You by Your permanence, which …”. It is the formula itself: the rule reads it one word further at each repetition. This one failed narrowly, because reader A gave 2 to a null stretch of the group as well.
- **One stretch below the threshold passed.** It is BB00003 at every 29th word, backward (score 22.23 against 27.26). By the plan it cannot become a hit. It reads well for a plain reason. The text repeats «قل ان كل … ما خلق و يخلق من … من يظهره الله افلا …» with a new subject each time, in about 30 words. A step of 29 falls one word further on in the next repetition, and so spells the open sentence again.
- **Short strings read easily.** The readers gave 2 or 3 to 13 and 10 of the 26 null stretches. A readable string of about 15 letters is therefore no evidence of anything.
- **The rule is strict.** It also turned away four planted passages and two pieces of prose, though the readers gave them 3 in all cases but one.
- **What the readers knew.** Both said that the project's own notes, loaded with every session, mention comparing readings with shuffled words and genuine prose. Both recognised the style as Bábí and Bahá’í. Neither traced a string to a text.

## Rerun

Python 3.9 and clang, no packages. `COLLECTION` is the pinned folder described in the [source guide](../partial-inventory/README.md). `WORK` is an empty folder outside the repository. It will hold the source text. A run needs about 18 GB of memory.

```sh
python3 -B run.py COLLECTION WORK prepare
python3 -B run.py COLLECTION WORK null
python3 -B run.py COLLECTION WORK control
python3 -B run.py COLLECTION WORK plants
python3 -B analyse.py WORK thresholds
python3 -B analyse.py WORK calibration
python3 -B analyse.py WORK power
python3 -B analyse.py WORK room
python3 -B run.py COLLECTION WORK real
python3 -B analyse.py WORK hits
python3 -B kit.py WORK
python3 -B after.py WORK
python3 -B check.py WORK real.tsv
python3 -B readers.py reader-a.csv reader-b.csv
```

`check.py` tests in Python that the stretches stand where their rules say. All 7,202 that it can test do. It does not test diagonals and verses. [`frozen.sha256`](frozen.sha256) has the hashes of the code before the real run.
