# When an author says "let us return", where does the reading resume?

**No answer yet.** The rules and `turns.py` are written, but nothing has been run. RAW and `format.csv` were not in this folder, so the input layout follows the written description. I have not seen one occurrence of the expression in these works. There may be too few to test.

## The idea

A writer leaves a subject, says something else, and then writes "let us return to what we were saying". Taken literally, that states a reading order: **the words after the expression continue an earlier place, and the words between can be passed over.**

| Earlier matter | Digression | Expression | Next 40 words | 80 words after those |
|---|---|---|---|---|
| where the thread was left | passed over | "let us return" | **choose** the earlier place | **check** it, unseen until then |

If this holds, it gives connected passages made of two separated stretches. Every word stays whole and in order, and the author supplies the reason for joining them. The words are already published. Only the connection could be new, and it would not be a hidden text.

## Why this instruction and not the others

This table rests on general grammar. The examples are **invented**, not quoted.

| Term | What it tells the reader | Used? |
|---|---|---|
| "After it" (بعد ذلك) | The next item in a sequence, normally given on the spot | No. It leaves no gap to cross. |
| "Once again" (مرة اخرى) | Repeat an act | No. It gives the same words again, and it belongs to the recite-again study. |
| "Complete this" (اتمم ذلك) | Supply an ending | No. It does not say where the ending is. The [map](../landscape/map.md) reports that a completion phrase locates a familiar saying (148). |
| "Turn back" (ارجع), said to a reader | Go to an earlier or different text | No. It does not say that the following words continue that text. |
| **"Let us return to what we were on"** (فلنرجع الى ما كنا فيه, باصل مطلب رجوع نمائیم) | A subject was left and now resumes | **Yes.** It states a place, a break and a continuation. |

## Evidence and analogy

- **Evidence from this corpus:** none so far.
- **Reported in the map, not checked by me:** joining separated text has usually failed. No joint reading carried a thought into the next paragraph (40). Two of 21 separated additions, and two reversals, passed both joins (282). Swapping words at random is too easy a comparison (39).
- **Analogy only:** speakers who say "as I was saying" usually do go back. That is a reason to test the expression, not a result.

The map gives one takeaway per series. None of them concerns an author's stated return from a digression, but a study could exist that the map does not show.

## The rule

1. **Find the expression.** It needs a verb of returning in the "we" form, or "the discourse returned", with a destination in speech: "what we were", "what we mentioned", "the matter". The full word lists are at the top of `turns.py`.
2. **Look back.** The preceding text is cut into windows of 80 words, from 5 to 25 of them. Window 1 is nearest.
3. **Choose.** The next 40 words pick the window that shares the most uncommon words with them. Ties go to the nearest window, which counts against the theory.
4. **Check.** The 80 words after those pick a window separately. They may not use any word that the first 40 used.
5. **Success** means that the first choice is window 3 or farther, so at least 160 words are passed over, and that the check lands within one window of it.

Step 4 is the independent continuation criterion. The check cannot see the first choice, and it is free to land somewhere else.

Spelling is simplified only for comparing words. Readers receive the supplied forms. Wording repeated for five words or more does not count, so a quoted or recited passage cannot produce a success.

## Two deciding tests

| Test | Compared with | Question |
|---|---|---|
| 1 | 3 to 9 ordinary places in the same work, with the same number of windows, paragraph position and language on each side | Is success commoner after the expression? |
| 2, only if test 1 passes | Other transitions in the same work: باری, فاعلم, واعلم, ثم اعلم, القصه | Does any change of subject do as well? |

Each family counts once, and copies of a passage count once. Probabilities come from 9,999 draws in which the expression trades places with its comparisons. The threshold is .05 for each test, taken in that order. With fewer than 8 families the result is `NO_DATA`.

**Could the method see a return at all?** The script inserts 320 words from elsewhere in the same work between two adjoining stretches, in memory only, and asks whether the join is found. Success must rise by at least .20, or a negative result says nothing.

**Kept back.** Split 4 is not scored or shown. Its words affect only how common each word is taken to be. `reserved.tsv` gives the locations for a later confirmation.

## False positives

| What could look like a return | Safeguard |
|---|---|
| The whole work has one subject | Comparison places come from the same work |
| Persian resumes after an Arabic quotation | Places are matched for language, and a same-language subset is reported |
| A refrain or repeated prayer | Runs of five words or more are ignored |
| One striking word appears twice | The check may not reuse a word from the first 40 |
| "We return to God", or a journey home | The destination must be speech. Other uses are scored separately. |
| "The Purpose" (المقصود) may mean the topic or God | Classed as unclear and kept out of both tests |
| Several copies of one passage | Counted once |

## Competing readings of the expression

Published translations were not supplied, so I make no claim about how any passage has been rendered.

| Reading | What it would predict |
|---|---|
| **The subject resumes** | Both blocks land together at an earlier place |
| **Only a transition**, close to "in short" | No advantage over باری and the others |
| **A return of persons, or to God** | An error of the word lists. The map shows "return" used of a year's end (84), of a rise and return (150) and of a return to the first (161). |
| **Someone else's words** | The return may belong to a quoted speaker. Some letters are also in an amanuensis's voice (270). |
| **A summary** | The words restate the earlier matter without adding to it. The score cannot tell this from a continuation. Readers must. |

`returns.tsv` has blank columns for the sense and for a published reading. Two readers mark the sense from the original words, and only then look up a translation. Keep any disagreement. If fewer than three quarters of the scored expressions are marked "subject" by both, do not describe the result as a finding about returns.

## Reading the passages

A score can show that vocabulary returns. **Only readers can say that the sense does.**

1. `reading-1.tsv` gives two earlier stretches of 120 words, unlabelled, and the next 40 words. One stretch is the chosen place and the other is the nearest text. Ordinary places are mixed in.
2. Two readers separately choose a, b, both or neither. They name the words that make the join and give a literal reading.
3. Only then do they open `reading-2.tsv`, with the following 80 words, and say whether the choice still holds.
4. `reading-key.tsv` is opened last.

A passage reads on if both readers choose the earlier stretch or both stretches, name the same connection, and still hold to it after step 3. Report this for the ordinary items too. If they do as well, no passage may be claimed. Anyone who has seen `returns.tsv` should not judge these items.

## Results

| `answer` | What may be said |
|---|---|
| `DO_NOT_USE` | A built-in check failed or a row could not be read. Correct that first. |
| `NO_DATA` | Too few independent examples |
| `TOO_WEAK_TO_SAY` | No advantage was seen, and the method was not shown able to find one |
| `NOT_SHOWN` | No reliable advantage, although planted joins were found |
| `RETURN_FOUND` | The words after the expression lead back to one earlier place. Other transitions may do the same, or were too few to compare. |
| `RETURN_FOUND_AND_SPECIFIC` | They also do so more often than after other transitions |

Even the last result describes composition. It would not show a second text, an intended code or new guidance.

## Limits

- The word lists are narrow and come from general grammar. "We have strayed from the subject", "I return" and unmarked returns are missed.
- Words with an attached "and" or "the" count as different words, which weakens the matching.
- The earlier place is found to within about 80 words, not to the exact clause.
- Expressions in the first 400 words, or within 120 words of the end, cannot be scored. Short letters are mostly excluded.
- باری may itself introduce a return, which makes the second test harder to pass.
- A word such as باری just before the expression may give an item away to a reader.
- Inserted prose is only a stand-in. A real digression may share more vocabulary with its surroundings.

## Running it

`python3 -B turns.py RAW OUT`

The script has not been executed. Time and memory have not been measured. It will not overwrite its own earlier output.

| File | Contents |
|---|---|
| `turns.json` | Start here: `usable`, `length_check`, `counts` and `sensitivity`, then the two tests. No source words. |
| `places.tsv` | Every scored place with its two choices. No source words. |
| `reserved.tsv` | Locations kept back |
| `returns.tsv` | Each expression in context, for judging its sense |
| `reading-1.tsv`, `reading-2.tsv`, `reading-key.tsv` | The packet for readers and its key |

`length_check` compares record lengths across the three files. Differences should be explained before any location is cited. `forms-index.tsv` is not used. Results under `described_only` have no probabilities and cannot rescue a failed test.
