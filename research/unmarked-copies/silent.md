# Does the prayer go on?

**Status: written, not run.** There are no results here. The script and this page were written after reading only `READING.md`, `copies.md`, `before.md` and `insertions.md`. No corpus file was available, so nothing was tuned to a case.

## The theory

An author sometimes places a complete short work, such as a prayer, inside a longer work without saying so. If the short work was one part of a longer unit the author reused, the host will carry on into the next part. The same words should then follow the same ending in a third, separate work.

This gives a rule for reading on:

> Short work S ends. Host H continues. Read on from S into H only if a third work T has **the last 8 words of S followed by the next 12 words of H**, with no break.

The claim is about *complete* works. Any two texts by one author may share a passage and then part, so the test asks whether the end of a complete work predicts a third witness better than an ordinary parting does. If it does not, finding S in H gives no special reason to read on.

**Example with letters.** S = `a b c`. H = `x x a b c d e y`. T = `z b c d e w`. The host continues with `d e`, and T has `d e` after the same ending. Reading on is supported as far as `e`. If T had only `q d e w`, then `d e` would be a movable phrase and would tell us nothing about S.

**What is different from the earlier pages.** `insertions.md` read the words that interrupt a parallel. `before.md` looked at source words left out around a quotation. `copies.md` compared copies of a quoted text. This test starts where a complete work has already ended and requires a third witness across the join. I could compare it only with those three pages and your summary of the self-quotations.

## The rule

| Step | Fixed choice |
|---|---|
| Short work | 40–600 words, not marked as an extract in the catalogue |
| Host | Same author, at least twice as long and 100 words longer |
| Complete | At least 90% of S in order, last 8 words exact. Up to 12 opening words may differ, to allow for headings |
| Inside | At least 20 host words before S and 12 after |
| Unannounced | No word such as “said”, “sent down”, “recite” or “prayer” in the 12 words before, and no “say” or “this” in the last 3 |
| Third work | Same author, at least 40 words of its own, and little else in common with H |
| Formula | Next 12 words found in more than 10 other works: set aside |
| Ordinary parting | Two longer works share 30–600 words, then differ and do not rejoin within 3 words. Same filters |

The nine exposed works, their families, and any text that is at least half made of their wording are marked `exposed` and never counted.

## Run

```sh
python3 -B silent.py --check                     # made-up words, no data
python3 -B silent.py RAW OUT                     # first pass
python3 -B silent.py RAW OUT2 OUT/summary.json   # split 4
```

The first pass drops every split 4 work, whether as short work, host or third work, and reports only how many were withheld. The third command refuses to run unless the first pass said `SUPPORT` and the script is unchanged. It then tests short works from split 4 only.

## Positive control

1. **Made-up words.** Seven cases with known answers and coordinates run before anything else. A wrong answer stops the program.
2. **Real words.** Up to 20 real short works per author are hidden in real hosts, with one word in 25 altered, and their endings are carried into a third work. At least 80% must be recovered. In a second set the third work continues differently, and there must be no joins at all.

`announcement_by_chance` shows how often the announcement filter fires at these arbitrary places. `exposed_sources_refound` shows which known works the search finds again. That is a check, not a result.

## When to stop

| Verdict | Condition | What to do |
|---|---|---|
| `CONTROL FAILED` | Under 80% recovered, or any false join | Draw no conclusion |
| `TOO FEW` | Fewer than 20 embeddings or 20 ordinary partings | Stop. The question stays open |
| `STOP` | Fewer than 5 joined cases, or less than twice the ordinary rate, or *p* > 0.01 | **Drop the theory.** Matches are ordinary reuse |
| `SUPPORT` | All conditions met | Read the cards, then open split 4 once |

Each condition must hold twice: with related cases grouped by short work, and grouped by family. The *p* value is an exact one-sided test within each author. If split 4 does not also give `SUPPORT`, the theory is not confirmed. Do not loosen a threshold to rescue a case.

## Reading the output

All locations are `paragraph:word`, counted from 1. No text is written out.

- **`summary.json`** has the verdict, counts and controls.
- **`rows.tsv`** has every embedding and the ordinary partings used for comparison.
- **`cards.tsv`** lists passages in mixed order: 20 words before the join and 40 after. Keep **`key.tsv`** from the readers.

| Result | Meaning |
|---|---|
| `joined` | A separate third work has the ending and the continuation |
| `loose` | The continuation recurs, but fewer than 8 words of the ending come with it |
| `dependent` | It recurs only in an extract, a near-copy, a linked or an exposed work |
| `formula` | Too common to be informative |
| `none` | No third work by this author has it |

**For the readers.** Two people work separately and say, for each card, whether the thought *goes on* across the mark or *something new begins*, and give a literal reading. A continuation counts as meaningful only if both say it goes on. Only the first 12 words after the mark were used to choose a case, so the rest is a fairer test of whether the sense holds.

**Two other leads, not part of the test.** `next_work` means another complete short work begins within 12 words, so the host may join two pieces. `cue` means a word of saying, reciting or revealing stands in the first 3 words after the join. Check in the text whether it really is an instruction.

## Three explanations to keep apart

- **Literary reuse.** The author, or a secretary, used the passage again. A joined case fits this. It does not show which version came first: S may be a shortened form, or the longer form may be an expansion.
- **Editing.** S may have been cut from H by an editor or cataloguer. Cases marked as extracts, or whose catalogue entries name each other, are `editorial` and not counted. An unmarked extract can still slip through, so check the printed source of every joined case.
- **Novelty.** The wording is never new, because it must already stand in two works. At most, the *connection* is new. `noted` is 1 if the catalogue already links any of the works. A 0 means only that this catalogue does not.

## Limits

- **Families.** If families were built from shared passages, S, H and T may fall into one family because of the very overlap being tested. The script therefore measures independence from the text, and separately reports `joined_third_in_other_family`. If `largest_family` is very large, expect `TOO FEW`.
- **Extracts.** I have not seen how the `Extract` column is filled in. It is ignored if it is empty throughout or marks more than half the catalogue. See `extract_column`; if it was not used, extracts are filtered only by links and overlap.
- **Announcements.** The word list is short and was written without the data. Read the 20 words before S before calling any case silent.
- **Exact wording.** One changed word near the join hides a third witness. Real matches will be missed.
- **Common sources.** Scripture or an older prayer can produce a joined case. `other_author` counts matches in the other authors, but outside sources need a separate check.
- **Coordinates.** Use only rows with `coordinates_ok` = 1.

A supported result would describe how texts were reused. It would carry no authority and would not show a hidden message.
