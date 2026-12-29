# How many of the counted words are numbers?

An audit of the repaired procedure in `original.py`, and the plan for `validate.py`. **The script has not been run**, so this note gives no estimate of real numbers yet. Earlier files and results are unchanged.

## 1. What can be said now

1. **The repaired first design reads إليك, "to Thee", as the number one.** `norm()` turns it into الیک. `strip_al()` then removes الـ as if it were the article and leaves یک, Persian "one". واليك fails the same way. The "strict" census keeps both, because یک is not on its list.
2. **The old lookup probably missed this word, and the repair lets it in.** The saved replay shows the index writing إلى with Arabic yeh, which the old lookup could not match. That إليك is written the same way is an inference.
3. **Its frequency is unknown here.** In the saved replay, joining the letters added 9,312 matches (24,081 to 33,393). At most that many can be newly admitted cases of إليك, or 27.9% of that total. The display run's own total is not in this folder.
4. **لم يك, "was not", is also read as one.** Its verb has the same letters as Persian یک once kaf and yeh are joined.
5. **The second design avoids both**, since it drops every form worth one. It keeps other ambiguous forms (group F below). It also reads تسعة عشر, nineteen, as nine, because عشر is excluded.

No earlier file here reports points 1 or 4 for the number studies.

## 2. Where spelling and number part

The other senses below come from general knowledge of Arabic and Persian. They are reasons to look, not evidence about these texts.

| Group | Forms | Other reading | Second design |
|---|---|---|---|
| A | إليك, واليك | "to Thee" | left out |
| B | احد, احدی, واحد, واحدة, یک after a negative | "no one", "anyone"; لم يك "was not" | left out |
| C | the same forms elsewhere | single, the same, the One, a division of a book | left out |
| D | نه | Persian "no", "nor" | left out |
| E | ده, ست, سه, شش, عشر, صد, ستون, سی, الف, هزار | "give"; ألست "am I not"; صدّ "hindered"; pillar; the letter alif. وده can be Arabic "his love" | left out |
| F | خمس, سبع, تسع, عشرة, اثنین, میتین, میتان, نود, هشت, شصت, چار | a fifth; beast of prey; "has room for"; companionship; Monday; the dead; Arabic نودّ "we wish"; "let go"; thumb; remedy | **kept** |
| G | the remaining forms | none common that I know of | **kept** |

**Negatives need two labels.** In نه این و نه آن the word is not a number at all. In لا يعرفه احد it is the word "one", but it gives no quantity. The cards keep these apart, so a reader can count either way.

Group B looks for a negative within three words. ما can also mean "what", so B is a sampling group and not a verdict.

## 3. The sample

`validate.py` finds every match as `original.py` does and puts each in one group. It draws occurrences at random within groups, using SHA-256 order.

| Group | A | B | C | D | E | F | G | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cards | 2 | 4 | 9 | 5 | 10 | 4 | 6 | 40 |

* A card shows up to twelve words on each side, within one paragraph. It has no source, author, group or value. Short paragraphs stay in, because removing them would bias the estimate.
* Split 4 is counted but not shown, following the earlier protocol. Applying the rates to it is an assumption.
* If a group has too few occurrences, the shortfall is recorded and not filled.

**Reading.** Two people who read both languages answer separately from `cards.json` alone. They should not see this note, `public/` or `private/` first. Each card then has three yes/no results:

1. **Number:** the word gives a quantity, alone or within a longer number.
2. **Right value:** the whole number equals the step value. The nine of "nineteen" passes the first test and fails this one.
3. **Instruction:** see section 5.

**Estimate.** For each result, multiply a group's occurrences open to sampling by its share of yes cards. Add B to G for the first design, or F and G for the second. Group A adds nothing, since its spelling settles it. If a reader calls an A card a number, stop and review that rule.

`summary.json` already lists the estimate and exact limits for every possible number of yes cards. The limits for all six groups hold together at least 90% of the time for one result. Use the lower number of yes cards for the lower limit and the higher for the upper when readers disagree or answer "unclear".

**What 40 cards can do.** They can expose a serious fault. They cannot certify the method. In a large group, six yes cards out of six still allow a true share as low as 45%, and four out of four allow 30%. If half of group G were wrong, all six cards would miss it one time in 64.

## 4. The cases that matter most

From saved results, all under the old lookup:

| Work | First 14 steps on the first plan's own ambiguous list | Note |
|---|---:|---|
| BB00007 | 12 | The first eight are all احد, so the opening is the work's first eight words |
| BB00020 | 12 | Twelve steps of one |
| BB00002 | 11 | Eight steps of one |
| BB00003 | 11 | Ten steps of one |
| AB00002 | 8 | See below |
| BB00016 | 5 | |
| BB00008 | 4 | |

* **Leaving out those forms changes all seven paths.** The second design excludes every form on that list.
* **The seventh place is unstable.** With letters joined, BB00011 replaced AB00002, the only source by ‘Abdu’l-Bahá. Joining ه and ة as well reversed this. The display repair keeps them distinct, so check BB00011 first. Whether إليك earned it the place is not known here.
* **Eligibility grew with the repair.** Works with at least 14 matches rose from 165 to 257.

The script repeats both choices of works without each group in turn, without flagged words, and with the clearest forms only. It reports which works stay, which keep the same first steps, and which stop qualifying. These are comparisons beside the original run and do not replace it.

## 5. When does a number act as an instruction?

| Level | What the passage itself shows | What it supports |
|---:|---|---|
| 0 | The spelling is on the list | A place to look |
| 1 | In context the word is a number | Counting it as a number |
| 2 | The passage names what is counted | A quantity |
| **3** | **Someone is told to act, and the number measures that act or its object** | **An instruction, for that act only** |
| 4 | The things counted are words or letters of an identified text, with a start and a direction | An instruction to step through a text |

**Level 3 is the first level at which a number works as an instruction.** Both readers must independently copy the same verb, number and thing counted. A command that is negated, only reported, or part of a story does not count.

Both designs start at level 0 and act as if they had reached level 4. "Forty nights" is level 2. Moving from forty nights to forty words is an analogy.

`map.md` has one-line reports of explicit operations on **letters** (series 67 and 104). For words, two of 66 figures fitted the number of adjacent words (series 105), and none of 459 other cues repeated a proposed word count (series 264). These are summaries, not quotations. One level 3 card would be an example. It would not license reading other numbers the same way. No level 3 cards among 40 would not show that there are none.

## 6. Running and checking

    python3 -B validate.py RAW OUT

It needs `study.py`, `pilot.py` and `summary.json` beside it. OUT must be absent or empty. Invented phrases are tested first, and any misreading stops the run.

| Output | Contents |
|---|---|
| `public/summary.json` | Totals, groups, limits, flags, sensitivity, affected works by catalogue number |
| `public/census.tsv` | Each form by group and removed prefix, most consequential first |
| `readers/cards.json` | Questions and cards. **Quotes the source, so not for publication.** |
| `private/key.json` | Source, position, group, value, flags and weight of each card |

1. Confirm that the four input files match those `probe.py` read.
2. Compare the total with 33,393. A difference is possible, since `probe.py` ignores joiners and punctuation that `norm()` keeps. Explain it before using the estimate.
3. In `census.tsv`, start with form `yk`, prefix `Al`: that is إليك. `decisive` counts works that would fall below the threshold without that one form. `first_steps` counts its uses in the opening paths of the chosen works.
4. `other` and `one` count flagged cases. `conflict` counts those that also have a number cue. Flags are incomplete and can be wrong. If the readers contradict more than one, do not use the flag totals.

Codes: A ا, b ب, t ت, v ث, j ج, H ح, x خ, d د, r ر, z ز, s س, c ش, S ص, E ع, f ف, l ل, m م, n ن, h ه, w و, y ی, k ک, p ة, ' ء, P پ, C چ.

## 7. Limits

* The groups and flags are my judgment, and their word lists are short.
* Some real numbers are missed altogether, such as ثلثة, مأة and پانصد. The script counts a short list of these. They are outside the estimate, so it is not a total for the corpus.
* Language tags are approximate. Four flags depend on them.
* Readers may recognize a passage or its author. The cards ask.
* Related works can share wording, so occurrences are not independent evidence.
* None of this bears on hidden meaning, intent or religious authority.

**Recommendation.** Do not describe either run as following the author's own numbers until the cards are read. In any new version, stop removing الـ from یک, and evaluate compounds as whole numbers. That would be a new experiment, not a further repair of this one.
