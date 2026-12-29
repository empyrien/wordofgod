# Do the letters in a circle pick words on the same radius?

**The known alignment of names is easy to see. We found no comparable reading of the outer prayer.** In the Cambridge example, 18 of 19 initials match in the recorded orientation and at most five match after any turn. In the separate three-band design the best uninterrupted stretch we actually read was two words. Two bands cannot supply even eight in a row under this rule, regardless of where we put the sector boundaries.

## What a match means

The [two circles](../alignments/circles.md) are different objects. The [Cambridge names](../alignments/names.md) suggest a question about the other one. They supply no instruction to use this rule there.

Take [the Báb’s outer prayer, BB00381 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=5&lang=original). Join 14 detached conjunctions to the following word, giving 77 units from 91 tokens. Take just the first 19 individually written letters in each of [¶¶8–10](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=8&lang=original). In each sector, take the first word beginning with its letter after removing marked conjunctions and articles. Keep prepositions. A gap stays a gap. Start at sector 1, proceed in order and stop at 19. The [parse](parse.md) and [word decisions](initial.tsv) preceded alignment.

The [proposal](alternatives.md) asked for two independent readings of the sector divisions. We have just one [guided transcription](../alignments/sectors.md). This makes the alignment a pilot. A separate calculation below covers **every** division into nonempty sectors in the same order, including implausible ones.

```text
sector    01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19
¶8         ·  ●  ·  ·  ·  ·  ·  ●  ●  ·  ●  ·  ·  ●  ·  ●  ●  ·  ·
¶9         ·  ●  ·  ·  ·  ·  ·  ·  ·  ●  ·  ·  ·  ·  ●  ·  ●  ·  ·
¶10        ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ●  ·  ·  ·  ·  ●  ●
```

| Band | Matches in order, with sector numbers | Longest run | Turns at least as full, including the drawing |
|---|---|---:|---:|
| ¶8 | 2 السموات · 8 و الإرادة · 9 ليس · 11 قد · 14 الأبصار · 16 و الإختيار · 17 العزيز | 2 | 8/19 |
| ¶9 | 2 و الأرض · 10 دافع · 15 ملكوت · 17 العزيز | 1 | 7/19 |
| ¶10 | 13 لا · 18 ينطق · 19 الملك | 2 | 18/19 |

Of 361 ways of turning ¶9 and ¶10 independently, 286 filled at least as many places in total. These are descriptive ranks. [Every turn](summary.json) is recorded, including the sensitivity check omitting insecure letters. The displayed words with intervening gaps do not constitute a sentence. We stopped before a reading trial as the specified minimum was eight consecutive matches.

## How much could a misread boundary change?

After the initial counts we fixed a [sensitivity test](bounds-plan.md) and [controls](checks-plan.md). For a run of eight, the initials must occur in order within the prayer, with room for every other sector. This permits exact bounds without sampling. In the optimistic column, let every doubtful letter be anything that helps, even when those choices are unlikely together. The numbers of doubtful letters were two, eight and four respectively.

| Longest possible run | Guided or each cut moved by 1 or 2 | Same, optimistic | Any cuts | Any cuts, optimistic |
|---|---:|---:|---:|---:|
| ¶8 | 2 | 3 | 9 | 11 |
| ¶9 | 1 | 3 | 5 | 7 |
| ¶10 | 2 | 2 | 4 | 4 |

There are 125,288,932,441,604,200 ways to put 18 boundaries in 76 spaces. Even for ¶8, a run of eight would require moving at least one boundary by **31 joined units** or **17** with all doubtful letters free. A sequence fitted that way would have no independent support from the picture. The bound fixes the word order, start, direction, spelling convention, definition of an initial and requirement that all 19 sectors contain words. Other conventions are outside its scope.

The [observed Cambridge comparison](checks.json) recovered the known sequence with a single mismatch at 18, a longest run of 17 and rank 1/19. The accompanying [Throne Verse](../index-table/circle.md) gave four matches and rank 13/19. These familiar examples check the apparatus. The [original limitations](limits.md) were written before running these controls.

## Reproduce

From the repository root prepare the [word files](../number-readings/prepare.py) and the [pinned Qur’án file](../index-table/results.md). Set RAW and QURAN to their absolute paths and D to an empty directory. Use Python 3.9 or later.

```sh
cd research/sector-initials
python3 -B test.py "$RAW" "$D/first"
python3 -B bounds.py "$RAW" "$D/bounds.json"
python3 -B checks.py "$RAW" "$QURAN" "$D/checks.json"
python3 -B check.py "$RAW" "$D/fresh"
cmp summary.json "$D/first/summary.json"
cmp bounds.json "$D/bounds.json"
cmp checks.json "$D/checks.json"
cmp check.json "$D/fresh/check.json"
```

The first [calculation](bounds.json) checked 5,184 small exhaustive examples. A separate [proof](proof.md) and [implementation](check.py) agreed on all these maxima and minimum displacements and checked 13,760 artificial cases by enumeration. Its [certificates](check.json) include examples reaching the bounds. The implementations share the transcription and parse. Neither supplies a second manuscript witness.
