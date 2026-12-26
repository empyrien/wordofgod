# Does ان كان at gates 3 and 11 reach beyond the Summary?

Written before any run of `study.py`. No result from the full texts is known here.

## The question

Each verse of the Summary (BB00016) ends with كان and three related words, for example جمالا جاملا جميلا. The word before كان is usually انه. In the Partial Inventory transcription it is ان at positions 3 and 11 of every block. We ask whether the longer Book of Names (BB00003) makes the same choice at the same gates, and whether verses of this type in other works do.

## Audit of the supplied material

**The Summary.** `rows.csv` has 361 rows. The ان flag is set in 38 and the انه flag in the other 323, never both or neither. The 38 are exactly positions 3 and 11 of the nineteen blocks. This looks like a frame of nineteen verses used nineteen times, so it amounts to about two facts about the frame, not 38 independent observations. A second flag behaves similarly. The one for و is set once per block, at position 6 in eighteen blocks and position 5 in block 12. The flags have no written definitions in this folder, so the script recomputes them.

**The longer work.** The [earlier rule](../last-gate/key.md) took the last three words of each Summary verse without looking at the word before them. In BB00003 it took the three words after the first انه كان. The two sides were therefore treated differently.

- That is circular for the present question. An ending with ان كان could never be recorded as such. It was either lost, or replaced by a later انه كان in the same section.
- The [report](../last-gate/README.md) gives 176 headings, 157 with a repeated name and 152 with a phrase. Five sections had a name and no phrase. The number that skipped to a later ending was not reported.
- It was not circular for the original purpose, which was to align names and final words. Missing phrases counted as zero, so the likely effect was to understate agreement.
- Any of the 85 matched phrases that fall at gate 3 or 11 count **against** carry-over. There the longer work has the Summary's three words after انه كان, where the Summary has ان كان. The supplied files do not break the 85 down by gate. The script reports this count.

**The forecast in other works.** [That test](../last-gate/fifteen.md) also required انه كان. From the [paragraphs cited with it](../last-gate/extracts.md), its five names appear to be those at Summary paragraphs 52, 54, 63, 75 and 141, which are positions 6, 8, 17, 9 and 15. None is 3 or 11, so it says nothing about this variant.

## The fixed selection

An ending is **كان followed by three words that share the strong letters of the section's or verse's name**. The word before كان is recorded afterwards and plays no part in the selection.

Strong letters are what remains after removing ا و ي ء ئ ؤ and writing a doubled letter once. Each of the three words needs at least three letters. An invented example: for the name اكتب, the words كتابا كاتبا كتيبا all reduce to كتب and qualify.

| | Longer work, BB00003 | Other works |
|---|---|---|
| Where to look | From بسم الله with a doubled name to the next different doubled name | From قل الله X فوق, up to 55 words, stopping at the next such opening |
| Address | The one Summary position with that exact name | The same |
| Unit | First qualifying ending, one per address | First qualifying ending, one per name in each catalogue family |

The 55-word limit comes from [the earlier comparison](../last-gate/extracts.md). Readings are ان, انه or other. A prefixed و or ف is allowed. A split ان ه is counted as other and can be seen in the shortlist.

The name supplies the address because it does not depend on the spelling being tested. It also avoids the printed numbers in unit VI, which run one gate behind after the gap. This is only partly independent, since a section must share its name with the Summary to enter. Two checks are reported: how often neighboring sections follow the Summary's order, and whether printed numbers agree, if the word files keep them.

## Comparisons

1. **Gate.** Gates 3 and 11 against all others, with a one-sided exact test on ان and انه.
2. **Other pairs of gates.** The same contrast for all 171 pairs of positions. Ties count against 3 and 11. This is the more relevant comparison if the text repeats a frame, because the exact test treats sections as independent.
3. **Adjacent gates.** Gates 2, 4, 10 and 12 are tabulated separately and paired with 3 and 11 inside the same unit.
4. **Ordinary wording.** A rival rule predicts ان when the preceding word occurs only before ان in the Summary. Another always predicts انه. The gate must beat both.
5. **Sensitivity.** The selection is applied to the Summary itself. If it finds fewer than 19 of the 38 known endings at positions 3 and 11, it is too weak and no conclusion is drawn.
6. **Background.** Endings of this kind in all other works are counted by author, once per family and set of three words, to show how common ان is there.

## How the result will be read

| Outcome | Condition in BB00003 |
|---|---|
| Too few endings | Fewer than 10 at gates 3 and 11, or fewer than 60 in all, reading ان or انه |
| Gate choice carried | At least half of those at 3 and 11 read ان, exact test at most 0.01, pair rank 8 or better of 171, and the gate beats both rival rules |
| Carry-over not shown | Anything else |

The same comparison is repeated without sections that are exposed, contain mixed readings, or recur. If the two outcomes differ, report both and claim neither. Other works are descriptive unless at least five names from positions 3 and 11 occur in at least three families. Identical wording in another family is listed and not counted again.

## Ties and exposure

Names at more than one Summary position are excluded and listed. Repeated sections keep the first occurrence. Sections with more than one reading are marked.

The pattern at positions 3 and 11 was known before this design and suggested it. We have also read the supplied notes, including the match totals and the paragraphs they quote. Those paragraphs are listed in the script and marked in the output. None of the notes states which word precedes كان in the longer work at a gate identified as 3 or 11.

## What this can and cannot show

Agreement would be evidence of shared wording at particular gates. It would not say whether the author, a copyist or a transcriber introduced it, and it would not show a hidden instruction. The resemblance between a repeated frame and a key is an analogy.

The regularity in the Summary could itself come from transcription. [The notes](../alignments/title-copies.md) say the relevant pages of its manuscript, MKI 4491, were not available. Images of a few verses at positions 2, 3 and 4 would be the most useful next check. ان may also stand for different words, so the shortlist keeps the written marks and assigns no meaning.

## Running it

`python3 -B study.py RAW OUT`

- `OUT/results.json` has counts only. Read `summary` first, then `long`, then `others`.
- `OUT/private/shortlist.tsv` has the wording and source position of every selected ending, with gates 3 and 11 first within each part, and the sections that were set aside.

The script stops if fewer than 355 of the 361 Summary addresses can be read. It has not been executed. Inspect the shortlist at gates 3 and 11 before relying on any outcome.
