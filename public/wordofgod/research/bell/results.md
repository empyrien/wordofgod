# Checks and reproducibility

The candidate texts were selected for specific reasons. The corners were reported in the literature. A separate investigation had turned up the grammatical explanation of a name. Neither was a random test sample. This work includes no claim of statistical significance. None of the recovered wording meets the project’s criterion for a new message.

## Order of work

| Local record | What had been seen | What was then checked |
| --- | --- | --- |
| [2c7378d](corners.md) | The linear Bell text, catalogue entries and MacEoin’s description | Arrangements, words and opening formula in the photographs |
| [64fd188](joins.md) | Rough joins in INBA 36, external clauses, differing geometry, catalogue descriptions of four prayers | Exact point of continuation in the second picture, four prayer diagrams, corpus controls |
| [79edffa](variants.md) | Old translations, typescript, four prayers and BB00005 ¶¶1159–65 | Printed order, a second copy, explicit number and grammar hypotheses |
| [f54e745](week.md) | First pairs and word lengths in BB00328, parts of the five runs | Further three names, day prayer lengths, five counts |
| [0f058f4](missing.md) | All five PI lists and digital gaps | Specific words on images of printed pp. 327–332 |
| [ace0349](turn.md) | Short concordance results, including part of BH07147 ¶3 and two pairs in BB00003 ¶5315 | Unseen continuations in the two works and other Tablets of the Hair |
| [ee616f5](child.md) | The 31 statements and their instructions in PI | Presence and position of a fourth future statement in INBA |

These are local records of choices, without independent timestamps. A collaborator locating source images is different from a reader given the images without the proposed answers. Two AI readers received one Bell picture each. Only parts of their readings were secure. Two other AI readers checked only the indicated printed lists in the Báb’s book. No reading by a second person or model adds a second manuscript.

## Reproduction

Use Python 3.9 or later and the [pinned PI collection](../partial-inventory/snapshot.json). The loader verifies the archive digests and excludes withheld originals and entries without a source. The two authors give **651 BB and 11,661 BH records**. After normalization there are 651 and 11,650 different whole strings respectively. Equality of complete strings cannot detect excerpting, partial overlap or multiple copies from one exemplar. For the comparison with Ocean of Lights save the [Arabic page](https://oceanoflights.org/bab-japa-11-11-fa/) as japa.html. The [source manifest](witnesses.csv) includes its hash and the printed images consulted. The HTML can change independently of the text.

```sh
collection=../PI_browser/data/collection
python3 research/bell/audit.py "$collection"
python3 research/bell/orders.py "$collection"
python3 research/bell/phrases.py "$collection"
python3 research/bell/compare.py japa.html
```

The commands compare fresh outputs to the recorded files. Only the explicit `--write` option replaces them. [audit.py](audit.py) imports the pinned [loader](../attestations/quotations.py), and the other scripts use that same normalization. Keep the research folders together. The [manual page counts](orders.py) and identifications of places on a page must also be checked visually. Software checking those constants cannot independently read a page.

### Four invocations and a response

[Screen results](screen.json) include all fourfold starts, all endings occurring exactly 28 times and all literal responses. Of 29 records with four instances of the same initial two to four words within 80 tokens from paragraph 1 or 2, 12 were BB and 17 BH. For each possible start we required an initial phrase there, allowing up to one whole prefatory paragraph. Across both authors, nine strings of 24 terminal letters occurred at exactly 28 paragraph ends in eight records. A bare final ف could be separated. Two of the strings are scattered across the Book of Names. Six are in prayers already represented in the [alphabet study](../nineteen/lights.md). Only BH00759 meets both screens and only it has the literal Bell response. That text defined the search. Another response of different length or segmentation may not be detected. No duplicate whole strings among these candidates. See [the layouts](README.md).

### Numbers and verbal forms

In the [name test](variants.md), substrings containing مستقدم give 34 occurrences, all BB. Only nine words match the singular with optional article and conjunction. Seven have a qualifying start within 300 words, including the instruction itself. None has 144 or 175 tokens or forms. The spans are 61, 62, 89, 233, 167, 4 and 3 words inclusive. These intervals can cut across two separate series. Only the instruction itself gives the prescribed start and end verbs nearby and in that order. The word-prefix scan is limited to its recorded spellings.

Six overlapping windows in four paragraphs bring حجاب, فعل and اسم within 60 normalized letters of one another. The exact expression حجاب الفعل occurs only in the source. BB00027 ¶65 concerns names and activity. BH00785 ¶10 includes the expression for acting as He wills. BH09823 ¶2 contains a veil and the name, without a second instruction to derive it from a verb. The four-term combination with كيان in 60 letters was absent. No second explicit example emerged. See [the counted lists](counts.md).

[orders.py](orders.py) records the first three forms in a different exercise, with three alternatives for the first and no word boundaries. It uses the leftmost non-overlapping matches, ignores intervening words and requires the end of the last term within 160 normalized letters from the start. Each first position counts once per attainable prefix length. The [data](orders.json) give 434, 16, 2, 1 and 1 starting positions at lengths 2 through 6, across 216, 7, 2, 1 and 1 records. All 720 orders in the comparison outside the selected prayer score zero. There is no population of competing full windows. Substituting approximate roots or enlarging the radius would require another protocol. [compare.py](compare.py) retains [the other edition’s differences](compare.json) after applying the four recorded gap positions. This is a check of an explicit alignment, not an optimization over alternative insertions.

### Follow-up language

[phrases.py](phrases.py) retains the two time expressions, a separately marked observed variant and [the positions](phrases.json). ازل القدم has only two unsegmented substring hits, both BH. قدم الازل has none under the fixed spelling. The table of exact pairs is empty for the specified contrast. The one comparison in the file is the **observed** alternative in BH07147. The pass with a nearby verb can therefore offer no additional independent pair. The rare phrases concerning glory and sanctity occur only in the reported paragraph. The child instructions also have a single locus. The search does not cover all manuscript spellings. [Detailed results](names.md).

## Remaining tests

In the Leiden manuscript check rubric direction, signs distinguishing readings, placement relative to the nine texts and whether the first word of each weekday section belongs to its heading. Obtain a distinct manuscript for the unpaired declaration before attempting any correction. For the circular sheet, an early copy with numbers, a copying instruction or a dated proof of editorial dependence could discriminate between the two routes. The two existing pictures permit more than one order.
