# Protocol: is a doubled letter counted once or twice?

Written on 15 December 2026, before any of the searches below was run and before any of their places was read.

## Question

Frontier 7 asks that the treatment of the shadda, the mark of a doubled consonant, be fixed before any number is computed. Two places are known in which the Báb himself names the choice. In the *Persian Bayán* VI.7 للّه is 95, which counts a third lām for the doubled one ([verified example](../persian-bayan-vi-7.md)). In BB00043 ¶4 he gives the number of «لله» “if the doubled Lám is not counted”, which is 65 ([number riddles](../number-riddles/README.md)). This study asks which count the two authors use when they do not say.

**Prediction 1 (stated numbers).** Where a text states the number of a word that has a doubled consonant, and the two counts differ, the number fits the word with the doubled letter counted once, as it is written. Tested for the Báb on all such numbers together; for Bahá’u’lláh if he has five.

**Prediction 2 (named doubling).** Where an author counts a doubled letter twice, he says so in the same passage, as in the two places above.

**Already known to the investigator.** The two places above. The numbers listed in earlier studies of this project: محمد 92, علي 110, حق 108, الرب 202 for علي محمد, «الله رب» 268, البهي 17, ديان 65, and the others in the datasets named under Sample A. These were collected for other questions. That they mostly fit the single count was noticed while choosing this question, before this protocol was written. So Sample A is a description, and only Samples B and C test the predictions.

## Samples

**A. Numbers already collected (descriptive).** Every pair of a word and the number a text states for it in `counted-words/stated.csv`, `letter-instructions/sums.json`, `article-rule/readings.json` and the two riddle tables of `number-riddles/README.md`, where one side is a word or words with a doubled consonant. Each is classed *once*, *twice*, *both* (the counts agree) or *neither*.

**B. New stated numbers (test of prediction 1).**

1. Every paragraph of every original text in the pinned Partial Inventory collection. A digit that opens a paragraph is dropped. Paragraphs linked from any earlier file of the project are kept apart as a descriptive sample, as in the [article rule](../article-rule/protocol.md).
2. **Anchors**, as in stage 2 of the article rule: words that contain «عدد» or «حساب», and «اسم», «اسمه», «اسمها», «اسمي», «اسمك» after dropping one first letter و, ب, ف or ل. The window is the ten words on each side.
3. **Numbers** are read by the parser of `article-rule/run.py`: digit runs, and numbers in Arabic or Persian words.
4. **Words.** Every word in the window, other than the anchor and the number words, whose typed form carries a shadda (U+0651) on a letter that is not the first letter after a written «ال». A shadda right after «ال» is the article assimilated to a sun letter, and the article is a different question. A leading و, ف, ب, ك or ل and a written «ال» are dropped. Its *once* value counts the letters as written; its *twice* value adds the value of each letter that carries a shadda. A shadda on «الله» or «لله» counts like any other, but these two words (with a first و, ف, ب or ت dropped) are kept whole, valued 66/96 and 65/95, and reported as a separate group, since their article cannot be dropped.
5. **Vote.** A number in the window equals the once value or the twice value of a word, and the two differ. One vote for each author, word and number.
6. **Readers.** Every vote goes to two readers who are not told the hypothesis, the two values or which count the number fits. Each sees the window and a wider passage and says whether the text states that the number is the number of that word (*stated*), whether they merely stand together (*other*), or *unclear*. A vote is stated when both readers say so.
7. **Test.** Among stated votes of the main sample, the share that fits the once value, against one half, one-sided binomial. A pass needs at least five stated votes and p < .05. Bahá’u’lláh is tested too if he has five; Holm’s correction then applies over the two.
8. **Chance**, reported only: the same windows with each value moved by ±1 … ±15.

**C. Named doubling (test of prediction 2).**

1. Every paragraph of both authors that contains, after removing marks, a word with «تشديد», «شدة» or «شده» right after a letter name or «حرف», «مشدد», «مشدده», «مشددة», or «مضاعف» or «مكرر» within three words of a letter name or «حرف». Letter names: الف الباء باء التاء ... the 28 names as listed in `doubled.py` before the run.
2. Each place is read by two readers, who say whether it concerns counting letters or a number, and if so whether the doubled letter is counted once, twice or neither is said.
3. Prediction 2 fails if a place read by both readers as counting a doubled letter twice is found where the text does not name the doubling. Since every place in this sample names a doubled letter, this sample can only show how often the authors raise the question and which way they decide it. Prediction 2 is tested in full by the stated votes of Sample B that fit the twice value: each is checked for a named doubling within the paragraph.

## What would count against the single count

A pass in B.7 for the *twice* value, or two or more stated twice votes in B where the paragraph does not name the doubling. Fewer than five stated votes makes prediction 1 not testable, and then Samples A and C give the description.

## What this cannot show

It shows how the authors count when they state a number. It cannot show that any number hides a word, and it recovers no text.

## Stage 2, written after stage 1 and before it was run

Stage 1 found three stated numbers in the main sample, all of Bahá’u’lláh and all counted once, so its test is not testable. While reading one of its places (BB00090 ¶19) the investigator saw, in the paragraph before, two more stated numbers that stage 1 missed: the anchor there is «عدّة», and «الجواد» is typed without a shadda. Stage 2 widens the search in these two ways and in no other.

1. **Anchors.** Those of stage 1, and every word that is «عدة», «عده», «عدته», «عدتها», «عدتهم» after dropping one first letter و, ب, ف or ل. («عده» can also be a verb; the readers decide.)
2. **Doubled words by lexicon.** A word counts as having a doubled letter if its stem, after the prefix and article are dropped as in stage 1, is typed with a shadda (not the article’s sun-letter shadda) in at least half of its occurrences in the whole collection, with at least three such occurrences. The doubled letters are those of the stem’s most frequent marked form. «الله» and «لله» stay apart as before.
3. **Sample.** Votes that stage 1 already gave to the readers are not read again. The rest go to two new blind readers with the same instructions. A vote is stated when both say so.
4. **Test.** As in stage 1, on the stated votes of the main sample of both stages together: the share that fits the once value, against one half, one-sided binomial, at least five stated votes, p < .05, for each author with Holm’s correction if both can be tested.
5. **Against.** As before. The “seen” sample is the same as in stage 1 (files of this study do not count as earlier links), with BB00090 ¶18 and ¶19 added, since the investigator has read them. The two numbers of ¶18 are reported in Sample A as noticed afterwards whatever stage 2 gives.

## Addendum of 18 December 2026: the “seen” sample is now a file

Written after both stages had been run and read. It changes no rule and no number.

**What was wrong.** Both scripts collected the “seen” places by reading every `.md` and `.csv` file in the repository at the moment of the run, with the function of the article rule or a copy of it. The list was not saved, so it grew with every later study. Stage 1 also skipped the folder of the article rule and not its own, so that on a rerun this study’s own `votes.csv` and `named.csv` counted as earlier citations. On 18 December a rerun of stage 1 therefore moved its own votes into the “seen” sample: 1 vote of Bahá’u’lláh’s in new places that counts once, where this study reports 3, and none of the Báb’s, where it reports 1. The reader kit came out with its items in another order.

**What was done.** The lists as they stood at each run were recovered from the repository’s history. The [article rule’s addendum](../article-rule/protocol.md) tells how. They are in [`article-rule/seen-places.csv`](../article-rule/seen-places.csv), and both scripts read that file. With it, every data file of this study comes out again byte for byte: the votes, the counts, the chance means and the reader kit. So the kit in this folder is the one the readers saw, and nothing had to be replaced.

**One thing this brought to light.** Because stage 1 skipped the folder of the article rule, the eight places that only that study had cited stood in the main sample and not in the “seen” one, against rule B.1. All eight have a window: BB00005 ¶1151, BB00008 ¶649, BB00024 ¶20, BB00035 ¶10, BB00039 ¶40, BB00047 ¶9, BH00644 ¶10 and BH01286 ¶9. No vote of stage 1 depends on them. Setting them apart would move six windows of the Báb’s and two of Bahá’u’lláh’s, from 2,076 and 9,740 to 2,070 and 9,738, and leave all votes and chance means as they are. Stage 2 did set them apart. The file keeps the list as it was used, so that the published numbers can be reproduced.

## Addendum of 21 December 2026: how `doubled.py` asks for the list

Written after both stages had been run and read. It changes no rule and no number.

Since 18 December `doubled.py` had named its list when it asked for it, `seen_places("doubled-letters")`. A replay script written separately for this study puts its own list in place of that function and calls it without an argument, as the first version did. The two would have stopped with an error once they stood in the same repository. `doubled.py` now has a function `seen_places()` of its own, without an argument, that returns the same 16,008 places from the same file. `stage2.py` needed no change, since its `seen_set()` never took one. Every file that the scripts write comes out again byte for byte.

**A correction to the addendum of 18 December.** It says that the reader kit comes out again. That holds for the kit of stage 1, which `make_kit.py` writes. No script here writes the kit of stage 2, `stage2-items.md` and `stage2-key.json`, so a rerun leaves these two files as they are and does not test them. They were checked separately on 21 December: the seven items are the seven votes of `stage2-votes.csv` that stage 1 had not given to the readers, in the same order, and the seven passages are those that the function in `make_kit.py` cuts.
