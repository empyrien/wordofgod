# How much work does the usual count do?

**Of 362,880 assignments of the nine skip distances, 81,573 favored the readable edits at least as much as the ordinary count.** That includes the ordinary assignment itself. It scored above average. A little over one in five of these conventions did as well. The words and the reading judgments stayed fixed throughout.

[Plan before the calculation](distances-plan.md) · [All eight summaries](data/distances.csv) · [Program](distances.py) · [Reader comparison](openings.md#isolate-the-readable-choices)

## One change to the rule

In the [original example](openings.md) each of three consecutive words in the Báb’s text supplies two instructions. Reduce the written abjad sum to one digit to get the number of words to skip. Count written letters to get the number of words to keep. The resulting positions in Bahá’u’lláh’s text must fit an edit exactly.

Imagine switching what 3 and 5 do. Every root of 3 now skips five words. Every root of 5 skips three. All other distances remain the same. The same change applies to all 1,555,484 source windows, every edit, and every comparison reading. All word lengths, spellings, adjacent pairs, paragraphs and judgments remain intact. We counted **every** way to assign the distances 1 through 9 once each. There are nine choices for the first root, eight for the second, and so on, giving 9 × 8 × 7 × 6 × 5 × 4 × 3 × 2 × 1 = 362,880. This includes exchanges, cycles and keeping everything in place.

## Did the usual assignment distinguish the readings?

For each approved edit, give one point if the source contains its three exact instructions and zero otherwise. Subtract the fraction of other orders of the same distances and lengths that also match. Average within each target paragraph and then across paragraphs. A positive difference favors the editor’s reading. The comparison includes **all** other orders, most of which have no language grades.

| Group | Usual advantage in percentage points | Mean across assignments | Equal or higher | Share |
|---|---:|---:|---:|---:|
| All 27 paragraphs with approved readings | 4.78 | 1.03 | 81,573 | 22.48% |
| First sample | 5.50 | 1.23 | 93,587 | 25.79% |
| Second sample | 3.74 | 0.73 | 131,214 | 36.16% |
| Arabic | 1.83 | 1.19 | 169,471 | 46.70% |
| Persian | 9.08 | 0.79 | 56,809 | 15.66% |

The comparison with the [pair audit](pair-audit.md) helps distinguish two questions. That audit varied which words occurred together under constraints. This one keeps even the triples unchanged and asks whether the ordinary assignment of distances is special. Neither comparison gave a strong reason to prefer the resulting readings.

### How many matches can a single choice produce?

The conventional count matches **63 of 88** approved edits. Across the assignments the mean is 60.35, with a range of **39 to 77**. In all, 107,120 assignments reached 63 or more. The 88 paired alternatives matched 60 times by the conventional count, against an average of 59.25. These are counts of short openings. No extra words of a continuation enter this comparison.

We also have 87 pairs where one text passed the two language assessments and the other did not. For 19 pairs the conventional count supported only the accepted version. For 13 pairs it supported only the rejected one. The net advantage was six. Of all assignments, 74,547 (20.54%) gave an advantage of at least six. Multiple pairs can come from the same paragraph.

## What the rank means

The ordinary convention was specified independently of the edits. Picking a convention because it fits 77 of them would throw that advantage away. No alternative here was selected for interpretation. These are artificial comparisons. They retain the frequencies of the roots but can change how often one skips a particular distance. We have no reason to assume all nine distances are historically interchangeable. **22.48% is a rank in this set of comparisons**, with no implication about the probability of intentional writing. The same texts and judgments were used in the first study and this retrospective check.

## Verification

After [preparation](replay.md), run the following with a fresh output directory.

```sh
mkdir "$OUT/distances"
python3 -B "$D/distances.py" "$OUT/indexed" "$D/data" "$OUT/distances"
cmp "$OUT/distances/distances.csv" "$D/data/distances.csv"
```

Each score uses integers with a fixed denominator given by **scale**. **Greater** is strict. Add **tied** to get the counts in the table. The SHA-256 digest covers all 362,880 signed integer scores as decimal lines with a final newline, in lexicographic order of the roots needed for distances 1 to 9. The code checks the original match counts, all eight original scores and four complete assignments by direct transformation.

There is also a way to check the mean without generating a single assignment. A requested triple and a source triple must have identical widths and the same places with repeated distances. If they do, each distinct root fixes one entry in the assignment. For example, three distinct roots leave six labels free, giving 720 ways to complete that match. For the same query, two different source triples of measurements cannot occur under the very same assignment. Count distinct compatible triples, multiply by the number of completions and add up the weighted contributions. This calculation agrees exactly with the sum of all scores for each of the eight comparisons.
