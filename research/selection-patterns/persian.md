# Could two words tell us where to read the next two?

[Procedure fixed before selection](pair-plan.md) · [All 20 addresses](data/pair-sites.csv) · [Individual outcomes](data/pair-outcomes.csv) · [Exchange comparison](data/pair-check.csv)

Claude proposed using the lengths of the words already read. Begin with the first two words of a Persian paragraph. Count their written letters, omit that many words and take the following two. Use those two to set the next gap. Stop after four pairs for the opening and after seven for the extension. The positions count inventory words, including a detached conjunction. Both the words and the new subject were left open.

In [BH00313 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00313&paragraph=3&lang=original), the first two words have seven letters together. That puts the next pair at 10 and 11. Those words again have seven letters, so the next pair is at 19 and 20. The complete position pairs are 1–2, 10–11, 19–20, 25–26, 35–36, 48–49 and 60–61. Its paired record begins with gaps of eight and seven, landing at 11–12 and 20–21. The paired version deliberately borrows the entire sequence of gaps, even after it begins reading different words.

| Which gaps? | Both readers accepted all 8 words | Both accepted all 14 words | Passed both lengths |
|---|---:|---:|---:|
| Measured from the preceding pair | 0/20 | 0/20 | 0/20 |
| Borrowed from the partner paragraph | 0/20 | 0/20 | 0/20 |
| Same words in scrambled order | 0/20 | 0/20 | 0/20 |
| Uninterrupted original prose | 18/20 | 19/20 | 17/20 |

The lower of the two grades at each length also gives credit for partial readability. Summing these lower grades over both lengths and all 20 records gave the original gaps an advantage of two points over the borrowed gaps. Of the 1,024 ways to reverse that comparison for whole pairs of records, 64 gave a larger advantage and 256 tied it. The resulting fraction is **320/1,024 = 0.3125**. The grades from a single model may be correlated. This comparison is descriptive.

These were additional records outside the 32 editorial examples. Only this exact move from two words to two more was tested here. The [six-word Arabic folds](fold-plan.md) and the [three-span edit](editor-plan.md) make different choices.
