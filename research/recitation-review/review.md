# Review: does "read these verses again" show where the verses start or stop?

**Not by itself, and `repeat.py` could not show it even if every test passed.** Its shortlist hardly reads the command, and it never predicts an end. The selection is careful about copies and advance predictions, but it needs work before the reserved part is opened.

I read `READING.md`, `map.md`, `repeat.md` and `repeat.py`. RAW was not available and I ran nothing. Points about the code come from reading it. I make no claim about how often anything occurs in the texts.

## Start and stop

I take "each" to mean each kind of command in the study. This table is about what the wording can say. It is an argument from language, not a result.

| Wording | Start | Stop |
|---|---|---|
| Read these verses again | Only if "these" has a clear referent nearby | No |
| Read them every day | No. It gives a habit | No |
| Read this verse nineteen times | As above | It ends the repetitions, not the passage |
| Read the Tablet of X again | Yes, if X can be identified | Only if the whole work is meant |
| Read again what was revealed before | Points back, without a place | No |
| Read again: *quotation* | Yes. The introduction to the quotation shows it | Needs a closing expression or a change of speaker |

So a start usually comes from a pointing word, a title or an introduction. A stop needs something else, such as انتهى ("it ends"), الى آخر ("to the end") or الى قوله ("up to his words").

Three features of the code matter here:

1. **The command's content is not used.** The shortlist depends on the words before the command and on where it stands (`repeat.py:824`). The noun, "these" and any title are not interpreted. They enter only as rare stems in one route. `pointing` is recorded but plays no part in the result.
2. **No end is predicted.** `named` checks only the start of the shared text (`repeat.py:859`). The end in the tables is where two texts stop agreeing. That may be a variant, an edit or the end of a record.
3. **"Within 40 words" is loose.** Each place covers up to 81 words. The five places in the same record can cover 405, which may be all the earlier text in a short record.

The most `NAMED_IN_ADVANCE` could support is: *the surroundings of these commands often lead to the neighbourhood where known text begins*.

## Is the selection sound?

**Worth keeping:** shortlists are saved before looking ahead, the motivating families are left out, related copies count once, the hamza is checked in the original spelling, and "not found" is not treated as "lost".

**Problems, most serious first:**

| Problem | Why it matters |
|---|---|
| T3 repeats T1 | A hit needs known text *and* a named place. Suppose known text follows 30% of commands and 5% of controls, and any shortlist covers half the possible starts. T3 then compares 15% with 2.5%, although the shortlist knows nothing |
| Two hits can decide it | With eight controls each and no control hits, two hits give p = (1/9)² = .012, below .0167. If at most four commands have known text, the answer is `NAMED_IN_ADVANCE`, however many commands had none |
| T2 is ignored | `answer` uses only T1 and T3 (`repeat.py:1018`). "Again" could do no better than plain "read" and still pass |
| Controls differ in depth | A control may have only 100 earlier words while its command has thousands (`repeat.py:519`). More earlier text means more chances of a match. If commands tend to come late, this favours them |
| Controls are not clause endings | New material often begins at a break. Ordinary places inside a paragraph do not test this |
| Resumed quotations are removed | If a source continues from what precedes the command to what follows, it is `PARALLEL` and not counted (`repeat.py:881`). "Continue from there" would look the same. The motivating example could be lost this way |
| Units can chain together | Any shared run of eight words joins two commands, even a stock formula (`repeat.py:480`). One development member moves the whole chain out of the holdout |
| Authors are pooled | Commands by ‘Abdu’l-Bahá count in T1 and T3, and no result is given by author |
| The known-example check is weak | `reuse_found` accepts any 12 matched words later in both works, formulas included (`repeat.py:1122`). It should require reuse soon after the command |

One reported result in `map.md` bears on the rare-word route. Series 263 found extra shared vocabulary near quotation edges in seven of ten panels. A hit by that route may therefore reflect a quotation edge, with or without a command. I have not checked that study.

## Specific errors to expect

The Arabic and Persian examples are mine unless marked. They show what the rules would do, not what the corpus contains.

**Selected wrongly**

| Form | Actual sense |
|---|---|
| ثانياً after أولاً | "Secondly" in a list, taken as "again" |
| تارة أخرى | Part of Qur’án 20:55, "bring you forth another time" (from memory) |
| كرّتين | "Look again twice", Qur’án 67:4 (from memory) |
| أقرأ | "I read". Its search spelling, اقرا, is the same as "read!", and `repeat.py` does not check the original for this form |
| لم تغن الآيات | "The signs did not avail", taken as "chant". Compare فما تغن in Qur’án 54:5 (from memory) |
| قرأتُ … كن | Arabic "I read … be", taken as Persian "do a reading" |
| بخوان | Also "call" (مرا بخوان) or "to the table of" (بخوان نعمت) |
| "Again" 7 to 14 words away | May belong to another clause |

Some of these become `plain` commands, so they distort T2's comparison group.

**Missed or misfiled**

| Form | What happens |
|---|---|
| تلاوت فرمایند, قرائت نمایند, تلاوت شود | Polite Persian requests. The helping verbs are not listed |
| أعد القراءة, أعد قراءتها, أعد تلاوته | Only the forms without article or pronoun are listed |
| مرة بعد أخرى, أيضاً, از نو, از اول | "Time after time", "also/again", "anew", "from the start" are not listed |
| تسع عشرة مرة, نود و پنج مرتبه | Counted repetition goes into `plain`, the comparison group |
| سورة … or لوح … with a title | The command is found but its title is not used |
| Very popular passages | Wording in more than 12 other families is a formula. Yet these may be what readers are most often told to repeat |
| A command and its text repeated together | Treated as a copy and excluded |
| The same text in two works | Only one is the target. Ties go to file order, so naming the other counts as a miss |

## What I would change

1. **Ask three questions separately.** Is this a command to read again? Where does the passage start? Where does it stop?
2. **Settle the selection first.** Two readers judge all development candidates, or a fixed random 200, seeing only the words up to the command. They also read a random sample of paragraphs with no candidate, to estimate misses. Require 90% agreement that selected items are commands. Then freeze the lists.
3. **Use the command.** Record its noun, number, pointing word, title, count and any "from … to …". Add title lookup only from a list prepared beforehand.
4. **Predict an interval.** Give one start and one stop. Score each within five words, and report 40 words only as a looser measure. Allow "no stop indicated".
5. **Test naming only where known text follows.** Compare each hit with the share of possible starts the shortlist already covers. Accept any work containing the same passage.
6. **Use closer controls.** Match depth, clause ending and author. Include other commands such as "look" and "give thanks". Require an advantage over plain "read" before saying anything about "again".
7. **Set a real minimum.** I suggest at least 20 commands with known text and at least half named, for each author.
8. **Report `PARALLEL` in two groups:** shared throughout the preceding text (probably a copy) and shared only just before the command (possibly a resumed quotation).

## New predictions

These do not use the T1–T3 counts. They were written without seeing the data.

| Prediction | Supports it | Counts against it |
|---|---|---|
| **1. Starts gather at the command** | Exact reuse begins 0–2 words after it | Starts spread evenly over 0–40 words, which would put about 7% there |
| **2. A passage has an edge of its own** | Two other works begin and stop at the same word | They share a start but stop in different places |
| **3. The command introduces something** | Opening words such as قوله, قل or بسم follow within six words more often than after plain "read" or "look" | No difference |
| **4. The command limits something** | A closing expression follows within 100 words more often than after those commands | No difference. The reader then has no explicit stop from this source |
| **5. The command adds information** | Readers mark the passage better with the command than with it blanked out or exchanged for another | Equal results. The context did the work |
| **6. The noun gives a size** | Readers' marked passages are shorter for "verse" than "verses", and shorter for "verses" than "tablet" | No order, or readers cannot agree on an end |

Predictions 1 and 2 concern the shared text. Success would show a real edge, but not that the command supplied it. **Prediction 5 is the direct test of your question.** Use two readers, shuffled items and separate marks for start and stop. My expectation is that they will agree on starts more often than stops.

For BH00653 ¶11, look at the 400 words before the command. Sharing nearly all of them with BH00223 suggests parallel texts. Sharing only the last stretch fits a quotation that resumes. Neither shows which work came first.

## The cross-check

`python3 -B compare.py RAW OUT` writes to `OUT/compare-dev`. It does not import `repeat.py` or repeat its tests.

| File | Contents |
|---|---|
| `summary.json` | Counts, predictions 3 and 4, counts for 1 and 2, and how much earlier text the same-record places cover by position alone |
| `commands.csv` | Every "again" and counted command, its distance from the verb, and any doubt from the first table |
| `missed.csv` | Possible commands from the second table |
| `reuse.csv` | Exact runs of 12 or more words, their edges in both texts, whether agreement resumes, and `before_shared` |
| `known.csv` | Exact runs of eight or more words between the BH00653 and BH00223 families |

Read `selfcheck_failures` and `input` first. Then read the known paragraph, `commands.csv` and `missed.csv` before the counts. IDs have the same form as in `repeat.py`, so the lists can be compared.

- **The holdout stays closed.** Text after a command is examined only in splits 0–2 and the known example. Changing `PART` to `holdout` opens it, so do that once, after the lists are final.
- **The development p-values are exploratory.** There are four, so I would use .0125 for each in the final run.
- **Matching is exact.** One variant word ends a run. `clean_stop` is false if the texts agree again shortly afterwards. A true value still does not prove an intended ending.
- **Popular wording is kept,** so `reuse.csv` will contain formulas. `other_families` helps identify them.
- **The doubt labels are prompts for a reader.** For example, some typists write أقرأ for the command. Doubtful and distant cases stay in the lists but are left out of the counts for predictions 1 to 4.
- It does not test titles, paraphrase, translation or predictions 5 and 6.
