# Notes on preparing the "who acts on whom" test

**Status:** script written, never run. No data were available here, so there are no counts, items or results, and I cannot say how many passages will qualify.

The plan can be implemented only in part by a program. Seven of its eight rules for accepting a sentence need someone who can read the Persian: what the verb is, who does it, whether a noun names a person, whether the exchanged sentence makes sense. `study.py` therefore works in two runs, with people in between.

## The two runs

**First run.** `study.py` lists every standalone را in the Persian-labelled records of the Báb and Bahá'u'lláh, orders them by the planned hash and examines the first 1,500. Each gets one outcome:

| Machine outcome | Meaning |
|---|---|
| rejected | No twelve-word card could satisfy rule 4: nothing before را, too few words left in the paragraph, or a second را in every possible card |
| proposed | A short word list found a doer, an object, a listed adverb between them and a verb |
| unresolved | The program could not tell. This is **not** a rejection |

Up to 40 proposals, one per family, become draft packets. They show what the cards look like. **They are not accepted items and should not go to the AI readers.**

**People.** A Persian reader fills in `private/screen.tsv`:

1. Write `accept` or a rejection reason in `decision`, working down the list.
2. For `accept`, fill all seven position columns, using the numbers in `numbered_words`. Positions already there are machine guesses.
3. Save the file as `RAW/role-marks.tsv`.

**Second run, new OUT.** Only marked passages are used. The script applies the family rule, stops at 40, and cuts to 40, 35 or 30 as planned. Below 30 it writes no packets and reports that the test was not feasible. Two other Persian readers then answer all five packets. If either misses a card, change that item's decision to a reason and run again.

## Files in OUT

| File | Contents | Who may see it |
|---|---|---|
| `summary.json` | Coverage, checks with expected and observed values, file hashes | Investigators |
| `coordinates.tsv` | Position and outcome of all examined occurrences, no text | Investigators |
| `packets-draft/` or `packets/` | Five shuffled packets in the original script | Readers |
| `after-reading/recall.md` | Original cards for the later recall session | Readers, only after the main reading |
| `withheld/continuation.tsv` | The next three words, and up to twelve more | Nobody until recall is finished |
| `private/key.json` | Sources, roles, forms and answers | Key holder |
| `private/screen.tsv` | Worksheet, first run only | The screener, who cannot also be one of the two checkers |

Each packet holds every item once. Across the five packets an item appears in all five forms, so the controls are the same twelve words: the author's order, the other order with the same roles, two forms with exchanged roles, and one with را misplaced. The altered forms are not the author's words and must not be quoted as such.

## Decisions the plan left open

- **Hash.** "Record" is the pin and "word" is the position of را, counted from 1.
- **Item numbers** start at 1, in hash order.
- **Conjunctions.** Machine proposals start the card after an opening و or similar word. In form 5, و followed by را could be read as the old pronoun ورا, "him". I suggest the screener do the same.
- **Marked action.** For compound verbs the card shows the noun as well as نمود, فرمود and the like. The verb alone would not say what was done.
- **Recurrence** is counted across all records, including Arabic and 'Abdu'l-Bahá, using simplified spelling. The four words must contain the whole verb or a whole phrase.
- **Distance** counts every word between the first phrase and the verb, including را. "Near" and "far" are as planned; five or six words is "middle".
- **Recall** leaves out items with fewer than three words remaining in the paragraph. They stay in the main test.

## Deviations

1. **Earlier cards are not excluded unless you supply the list.** It is not in this folder. Put it in `RAW/used-paragraphs.tsv` as pin, tab, paragraph. Until then the check fails.
2. **The minimum stays at 30.** You can support 24 to 40 passages, but the plan calls fewer than 30 not feasible. The range of 24 to 40 is checked only for the draft.
3. **The reader prompt has small changes.** The answer choices are on each card, and a line asks for one answer per line.
4. **Not prepared:** scores from the old program, whose data are not here, and the comparison with series 39, 183, 223 and 277, because `map.md` is not here.

## Problems to watch

- **Draft proposals are a biased sample.** They favour clauses containing words such as نیز or الیوم, ordinary verbs and short phrases. A low draft count could reflect the word lists, the rules or the texts. `machine_reason_whole_list` helps separate these, but only the marked run measures eligibility.
- **Proposals can be wrong.** Unwritten ezafe hides where a phrase ends, the clause start is inferred from sentence stops and a verb list, and the name list is short. The program does not check that both nouns take the same verb form.
- **Hidden را is missed.** Forms such as مرا are not standalone and are not counted.
- **Language labels are approximate.** Persian passages labelled Arabic or unlabelled are left out, as the plan requires.
- **The two-person check is not recorded in OUT.** Keep both sets of answers separately.
- **Structural checks are not language checks.** They can show that a card has the right words in the planned order. They cannot show that it reads as Persian.

## Before relying on the output

Look at `failed_checks` in `summary.json`. The first check runs the plan's composed host-and-guest sentence through the program and compares all five forms. If that fails, ignore the packets. Mismatched word counts between the input files are reported but do not stop the run.

I recomputed the plan's pass marks by hand and they agree with its table. The script recomputes them exactly.

`format.csv` was mentioned but is not in the folder, so I followed the column names in the request. `forms-index.tsv` is not used. `records.tsv` is used only to compare word counts.

## What this can show

If the test is completed, it measures whether a reader recovers marked roles in continuous Persian. Applying that to paths that join distant words would be an analogy, not evidence. It says nothing about Arabic, and it does not change any earlier count.
