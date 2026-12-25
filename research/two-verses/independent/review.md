# Review of the BB00675 identification and the corpus search

Based on the files in this folder only. No code has been run, including `check.py`. Figures marked *derived* are arithmetic from the supplied tables.

## Conclusions

1. **The two lines of BB00675 have close counterparts in all three Princeton versions, in the same order.** Line 1 differs by 1 letter in 45. Line 2 differs by 9 in 41, 9 in 41 and 13 in 41. The nearest competing couplet for line 2 is at about 28 edits in each version (*derived*). This supports a textual relationship. It does not show the direction of borrowing, the immediate source or who chose the lines.
2. **"All three versions pass" is true for line 1 but not for the whole of line 2.** In the first version, line 2 passes only after its last word is left out, and then exactly at the limit. The whole line fails.
3. **The scanner's filter and scoring look correct.** I found no error that would lose a qualifying window. The output is narrower than the plan says: it gives one best window per query and paragraph, not every window.
4. **Finding BB00675 in the corpus is a positive control.** The poem was identified from these lines, and the search was redesigned after missing the second. The new information is the absence of other hits, within the limits below.

## Findings, most important first

### 1. One-sided truncation at the threshold

The corpus window may start and stop at any word, and omitted corpus words cost nothing. The poem's two half-lines must be used whole. For line 2:

| Version | Best window | Window edits | Limit | Whole line | Whole line passes |
|---|---|---:|---:|---:|---|
| first | words 1–9 of 10 | 9/36 | 9 | 13/41 | no |
| second | words 1–10 | 9/41 | 10 | 9/41 | yes |
| third | words 1–9 of 10 | 8/40 | 10 | 9/41 | yes |

One further edit would remove the first version. `fuller-plan.md` expected the second line to pass in two recensions. The third pass comes from trimming.

In the first and third versions, adding word 10 raises the edit count. That word therefore gives no net support there. If it is انجلت, part of the anchor named in `plan.md`, this should be stated.

Free ends are reasonable when looking for a quotation inside prose. The remedy is to report both figures, with the omitted words, and to say "nine of ten words" for the first version.

### 2. A half-line shift in the second version

Counting half-lines from the `cell` column (*derived*), line 2 begins 52 after line 1 in the first version, 27 in the second and 68 in the third. The odd number means the second version changes phase between the two lines. The locations agree: line 1 runs left then right (15.2L+15.3R), line 2 right then left (16.5R+16.5L).

The right and left labels still alternate, so one skipped label would not explain it. Possible causes are a heading or centred half-line occupying a cell, a half-line missing from or added to the witness, or a transcription error. Searching every adjacent pair kept the match from being lost, but the odd cell should be found and described.

A quick check against the photographs: if cells are numbered over complete two-cell rows from the first left cell, the locations imply 11 rows on p. 15, 27 on pp. 9–10 together and 26 on pp. 21–22 together.

### 3. Circular steps

* `plan.md` says both verses had already been seen at pp. 3 and 7 of a modern printed text. Their order and separation were therefore known before Princeton was opened. The codex confirms the reading in another witness. It is not a blind prediction.
* The 9-in-41 distances were known when the exact-seed rule was removed. Recovering line 2 afterwards does not measure sensitivity to unknown quotations.
* `align.py` ranks couplets within one poem. It can show which line is nearest, not that this poem is nearer than others. The one outside decoy shares the opening of line 1. Line 2, the weaker match, has none.
* The catalogue says the versions diverge from line three. Line 1 is at cell 3, the second verse, in the shared opening. Its three matches are one observation.
* A separate Claude session naming the poem is a useful cross-check, but it may share the same background knowledge.
* `other.py`, `full.py` and the direct comparison all share `fold`, `entries` and `distance`. Agreement tests the C++ engine, not the transcription, spelling rules or construction of queries.

### 4. Limits that are not reported

* **Short half-lines.** `other.py:43` drops any pair with a half under 14 letters and does not count the loss. Damaged or partly read half-lines are the likeliest to go, and each can remove two poem queries. List them.
* **One result per paragraph.** A second quotation in a long paragraph is lost. The overlap table can also miss agreement between versions, because each version contributes only its own best window.
* **Paragraph limits.** A couplet printed as two paragraphs cannot be found.
* **Unit of search.** A single quoted half-line is outside the design. The result should read "no other adjacent pair of half-lines within one paragraph at this threshold", not "no other quotation of the poem".
* **The displaced control.** The supplied table has no displaced hits and no poem hits outside BB00675. Zero against zero does not show how much looser the threshold could safely be.

### 5. Smaller points in `align.py`

* `PLACED` for line 2 in the first version rests on 26 < 27. One more edit would change the label. The rule is sufficient but not necessary, and the direct margin (13 edits against about 28) is much safer. Report that margin.
* The fragment is `PLACED` if its lines fall on different couplets. The code checks neither order nor overlap, although adjacent couplets share a half-line. The cell numbers settle this here: 3 comes before 55, 30 and 71.
* The reversed-word control still ranks the true couplet first for line 2 in the second and third versions, at 0.27 and 0.29. Shared words alone can do this. It is a baseline for scores, not a control for location.

## What I checked in the search code

* **Filter.** Each edit removes at most three triples from the longer string, so at least L − 2 − 3⌊L/4⌋ survive. `scan.cpp` takes the minimum over all admissible lengths and counts in a window at least as wide as any candidate. This is lossless.
* **Length limits.** The bounds 3n/4 and 4n/3 follow from the quarter rule.
* **Counting and scoring.** Repeated triples are added and removed symmetrically. The bit-vector recurrence charges for a leading gap, as intended. Tie-breaking matches the Python reference.
* **Gap in testing.** The rows in `full.py check` are barely longer than the widest window, and BB00675 has two short paragraphs. Counting that slides through a long paragraph is almost untested. It reads correctly, but planted matches deep inside long paragraphs should be added.

## The independent check

`check.py` starts from the inventory text of BB00675 instead of the Princeton transcription. It uses no filter, word-boundary rule or paragraph limit, and lists every separate place. It tests the following:

| Question | Result that would count against the survey |
|---|---|
| Do the three data files agree for each record? | Missing records, paragraphs or tokens |
| Do letter counts fit the reported windows? | Anything other than 41 letters in line 2, or more than 36 in words 1–9 |
| Do the lines occur elsewhere? | A place outside BB00675 that passes the survey's rule, or passes only across a paragraph break |
| Is a quarter a sensible limit? | Unrelated text, or the same words reversed, coming as close as a quarter |

The 41 and 36 are predictions derived from the tables. A place found elsewhere needs reading before it is called an error, since the two searches use different queries. The script also searches each half of each line, divided near the middle and not necessarily at the metrical break. Common blessings may appear there.

It **cannot** retest the link between BB00675 and the poem, because no poem text is in the supplied data. It also says nothing about the poem's other lines.

## Not verifiable from this folder

* The transcriptions, `placement/deal.py`, `placement/align.py`, `other-citations.md`, `counts.json` and the overlap table are absent. I could not check how gaps and uncertain letters were encoded, how many queries were dropped, or whether corrections preceded matching. `other.py` and `full.py` cannot run without the `placement` files.
* I take `matches.csv` to be the output of `full.py`, since it contains line 2, which the seeded search is said to have missed.
* No result is given for prediction 3, the spelling closer to بازخ and شرطلح. Edit totals cannot settle it. It needs the letters and dots from the page.

## Suggested wording

> Both lines of BB00675 have close counterparts, in the same order and well separated, in three related versions of the poem in one Princeton codex. The first differs by one letter in each. The second is less exact: 9, 9 and 13 edits over 41 letters. A search for adjacent half-lines within single paragraphs found no other match at the chosen threshold. The poem was already known from these lines, so this is confirmation in another witness and not an independent discovery.
