# Reproducing the forward reading tests

[Findings](README.md) · [Shared rule](protocol.md) · [Per-work rule](continuation.md)

Use Python 3.9 or newer and the [PI Browser collection at c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection). The [inventory reader](../partial-inventory/inventory.py) checks the archive hashes in the [snapshot](../partial-inventory/snapshot.json). From the root of this repository or the extracted research download run

```sh
python3 -B research/fragments/test.py ../PI_browser/data/collection
python3 -B research/fragments/ambiguity.py ../PI_browser/data/collection
python3 -B research/fragments/continue_test.py ../PI_browser/data/collection
python3 -B research/fragments/audit.py ../PI_browser/data/collection
```

These commands verify the saved results. Run without optimization so Python assertions remain active. The two main tests regenerate the artificial copies locally, compare their SHA-256 digests and those of the answer keys to the commitments, regenerate the forecasts byte for byte, and check the results. No extended copies of the source works are included.

## What the prediction program could see

A separate agent chose the secret positions and donor fragments. It returned counts and the hashes of the synthetic records and keys. Both sides knew the permitted family of positions. The fitting programs read the challenge files but used only the designated fitting positions. Predictions were committed before reading the keys or scoring the respective validation data. This is computational masking. The originals were accessible on disk and earlier projects have studied some of them.

| Stage | Source files | Frozen outputs and checks |
| --- | --- | --- |
| Shared positions | [Sample](sample.py) · [Pair counts and optimization](learn.py) · [Control generator](plant.py) | [Positions](forecast.json) · [Scorer](test.py) · [Results](results.json) |
| Opening ties | [Enumeration](ambiguity.py) | [BB00272](ambiguity.json) |
| Separate positions | [Forecast](local.py) · [Control generator](plant_local.py) | [Positions](local-forecast.json) · [Scorer](continue_test.py) · [Results](continuations.json) |
| Overlap and strongest result | [Audit](audit.py) | [Output](audit.json) |

The [first freeze](https://github.com/empyrien/wordofgod/commit/64b269ef28fdc7b1e7df71af29c7350779d8fb0b) and [second freeze](https://github.com/empyrien/wordofgod/commit/c041e20cbe85e5ea8efb8af0690cd1a66b3c92ed) precede the respective key disclosures. The generators use the seeds stored in the scoring scripts. The forecast scripts use exclusive file creation to protect the recorded predictions.

## Sampling and limits

Hash each inventory identifier after the literal prefix `carry-five/` and reduce the SHA-256 integer modulo three. Group 0 trains the pair counts. Group 1 selects the shared pattern. Group 2 tests it and supplies the longer works for the follow-up. The [exclusion list](../imagery/prior.txt) and eleven further identifiers in the sample code apply to selection, validation and donors. Training uses **all** eligible group 0 paragraphs, including ones from earlier studies. Identical normalized training paragraphs are counted once. Short formulas and overlapping witnesses can still recur.

[Normalization](../blind/predict.py) folds spelling variants, removes vocalization and retains Arabic-script words. Word counts include headings. Record labels are estimates from function words over 570 tokens. A record can contain more than one language. The first validation includes 81 BB and 177 BH records in the Arabic group, 3 BB and 89 BH in the Persian group. The second has 40 BB and 51 BH, then 2 BB and 22 BH. BB and BH are inventory attributions to the Báb and Bahá’u’lláh. No inference about one author’s Persian style should be drawn from these samples.

Training supplied 1,475,403 Arabic and 432,404 Persian pair observations. A pair containing a word with a marginal count below five receives a neutral weight under the [prespecified score](protocol.md), and common combinations can tie at its upper limit. The optimizer keeps the best path per starting and current position. This computes the maximum over all admissible paths without storing a million phrases. Offsets in the JSON are zero-based within each 19-word block. To convert index j and offset d to a word in the first cycle, use 1 + 19j + d. Add 95 per cycle.

## Understanding the controls

The shared-rule control inserts five separate five-word fragments per record, from distinct donor identifiers in the same split. The separate-rule control inserts 60 consecutive words from inside a paragraph under a new random key per record. Both leave at least five words on either side of the donor excerpt. Some donors recur across records. The second test used 88 distinct Arabic and 24 distinct Persian donor identifiers.

In the second control the program got 2,133 of 2,275 Arabic and 487 of 600 Persian validation words right. The individual slot counts and the scores across the four joins between fragments appear in the [results](continuations.json). All four planted comparisons gave p = .0001, the smallest attainable value here. This measures the visibility of an intentionally strong insertion under the specified spacing.

In the follow-up overlap check, 114 of 115 whole targets were absent from eligible training paragraphs. Of the 94 exact recoveries, 93 were in this group. For the stricter subset, we checked all 21 possible consecutive five-word runs in each 25-word target. The report gives the first successful carrier in identifier order for each language. Donors are identified by one-based paragraph and normalized word position. The program only used pairs in fitting.

The additional maximum check takes the largest unaltered 25-word score within each language. For each work count the fraction of its 95 possible starts giving a score strictly below that maximum. One minus the product of those fractions is the chance of at least one score as high, under independent uniform phase shifts. It was .1006 for the Arabic group and .3781 for the Persian group. This check is exploratory. All phase comparisons assume starts are exchangeable under the null. Headings, quotations and ordinary repetitions can break that assumption.
