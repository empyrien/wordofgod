# Does "read these verses again" tell us which verses?

**No answer yet.** The rules and `repeat.py` are written, but nothing has been run. RAW and `format.csv` were not in this folder, so the input layout follows the written description. There are no findings about the texts here.

## Question

When a passage tells the reader to recite verses again, can we name the verses from the words up to and including the command, before looking at what comes next?

This involves two claims, and the first can hold without the second:

1. Text we already have elsewhere follows the command.
2. The command and the words before it say **which** text.

**What is known.** I was told that BH00653 ¶11 has such a command, and that there is literal reuse involving BH00223 from ¶16 on. I have not seen either passage, the exact words, or which work reuses the other. This example suggested the question, so both catalogue families are left out of every test and reported separately.

**What is only analogy.** A modern cross-reference points to one place. A command to recite again may simply mean the verses just read, or encourage devotion in general.

## Method

An invented example:

> … *the river remembers the rain* … Recite these verses again ‖ *the river remembers the rain, and the reeds* …

Everything left of ‖ may be used to name a place. Everything to the right is opened later.

1. **Find commands** with fixed Arabic and Persian word lists.
2. **Name places.** For each command, write a shortlist of up to 13 places using only the words before ‖. All shortlists are saved to `predictions.csv` before any following text is examined.
3. **Look onwards.** Search the whole collection for the words after ‖. This search does not use the shortlist.
4. **Compare.** A place counts as named if the shared text starts within 40 words of it.

The shortlist always has the same sources:

| Source | Places |
|---|---|
| Wording just before the command that also occurs elsewhere | Start and end of the three longest matches |
| The same record | Start of this paragraph, the two before it and the record, and the point after the last "say" or "he said" |
| Rare words before the command | The two best windows in other works |

### Kinds of command

| Kind | Meaning |
|---|---|
| `again` | A command to read or repeat, a word for verses, tablet or similar, and "again", "once more" or a verb meaning "repeat" |
| `often` | The same with "every day", "morning and evening", "repeatedly". This is habitual repetition |
| `plain` | A command to read, with neither |
| `loose` | "Again" with "you may read", "let them read", or no object. Described only |

اقرء ("read") and أقرّ ("acknowledge") look alike once marks are removed. The original spelling must show a hamza after the rāʾ, and rejected cases are counted.

### What follows

| Label | Rule | What it means |
|---|---|---|
| `LITERAL_HERE` | 12 or more matched words, starting within 40 words, from earlier in the same record | Known material |
| `LITERAL_ELSEWHERE` | The same, from another family | Known material. Which came first is not shown |
| `PARALLEL` | The other text already runs on from what precedes the command to what follows it | Probably two copies, one lacking the command. Not counted as a reference |
| `GENERIC` | At least half of the next 30 words are formulas found in more than 12 other families or at more than 60 places | Generic wording |
| `NEAR` | No literal match, but more rare words in the same order than in 99% of the development comparison places | Possible paraphrase, for a reader to judge |
| `NO_TEXT` | Fewer than 12 words follow in the record | Nothing to compare |
| `NOT_FOUND` | None of these | Not found by this method. **This does not mean lost** |

`NEAR` is never assigned if there are fewer than 100 development places to set its limit. A match may skip up to two words at a time if three then agree. A source that contains the command as well is a copy of the passage and is not counted. Wording found more than three times in one record is treated as a refrain.

## Boundaries

Matches ignore paragraph breaks, so a printed division cannot cut one short. For both works, the tables give the paragraph and word at each end, the breaks crossed, and the number of words **beyond the first unit**. They also show:

- whether the text starts in the command's own paragraph or a later one (`starts_in_unit`)
- whether one record ends while the other continues (`source_ends_first`, `host_ends_first`)
- where the wording goes next, if another match takes over (`then_pin` and the columns after it)

If a command stands at the end of a record, `next_record` names the next one in the file. That is a lead only.

## Tests

Each uses a threshold of .05/3. The decision comes from splits 3 and 4 only.

| Test | Question | Compared with |
|---|---|---|
| T1 | Does known text follow? | Up to 8 similar places for each command |
| T2 | More than after an ordinary command to read? | `plain` commands of the same author and language |
| T3 | Was the place named beforehand? | The same 8 places, each with its own shortlist |

**Comparison places** match on author, language, position in the paragraph and text available on each side. Persian means two or more common Persian words among the last 20, because the `lang` label is approximate. Up to half come from the same record and the rest from records of similar length. T1 and T3 are exact: they ask how often the command would do this well if it were any member of its own set.

**Independent units.** Commands in the same family, or sharing eight consecutive words, count once. If any member is in splits 0–2, the whole group is development material.

**Invented cases.** Six types, 40 each, show what the search can recover: exact text, 15% and 35% of words edited, shuffled pieces, text quoted before the command, and text only hinted at by scattered words.

**Second search.** Rare word stems are used to find the following text again by a different route. `second_search_agrees` reports whether both reach the same place.

## Reading the result

Check `summary.json` first:

1. `usable` is true. `records_where_written_forms_do_not_line_up` should be near zero, because the hamza check needs the written forms.
2. `invented_cases`: exact text is nearly always found at the right place, and shuffled text rarely called literal. If not, stop there.
3. `known_example`: `command_found` and `reuse_found` are both true. If not, `known/example.json` lists every listed word in ¶11. A change to the word lists after seeing this is a new version of the study.

Then settle any concerns about the word lists using `dev/`, and only then open `holdout/tests.json`.

| `answer` | What may be said |
|---|---|
| `NO_DATA` | Fewer than 8 independent commands. The census can still be read case by case |
| `NOT_SHOWN` | No reliable advantage under these rules |
| `KNOWN_TEXT_FOLLOWS_BUT_IS_NOT_NAMED` | Such commands introduce known text, but do not identify it beforehand |
| `BETTER_THAN_CONTROLS_BUT_NOT_PRECISE` | The place is named more often than chance, but for fewer than half of the known texts |
| `NAMED_IN_ADVANCE` | The shortlist usually contains the place. Check `named_by_route` before saying how |

`NAMED_IN_ADVANCE` still means one of up to 13 places. If the hits come mostly from `this_paragraph` or `paragraph_before`, the command means "what you have just read". That is a real reference, but an ordinary one. `described_only` holds variants without a role in the decision.

**Readers.** `reading-before.tsv` mixes commands with comparison places and stops at ‖. Two readers should each say whether it is an instruction to recite again, and which verses are meant, before opening `reading-after.tsv`. The key comes last.

## Limits

- The word lists are my own and untested. An unlisted expression is missed. Some listed forms can also be past tense, and "again" may belong to a nearby clause.
- The command is taken to end at its last listed word, up to 14 words after the verb. If the quotation has already begun, a few of its words count as "before". `T3_command_ends_within_6_words` checks this.
- Whether a five-word run is rare is judged from the whole collection, which includes the text after the command. No following words or places are used in the shortlist.
- Scripture, traditions and lost works are outside the collection. A quotation from them will usually be `NOT_FOUND`.
- Shared text under 12 words, translation between Arabic and Persian, and very popular texts are missed.
- Only earlier text in the same record is known to be earlier. Between works, a match gives no direction.
- The holdout is sealed only by the reader's restraint, because one run writes everything. `predictions.csv` and `summary.json` also cover both parts.

## Running it

`python3 -B repeat.py RAW OUT`

It stops if OUT already holds results. Time and memory have not been measured.

| File | Contents |
|---|---|
| `summary.json` | Checks, counts, invented cases, settings, input hashes |
| `predictions.csv` | Every shortlist, saved before the following text is examined |
| `known/example.json`, `known/shared.csv` | The known example, and all shared runs of five or more words between the two works |
| `dev/`, `holdout/` | `tests.json`, `commands.csv`, `controls.csv`, `runs.csv` and the reading packets. `known/` has the same tables without tests or controls |

`commands.csv` lists every `again` and `loose` command, copies included, and a sample (one command within any 15 words, the most explicit first) of up to 300 each of `often` and `plain`. Paragraphs and words count from 1. A word in [brackets] is the search spelling, used where the written row did not line up.
