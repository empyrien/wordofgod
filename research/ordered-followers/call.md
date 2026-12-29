# Can the word just read choose the next Tablet and word?

**The rule failed on the unmodified texts.** It did recover long pieces of ordinary Arabic planted in the same kind of material. The strongest unmodified selection was poorer than 758 of the 999 comparison maxima allowing ties. Among all 24 assignments of the four numbers the chosen assignment came last. [All comparisons](data/call-banks.csv) · [One outcome](data/call-evaluation.csv) · [Positions](data/call-positions.csv)

## How one step works

Suppose the current word has fewer than four letters. Take the next Tablet offering a word worth **6** followed by another word. Use only the very first such follower. Its form tells us what to seek next. There is no choice based on the meaning of the next word. Never move past the end of the volume. The reader can start at any offered position and each start counts in the search.

| Form of the previous selection, first applicable rule | Next number | Usual marker in the training works | Frequency at first eligible occurrence |
|---|---:|---|---:|
| Shorter than four letters | 6 | و | 2,958 of 2,962 |
| A possible definite article | 41 | الي | 1,311 of 2,854 |
| A possible suffix | 11 | هو | 1,691 of 2,918 |
| Remaining words | 110 | علي | 2,320 of 2,720 |

The numbers and assignment came from [3,074 other Arabic works](call-plan.md) following [Claude Code’s proposal](call.py). We set aside 768 for prose samples. [Mapping scores](data/call-maps.csv) and [marker counts](data/call-markers.csv) make one limitation clear. Selecting 6 is almost the same as selecting the conjunction و. A different volume can also have a different favorite spelling. For 11 the calibration host favors يا. Even an attractive result might be explained by ordinary grammar.

## How hard was it to recognize Arabic?

1. With [variable length](data/call-power.csv) and five percent of placements omitted, the search detected and located 6, 8 and 11 of 20 planted samples of 16, 32 and 64 words respectively. Even if all words were planted, the winning route included every intended position in just 3 of 20 attempts. A fluent shorter string could win. [Changing a single placement](call-loss-plan.md) could also send a reader to the wrong Tablet. Starting at the known origin, 826 of 876 altered paths with room left eventually rejoined the intended one. Median time among those rejoining was four steps. [Losses](data/call-loss-summary.csv).
2. [Requiring exactly 64](call-length-plan.md) improved matters. Of 40 new intact placements, 38 passed, as did 11 of 40 with pairs in the wrong order. A [test of both ways of breaking into pairs](call-pairs-plan.md) kept all 60 intact in the next set. One scrambled pair sample, 47 groups-of-four samples and 58 groups-of-eight samples also passed. [Lengths](data/call-length.csv) · [Pairs](data/call-join.csv).
3. We [reused the same 60 for development](call-blocks-plan.md), checking every starting offset for four- and eight-word groups as well. For example, a phrase can read well for four words and then break when it meets the next phrase. Giving extra weight to connections two words apart helps detect some of those breaks. [Development](data/call-phase.csv).
4. The [final test on 80 new placements](confirm-call-plan.md) used the rule through groups of four as its minimum for opening the archive. The stronger groups-of-eight requirement remained in place for any claim.

| Fresh placements in the calibration volume | Through four | Through eight |
|---|---:|---:|
| Intact prose | 73/80 | 59/80 |
| Shuffled words | 0/80 | 0/80 |
| Shuffled pairs | 0/80 | 0/80 |
| Shuffled groups of four | 4/80 | 0/80 |
| Shuffled groups of eight | 69/80 | 1/80 |
| Prose with 5% omissions | 60/80 | 32/80 |

[All cells](data/call-confirm.csv). The first control only just meets the allowed false positive count for groups of four. The second recognizes too few genuine passages. We cannot rely on either to decide the fate of damaged language on its own.

## The unmodified texts

Twelve [volumes](data/call-volumes.csv) supplied 5,699 possible starts between them after reserving the calibration book. The best 64-word string came from INBA 19. Its score was −20.918 before accounting for the search and −33.395 after. The independent sets of 999 reordered and relabelled searches equaled or exceeded it 758 and 568 times respectively. One local test at pairs would have passed. At least one offset in groups of four and eight failed by a wide margin. The language criterion was fixed before opening those results. We have no case to offer a sentence. These results concern only this exact rule, the specified spelling convention and the available ordered texts.

### Repeat

Use the same RAW as [the first experiment](README.md). In this directory run the following scripts in sequence with Python 3.12 and NumPy. Supply a fresh existing output directory. The last argument to the final script should be a private scratch file.

```sh
for test in calibrate_call call_loss length_call pair_call block_call confirm_call
do
  python3 -B "$test.py" "$RAW" "$OUT"
done
python3 -B read_call.py "$RAW" "$OUT" "$PRIVATE"
```
