# BB00675: which leaf to open next

**Request Cambridge F.23, f. 130v first.** Read lines 1–8, the lines directly below them, and all margins. Request f. 130r with it if possible. The question is what stands directly before the instruction about a "first" and "second" verse.

This is a plan. I have seen no images. Everything below comes from colleagues' notes in this folder, or from arithmetic on the locators they quote.

## What the notes report

- In INBA 6007C, p. 494, the two verses stand directly above the instruction BB00674, with a fresh basmala between them (`README.md`).
- In three Princeton versions of the *Jaljalūtiyya*, the verses start 52, 27 and 68 half-lines apart.
- A similar instruction closes BB00461: ¶8, words 33–70 (`seam.md`). The corpus search found the verses only in BB00675 (`matches.csv`), so the BB00461 transcription appears to lack them.
- Cambridge F.23 and F.20 are listed as further copies "for the prose". The notes do not say which record those locators index, and nobody has examined the leaves.

The position on the page suggests a link between verses and instruction. The basmala and BB00461 suggest separation. Neither settles it.

## Why F.23, f. 130v

I read the locators as folio, side and line.

| | F.23, 130r08–130v08 | F.20, 012r09–012v03 |
|---|---:|---:|
| Lines in the range | lines on 130r + 1, so at least 9 | lines on 12r − 5, so at least 4 |
| Lines on the verso | 8 | 3 |
| Words per line needed to fit the 38-word instruction on the verso | 4.75 | 12.7 |
| Words per line needed to fit all 70 words of ¶8 | 8.75 | 23.3 |

In F.23 the start of the instruction probably falls within one page. In F.20 it may fall at the turn of the leaf.

The place to look depends on what the F.23 range covers:

1. **BB00461 including ¶8.** The instruction ends at 130v08. Count back 38 words to its start, and 70 to the start of ¶8. At ten words a line, for illustration, these fall in lines 5 and 2.
2. **BB00461 without ¶8.** Plan.md reports one scan where the letter ends after ¶7. The instruction, if present, would follow from 130v09.
3. **BB00674 alone.** The verses would be just above 130r08. This is less likely, because the short text would fill only about four words a line.

**A quick check of 1 against 2:** in `RAW/records.tsv`, the BB00461 row gives cumulative word counts by paragraph. Divide the counts through ¶7 and ¶8 by (lines on 130r + 1). See which is closer to the words per line on the leaf. The two counts should differ by 70. If they do not, check the coordinates first.

## What would separate the explanations

Fix this table before opening the image.

| Code | Seen on the leaf | Points toward | Weight |
|---|---|---|---|
| A | Pair beside the instruction, which has BB00461's readings | Against a detached neighbour: they were probably together before the two text forms parted | Strong |
| B | Pair beside the instruction, which has BB00674's readings | Little change: F.23 may share a source with 6007C | Weak |
| C | No pair, gap or mark, with BB00674's readings | Detached neighbour, or a pair added in 6007C's line | Moderate |
| D | No pair, gap or mark, with BB00461's readings | Little change: the transcription already suggests this | Weak |
| E | Different verses in the same place | Independent selection by copyists | Strong |
| F | Pair in the margin or another hand, tied by a mark to شعر الاول or شعر الثانى | Later selection by a reader | Moderate |
| G | Pair under its own heading or close, or part of a longer run of verse | Detached neighbour | Moderate |
| H | Pair, days and instruction within a series of similar items, or under a named book | Copying from a manual | Moderate; strong only in an earlier, independent witness |
| N | No instruction on either side | Nothing about the pair; go to F.20 | None |

More than one code may apply. The weights are judgements, not probabilities.

**What this leaf cannot settle.** It mainly tests whether the pair belongs with the instruction. A manual's compiler also selected the verses at some point, so "manual" and "selection" differ in when the choice was made. Separating them needs an earlier witness with the same pair, days and instruction. The folder gives no locator for one, and no dates for 6007C, F.23 or F.20.

**One thing to watch for.** The first verse starts at half-line 3 in all three Princeton versions, so it is probably the poem's second verse. If F.23 has the poem's opening line in this place, "first" and "second" may refer to the poem's own order. This is an inference, not a finding.

## Is F.23 a separate witness?

Compare these four places in the instruction (`seam.md`). Three or four agreements with one column assign the text form. Anything else is mixed.

| Place | BB00674 | BB00461 |
|---|---|---|
| Word for silk | حريرات | حریر |
| Word after عشر | علّيات | عینات |
| Verb of giving | يعطى | یؤتی |
| Before یوم الثلثآء | no فی | فی |

In the verses, compare جلال / جمال, باذخ / بازخ, بركوت / بركوة and the division وشر نطخ. Shared odd spellings suggest a common source for the pair. They do not show who chose it.

## Procedure

1. Re-read the scan of 6007C, p. 494 and the page before it. The notes do not say what stands above the verses.
2. Ask for full sides of F.23, ff. 130v and 130r, with margins and gutter. Confirm the full shelfmark and foliation, since the folder gives only short forms.
3. Have two readers each fill in a copy of `collation.tsv`, one per side, without consulting BB00675 or the table above. They should keep odd spellings.
4. Complete the `compare` rows together. Keep both original sheets.
5. Repeat with F.20, f. 12v and the foot of f. 12r. If F.20 and F.23 share a text form and layout, count them as one witness until shown otherwise.

In the sheet, `ABS` means looked for and absent, `NV` not visible on the image, `NA` not applicable. A blank means not yet examined. Certainty is `clear`, `doubtful` or `illegible`.

## Limits

- Cataloguing under the Báb does not show who chose the verses or joined them to the instruction.
- An absent pair may be a copyist's omission. A present pair may be a later addition.
- That two verses were chosen for devotional use is not evidence of a wider method of extraction.
