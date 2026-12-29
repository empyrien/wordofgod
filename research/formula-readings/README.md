# What changes inside a repeated prayer?

[December handoff and open tests](december-pause.md) · [Research checkpoint](checkpoint.md) · [The chapter of Unity](highest.md) · [The Prayer of the Tens](tens.md) · [After the quotation](after-unity.md) · [A manuscript comparison](cup.md)

**The surest reading here is an opening written a second time.** In the Báb’s [prayer for the beginning of each night](https://portlandiator.github.io/PI_browser/?id=BB00256&paragraph=2&lang=original) the prayer asks for blessings on one letter at a time. Read those letters in order. They give the four words at the top, through all 19 places. This example was already on the [project record](../letter-streams/README.md). We used it to test harder questions.

| Question | Outcome |
|---|---|
| [Can the dawn prayer predict words paired with those letters at night?](night.md) | All three specific assignments at 4–6. Twelve of nineteen nouns matched literally. The predicted refrain failed in all nineteen positions. |
| [Can the earlier prayer tell us when an attribute will change to its description?](columns.md) | The five new forecasts all failed. The two kinds of words recur in a few related prayers, sometimes side by side. |
| [Do the words after the names say something in that order?](columns.md#what-follows-the-names) | No order passed. The same check identified 31 of 40 controls made from ordinary prose. |
| [Can the meaning be new, with no second text to match?](joins.md) | An independent test of the joins between consecutive fragments qualified two works. Neither opening passed. It missed 30 of 40 positive controls. |
| [Does an opening leave a trace in ordinary vocabulary after explicit letter names are removed?](night.md#can-we-read-the-letters-without-their-names) | The test failed even in the prayer with the complete opening. |

## How we got to the two prayers

Claude Code wrote a [reader](slots.py) for markers like “he said”. A text might introduce a piece of an older passage, comment, introduce another piece, and continue. We ask if the same recurring word can lead a reader forward through another work. This first test can find only language with a surviving parallel. The [other tests](joins.md) allow for wholly unfamiliar wording.

The [rules](plan.md) allowed up to ten locally frequent opening words in each work. Compare the seven letters immediately after each opening with seven letters anywhere in the collection, even across a word boundary. Follow a path with at least eight successive matches covering at least 100 letters from the first start to the last. Each step must span at least twice as much space in the longer treatment. We limit common phrases, discount identical preceding letters and compare with both reversed and displaced readings.

In 23,211 inventory works and 114 Qur’ánic chapters, 15,197 works offered 42,012 possible opening words in context and 1,106,900 positions after them. After excluding matches inside one family, 6,168 groups of nearby matches supplied enough distinct positions. **Eleven** passed the numerical screens. They reduced to just **two** host families. Both were also selected in the run that allowed self-matches.

| Marker in the longer treatment | Text with the corresponding list | Hits | Letters actually accounted for | Occurrences of the marker skipped between first and last |
|---|---|---:|---:|---:|
| [BB00207](https://portlandiator.github.io/PI_browser/?id=BB00207&lang=original), الله | [BB00678 ¶29](https://portlandiator.github.io/PI_browser/?id=BB00678&paragraph=29&lang=original), words 1168–1214 in the work | 12 | 84 of 182 | 5 |
| [BB00201](https://portlandiator.github.io/PI_browser/?id=BB00201&lang=original), لاَسئلنك, in a repeated request | [BB00258 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00258&paragraph=5&lang=original), words 296–391 | 11 | 77 of 298 | 1 |

In both cases ordinary devotional lists account for the resemblance. Only the seven-letter segments were read. The gaps are substantial. For example the second result leaves **221 letters** in the matched interval unread. The short initial word is a location marker. It supplies no instruction to add the missing material.

The numerical bound in [the results](data/candidates.csv) assumes chance order among a fixed set of hits. The presence of a familiar sequence of divine attributes violates that assumption. These scores cannot serve as probabilities for discovering hidden guidance. The [positions](data/paths.csv) show which letters can be checked independently, even if a better explanation is found.

## How much could this reader detect?

* [Known commentaries](data/summary.json). The commentary on Joseph gave a longest qualifying-cluster path of three to súrih 12, too few. The two works on the Cow gave 16 and 153 individual matches respectively, neither with an eligible cluster to súrih 2. Commentary can proceed in order without following this specific rule. The planned commentary test remains inconclusive.
* [Inserted examples](data/parallel-controls.csv). We put 66 words of an existing paragraph into another text in 22 groups of three, each after the same marker, with 24 filler words after each group. The original was still in the collection. We required at least eight matched locations in the correct interval of the correct work. **18/20 Arabic and 19/20 Persian**, including at least eight correct offsets in each recovery. **0/40** for the same triples in random order. This is a favorable test of scattered quotations. The 100 artificial examples were all detected.
* [A more difficult control](joins.md) took source passages out of the collection. The loss in sensitivity is important when judging how far a negative result extends.

## Replay

Use the [inventory and manuscript preparation](../numbered-copies/README.md#reproduce-the-tables), [earlier texts](../nineteen-rivers/short.md) and the same Qur’án JSON as in the [earlier checks](../nineteen-rivers/echo.md). RAW contains forms.tsv, records.csv and catalog.csv. PREP contains the 53 prepared witnesses. OLDER is the tab-separated original-language comparison set. Use Python 3.12 and NumPy. The output tables give positions, counts and short lexical forms. No public copy of the full transcriptions is required here.

```bash
D=research/formula-readings
OUT=$(mktemp -d)
export PYTHONHASHSEED=47
python3 -B "$D/measure.py" "$RAW" "$QURAN" "$OUT"
python3 -B "$D/joins.py" "$RAW" "$OUT"
for arm in synthetic parallel ordered shuffle score
do
    python3 -B "$D/controls.py" "$RAW" "$QURAN" "$OUT" "$arm"
done
python3 -B "$D/marks.py" "$RAW" "$OUT"
python3 -B "$D/night.py" "$RAW" "$OUT"
python3 -B "$D/shade.py" "$RAW" "$PREP" "$OLDER" "$OUT" "$QURAN"
python3 -B "$D/zone_gate.py" "$RAW" "$OUT"
python3 -B "$D/columns.py" "$RAW" "$PREP" "$OLDER" "$OUT" "$QURAN"
python3 -B "$D/echo.py" "$RAW" "$PREP" "$OLDER" "$OUT" "$QURAN"
diff -rq "$D/data" "$OUT"
```

Small changes in floating-point scores with different numerical libraries can occur. Keep the input order, spelling rules and paragraph boundaries fixed. The project had used these collections previously. The plans separate what was already visible from the comparisons specified in advance.
