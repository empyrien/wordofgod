# Reading 23 passages when 24 were planned

**Yes, the 23 passages can be read as they stand. The locked trial stays on record as not completed.** The sign test in [test.md](test.md) depends on how many passages differ, not on how many were drawn, so none of its lines has to move. What changes is a small loss of balance, described below. This is a separate, exploratory calibration of how readers rate language.

This page was written knowing only the count, 23 of 24. Its author has seen no passage, card, cell count or rating, and could not run `unbalanced.py`. Keep this page from the readers.

## What stays as it was

* **The 24-passage trial:** planned 24, found 23, no cards, no readers, no result. Nothing learned here completes it.
* **The choices:** the same 23 passages and placebo endings, with the same settings, salt and order of drawing. The empty place is not filled, and no passage is dropped to even things out.
* **The reading:** the same cards, instructions, four readers in two panels, and definition of a pass.
* **The lines:** every threshold in test.md, including those stated out of 24 or 12.

The locked program did not save a list of its 23 passages. `unbalanced.py` therefore repeats the selection with the functions in `method.py` and requires the same counts in all twelve cells. That the passages are the same rests on the same code, salt and input files. The counts alone would not prove it.

## Balance

A cell holds at most two passages. A total of 23 therefore means eleven full cells and one with a single passage. `audit.json` will name the short cell.

| | Planned 24 | These 23 |
|---|---|---|
| Written and placebo card for every passage | yes | yes |
| Panel 1 | 12 written, 12 placebo | 12 written, 11 placebo |
| Panel 2 | 12 written, 12 placebo | 11 written, 12 placebo |
| Rare and familiar passages | 12 and 12 | 12 and 11, in one order or the other |
| Splits 1 and 3 | 12 and 12 | 12 and 11, in one order or the other |
| Three author and language groups | 8, 8, 8 | 8, 8, 7, in some order |
| Inside the short cell | each panel sees one card of each kind | panel 1 sees only the written card, panel 2 only the placebo |

**The main comparison keeps its matching.** Each written card is compared with the placebo made for the same passage, and all 23 pairs are whole.

**The panels are uneven by one passage.** Suppose endings made no difference and one panel were simply more lenient, accepting passages at random. The chance of reaching the line in favor of written cards would be at most 0.9%, against 0.7% with 24. Both are below the 2.5% the test allows in that direction.

**Panels follow the original places.** `method.py` assigns panels by running number (`method.py:446`). With a gap, every passage after it would switch panels. `unbalanced.py` keeps the numbers 1 to 24 and leaves one unused.

## What the result is conditional on

1. **The count, not the ratings.** The decision to go on was made after seeing 23. That number came from the texts and a fixed hash, before any reader was involved, so it cannot favor either kind of card.
2. **Passages that could be matched.** The place is empty because no second passage in that cell, from an unused family, met every condition. It is not a random loss. The 23 describe matchable prose, as the 24 would have, with less from that cell.
3. **The order of filling.** Rare cells are filled before familiar ones, and a family is used once. If the short cell is familiar, a rare passage may have taken the family it needed. `audit.json` shows this in counts. Another order might reach 24, but it would be a different set of choices.
4. **Passages that differ.** The test sets aside passages where both cards pass or both fail. It speaks only about the rest.

## Primary estimand, fixed before reading

> Take the 23 passages, each counted once. Among those where exactly one of the two cards passes, in what share is it the written card?

The comparison value is one half. The test is the original two-sided sign test at 5%, with the original lines. It is the only test.

| Passages that differ | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Must favor written (original) | 6 | 7 | 8 | 8 | 9 | 10 | 10 | 11 | 12 |
| Would stand if a 24th went the other way | none | none | 8 | 9 | 10 | 10 | 11 | 12 | 12 |

| Passages that differ | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Must favor written (original) | 12 | 13 | 13 | 14 | 15 | 15 | 16 | 17 | 17 |
| Would stand if a 24th went the other way | 13 | 13 | 14 | 15 | 15 | 16 | 17 | 17 | 18 |

The first line decides. The second is reported beside it as a description. A near miss remains a miss, whatever a 24th passage might have added.

Counting each passage once gives the short cell half the weight of any other. Its one passage is not counted twice to make up for this.

Beside the test, report written passes minus placebo passes, out of 23, and the descriptive tables listed in test.md. Give no further p-values.

## Lines stated out of 24 or 12

No passage stands behind the empty place, so nothing is estimated for it. To keep these lines without rescaling them, count the place once as a pass and once as a failure. If the two answers disagree, the line is undecided.

| Line in test.md | With 23 |
|---|---|
| Fewer than 12 of 24 written cards pass: the test misses too much real prose | 10 or fewer: applies. 11: undecided. 12 or more: does not apply |
| A gap of fewer than five passes between rare and familiar is unresolved | Add 0, then 1, to the passes in the smaller tier. The gap must be at least five both times |
| 0 passes in 24 leaves an upper 95% limit of 14% | 0 in 23 leaves 15% |

Show the actual counts, out of 11, 12 or 23, next to these.

## When the 23 cannot be analyzed

| Situation | What to report |
|---|---|
| The rerun does not give eleven cells of two and one of one | Cannot be analyzed under this design. The script writes no cards and gives the reason |
| The repeated selection or the recount of matching conditions disagrees | The same |
| A reader does not finish | The primary comparison cannot be analyzed. Do not bring in a replacement who knows any answers |
| Fewer than six passages differ | The primary test cannot succeed. Give the counts and offer no substitute test |
| Any question about one cell, including the short one | Cannot be analyzed. One or two passages are too few, and in the short cell the kind of card cannot be separated from the panel |

The rule for a reader who does not finish is new, because test.md has none.

## Use of the results

The ratings describe these readers on these passages. They may not be used to choose passages, a 24th item, settings, readers, a reading rule or a candidate text. The paragraph in test.md about mixing in a new passage does not apply here.

If the line is reached, say: "In an exploratory calibration of 23 passages, the written card was favored in *w* of the *m* that differed, which reaches the original line. The planned trial of 24 was not completed." If it is not reached, say so in the same form. Confirmation would need a new draw, fixed in advance, with new readers.

**Evidence:** the counts in the collection, and what four readers enter on 46 cards.

**Analogy:** any step from these cards to other prose, to other readers, or to words selected by a rule. A placebo is an assembly that neither author wrote, so never quote a card as scripture.

## Order of work

1. Keep the `report.json` of the failed run. Save a dated copy of this page.
2. Run `python3 -B unbalanced.py RAW OUT`. It carries out the locked selection twice, so expect it to take longer than `method.py` did.
3. Compare `OUT/locked-24/report.json` with the saved report. With the same inputs and code they should be identical. If they are not, stop.
4. Read `status`, `short_cell`, `card_counts` and `balance_of_ending_words` in `audit.json`. Note any visible difference in marks or word length as a possible clue. Do not change the design in response.
5. Continue from step 3 of "Before reading" in test.md, with 23 written passages and 46 cards.

| Output | For |
|---|---|
| `locked-24/report.json` | The unfinished trial, written by `method.py` itself |
| `audit.json` | Custodian only. Status, file digests, short cell, balance and the lines above |
| `KEY.tsv` | Custodian only. `passage` is the original place, 1 to 24, with one missing |
| `reader-1-openings.txt` … `reader-4-endings.txt` | The four readers, eight files |
