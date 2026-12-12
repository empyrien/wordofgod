# Reproduce the abjad step tests

[Report](README.md) · [What the Báb wrote](sources.md) · [Original protocol](protocol.md) · [Replication plan](replication.md)

Use Python 3.9 or later. Put [PI Browser revision c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) next to this repository. The [inventory reader](../partial-inventory/inventory.py) verifies the archive digests. From the root of the repository or extracted research download, run these commands without Python optimization.

```sh
python3 -B research/word-steps/run.py ../PI_browser/data/collection
python3 -B research/word-steps/check.py ../PI_browser/data/collection
python3 -B research/word-steps/detail.py ../PI_browser/data/collection
python3 -B research/word-steps/clues.py ../PI_browser/data/collection
```

Each command reconstructs the corresponding files and compares the bytes. The first rebuilds the synthetic copies and their keys with the released seed, checks both hashes against the initial protocol, verifies the choices, and scores the paths. The public data contain coordinates and statistics. The programs build source passages locally.

| Stage | Procedure | Data |
| --- | --- | --- |
| Initial choices | [Input and step definition](inputs.py) · [Choice code](forecast.py) · [Control generator](generator.py) | [Frozen choices](choices.json) |
| Primary comparisons | [Scoring](run.py) | [Summary](results.json) · [5,726 paths](paths.csv) |
| Shorter works and mechanism | [Checks](check.py) | [Cohorts, decomposition and controls](follow-up.json) |
| Exploratory language checks | [Variants](detail.py) | [16 comparisons](detail.json) |
| Source passages and mnemonic | [Search](clues.py) | [Counts and coordinates](clues.json) |

## Record selection and conventions

The [first commit](https://github.com/empyrien/wordofgod/commit/823bacdd5f31a00c740e91276e618a1fd552081f) fixes the original rules, choice program and decisions. The [second commit](https://github.com/empyrien/wordofgod/commit/5fa275db734e1f6ac0120d755e640c6d013bdd78) fixes the follow-up after reporting the first result. A separate agent produced both secret files for the single calibration challenge. Neither key information nor donor coordinates entered the choice program. Because candidates can overlap, this test measures recovery under a concealed rule, not perfectly unseen words.

The selection uses the earlier [hash split and function-word classifier](../fragments/sample.py) with [word-pair counts](../fragments/learn.py) trained on group zero. Groups one and two supply the tests. The earlier fragment study’s extra list of previously visited identifiers was not used for the openings. Eighteen BH opening records are on that list. An independent audit reconstructed all 700 BH opening paths for the units rule, both score columns for the 693 scored paths and the count of 654 complete paths. Two extra records had duplicate opening sequences of 241 words. For the shorter follow-up we screened against opening overlaps of 241 words with training records, longer records and previously selected shorter records, excluding one of 844. Five further trajectories stopped before five words. The collection includes excerpts, variant texts and mixed languages. An inventory number is not a guarantee of an independent work.

A position in [paths.csv](paths.csv) is one-based in the normalized record. Base zero means the full value. Interior start is the initial selection before advancing past the reserved boundary. The positions field lists the words actually scored. Control positions refer to altered copies. Exact control keys can be regenerated from the seed in [run.py](run.py). Scores in the CSV are millionths of the pair score, with empty fields for readings shorter than five. Offsets in the frozen JSON are zero-based relative to the interior segment.

We use the project’s [spelling folds](../fourteen/counts.py) on the [normalized text](../blind/predict.py). One character, the high hamza U+0674, especially affects Persian eligibility. For the primary test no unknown character receives an invented value. The path stops at an unvalued word. The stricter comparison needs every potential step defined. An exploratory variant counted this high hamza as one in the abjad calculation without changing the stored word for language scoring. This expanded the Persian remapping samples from 39 to 216 original and from 46 to 163 shorter records.

## Diagnosing a positive result

The main statistic gives every qualifying path equal weight. For every nonadjacent transition x to y, the [pair model](../fragments/protocol.md) considers the count of the pair and the marginal counts of x and y. To find the part attributable to the marginals, recompute the score at zero pair count while keeping both marginals fixed. Subtract that baseline from the actual score to obtain the increment from seeing this pair. The two parts sum to the total up to rounding.

For the remapping check, the reference includes the actual assignment and 999 other assignments of steps 2 through 10. The mapping of 1 stays fixed everywhere. The original score ranks 827th of 1,000 in the longer group and 305th in the shorter, counting ties against it. The fully valued samples differ from the broader samples in the first test. However, their advantages against gap shuffling alone were still +0.0876 and +0.1370 respectively.

The language checks were conducted after the two scheduled comparisons. Using the existing spelling convention on fully valued passages, the remapping fractions were .779 and .327 for Arabic and .843 and .363 for Persian, longer group first. Including the high hamza as one yielded .400 and .286 in Persian. Counting each distinct letter only once within each word was an additional exploratory application of the Báb’s operation on a set of letters. Across all sixteen exploratory comparisons the smallest reference fraction was .224. No reading was selected from these comparisons for interpretation.

The gap-shuffle comparison does not preserve which words initiate a jump of one. It should not be reused alone to support a linguistic claim. The remapping comparison preserves this feature but does not guarantee equal jump frequencies, and neither procedure directly measures meaning. The [source example](sources.md) motivates asking what information a rule preserves beyond a total.
