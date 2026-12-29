# Can a number supply the part of speech a sentence needs?

Suppose what we have read so far calls for a noun. Could we look ahead for a particular abjad value, then take the word following it without inspecting the alternatives? The key test is whether it works with **different marker words** that happen to have the same value.

**It did not transfer.** The strongest pair in development was 245 for nouns and 306 for verbs. The apparent advantage fell from 14.82 percentage points to 0.56 on the held-out Bahá’u’lláh data. The verb half ran in the wrong direction. On the Báb’s texts the average was 0.17 points. A separate reading test found no new sustained sentence.

## How the comparison works

[Fixed plan](plan.md) · [labels](labels.json) · [sample sizes](data/counts.json) · [every value](test/values.csv) · [decision statistics](test/summary.json)

* Use the first eligible instance of each marker spelling per record, in the same paragraph as its successor. Keep one representative per author and text family. Separate the BH development and evaluation records using the existing splits. Separate the markers too, by sorted letters, and remove overlapping simplified cores. Spelling and value remain fixed. Repeated occurrences of a single noun can otherwise look like evidence about its number.
* An eligible marker type occurs in at least three families. There are 24,695 spelling and language rows across the three panels. Allow a sum to compete only with at least five distinct letter groups on each BH side and some evidence in both languages. Of 337 qualifying sums, 19, 95 and 361 qualify. 5 and 9 have only four development groups each. We still tried 9 directly in the sentence experiment.
* Obtain conservative noun and verb indicators from two external treebanks. Match markers on language, coarse grammatical class, length, frequency and initial form, as detailed in the plan. Calculate both responses relative to comparable words. The selection statistic averages the noun advantage at the noun number and the verb advantage at the verb number. A missing label contributes no hit. The comparison measures detected labels.
* Two controls redo **the entire choice** 1,999 times, once with letter values reassigned within magnitude bands and once with sums reassigned among comparable letter groups. Require both p-values ≤ .01, an average advantage of at least five percentage points, both roles and languages positive and a stronger forward than reverse result.

| Test | Noun advantage | Verb advantage | Average |
|---|---:|---:|---:|
| BH development | +16.11 | +13.53 | +14.82 |
| BH evaluation | +2.23 | −1.11 | +0.56 |
| BB transfer | +0.53 | −0.20 | +0.17 |

All entries are percentage points. Only six noun-number rows and five verb-number rows contribute to evaluation. The two probabilities are .4155 and .3915. Removing the two BB representatives with a family also in BH leaves an average of +0.17 points. All splits hold out data for this test only. The archive has extensive prior use.

### Could the labels miss the signal?

The strict indicators recognized primary labels on 46.3% and 56.3% of held-out Arabic and Persian treebank tokens respectively, with 99.5% and 99.8% accuracy on those selected. The performance on historical prose is unknown. Repeated forms, unwritten vowels and changes in usage matter.

* A second [measure based on contexts](context-plan.md) learned from separate devotional AB texts gives **−0.79 points** on the same held-out observations for 245 and 306. Reselecting on the development set gives 68 and 502, +4.68 points in evaluation and −0.12 in transfer. The two control probabilities are .195 and .1625. [Results and exclusions](context-test/summary.json).
* The [first simulation](test/plants.csv) recovered both planted numbers in 179 of 200 trials under 20% replacement and 200 of 200 at 50% and 100%. A [stricter follow-up](sensitivity.md) also required the entire decision to pass. With 20% signal on every eligible type it recovered the pair and passed in 100 of 100 trials. At 5% this fell to **0/100**, and at 20% confined to a random quarter of letter groups to **3/100**. Two of 100 background simulations passed with spurious pairs. These are model-based sensitivity checks, not a general guarantee. Weak, rare, or context-dependent rules remain possible. [All trials](power/trials.csv).

## Let the words speak

[Rules written before extraction](walk-plan.md) · [every path](walk/paths.csv) · [lengths and comparisons](walk/summary.json) · [masked readings](graded/summary.json)

Start at the first word of the record. Learn from AB whether the last output prefers a following noun or verb relative to their usual rates. On a tie request a noun first, then alternate. Only the request and the marker can choose the next position. Always accept its immediate successor. Continue forward up to eighteen outputs. A path can run out of markers.

| Noun / verb values | BH paths reaching 12 | BB paths reaching 12 |
|---|---:|---:|
| 245 / 306 | 2 | 6 |
| 306 / 245 | 2 | 3 |
| 9 / 19 | 2 | 8 |
| 19 / 9 | 2 | 11 |

The more flexible rule takes the best development estimate among the next nineteen eligible markers, ties to the earliest. Controls exchange the role columns, remap the letter values, shuffle the outputs or use intact prose. The search made 33,912 paths across nine rules on 3,189 BH and 579 BB records. Of these works 196 BH and 296 BB reached twelve outputs in all five comparable streams. None of the eight planned comparisons for the first or next six against the two numerical controls favored the proposed method at the required level. All eight one-sided p-values exceeded .59.

The [119-line reading](graded/screen.csv) took up to four top openings per direct rule per author and eight per author in each longer comparison. The following six were mandatory. Two sets of AI readers gave **0/23** joint continuations for the four direct rules and **0/16** for the flexible one. They accepted 8/8 intact controls, 0/8 scrambled and 12/16 ordinary shortlists. No cross-author family was on the shortlist. In one remapped control, word 29 of BH00012 also appeared in the ordinary calibration text. This overlap was found after selection. The readers are not independent human authorities. A missed line does not prove there is no intelligible language.

## Replay

Use [UD Arabic PADT](https://github.com/UniversalDependencies/UD_Arabic-PADT/tree/r2.17) and [UD Persian Seraji](https://github.com/UniversalDependencies/UD_Persian-Seraji/tree/r2.17), train and test CoNLL-U files at r2.17, named `ar-train.conllu`, `ar-test.conllu`, `fa-train.conllu` and `fa-test.conllu` in `UD`. Match the hashes in [labels.json](labels.json) and observe the terms in the [plan](plan.md). The repository contains no treebank texts. Use a [prepared inventory](../number-readings/prepare.py) as `RAW`. Run from the root with Python 3.12 and NumPy (tested with 2.3.5).

```sh
D=research/roles-and-values
O=$(mktemp -d)
python3 -B "$D/labels.py" "$UD" > "$O/labels.json"
python3 -B "$D/observations.py" "$RAW" "$UD" "$O/data"
python3 -B "$D/transfer.py" "$RAW" "$O/data" "$O/test"
python3 -B "$D/sensitivity.py" "$RAW" "$O/data" "$O/power" 4
python3 -B "$D/walk.py" "$RAW" "$UD" "$O/data" "$O/walk"
python3 -B "$D/read.py" "$RAW" "$O/walk" "$O/packets"
python3 -B "$D/scoring.py" "$RAW" "$O/walk" "$O/graded"
python3 -B "$D/contexts_check.py" "$RAW" "$UD" "$O/data" "$O/walk" "$O/context-test"
```

The scoring step reuses the [recorded judgments](judgments/). Keep re-created packets private.
