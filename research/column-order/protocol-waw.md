# Are the names at XII.5 and XII.6 out of order, or only the و?

Written before any run of `study.py`. Nothing here reports a result from the full texts.

The folder already had a `protocol.md` for a different study, on ان and انه at gates 3 and 11. It is unchanged. It also refers to a `study.py`, which was not in the folder. **The present `study.py` belongs to this page.**

## What the supplied files establish

| Point | Evidence |
|---|---|
| Nineteen rows of the Summary (BB00016) have a detached و after من احد | `rows.csv`. Gate 6 in eighteen groups, gate 5 in group XII (¶271). ¶272 has none. |
| Group XII has not slipped as a whole | `rows.csv`. ان without انه is still at XII.3 and XII.11, as in every group. Any change is local, between those rows. |
| Names in the longer work (BB00003) broadly follow the Summary | [README](README.md). 119 of 176 headings have the same name at the same number. |
| One name in XI is known to agree | XI.13, امدد. It is among the ten forecasts in [key.md](key.md) that README reports as confirmed. |

Three things are **not** established here:

- **The reading ولا.** No supplied note gives the word after the detached و. The script tests whether it is لا and whether other rows have ولا in the same place.
- **Coverage of XII and XIII.** The 176 headings give 175 addresses out of 361, so more than half have no heading. The notes cite XI.8 and XI.13 but nothing in XII or XIII. The decisive comparison may not exist.
- **An earlier table of names.** `rows.csv` has flags and no names. `key.json`, Browne's list and `format.csv` are not in the folder.

## Two separate questions

**Is the و only a space?** One equivalence is fixed: a و standing alone is joined to the next word. It applies to every row and every comparison text. No other spelling is changed for this test. A row is *space only* if both conditions hold:

1. another row has the joined form between the same two neighboring words;
2. after joining, its recurring words from من احد onward match a row that had no detached و.

Otherwise it is *unresolved*. All 19 are tested. They probably repeat one feature of a reused frame, so 19 successes would be close to one observation, with XII as a second.

**Are the names out of order?** Joining a و cannot answer this. It needs the names in the longer work.

## Three kinds of evidence, kept apart

| Kind | Rule |
|---|---|
| Heading | A short paragraph in BB00003 with two numbers from 1 to 19, in digits or words. If digits do not say which is the unit, their running order decides. Names are never used to read a label. |
| Body | The first بسم الله A A after the heading and before the next one. Remove the article and compare with the Summary's name at that number. |
| Quotation | قل الله X فوق anywhere outside the Summary, for up to 55 words. Counted separately for BB00003, and once per unrelated catalogue family elsewhere. |

Spelling is compared without vowel marks and with forms of alif, yāʾ and kāf merged. A difference only in hamza is reported separately.

## Reading group XII

| Names under labels XII.5 and XII.6 | Conclusion |
|---|---|
| Both match the Summary | The names are in place. Only the و is a row early. |
| Each matches the other Summary row | The two lists disagree on the order. The و moved with its row in one of them. This does not say which list is older. |
| One missing, different, or ambiguous | Undetermined |
| Neither has a heading | Undetermined. **Missing text is not evidence of agreement.** |

A single reversed name is insufficient, because a one-gate slip gives the same sign. Every neighboring pair in XI, XII and XIII is checked in the same way, and all units supply the background rate.

The recurring words of rows 5 and 6 are compared with the usual rows 5 and 6 in the other groups. If those differ only by the و, the wording cannot distinguish exchanged rows from a moved و.

The order in which the two names occur in other works is also reported. It is a lead, because those works may not be lists.

## Missing or ambiguous material

- **Unit VI.** Its labels run one gate behind after a known gap. The script leaves them alone and reports *at another address*.
- **Repeated labels.** XVII.1 occurs twice. If names under one label differ, no name is chosen.
- **Repeated names.** The Summary has 355 distinct names in 361 rows. A name with two addresses is marked ambiguous.
- **Several names in one section.** These are counted and listed, since a heading may have been lost.
- **Unread headings.** If the word files dropped the numbers, fewer than 158 addresses will be found and no conclusion is drawn for XII. Totals are also checked against README.

## How independent is the longer work?

Only partly. Both texts come from the same inventory and share an order of names. Agreement can show a common source or a common editor. A detached و is a feature of the electronic text until a manuscript is checked.

The labels in unit VI continue counting where the names skip a gate. That suggests they were not assigned there by matching names to the Summary. This is an inference about one unit. A quoted verse may likewise have been copied from the Summary or from the same source.

## Exposure and limits

The و pattern and its exception were known before this design. So were the totals in README. The names at XII.5 and XII.6 have not been seen in either text.

The idea of a block typed once and reused is an analogy from ordinary typing. No supplied document describes how the transcription was made. Nothing here identifies the pen of the Báb, a scribe or a typist. The next useful check is an image of the Summary at XII.4–7, asking which name comes fifth and whether a gap follows the و.

## Running it

`python3 -B study.py RAW OUT`

| Output | Contents |
|---|---|
| `results.json` | Counts. Read `summary` and its `problems` first. |
| `keyed.csv` | All 361 addresses with the test of the و and the status of the name. Coordinates only. |
| `private/headings.tsv` | Headings of both works |
| `private/rows.tsv` | The 19 rows, all rows 5 and 6, and groups XI–XIII |
| `private/bodies.tsv` | Names called in the matching sections of BB00003 |
| `private/quotations.tsv` | Verses and invocations with these names elsewhere |

The script has not been executed. It begins with checks on invented examples and stops if they fail, if fewer than 355 Summary rows are read, or if no usable detached و is found. Read ¶¶271–272 in `rows.tsv` before relying on any outcome.
