# Plan: how long must a hidden passage be to escape a search of every text?

Written on 21 December 2026, before any real stream was scored. Work and wording by a language model (Claude Opus 5.6). No person has checked it. Later changes go in dated addenda at the end.

## The question

Suppose a readable passage were hidden in one of the 12,309 texts of the Báb and Bahá’u’lláh in the pinned collection, under a simple rule of position: every seventh letter, the third word of each paragraph, and so on. Would we have found it? How long would it have to be?

There are two useful answers. Either some stretches pass a threshold that the whole search passes by chance less than one time in a hundred, and blind readers can look at them. Or none do, and the measured limits say what kind of hidden passage is now ruled out in these typed texts.

**What we expect.** A null result.

## The closest earlier work

- [Acrostics in all texts](../acrostics/README.md) read the first and last letters of words and paragraphs, the first of each ten and nineteen letters, and the letter beside a recurring word. No hidden text was found, with a measured reach of 16 to 30 letters. This study does not repeat those families. The first and last letter of each paragraph return here only as a cross-check.
- [Word steps](../word-steps/README.md) let the value of each word choose the next, on 905 texts. Its lesson is that a comparison which treats frequent words differently on the two sides gives false success. Every score here is set against copies that go through the same program.
- [Fragments](../fragments/README.md) tried word patterns in blocks of nineteen. [Groups of ten](../groups-of-ten/README.md) read the first of every ten letters in four openings. An [earlier notebook](../audit/audit.md) looked for five names at letter skips of 2 to 100 in three works. None asked for readable language at all skips in all texts.

## Material

All originals of the Báb (BB) and Bahá’u’lláh (BH) in the [pinned collection](../partial-inventory/snapshot.json): 12,309 texts, 6,154,741 words, about 23 million letters, 106,976 paragraphs. Letters are reduced to the 28 of the abjad as in the acrostic study: marks and free hamza dropped, ة as ه, ى and ئ as ي, ؤ as و, and پ چ ژ گ as ب ج ز ك. Words are the typed words, including a separately typed و. Editors’ brackets are read as they stand.

**Verses.** Twelve typed texts mark verses or sentences by a line break, a star or a full stop. The rule in [`prepare.py`](prepare.py): at least 20 marks of one kind, dots in ellipses left out, and a median unit of 3 to 60 words.

**Folds.** The texts are divided into five folds by a hash of their family label in the [text-family study](../text-families/README.md), so that related texts stay together (`assert_separate`). A text is only ever scored with language models made from the other four folds.

**Development and confirmation.** Fold 0 (2,517 texts, 17% of the words) is for development. Its real streams may be scored and looked at while the program is still changing. Folds 1 to 4 (9,792 texts) are scored once, after everything is frozen. A hit in fold 0 is marked as found in development.

**Seen beforehand.** Counts of texts, words, paragraphs and marks. Language-model scores of running prose. Scores of null copies and of planted passages, described below, on which the scoring was designed. No real stream of any rule below was scored or printed.

## The rules

A closed list. Each is read forward and backward, so there are 1,424 rules in all. Every possible starting place is tried.

| Family | Rule | Variants |
| --- | --- | ---: |
| **L** | Every k-th letter, word breaks ignored, k = 2 to 400 | 798 |
| **W** | Every k-th word, k = 2 to 120 | 238 |
| **P** | The n-th letter, or the n-th word, of each successive paragraph, n = 1 to 19, counted from the start or from the end. The same for each verse in the twelve texts that mark them. The diagonal: the first of one paragraph, the second of the next, and so on, from every paragraph | 320 |
| **K** | Steps that run through the letter values of a word, again and again, in letters or in words | 40 |
| **G** | Steps that grow by a fixed law, in letters or in words | 28 |

- **Why these limits.** At k = 400 only a text of 16,000 letters could hold 40 letters, and few are longer. At k = 120 only a text of 3,000 words could hold 25 words. Nineteen is the number of the Váḥid, which orders both Bayáns.
- **Short paragraphs.** A paragraph too short to have the wanted letter or word is passed over. On the diagonal the count still goes on.
- **K, ten key words.** باب (2, 1, 2), بهاء (2, 5, 1, 1), علي (70, 30, 10), محمد (40, 8, 40, 4), واحد (6, 1, 8, 4), حي (8, 10), قيوم (100, 10, 6, 40), الله (1, 30, 30, 5), هو (5, 6), حسين (8, 60, 10, 50). They are the authors’ names and titles and the names of God and of units that the texts themselves count or explain letter by letter. The hamza of بهاء counts one. Every phase of the cycle is tried at every place.
- **G, seven laws.** Steps 1, 2, 3, … Steps 1, 3, 5, …, which land on the squares. Steps 1, 4, 9, … Steps 19, 38, 57, …, for the Váḥid. Steps 9, 18, 27, …, for بهاء. Steps 1 to 19 and again. The 28 letter values in abjad order, 1 to 1,000, and again, after the Báb’s use of units, tens, hundreds and thousands. The first five are read from every place for 120 letters or 60 words. The last two are cycles and are read like K.
- **Not included.** Doubling steps, since a text of a million letters gives only 20. Shrinking steps. Keys that change letters. Rules whose step depends on the word just read. Two rules at once.

## The score

[`scan.c`](scan.c) has the exact arithmetic. In words:

1. **Language.** For letters, the chance of each letter after up to seven letters before it, in the running text of the other folds. For a text of the Báb, half the weight goes to a model from his texts alone. For words, how much likelier a word is after the two before it than by itself, from word pairs and triples and from 256 word classes that [`classes.c`](classes.c) learns from the same folds. A small share goes to chance, so that one wrong letter does not end a stretch.
2. **Dull explanations.** The language score is divided by the best mixture of explanations that need no hidden text. For letters: the same rule in the other folds, the letters of the whole text, the letters nearby, a refrain read askew (the letter just after or before the last one read), a repeat inside the stream, and an alphabet. For words: ordinary word pairs at the distances the rule uses (up to 12 words), a refrain read askew, and a repeat inside the stream. Each word is also weighed against the 80 words around its place, so that a rule which picks words no better than their neighbours has an expected ratio of one.
3. **Stretch.** The score of a stretch is the sum of the logarithms of these ratios. The best stretch anywhere in the stream counts. A quick version finds places worth the full score.

**Mechanical classes.** Applied by the program to every stretch, before anything is read:

| Class | Rule |
| --- | --- |
| Refrain | At least half of the steps lead to the unit that follows, or precedes, the last one in the source. Or at least 60% of the stretch repeats itself at some period. Or five different letters or fewer. Or fewer than half of the words are different |
| Alphabet | At least half of the letters are neighbours of the last one in the abjad or the usual alphabet |
| List | At least half of the words share their first two letters and their last. Or at least 55% end in the same letter |
| Quotation | At least 70% of the letters lie in strings of 12 letters, or 60% of the words in strings of 4 words, that occur in the running text of the collection. These are reported apart. They still go to the readers, since a hidden quotation would be a finding |

The first three classes are **explained**. All others are **open**.

## The comparison

**Null copies.** Each text is copied with its phrases rearranged. A phrase has 2 to 12 words. It ends where a hash of the two words at the cut says so, and neighbouring phrases change places in groups of three or more, in an order that depends only on their own words. So a refrain is cut and rearranged in the same way wherever it recurs, and keeps its words and its period. Small skips still read ordinary phrases. The letters and words of each place stay near that place. But any message that depends on exact positions is broken every few words. For the P family whole paragraphs, or verses, change places in the same way.

**Threshold.** The whole search, over all families and texts, may give a false alarm with probability at most .01. It is divided equally among eight groups: L, W, and P, K and G in letters and in words, .00125 each.

- Twenty null copies of all texts (seeds 1 to 20) go through the whole search. For each group and copy, each text gives its best open score.
- Take the 200 highest of these in a group, over the 20 copies. Let u be the lowest of them and m the mean excess over u. The tail is taken as exponential with rate λ = (1 − 1.96/√200)/m, and at most 1. The threshold is u + ln(10/.00125)/λ. The factor before 1/m makes λ low, and so the threshold high.
- **The text’s own bar.** A stretch must also score higher than the best open stretch of its group in all 20 null copies of the same text, and in the same text under the control rules below.

**A hit** is an open stretch that passes both.

**Checks of the calibration.** Ten more null copies (seeds 21 to 30), and the real order of the texts under control rules that nobody would propose: skips of 401 to 799 letters and 121 to 239 words, units 20 to 38 of paragraphs, the diagonal that starts at the sixth unit, the ten keys with one added to every step, and seven other laws of growth. For each group we report how many texts pass the scores that 5, 1 and .2 texts per copy should pass, and how many pass the threshold. If a group has more than one text over the threshold in the ten copies, or in the control rules, its calibration has failed and we say so.

## Power, before the real streams

Pieces of real texts are planted in null copies (seeds 31 and up), so that no real stream is read. The rule is drawn from the family’s list. The host is drawn evenly from the texts of one author that are long enough. The planted passage comes from another text of the same author, of another family, that the models have not seen. No seven words in a row in or across it may occur in the other folds. It is put at the exact positions of the rule. The host’s letters or words there are replaced.

- **Lengths.** 12, 16, 20, 24, 28, 32, 36, 40, 50, 60, 80 and 100 letters. 4, 6, 8, 10, 12, 15, 18, 22, 26, 30, 40 and 60 words.
- **Four kinds of passage.** Arabic and Persian of each author. A paragraph counts as Persian if at least 6% of its words are on a list of Persian function words, and as Arabic if at most 1% are.
- **Three conditions.** Exact. One unit in ten wrong. Slips: one letter in 1,000 of the host, or one word in 200, dropped or added in copying, which moves everything after it. Slips are not planted for P, where they hardly matter.
- **Found** means that a hit by the full definition overlaps the planted place.

**Detection limit.** The shortest length from which at least 95% are found, by straight lines between the lengths tried after making the shares rise steadily (pooled neighbours). Reported by family, author and language, and for bands of k. If 100 letters or 60 words are not enough, we say so.

**Room.** For each family we count the texts that are long enough to hold a passage of the limit. A text too short to hold one is not covered.

## What may change in development, and what may not

Fixed now: the material, folds, rules, null copies, threshold formula, error rate, plants and the definition of a hit. After looking at the real streams of fold 0, only the parts and weights of the score and the mechanical classes may change, to catch dull patterns that the null copies lack. Then the code is frozen with a hash, the null copies and power are computed again, and folds 1 to 4 are scored once.

## Readers

Hits are not judged by the investigator. They go into a blind kit in random order together with:

- the best open stretches of null copies in the same groups, of like length,
- planted passages as the program recovered them, rough ends included,
- genuine prose of the same lengths, with word breaks removed for letters.

If fewer than 12 stretches are hits, the three highest open stretches of each group below the threshold are added. The key marks them as below the threshold. They cannot become hits. They show readers and critics what the search’s near misses look like. The key is in a separate file.

A candidate counts as a passage only if two independent readers write out the same three or more words in a row (letters) or explain the same connected clause of four or more words (words), and judge it higher than any null stretch of its group. The rule is then followed beyond both ends of the stretch without change.

## What will not be concluded

- A hit is a pattern in a typed text until it is checked in a manuscript and read by people.
- A null result covers these rules, in these typed texts, for passages of the limit or longer, in language like that of the two authors. It does not cover other rules, other spellings, hidden text in a changed alphabet, texts outside the collection, or the lines and pages of manuscripts.
- Letter and word skips need every letter or word between the first and the last to be typed as the author wrote it. The slips condition measures how much that matters. The real rate of slips in these typed texts is not known.

## Addendum A, 21 December 2026: development, and the frozen score

The plan above was committed as `ce6142f4` before any real stream was scored. Then the real streams of fold 0 were scored four times while the program changed. The highest stretches of each group were printed and seen. Folds 1 to 4 were not scored, in the real order or under the control rules.

**What was seen.** The first pass gave word stretches far above the null copies. They came from litanies of the Báb read at a skip close to the length of the refrain: BB00141 and BB00142 at every 32 to 35 words, BB00236 with the key الله. The rule walks slowly through the refrain, one or two words further each time. In the letter groups the real order gave no more high scores than the copies.

**What was changed in [`scan.c`](scan.c).**

1. *Refrain read askew, words.* The dull explanation now covers a word up to six places before or after the last one read, not only the word beside it.
2. *The class Refrain, words.* It now counts steps that lead to a word found up to six places before or after the last one. Steps of six words or fewer cannot leave a phrase, so the longer steps decide, if there are at least four and they are at least a quarter of all.
3. *Both explanations, letters and words.* The unit now read does not count as its own neighbour. Before, a step of one always looked like a refrain.

The other rules, weights and classes are as in the plan.

**Real order and copies in fold 0 after the changes.** Number of texts of fold 0 whose best open score is at least the value shown, in the real order and as a mean of five null copies (seeds 41 to 45, used only here).

| Group | 12 | 14 | 16 | 18 | 20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| L | 262 / 260.0 | 73 / 73.8 | 9 / 11.4 | 2 / 1.4 | 0 / 0.2 |
| W | 62 / 48.2 | 13 / 6.4 | 5 / 0.4 | 0 / 0 | 0 / 0 |
| P, letters | 1 / 0.4 | 0 / 0.2 | 0 / 0 | 0 / 0 | 0 / 0 |
| P, words | 4 / 4.4 | 1 / 1.2 | 0 / 0.2 | 0 / 0.2 | 0 / 0 |
| K, letters | 85 / 85.4 | 12 / 20.0 | 1 / 2.6 | 0 / 0 | 0 / 0 |
| K, words | 82 / 95.4 | 38 / 36.8 | 17 / 12.4 | 7 / 3.6 | 2 / 0.8 |
| G, letters | 224 / 219.4 | 50 / 56.4 | 15 / 9.4 | 2 / 1.2 | 0 / 0 |
| G, words | 43 / 45.2 | 7 / 7.8 | 3 / 1.0 | 0 / 0 | 0 / 0 |

W still has a few more texts at 14 to 16 than its copies. They are litanies again. The program is not tuned further. The control rules, which read the same litanies in the real order, will show whether this reaches the threshold.

**Frozen.** The hashes of all files are in [`frozen.sha256`](frozen.sha256). [`plan.sha256`](plan.sha256) holds those of the first commit. From here the order is: null copies, thresholds, calibration, power, a commit of all three, and only then the real streams of all folds.

While the null copies ran, one thing was added to `scan.c` that touches no score: planted passages are written out as the program recovered them, for the reading kit.

## Addendum B, 21 December 2026: one change after the freeze, made on null copies only

The code was frozen in commit `d71dee06`. While the null copies ran, copies 1 to 4 showed very high scores for key-word steps in words, up to 29. Nearly all came from one key, بهاء (2, 5, 1, 1). Its two steps of one read three words in a row, which is ordinary prose, and the dull explanations had no part for that.

Since then `scan.c` says: when a key's steps read three words running, the language model itself counts as a dull explanation at that word. This touches only the group K in words. No real stream had been scored since the freeze, and none of folds 1 to 4 at any time. Two versions were compared on copies 2 to 4 and on plants. The one kept raised the share of planted passages found at 40 words from 51% to 65%, because the threshold falls.

The null copies already made keep their rows for the other seven groups. The K rows of all 30 copies were made again with the new code.

## Addendum C, 21 December 2026: a second change made on null copies only

In all of the first ten null copies the highest word-skip score came from one text, BB00395 at every second word. It is a litany of nouns in ـك, joined by a separately typed و. The و kept it out of the class List.

Since then `scan.c` counts endings without the separately typed و: a stretch is a List if at least 55% of its other words end in the same letter. The longest rules are now started first, which changes no score. The W, P and K rows of copies 1 to 10 were made again with the new code, and copies 11 to 30 were made with it alone. The class can also touch the group G in words. Whether it does in copies 1 to 10 is checked and reported in the README. Still no real stream had been scored since the freeze.

This is the last change to the score.

## Addendum D, 21 December 2026: thresholds, calibration and power, before the real streams

Made from the null copies, the control rules and the plants, with the code of commit `cfef944b`: [`thresholds.json`](thresholds.json), [`calibration.json`](calibration.json), [`power.csv`](power.csv), [`limits.json`](limits.json), [`room.json`](room.json).

| Group | L | W | P letters | P words | K letters | K words | G letters | G words |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Threshold | 27.33 | 27.26 | 24.23 | 32.92 | 26.73 | 38.77 | 28.53 | 27.92 |

**Calibration.** In the ten held-out copies, the number of texts at the three looser scores is close to the number predicted in every group. Under the control rules, in the real order, no text passes a threshold in any group. In the held-out copies one text does, in the group P in words: BB00016 on the diagonal, 33.70 against 32.92. It also passes the text's own bar. The whole search should give .1 such texts in ten copies, so one has probability about .1. The plan calls a group failed at more than one. None failed, but a hit in P in words would deserve more doubt than the others.

**Added.** [`check.py`](check.py) tests, apart from `scan.c`, that the stretches of an output file stand at the places their rules select. It changes nothing.

The real streams of all folds are scored next, once, with `run.py … real`.

## Addendum E, 21 December 2026: after the real streams

The real streams of all folds were scored once, with the code of commit `731ecc94`. Two stretches passed, both in the group W. Written after they were seen, and marked so:

- [`after.py`](after.py) measures how far a stretch of words fills the changing place of a repeated formula. It decides nothing. Both hits stay hits and are in the kit.
- **What the comparison missed.** The null copies cut texts into phrases of 2 to 12 words and move them. That breaks a formula whose one changing word recurs at an exact distance. The control rules did not show the gap, because they begin at every 121st word and such formulas are shorter. So the rate of false alarms of .01 is not met for word skips in litanies.
- Copies 1 to 10 kept their G rows from the code before Addendum C. Copy 1 was run again in full with the final code. All its stretches of 14 or more are the same. Scores of G in words differ in class for 227 texts, none above 11.1. Of the 896 open G stretches in words of the ten copies, 3 would now be lists. The highest is 16.03, so the threshold of that group could move by a small fraction of a point.

## Addendum F, 21 December 2026: the blind readings

The scoring of the readings, [`readers.py`](readers.py), was committed as `f8fcd850` before any answer existed. It sets in numbers what the plan says in words: both readers' longest runs must share four words in a row, or three for letters, and each reader must judge the string higher than every null stretch of its group.

Two readers (Claude Opus, fresh sessions, one of them working from the last string to the first) had copies of the kit and the instructions, and nothing else from this study. Neither hit passed. BB00161 failed on one point only: reader A gave it 2, and gave 2 to a null stretch as well. The plan foresaw that stretches below the threshold cannot become hits. One of them, BB00003 at every 29th word, passed the readers' rule. Its place in the text was looked at afterwards, and the README says why it reads well.
