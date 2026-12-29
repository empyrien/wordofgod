# What still points to the right continuation when the names are blank?

**Mostly the grammatical gender of the hidden name.** With the names visible, all three readers matched all 11 passages. With the names blanked, they matched 7, 7 and 8 of 11, where 9 were needed. Five passages still showed a gender, and readers were right in 14 of 15 answers there. The other three prayer passages showed none, and they were right in 2 of 9. In the three passages from BB00016, the only clue was that one option had the more regular formula. That was right twice and wrong once.

This is a pilot. It has 11 passages, and the program sets 24 as the minimum for a full test. The explanation by gender came after seeing the answers, so it is a lead to test.

## Scores

| Card | Cards | Right (a, b, c) | Needed | Best score from always giving one letter |
|---|---:|---:|---:|---:|
| Names visible, second half of the same row | 11 | 11, 11, 11 | 9 | 7 |
| Names blanked, second half of the same row | 11 | 7, 7, 8 | 9 | 8 |
| Names blanked, opening of the next row | 9 | 4, 6, 4 | 8 | 6 |

By majority the readers got 8 of 11 passages in the second line (one-sided p = 0.11) and 4 of 9 in the third. On the 20 blanked cards all three gave the same answer 14 times, and five of those shared answers were wrong. Three readers are therefore not three independent tests, and the passage is the unit here.

Missing the threshold is weak evidence of absence. A reader who was truly right 70% of the time would reach 9 of 11 only about 31% of the time.

## Each passage

All names-visible cards were 3/3, so they are left out. An asterisk marks a **challenged** card: a reader wrote *guess*, or the readers disagreed. The Arabic comes from the readers' quotations.

| Passage | Same row | What the visible words offer | Next row | What the visible words offer |
|---|---:|---|---:|---|
| P01 BB00181 ¶26 | 0/3* | Nothing. The endings differ in gender and the opening shows none | 0/3* | Nothing cited |
| P02 BB00212 ¶8 | 3/3 | Feminine ركبة with كلّها | 1/3* | Nothing cited |
| P03 BB00254 ¶16 | 2/3* | Contradictory: masculine بادومه, feminine دائمة. The source has كلّها | none | See below |
| P04 BB00254 ¶12 | 3/3 | Feminine باجلها and جليلة with كلّها | 0/3* | Nothing. Both options open alike |
| P05 BB00254 ¶2 | 3/3 | Feminine عظيمة with كلّها | none | No earlier row to compare |
| P06 BB00254 ¶24 | 3/3 | Masculine باستقلاله with كلّه | 3/3* | Weak: باستقلاله resembles باقتدارها in form |
| P07 BB00181 ¶22 | 0/3* | Nothing in the opening. The fuller formula misled | 2/3* | Nothing. Both options are feminine |
| P08 BB00254 ¶5 | 2/3* | Nothing. Noun and adjective are both blank | 1/3* | Nothing. One reader cited a general expectation and missed |
| P09 BB00016 ¶218 | 3/3* | Formula only: انه كان preferred to ان كان | 3/3* | Nothing cited |
| P10 BB00016 ¶150 | 3/3* | Formula only: the same preference | 3/3 | Formula only: فوق كل ذا repeated, ذا missing from the other option |
| P11 BB00016 ¶157 | 0/3* | Formula only: the same preference, and the source has ان كان | 1/3* | Nothing cited |

## Did the challenged ties contain any information?

Fifteen of the 20 blanked cards were challenged.

| What was visible | Cards | Answers right |
|---|---:|---:|
| Nothing connecting the opening to either option | 9 | 10 of 27 |
| A more regular formula in one option | 4 | 6 of 12 |
| A connection, but contradictory (P03) or weak (P06, next row) | 2 | 5 of 6 |

"Nothing" means that the options differed but no reader quoted words tying the difference to the opening, and we found no such tie in the literal readings. Agreement does not change that. All three were right on P09's next row, and all three called it a guess.

**The clearest tie is P01 beside P07.** Each reader gave cards 302 and 303 identical literal readings, such as "O God, I ask Thee of ▢ ▢, and every ▢ ▢". The two sources continue differently. P07 has the masculine كلّه without انّى اسئلك, and P01 has the feminine كلّها with it. That opening cannot choose between them. All six answers were wrong, which may reflect a shared habit. It is not evidence of a hidden signal.

**A preference for regular wording is a different kind of clue.** It compares the two options with each other and ignores the opening. Choosing انه كان was right for P09 and P10 and wrong for P11.

**One tie was complete.** P03 has no next-row card. Both neighboring rows exist, so under the rules in [test.py](test.py) the card was dropped because the openings of ¶15 and ¶17 became identical once blanked.

## Why some genders survived

The program blanks words that share two letters, in order, with the name in either row. It usually leaves an agreeing word from another root. The names-visible cards let us check this:

* **Same root, gender blanked:** P01 (ذارئيّة, ذارئة), P07 (شكر, شاكر), P08 (ديموميّة, دائمة).
* **Different root, gender left visible:** P03 (سلطنة, دائمة), P04 (كينونيّة, جليلة), P05 (اسماء, عظيمة), P06 (ثبات, باستقلاله).
* **Probable slip, gender left visible:** P02. Two readers suspect that ركبة is a mistake for زكيّة. That spelling shares its root with زكائيّة and would have been blanked. We have not checked a manuscript.

The surviving word agrees with the hidden name, so it is a trace of that name. It helps only when the other option has the opposite gender. We cannot say how often that happens in the full works.

## How representative are these passages?

They were chosen because both halves still differed from the neighboring row after blanking. In BB00016 only three of 171 neighboring pairs qualified. All three were used, since the limit of 36 passages was never reached. In 166 of the 171, the two openings had the same set of words once words related to the names were set aside, so those words could not choose between the second halves.

The [program's results](summary.json) agree for halves of the same row. BB00016 gave 0 right, 1 wrong and 170 undecided. The prayers gave 1 right, 0 wrong and 13 undecided. The same test detected an invented link in nine of ten trials.

There is one positive result, on a different question. In BB00016 the end of a row favored the true next opening 38 times to 14, with 119 undecided (p = 0.0006). The prayers gave 4 to 2. Runs of similar wording in neighboring rows could produce this, but the word list needed to check is not in this folder. Three passages from BB00016 are too few to confirm or refute it.

## Limits

* protocol.md, the cards and the answer options are not in this folder. We took the rules from test.py, [pilot.py](pilot.py) and summary.json, and the wording from the readers' notes. An unquoted clue could have been missed. For P06 no reader quoted the other option's ending.
* Readers a and b are separate Claude sessions and c is Sol. They do not replace independent human judgment. The folder does not say whether one session read more than one deck. If it did, a visible name in one deck could have helped with a blank in another.
* Eight passages come from three prayers with similar wording and three from one other work. The results describe these texts. They say nothing about intention or a second text.

A fair repeat would also hide the agreeing adjectives, pronoun endings and كلّه / كلّها, set the regular formula aside, and use at least 24 passages.

## Reproduce

```sh
python3 -B score.py KEY STUDY OUT
```

KEY holds key.json, STUDY holds preliminary/ and choices/, and OUT is a new folder. [The script](score.py) writes OUT/summary.json with the scores, challenged cards and identical readings. It counts any reason containing "guess" as a guess, including one "weak guess" on card 301. The descriptions of visible words are our reading and are not computed.

The counts above were made by hand from the tables. **The script has not been run**, so compare its output with this page first.
