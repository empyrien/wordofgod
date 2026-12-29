# Protocol: is a stated number taken without the article?

Written on 14 December 2026, before any of the places below was searched for or read.

## Question

The [study of counted words](../counted-words/README.md) found that where the Báb gives the number of a word written with «ال», “the”, the number fits the word without it in eight of nine cases. That was noticed afterwards, on figures written in digits. This study tests the same rule on places not used before, chosen by a fixed rule. Most of them state the number in words, such as «تسعة عشر», which the earlier study did not search at all.

**Prediction.** Where a number stated near «عدد» (“number”) fits a nearby word with the article in one form only, it fits the form without the article more often than chance gives. Tested for the Báb, and separately for Bahá’u’lláh.

**Already known to the investigator.** The 16 figures of the earlier study, the riddles of the [number-riddles study](../number-riddles/README.md), the Báb’s usual numbers for واحد (19) and كل شيء (361), and that he gives مستغاث both as 2001 and with the article. Every paragraph that an earlier study of this project links to is therefore left out of the main test (rule 3).

## Rules

1. **Sample.** Every paragraph of every original text in the pinned Partial Inventory collection, BB for the Báb and BH for Bahá’u’lláh. A digit that opens a paragraph is dropped, as a verse number.
2. **Anchor.** Any word that contains the letters «عدد» after normalisation (عدد, بعدد, عدده, عددها, الأعداد is not included since it lacks the run). The window is the ten words before the anchor and the ten after it, the anchor not counted. Windows of one paragraph that overlap are joined.
3. **Left out.** Paragraphs linked from any earlier file of this project (`id=…&paragraph=…` in `research/**/*.md` and `*.csv`), and the tables named in the earlier protocol: BB00005 ¶¶1424–1435 and 1509–1527, BB00047 ¶23, all of BB00108. They are counted again, separately, as a description.
4. **Numbers.** In the window: every run of digits (Western or Arabic-Indic); and every number written in Arabic or Persian words, read by the parser in `run.py`. A run of number words joined by «و» is read as one number, and each single number word also counts on its own. The parser’s word list is fixed in the script before the run.
5. **Words.** In the window: every word that begins with «ال», or with one of و ف ب ك ل followed by «ال», or with «لل». The prefix letter is dropped. The stem after «ال» must have at least two letters, and the word must not itself be read as a number word. Its two values are the stem alone and «ال» plus the stem. Standard abjad with the letter values of the earlier study’s script, `figures.py`: ة = 5; ؤ, ئ and ء count as و, ي and ا; Persian letters are folded to their Arabic forms. «الله» is left out of the main test, since its article cannot be dropped from the name and its number 66 is widely known; its votes are reported apart. The anchor word itself is not a candidate.
6. **Hit.** A number in the window equals one of the two values of a word in the window. A *without* hit equals the stem; a *with* hit equals «ال» plus the stem. Words of the number itself are not candidates.
7. **Unit.** One vote for each different author, stem and number. A repeat elsewhere does not add.
8. **Chance.** The same windows are searched with false targets: each value moved by d, for d = ±1 … ±15. For each form this gives the number of votes that a near miss of the true value finds. The share expected for *without*, p0, is the mean of these counts for *without* divided by the sum of the means for both forms. This allows for small numbers being commoner than large ones.
9. **Test.** For each author, the number k of *without* votes among the n votes that fit a form is compared with a binomial (n, p0), one-sided. Two tests, Holm’s correction at .05. If n is below 5 for an author, that test is reported as not testable.
10. **A second condition.** The rule is said to be in use only if, beside a pass in 9, the *without* votes are at least three times the chance mean for that form. Otherwise the result is a difference between two kinds of chance.

## Reading

Every vote that fits a form is read afterwards by the investigator, who knows the hypothesis. Each is classed as *stated* (the text says that the number is that word’s number), *other* (the number and the word stand together by chance) or *unclear*. This reading is descriptive and is labelled so. If time allows, two readers who are not told the hypothesis classify the same places, without the two values.

## What would count against the rule

A failure in 9 or 10 for the Báb. A run of *with* votes read as *stated*, beyond the cases already known in the Book of Five Modes. Either would mean that a test on a name should not assume the shorter form.

## What this cannot show

It can show how the authors count. It cannot show that any number hides a word, and it recovers no text.

## Stage 2, written after stage 1 and before it was run

Stage 1 gave 4 votes for the Báb and none for Bahá’u’lláh, so its test was not testable. Its chance control also showed that a coincidence fits the shorter form about 13 times in 14, so no count of coincidences can decide the question. What matters is the numbers that a text states. Stage 1 was read by two blind readers, and three of its votes were found to be stated, all without the article. One sentence, BB00005 ¶1151, was noticed in reading. This stage widens the sieve and lets readers decide.

1. **Anchors.** Words that contain «عدد» or «حساب», and words that are «اسم», «اسمه», «اسمها», «اسمي» or «اسمك» after dropping one first letter و, ب, ف or ل. All other rules of stage 1 stay: window, sample, numbers, words, «الله» apart.
2. **Readers.** Every vote of the main sample that stage 1 did not already have goes to two readers who are not told the hypothesis or the two values. Each classes it as stated, other or unclear, as in stage 1.
3. **Count.** A vote counts as stated when both readers say so. Stage 1’s stated vote in the main sample is added.
4. **Test.** Among stated votes, the share that fits without the article, against one half, one-sided. A stated number is not a coincidence, so the two forms are equally open to an author. A pass needs at least 5 stated votes and p < .05. Bahá’u’lláh is tested too if he has 5; then Holm over the two.
5. **Against.** Fewer than 5 stated votes means not testable. Stated votes with the article, beyond the uses of the Book of Five Modes that the text marks, count against the rule.

## Addendum of 18 December 2026: the list of places cited before is now a file

Written after both stages had been run and read. It changes no rule and no number.

**What was wrong.** Rule 3 leaves out the paragraphs that an earlier study had linked to. `run.py` collected them by reading every `.md` and `.csv` file in the repository at the moment of the run, and the list was not saved. Every study added later made the list longer, so a rerun moved places from the new sample to the sample cited before. On 18 December a rerun gave 550 and 341 windows in new places where this study reports 556 and 353, and 140 and 70 in places cited before where it reports 134 and 58. The votes and the chance means were the same.

**How the list was recovered.** It did not have to be guessed. The studies of 12 to 16 December were made one after another in one working folder, and the log of the runs gives their order. That folder stood at commit `64eb8db` all that time, so the list is every link in that commit, and every link in the 26 studies made there before this one, as commit `504107f` has them. `two-names` was published elsewhere on 14 December and was not in the folder, so its links do not belong to the list. [`recover_seen.py`](recover_seen.py) builds the list from the two commits.

**How it was checked.** With this list, `run.py`, `stage2.py` and `statements.py` write every data file of this study again byte for byte. The doubled-letters study, which uses the same function, also comes out byte for byte. With the links of `two-names` added, two windows of the Báb’s fall on the wrong side. The check has a limit: only 158 of the 15,921 places have a window of this study. If a later edit to an older study added or removed a link to any other place, the outputs could not show it, and it would make no difference to them.

**What changed.** `seen_places()` reads [`seen-places.csv`](seen-places.csv) and nothing else. The column `seen_from` names the first search for which a place counted as cited before: this study, stage 1 of [doubled letters](../doubled-letters/protocol.md), or its stage 2. Each later list contains the earlier ones.
