# Does the column of changing words carry on?

**Fixed before any count or card was seen.** When this was written the folder held only
[`READING.md`](../../READING.md), [`source.md`](source.md), [`source.py`](source.py) and
[`earlier.md`](../litany-slots/protocol.md). There was no data and no output from either method.
[`cards.py`](cards.py) implements this page and has not been run.

## Question

Many Tablets repeat an opening, paragraph after paragraph, and then change. Take the first
word after the repeated opening, in order: this is the *column* (the "spine" of `source.md`).
If readers see its first six words, do the next six carry on from them, more often than the
same words do in another order?

The expected answer is no. A refrain that calls for a noun yields a list of nouns. Readers are
not told that a sentence is expected, and "list" and "no connection" are full answers.

## What is taken from the frozen script

Only its choice of words: at least 6 paragraphs, an opening shared by at least 70% of them, and
the next word from each paragraph that has the whole opening. `cards.py` repeats that rule
unchanged. Its scores play no part in choosing cards, so its outcome cannot steer this test,
and this test does not revise its outcome.

Reading the code turned up points that matter when its results arrive. None is corrected here.

| In `source.py` | Consequence |
|---|---|
| The "first word" comparison always picks the first word of the refrain. | It is one word repeated, so it can never score. The column competes with at most three other positions, not four. |
| Split 4 is scored and written into the same packet and tables as the rest. | `packets/reading.tsv`, `key.tsv`, `candidates.tsv` and the `holdout` section of `summary.json` expose the holdout. Keep them closed. |
| `key.tsv` contains the written words. | It is not a text-free result. |
| Random seeds use Python's `hash()` of strings, which changes from run to run. | Borderline p-values, and so the count of successes, may not reproduce. |
| Planted phrases drop common words and close the gap. | Some planted neighbours were never neighbours. `self_check_failed` could come from this alone. |
| The binomial sum overflows at 1,030 or more texts. | The run would stop before writing anything. |

## How it differs from the two-sided slot

| | Two-sided slot (`earlier.md`) | Column after the opening |
|---|---|---|
| What is fixed | The words on both sides | Only the words before |
| Place in the text | Anywhere, across paragraph breaks | Start of a paragraph |
| Main weakness | Both neighbours restrict the word, which favours lists | Depends on where an editor began each paragraph |
| How texts were chosen | Best language score on the opening | By hash, with no score |
| Continuation | Up to 6 words after 8 | Always 6 words after 6 |

The methods can pick the same words. For each column the key records `bounded`, the largest
number of its 12 words followed by the same next word. At 8 or more the earlier method could
have reached much of the column, so it is not independent evidence. Those columns are reported
separately. The earlier method's `coordinates.csv` can also be compared with ours by position.
There is no separate two-sided arm: within 96 cards it would be too small to decide anything.

## Cards

At most 96 cards, 48 in each of two packets. Every text gives two cards, one per packet, so
**no reader sees the same text twice**.

| Texts | One packet gets | The other gets | Cards |
|---|---|---|---:|
| 24 columns | source order | the same words rearranged | 48 |
| 12 prose passages | intact | the same words rearranged | 24 |
| 12 prose passages | intact | intact opening, then six words from another paragraph of that work | 24 |

- **Columns.** The Báb and Bahá'u'lláh, splits 0–3, 12 texts each where available. The first 12
  words of the column are used, with at least 4 different words in each six. One text per
  family. A column sharing more than 6 different words with one already accepted is skipped.
- **Rearranged.** Words move only within their own six. No two words that were neighbours in
  the source order remain neighbours in that order.
- **Prose.** Twelve consecutive words from inside one paragraph, by the same author and in the
  same catalogued language as a chosen column, from a work without a qualifying refrain. It
  starts and stops away from the paragraph's edges, so it may begin mid-sentence.
- **Balance.** Each packet has source order for half the texts of each kind.
- **Too few.** With fewer than 12 columns, no cards are made and the result is `TOO_FEW`. No
  threshold is relaxed.

## Reading

Two readers per packet, four in all, who know this register and have not seen this page, the
key, or cards from either earlier method. They work alone and do not search. Send each reader
`instructions.txt` and `part-1.tsv` from their packet. Send `part-2.tsv` once part 1 is back.

| Code | Part 1: the first six words | Part 2: the next six |
|---:|---|---|
| 0 | No connected reading | Does not follow |
| 1 | List or stock expression | Same list or kind of word only |
| 2 | Connected fragment | Joined by grammar |
| 3 | Coherent passage | Carries on the same thought |

A 2 or 3 needs a literal rendering and one named join between two words. Without both it counts
as 1. Readers also note unresolved words and any quotation they recognize. A blank counts as 0.

**A card is connected when both of its readers give 2 or 3 in both parts.**

If AI readers are used, each gets one packet in a fresh session. Their results are reported as a
separate panel, which can suggest leads but cannot settle the outcome.

## Sensitivity comes first

Score the prose before looking at any column result. The test is usable only if all three hold:

1. at least **18 of 24** intact passages are connected;
2. at most **2 of 12** rearranged passages are connected;
3. at most **2 of 12** passages with a foreign continuation are connected.

Readers who recognized only half of intact prose would pass the first condition about 1% of the
time. Readers who accepted half of the altered cards would pass the second, or the third, about
2% of the time. The third condition checks for the error that matters most here: accepting a
continuation because it is good Arabic or Persian, although it does not follow.

Intact passages recognized as a particular quotation are removed from condition 1. At least 16
must remain, and three quarters of those must be connected. If fewer than 24 texts are available,
`summary.json` gives the matching limits. If any condition fails, the result is `TOO_WEAK` and
the columns support no conclusion in either direction.

## Decision

Pair the two cards of each column. Let **b** be the columns connected only in source order and
**c** those connected only when rearranged. Columns with the same result both ways are not
counted. This is a one-sided sign test at 0.05:

| c | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| b needed | 5 | 7 | 9 | 10 | 12 |

- `ORDER_MATTERS`: b reaches the limit. Source order reads on more often than chance order. This
  is a reason to open the holdout. It does not show intent.
- `NOT_SHOWN`: it does not. If no source-order column was connected, connected columns are
  probably at most about 12% of eligible texts, or 16% if readers catch three quarters of them.

The test detects a **common** practice. Five or more of 24 texts must show it, so one
remarkable Tablet could not carry the result. Columns that begin to connect after word 12 are
also missed. Results by author, language, `bounded` or single code are descriptive and cannot
change the outcome.

## If a column does read on

A column connected only in source order is a lead, whatever the overall result. Before
calling it a reading, both readers must agree on how the words relate, not just on the topic.
Then ask three separate questions:

| Question | Check | What would count against the lead |
|---|---|---|
| **Literary dependence** | `known_run` is the longest stretch of the column found as running text in another family, by any of the three authors, in the open splits. Also check scripture, prayers and litanies with a similar order. | A run of 3 or more, or a recognized quotation, points to shared wording. It does not say who drew on whom. |
| **Editorial convention** | `skipped` counts paragraphs passed over. `inner` counts refrains inside paragraphs. If either is above 0, read again with every refrain included. Compare another edition or manuscript. | The reading depends on one editor's paragraphs. |
| **Novelty** | Ask separately whether the wording is new and whether the idea is new. | An ordinary thought in rare wording, or a familiar phrase in a new place. |

Passing all three would leave deliberate design, authorship of a second text, and religious
authority open.

## Holdout

By default `cards.py` skips split 4, and any family with a member in it, before parsing their words.
Open it only after the development result is written down, and only for `ORDER_MATTERS` or a
named lead. Run it once, with new readers and the same limits:

`python3 -B cards.py RAW OUT holdout`

## Files

`python3 -B cards.py RAW OUT` needs a new or empty OUT. To check the columns against a finished
run of the frozen script, put its `key.tsv` in RAW. Any disagreement stops the run. Otherwise
`summary.json` says `not supplied`.

| File | Contents | Afterwards |
|---|---|---|
| `packets/A/`, `packets/B/` | Instructions and the two parts, with source wording | Delete after reading |
| `keep/key.tsv` | What each card is, and the measures above | Keep; hide from readers |
| `keep/coordinates.tsv` | Tablet, paragraph and word number for every position | Keep; hide from readers |
| `keep/summary.json` | Counts, limits and checksums | Keep |

Nothing in `keep/` contains source wording. The packets can be rebuilt from RAW and compared with
their checksums. Readers' renderings may quote the text, so store codes only with the permanent
results. The catalogue is not used.
