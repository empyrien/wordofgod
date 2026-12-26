# What holds a row together once its name is hidden?

**In a list, neighboring rows can trade places and the grammar does not notice. In a sequence, something in one row expects the next.** We test for that expectation in the Summary with 361 places and in the Báb's light prayers, after setting aside each changing name and every word that resembles it.

Written 24 December 2026, before any run. `test.py` has not been executed. These are known texts, so this measures how they work. It is not a search for a new reading.

## An invented example

> Say, the Strong is above all strength **by day**, and none escapes. **The sun** bears witness to its strength.
> Say, the Wise is above all wisdom **by night**, and none escapes. **The moon** bears witness to its wisdom.

*Strong* and *strength* already show which halves belong together. That earns no credit here. Hide them and two questions remain:

* **Within a row.** Does *by day* go with *the sun*? If so, words outside the name choose the second half.
* **Between rows.** Does the row of the sun lead to *by night*? If so, the order has support in the wording.

| Within a row | Between rows | What we would call it |
|---|---|---|
| no | no | A frame with a changing name. The wording permits any order. |
| yes | no | A set of bound pairs. Each row holds together, and the rows can move. |
| no | yes | A sequence of rows whose halves are linked only by the name. |
| yes | yes | A sequence of bound pairs. |

**Finding no link does not mean there is no order.** An alphabet, a numbered address or steady repetition can fix an order while the grammar stays silent.

## What the files already show

| Point | Source | Kind |
|---|---|---|
| The prayers follow an alphabet that was already documented. | petitions.md | Published |
| Moving the middle column out of step cut the correct letters from 107 to 70 of 112. The repeated name ties the parts of a row together. | petitions.md | Published |
| The Summary is read by taking X in قل الله X فوق at each address, and its units have month headings. | title-copies.md | Published |
| One prayer has الأمنع الأرفع and another has الأرفع الأمنع. A quotation lacks الأمنع altogether. | title-copies.md | Published |
| So a run of titles can change order or lose a member and still read as a run of titles. | The row above | My inference |
| Rows of the Summary or the prayers might be equally free to move. | None yet | Analogy, tested here |

Two details in `eligible.csv` affect the design:

1. **It lists three light prayers, not four.** Green (BB00181), Yellow (BB00212) and White (BB00254) are there. Red (BB00227) is absent and the file does not say why. The script reports the reason, and does not open Red if it is in split 4.
2. **Its intervals are not rows.** In the prayers they begin at word 7, 14 or 9 of one paragraph and run into the next, so an interval can contain two names. Yellow's two markers are also listed in the opposite order from White's. We therefore compare paragraphs, which the links in petitions.md treat as rows.

The counts 27, 27, 28 and 360 say how often two markers take turns. They are not evidence of order.

## What can be checked here

| Question | Answer available |
|---|---|
| Do recurring words outside the name go together across the two halves? | Yes, by `test.py` |
| Do recurring words favor one order of neighboring rows? | Yes, by `test.py` |
| Does a pronoun, an agreement or a rare word make the link? | Only by readers, using the cards |
| Does the name recur, or the alphabet come out? | Already published, so not counted |
| Do the manuscripts agree with this wording? | No. The relevant pages of the Summary have not been seen. |

## The rows

A row is one paragraph with both markers once each, the name marker first. Every other paragraph is skipped and counted.

| Work | Name follows | First half starts | Second half starts | Paragraphs |
|---|---|---|---|---|
| Summary, BB00016 | قل الله, and فوق comes next | at قل الله, leaving out any address before it | من احد | 47–425 |
| Green, BB00181 | و كل | at the paragraph opening | عندك ثم | 2–29 |
| Yellow, BB00212 | اذ كل | at the paragraph opening | ثم في | 2–29 |
| White, BB00254 | و كل | at the paragraph opening | ثم في | 2–29 |

The second half always runs to the end of the paragraph. All four are checked to be main records outside split 4.

**A word resembles a name if it has two of the name's letters in the same order.** We ignore ا, و and ي, and the ending ـك or ـتك on names in the prayers. This is meant to remove too much rather than too little. A name with only one remaining letter removes every word with that letter.

## The one test

1. Take neighboring paragraphs two by two: 47 and 48, 49 and 50, and so on. Each row is used once.
2. Within each two, exchange the second halves. Only words that differ between the rows can now matter.
3. Set aside every word resembling either name.
4. Score the source arrangement against the exchanged one, using **only rows already passed**. Two words support each other if they occurred together more often than their separate frequencies predict. Each must have occurred in at least two earlier rows of a work. Rows with a related name are left out.
5. Count the two as right, wrong or silent.

Comparing neighbors matters. If the wording drifts slowly through a long text, distant rows will differ in both halves for that reason alone. Neighbors mostly share the drift.

**The prayers count once.** `eligible.csv` reports that Yellow and White share at least twelve consecutive words with Green. They are read side by side, and paragraphs 2 and 3 of all three give a single result. That allows at most 14 results from the prayers and 189 from the Summary.

If the halves are interchangeable, each result that is not silent is as likely to be right as wrong. Since the scoring uses only earlier rows, the exact coin-toss probability applies. For example, 5 of 5, 10 of 12 or 11 of 14 falls below .05.

> **The outside words are said to choose the second half only if the Summary and the prayers each pass at .05.** One cannot make up for the other.

**Could the test have seen a link?** We add an invented word to each half, agreeing in about nine rows of ten, and repeat the whole test five times. If fewer than four of the five are detected, the finding for that group is "cannot tell," whatever its own score.

## The next row is measured differently

Here we keep each row whole and exchange the two rows in place. The end of the row before them, and the end of whichever comes first, must favor the source order over the reverse. The words of all three names are set aside. The same counting, threshold and invented-link check apply. This decides the "between rows" column and has no effect on the main test.

A third comparison uses the prayers alone. When two prayers have the same name in the same paragraph, does the second half carry the same outside words too? If so, the wording travels with the name, or one prayer was modeled on another. The two cannot be separated here, so this is descriptive.

The script also reports how often neighboring rows are identical outside the name. **If nearly all are, that is the main result:** the second half has no different content left to predict.

## Cards for readers

The count sees only words that recur. Readers may see grammar that it misses. Up to 36 passages are used, no more than 14 from the prayers. A passage qualifies only if both halves differ from the neighbor's outside the names. **With fewer than 24, the cards are a pilot.** No filler is added.

| Kind | First sheet | Second sheet | Purpose |
|---|---|---|---|
| outside | First half, names hidden | Its own second half or the neighbor's, names hidden | The question itself |
| name | The same, names visible | The same, names visible | Control. The shared root should make this easy. |
| next | Whole row, names hidden | Opening of the row after or the row before, names hidden | Order. Left out if there is no such row or the two openings are identical. |

On the cards, ▢ replaces every word resembling any name involved, whichever row it came from. A gap therefore does not reveal its owner.

Use three new readers for each of three decks and take the majority answer. Collect the first sheets before giving out the second. If the *name* cards fall short of the score in `summary.json`, disregard the deck results. Reader scores are reported beside the main test and cannot overturn it. Most of the passages come from one work, so their coin-toss threshold is only a guide.

## What the results would mean

| Result | Conclusion |
|---|---|
| Both groups pass | Outside words help choose the second half. Read the word pairs in `private/links.csv` before calling the link grammatical. |
| One passes | A feature of that text. No general claim. |
| Neither passes, invented links found | No regular link of this strength between recurring words. The shared name is the only tie we can document. |
| Invented links missed | The rows are too few or too uniform for this test. |
| Next row passes | The wording supports the order in that group. |
| Next row fails | The known order rests on the alphabet or the addresses as far as we can tell. |

A pass would justify one repeat, unchanged except for its markers, on a work that shares no twelve-word run with these four. It would not show a hidden text or an instruction to read one.

## Limits

* All four works are attributed to the Báb. Nothing here extends to Bahá'u'lláh. The authorship label of the Summary follows the inventory.
* The Summary shares wording with the Book of Names (BB00005), so that book is not independent confirmation.
* Words are compared as spelled, without vowels or hamzas, and without regard to their position in a half. Synonyms of a name are kept.
* An agreement governed by the form of the hidden name, such as its gender, could look like a link between outside words.
* An irregular spelling can escape the resemblance rule. Requiring two earlier rows reduces that risk.
* The markers, paragraph ranges and resemblance rule were chosen from the published reports. I have not seen the passages in this transcription.

## Run and audit

`python3 -B test.py RAW OUT`, with `study.py`, `eligible.csv` and `summary.json` in the same folder. **The runner must call `test.py`.** Calling `study.py` repeats the earlier experiment.

| Output | Contents |
|---|---|
| `summary.json` | Findings, invented-link checks, skipped paragraphs, Red's status, hashes |
| `units.csv` | The score of every two rows, with no text |
| `coordinates.csv` | Paragraph and word positions of every row, with no text |
| `cards/`, `withheld/` | Three shuffled decks and their second sheets |
| `private/` | `key.json` with the answers, `links.csv` with the words behind each score |

First check that `status` begins with "ready." The script repeats the detection for these four works and must reproduce their lines in `eligible.csv`. Then look at `rows` and `paragraphs_skipped`. If a prayer has far fewer than 28 rows, the markers do not fit it, and its silence means nothing.
