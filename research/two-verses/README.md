# Two separated verses appear together on one page

The two lines catalogued as [BB00675](https://portlandiator.github.io/PI_browser/?id=BB00675&paragraph=1&lang=original) can be located in the *Jaljalūtiyya*, a devotional poem associated with the divine names and the letters of the basmala. On the surviving page we checked, those lines are together. In **all three versions in one Princeton manuscript**, they are far apart and in the same order. The distance changes considerably. This is a source identification. Who chose the pair and why remain open.

**[Read the follow-up checks](response.md).** The first version's second line fails a separate 25% edit limit when kept whole. No further record matched when the search was expanded across paragraph breaks.

## How we found the question

One of the **intact controls** in a [blind reading](../phrase-joins/five/s1234/d2a.psv) turned out to be [BB00461 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00461&paragraph=8&lang=original). The puzzle was simple. An instruction mentions writing out the first and second verses, but which verses? The [available page](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba65.jpg) and [its continuation](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba66.jpg) show a close after the preceding paragraph, then a new opening. We cannot use that transcription alone to fix the work boundary.

The search for the missing context led to the [inventory](https://bahai-library.com/inventory/ALL%2A%26sort%3Dmss-asc%26start%3D15150). In INBA 6007C, printed p. 494, PDF page 247, two rows of poetry sit directly above a closely related [instruction, BB00674](https://portlandiator.github.io/PI_browser/?id=BB00674&paragraph=1&lang=original). A **fresh basmala** separates them. The short instruction mentions Thursday and Tuesday. The [comparison of the two records](../terminal-extracts/counts/seams.csv) shows extensive overlap but a count of ten has differing readings, عشر عینات and عشر علّيات. I would leave its meaning unresolved. The page does not demonstrate that one text governs the other.

```text
INBA 6007C, p. 494       Princeton copy, in half-line cells

   first line  A          version 1      A ───────── +52 ───────── B
   next line   B          version 2      A ─── +27 ─── B
   new basmala            version 3      A ───────────── +68 ───────────── B
   first, second …
```

Distances are between the first cells of each match. Count in reading order, across lines where necessary. The spaces above are schematic. A cell is half a line of writing on a page. A shift of 27 cells is a warning against treating every physical row as a complete metrical verse.

## Check against the other manuscript

[Princeton's catalogue](https://digital-collections.princeton.edu/i/%D9%82%D8%B5%D9%8A%D8%AF%D8%A9-%D8%AC%D9%84%D8%AC%D9%84%D9%88%D8%AA%D9%8A%D8%A9/item/b920fd94-709c-4e8b-a228-d95ce649899d) dates the codex to 1750–1850 and describes three versions and a prayer. The poem is traditionally ascribed to ʿAlí. A manuscript description cannot establish its historical authorship. These versions share a codex. A separate [printed text, page 3](https://kutub.nur.nu/Turkish/Ismail-Haqqe_books/celcelutiyye-16.pdf#page=3) and [page 7](https://kutub.nur.nu/Turkish/Ismail-Haqqe_books/celcelutiyye-16.pdf#page=7) was known before the [manuscript predictions](plan.md) were fixed. A second model independently suggested the poem from the catalogue texts. There is no claim to priority.

| Version | A starts at | B starts at | B's reading | Whole lines, letter edits A / B |
|---|---|---|---|---|
| [First](placement/first/summary.tsv) | [f. 3a, left 2](https://iiif-cloud.princeton.edu/iiif/2/22%2Fc9%2F70%2F22c9704d8fb145e5b5331d61b0685b34%2Fintermediate_file/full/1000,/0/default.jpg) | [f. 4a, left 1](https://iiif-cloud.princeton.edu/iiif/2/38%2F67%2Fc9%2F3867c9e2a76f4f5fb4022dd5ff0a0335%2Fintermediate_file/820,915,1590,440/full/0/default.jpg) | جمال | 1 / 13 |
| [Second](placement/second/summary.tsv) | [f. 6a, left 2](https://iiif-cloud.princeton.edu/iiif/2/6e%2F2c%2F20%2F6e2c209281fc4140bd0488902eacd420%2Fintermediate_file/full/1000,/0/default.jpg) | [f. 6b, right 5](https://iiif-cloud.princeton.edu/iiif/2/fe%2F81%2Ff3%2Ffe81f3dd1efd48759706662bb14f639e%2Fintermediate_file/270,1690,1930,500/full/0/default.jpg) | جلال | 1 / 9 |
| [Third](placement/third/summary.tsv) | [f. 9a, left 2](https://iiif-cloud.princeton.edu/iiif/2/a5%2F74%2Fca%2Fa574ca743684478499a974c7521fe514%2Fintermediate_file/full/1000,/0/default.jpg) | [f. 10a, left 10](https://iiif-cloud.princeton.edu/iiif/2/fd%2F88%2F41%2Ffd8841c68e1b4be8a137c646cc745d7e%2Fintermediate_file/832,1910,1590,550/full/0/default.jpg) | جمال | 1 / 9 |

Use the [manifest](https://figgy.princeton.edu/concern/scanned_resources/b920fd94-709c-4e8b-a228-d95ce649899d/manifest) for the complete leaves. Row counts follow the supplied transcriptions after headings. A starts with a blessing on Muḥammad. That first half-line on its own also occurs with a different ending. B combines a phrase about light with a series of difficult names and an ending about darkness departing. The second halves matter.

### What survived the test

* **Body of the verses.** The six locations found by eye agree with a separate written comparison. Three readers transcribed one version each without the catalogue verses. Their rough transcriptions contain substantial errors, especially in unusual names. The matcher was designed without seeing the poem. It used every pair of successive cells and one rival blessing, giving 136, 156 and 205 possible positions in the respective versions. The [rule](placement/review.md) requires a unique nearest candidate and a separation margin. For B in the first version, twice 13 edits is 26 against a nearest alternative 27 edits away. One more edit could lose the placement. No reversed-word control qualified. The decisions are [recorded separately](placement/assignment.md). Neither these counts nor the reversals yield a discovery p-value.
* **Literal predictions.** B has جلال in only the middle version. The [two](placement/transA.psv) [readers](placement/transB.psv) of cropped details mostly agree on جمال in the others. On the middle leaf a form like بركوة may stand for بركوت, but one reader also allows بزكوة. Under the spelling allowance one version looks consistent with the proposed anchors, pending expert confirmation. An exact match to every anchor across all three fails. No confidence about a disputed dot is needed for the broader identification.
* **Failed spelling forecast.** The middle version appears closer to the inventory's باذخ than to the modern edition's بازخ. Readers disagree about several other letters. The prediction about the printed form is unsupported. Keep both the initial uncorrected readings and the more focused inspections.
* **Missing context.** I did not find the adjacent day instructions or a set of ten corresponding signs attached to the matched verses in these versions. Drawings elsewhere in the codex do not supply that missing connection.

### Does the same poem appear elsewhere in these transcriptions?

The initial [nine-letter anchor search](other-citations.md) found only A at BB00675. It **missed a known line**. The [follow-up](fuller-plan.md) removes the seed requirement and retains the 25% letter-distance limit. It compared 492 candidate pairs and 492 displaced alternatives against all whole-word spans within 148,554 paragraphs (8,260,110 tokens, including comparison works). All six qualifying locations were again in BB00675, none in the displaced set. [Inspect all six](exhaustive/matches.csv).

This time the window boundaries are free. For B, the best windows from the first and third versions **stop at word nine of ten**. Only the second version's best window takes all ten. The complete, fixed-length comparisons above remain the measure of the full-line claim. The two studies reuse the same transcriptions and should never be counted as independent confirmations. The 14-letter minimum per half, one-paragraph limit, rough readings and inventory coverage all limit the negative result.

### The decisive next evidence

An older source might already place these two quotations together as a ready-made pair. A compiler could have joined separate notes. To distinguish these possibilities, inspect the other copies listed for the prose, especially Cambridge F.23, 130r08–130v08 and F.20, 012r09–012v03, checking both sides of the leaf, heading, hand and rulings. These have **not** been examined here. Seek an earlier witness pairing the same two verses with the same days, unusual spellings and instruction. A source that actually calls for those lines in those positions would be stronger than shared devotional vocabulary. Nothing here establishes an instruction to extract unknown passages from Bahá’u’lláh's writings.

### Reproduce

The [corpus](../number-readings/prepare.py) stays outside Git. The local inventory scan used for page layout is INBA 6007C, PDF SHA-256 `59f0f444e12b31721365a81812f9ddb1c1cf9c2a42263d0f881053cf39a5eb72`. The [transcription and comparison keys](placement) preserve the exact inputs used for computation. To repeat with new readings, keep the old outputs intact and identify the changes.

From the repository root with `RAW` set to the prepared directory and `OUT` to a fresh directory on the same computer, run

```sh
mkdir -p "$OUT"
P=research/two-verses
python3 -B "$P/placement/deal.py" "$RAW" "$OUT/inputs"
for version in first second third
do
  python3 -I "$P/placement/align.py" "$OUT/inputs/$version" "$OUT/$version"
  diff "$P/placement/$version/summary.tsv" "$OUT/$version/summary.tsv"
done
python3 -B "$P/other.py" "$RAW" "$OUT/seeded"
c++ -std=c++17 -O3 "$P/scan.cpp" -o "$OUT/scan"
python3 -B "$P/full.py" check "$OUT/scan"
python3 -B "$P/full.py" scan "$OUT/scan" "$RAW" "$OUT/all"
diff -r "$P/exhaustive" "$OUT/all"
```

The direct Python distance calculation agrees with the optimized search on 4,320 constructed comparisons (514 passing) and on all 1,968 comparisons of the two known paragraphs, including shortest and longest eligible windows. The algorithm uses three-letter counts as a necessary condition and a bit-vector implementation of edit distance for final scoring. The exact spelling choices still need human review.
