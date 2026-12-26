# Was one block of nineteen rows used nineteen times?

This is the plan for `independent_study.py`. The older `study.py` mentions a different `plan.md`, which is not in this folder.

Written 24 December 2026. **The script has not been run.** I had already seen `by_row.csv`, so this is a second route to a known pattern and not a blind test. The script does not read that file or import `diagnostic.py`.

## What the files already show

| Observation | Source |
|---|---|
| ان without انه occurs at places 3 and 11 of every group. The other 323 rows have انه. | `by_row.csv` |
| 19 rows have a detached و. In 18 groups it is at place 6. **In group XII it is at place 5 (¶271), and ¶272 has none.** | `by_row.csv` |
| Five rows lack ذا: ¶75, ¶76 and ¶353 have ذي, ¶149 and ¶200 have neither. | `by_row.csv` |
| All 38 wins in the earlier score disappear when ذا is ignored. | `counts.json` |

That table has two limits. It records whether a word occurs **anywhere** after من احد, so it does not establish a two-word ending. It also ignores hamzas and does not give the next word. If ان is followed by a noun where انه has its pronoun, the missing h is ordinary grammar and not a spelling variant.

The 38 wins are not 38 pieces of evidence. They reuse one repeated pattern and a handful of rows without ذا.

## Explanations to separate

1. **Wording.** The author wrote nineteen closings and repeated them.
2. **Copying by hand.** A scribe repeated or completed a familiar set.
3. **Editing.** Someone typed one block of nineteen, copied it and changed the names.

All three predict the h pattern. Only accidental features can favor the third. If a stray space or an unusual code point returns at the same place in every group, a reused block is the simplest account of the electronic text. The h could still have been in the manuscript of the first block.

Copying and pasting is an analogy from ordinary typing. Nothing in this folder documents how the transcription was made.

## Checks

**Rows.** Paragraph = 46 + 20 × (group − 1) + place. The script separately looks for the opening قل الله … فوق and reports any difference.

**Closing.** Take the last ان or انه in the row, with its displayed code points, next word and distance from the end. Repeat on the letters with all spaces removed. A third reading uses `records.tsv`. It comes from the same transcription, so it can only catch processing errors.

**Detached و.** Count it from من احد to the end of the row, as the claim does. Report earlier ones separately. Join each to the next word. If the joined word occurs in other rows, the difference is probably only a space. If not, و may be an added word.

**Spacing, marks and letter codes.** For each feature that varies, count the mistakes made by three guesses:

| Guess | Based on |
|---|---|
| Same place | The same place in the other 18 groups |
| Always usual | All rows of the other 18 groups, ignoring place |
| Same group | The other 18 places in the same group |

Several features can record one event. A single space can change more than one of them, so they are not independent.

**Rows out of place.** Compare each row's recurring words with every place in the other groups. If XII.5 resembles place 6 and XII.6 resembles place 5, the rows may have been exchanged. If only the و separates the two places, this cannot be decided here.

**Elsewhere in the work.** List every other ان and انه in the rows, headings and remaining paragraphs. Also report headings and rows with digits or with words such as باب and شهر. One forecast is fixed now: in any run of at least nineteen consecutive paragraphs outside the table with this closing, of the first nineteen only the third and eleventh lack h. If there is no such run, the forecast is untested.

No p-values are given. The 361 rows are not independent, and the nineteen groups may be copies of one.

## How to read the result

| Result | Reading |
|---|---|
| The next word always differs between ان and انه | The h belongs to a different clause. Grammar explains it once the clause is known. |
| Accidental features follow place | Favors a reused block. Count the h pattern **once**, not nineteen times. |
| Accidental features vary without regard to place | A reused block loses support. A repeated wording remains possible. |
| Accidental features follow group | Suggests separate typing sessions or later corrections. |
| Displayed frames are uniform | No information. Automatic cleaning would also produce this. |

**Independent predictive content.** Place can predict the closing in a withheld group without a mistake and still add nothing new, because the groups may be copies. The pattern would gain weight only from the forecast above, from another text not derived from this one, or from a witness. It gives no instruction for reading and no new words.

The input has separated words, not original line spacing. The width of a space, line ends and deleted punctuation cannot be recovered.

## What to verify in a witness

`title-copies.md` points to MKI 4491, pages 316–341. Those pages have not been examined for this work.

1. **Is the closing written out in every row?** Ask this first. If the copy abbreviates the refrain, whoever expanded it supplied the repeated endings.
2. **Is there an h after the nun?** Record the whole closing and the next word. Start with places 3, 4, 11 and 12 in groups I and XIX: ¶¶49, 50, 57, 58, 409, 410, 417, 418. Places 4 and 12 are controls. Then check all nineteen groups.
3. **Is there an extra و at place 6?** Look for a letter, not a gap. Spaces around و in handwriting are weak evidence.
4. **In group XII, which name comes fifth and which sixth?** Compare ¶¶271–272 and note where the و falls.
5. **Are there nineteen rows under each heading, in this order?** Our places come from counting paragraphs. One missing row moves all the later ones.
6. **What was the transcription made from?** Look for its source copy, an early version of the file and any note on repeated text.
7. **Does a second copy with a separate line of descent agree?** One manuscript can remove the modern editor as the source. It cannot separate the author from a scribe.

Two readers should transcribe the closings separately without seeing the expected forms. Give them only the paragraph, group, place and name from `private/check.csv`. Mark illegible places as unknown.

If the first eight places show h throughout, the pattern did not come from that copy. If they agree with the electronic text, continue. Eight places do not confirm the other groups.

## Run

`python3 -B independent_study.py RAW OUT`

| Output | Contents |
|---|---|
| `summary.json` | Claims, exceptions, patterns, tallies and hashes |
| `cells.csv` | Coordinates and closing of all 361 rows |
| `letters.csv` | Normalized letter counts for each row |
| `codepoints.csv` | Characters as displayed, by region |
| `features.csv`, `places.csv` | What varies, by place and group |
| `elsewhere.csv` | Other occurrences of ان and انه |
| `private/` | `check.csv` for visual comparison, feature labels, opening words of headings |

Read `status` and `problems` first. Then check `words_from_end` and the next word before calling anything a two-word ending. **Do not publish `private/`.** The other files contain counts, coordinates, single letters and catalog details, but no passages.
