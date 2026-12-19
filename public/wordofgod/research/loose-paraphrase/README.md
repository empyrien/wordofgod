# The Báb’s changed words in looser Qur’ánic paraphrase

The [changed-word reading](../changed-word-reading/README.md) took one word from each place where the commentary on Joseph repeats a Qur’ánic passage with exactly one word changed. Read in order, those words did not form a sentence. It left open the “looser paraphrase that an alignment of exact runs cannot see”, such as the reworking of Qur’án 17:42 in chapter 27. This study aligns the commentary with gaps, so that two or more words may be changed, added or left out, and asks the same question of those words.

**Result: no sentence.** In the 54 held-out chapters, 62 looser paraphrases give 97 changed words at 48 places. Read in manuscript order, the joins between places are no more often real Arabic pairs than when the places are shuffled: 13 of 47 against 13.8 on average (p = .73). For the substituted words alone the figure is 3 of 35 against 5.5 (p = .97). Two blind model readers were given the true order, three shuffles and the replaced Qur’ánic words. Neither picked the true order. One found no list more connected than the others, and the other narrowly preferred a shuffle. The test would very probably have caught a hidden passage running through the whole sequence (power .82). It had little chance of catching one confined to a 16-place stretch (power .04).

## What was fixed in advance

The [protocol](protocol.md) was written after tuning on the 57 development chapters (the odd-numbered chapters and chapter 14) and before the 54 held-out chapters were aligned. [`frozen.sha256`](frozen.sha256) holds the hashes of [`loose.py`](loose.py) and [`score.py`](score.py) at that point, and both still match.

- **Text.** INBA 3 as typed, corrected at the twelve places where the photographs showed that the typist had restored the Qur’án. The [disputed-runs study](../disputed-runs/README.md) asks for this text for any rule that counts added or dropped words. All twelve corrections applied.
- **Alignment.** The seeds are those of the earlier study. From each seed the alignment is extended in both directions with gaps, within three diagonals: +1 for an equal word, −1 for a different one, −1.5 for a word on one side only, stopping 4 below the best. A segment is kept when it has at least six equal words holding sixteen letters, at least two differences, and at least 60% equal words.
- **Changed words.** These are the substituted and inserted commentary words. A word is set aside when it differs only by spelling, when it is one Qur’ánic word that the Qur’án file splits in two, or when the five words round it stand three or more times in the commentary.
- **Score.** Each paraphrase gives a block of words. Inside a block the words are the Báb’s own phrase, so only the joins between places are counted. A join counts when the last word of one place and the first word of the next stand side by side anywhere in the Qur’án or the commentary. The null shuffles whole places. Two sequences were tested at .025 each.
- **A change made on the development data.** The first draft scored every neighbouring pair, as the earlier study did with one word per place. On the development chapters it gave p = .0001, for the replaced Qur’ánic words as much as for the Báb’s. The reason is that words inside one paraphrase are adjacent by construction. The draft was replaced before freezing. The protocol records both versions.

## The paraphrases

| | Development | Held out |
| --- | --- | --- |
| Chapters | 57 | 54 |
| Segments kept | 60 | 62 |
| Changed words | 137 | 137 |
| Kept for reading | 111 | 97 |
| Places with a kept word | 54 | 48 |

The held-out segments have 85 substituted words, 52 inserted and 18 dropped. Most have two differences (38 of 62), and five have four or five. [`changed-words.csv`](changed-words.csv) lists every segment of both halves with its Qur’ánic passage, both wordings and the reason any word was set aside.

The aligner finds the example the frontier named. In chapter 27, Qur’án 17:42 “if there were other gods with Him … they would seek a way to the Lord of the Throne” becomes “if there were a Gate with Him, as you say, you would seek a way to the Remnant of God, the Friend” («باباً», «لابتغيتم», «بقيّة الله الوليّ»). That chapter is in the development half.

## Scores

| Sequence | Places | Words | Joins attested | Shuffle mean | p |
| --- | --- | --- | --- | --- | --- |
| Primary: substituted and inserted words | 48 | 97 | 13 of 47 | 13.8 | .73 |
| Secondary: substituted words only | 36 | 50 | 3 of 35 | 5.5 | .97 |
| Comparison: the Qur’ánic words replaced | 36 | 50 | 7 of 35 | 4.1 | .06 (not tested) |

Neither tested sequence passes .025 ([`held-score.json`](held-score.json)). On the development chapters, which were seen while tuning, the primary sequence gives p = .57.

**Power.** Contiguous Arabic of the *Kitáb-i-Aqdas* was cut into places of the observed sizes and scored the same way. That text is outside the reference pairs, and 28% of its neighbouring pairs are attested in them. A sequence running through all 48 places would pass in 82% of 200 trials. A 16-word run, one word at each of 16 places, put into the real sequence passes in 4%. So the score can rule out a passage spread across the whole sequence. It cannot rule out a short one confined to a stretch. The reader test is the better check for that, and it found nothing.

## Readers

Two model readers each had the five lists ([`readers.md`](readers.md)). Neither named the true order as most connected. Both found the same one command, «فأتوا بشهدآئكم» (“so bring your witnesses”). It is a single place, the Báb’s rewording of Qur’án 2:23 in chapter 68, so it appears in every shuffle and the Qur’án’s own wording has the command too. Both readers found only fixed phrases from single places, with nothing connecting them across places.

## Noticed afterwards

- The replaced Qur’ánic words join slightly more often than the shuffles (p = .06, not one of the pre-registered tests). The likely reason is that several places paraphrase neighbouring verses of the same sura. The earlier study’s pattern shows again. «الذّكر», «الباب», «باب» or «ذكر» make up 11 of the 97 changed words, often where the Qur’án has God, His Messenger, His good pleasure or His religion. These are the titles the commentary gives its author, put openly into the verse. They carry a meaning in plain sight, not a second text.
- Many inserted words are the commentary’s own refrains: «قد» before a verb, «الحقّ» after God, «هو». The stock-phrase rule sets aside only those that recur in a full five-word window.

## Limits

- The readers were two language models of one family, not people who read Arabic.
- The aligner needs three equal words in a row, or four round one free word, to seed a segment. Paraphrase with no such run, or one that rearranges a verse, is still unseen.
- The adjacency reference is the Qur’án and the commentary. It catches Qur’ánic and commentary idiom better than other Arabic. That is why the *Aqdas*, which has 28% of its pairs attested, sets the power.
- The development half was seen while tuning and is reported but not tested.
- Only the corrected typed text of INBA 3 was used. The twelve corrections cover the places read in the photographs, not every place.

## What this changes

Neither the strict rule (one changed word per place) nor this looser one finds a sentence in the Báb’s changed words of the commentary on Joseph. The question of single changed words and short paraphrase need not be asked again of this text with an ordering rule alone. A new attempt would need a rule that chooses fewer words for a stated reason, or one taken from a passage where an author says how to read the changes. The [frontier on Qur’ánic allusions](../frontiers.md) is updated.

## Rerun

Python 3.9 or later, no packages. `inba3.txt`, `quran.json` and `kitab-i-aqdas.xhtml` are the source files named in the [changed-word reading](../changed-word-reading/README.md) and the project’s local sources. The scripts import `text.py`, `align.py` and `score.py` of the changed-word reading and `rerun.py` of the disputed-runs study unchanged.

```sh
shasum -a 256 -c frozen.sha256
python3 loose.py inba3.txt quran.json ../disputed-runs/results.csv dev.json dev
python3 loose.py inba3.txt quran.json ../disputed-runs/results.csv held.json held
python3 score.py inba3.txt quran.json kitab-i-aqdas.xhtml held.json held-score.json reader-lists.txt reader-key.json
python3 tables.py dev.json held.json changed-words.csv
```
