# Reproducing the name and fragment study

[Report](README.md) · [Original protocol](protocol.md) · [Wider trial](wide.md)

Use Python 3.9 or newer, without optimization, and the [PI Browser collection at c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection). From the root of this repository or the extracted archive, run

```sh
python3 -B research/name-fragments/model.py ../PI_browser/data/collection
python3 -B research/name-fragments/transfer.py ../PI_browser/data/collection
python3 -B research/name-fragments/calibrate.py ../PI_browser/data/collection
python3 -B research/name-fragments/wide_score.py ../PI_browser/data/collection
python3 -B research/name-fragments/subsets.py ../PI_browser/data/collection
python3 -B research/name-fragments/six.py ../PI_browser/data/collection
```

The commands compare reconstructed files to saved bytes. Both calibration scripts regenerate their own challenge and answer files locally and check both digests and prediction files. The [inventory reader](../partial-inventory/inventory.py) verifies the [snapshot](../partial-inventory/snapshot.json) and uses public records with publication or manuscript references. The data omit long source passages.

| Step | Code | Data |
| --- | --- | --- |
| Báb names and candidate sets | [Extraction](model.py) | [Name labels, values and short source readings](source.json) |
| Unaltered tests | [Transfer](transfer.py) | [Census, name bands and outcomes](transfer.json) · [Matching paths](paths.csv) |
| First 120 cases | [Generator](generator.py) · [Forecast](forecast_names.py) · [Score](calibrate.py) | [Predictions](predictions.json) · [Answers and results](calibration.json) |
| Next 120 cases | [Generator](wide_generator.py) · [Forecast](wide.py) · [Score](wide_score.py) | [Predictions](wide-predictions.json) · [Answers and results](wide-results.json) |
| Additional checks | [All letter subsets](subsets.py) · [Allow articles](six.py) | [Subset data](subsets.json) · [Six names](six.json) |

## What was fixed

The [first commit](https://github.com/empyrien/wordofgod/commit/606d5186f4906b0db8a02705aa1585b71bee906b) contains the source values and inventories, the two length rules and the first predictions. The forecast script was subsequently renamed from predict.py to forecast_names.py to avoid an import collision with the normalization module. The [second commit](https://github.com/empyrien/wordofgod/commit/68f3c6b31306d4cc249b4731c09a25070718a660) records the first results and locks the wider predictions. A separate agent generated the calibration inputs. The program could access the public corpus, but the forecasts did not receive donor locations or answer paths. These are tests of computational recovery under controlled conditions.

The name screen uses the next normalized word after the literal two-token marker in BB00003. It can miss alternative styles of heading or include ordinary words. It does not require that each label be an independently attested divine epithet. The first occurrence in archive order supplies the example coordinates for each distinct reading. Inventory characters follow the [normalizer](../blind/predict.py). The [numerical folds](../fourteen/counts.py) apply to values only. For example, distinct written variants can contribute the same number. A reading with an unvalued letter is ineligible.

## Text comparisons

The consecutive census includes both corpora and is descriptive. One of the Báb’s four-word groups, [BB00254 ¶30](https://portlandiator.github.io/PI_browser/?id=BB00254&paragraph=30&lang=original), has the same sum as [الخير, BB00003 ¶764](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=764&lang=original), 841. Its grammatical boundaries were not specified by the author. The inventory attached to that sum in this experiment was obtained by searching the Báb’s corpus for the sum, not by an explicit instruction linking the passages.

For the forward search we exclude hash class zero, which trains the [pair model](../fragments/learn.py). The [language screen](../fragments/sample.py) applies to the whole paragraph. Of 7,570 eligible name and record combinations, 21 duplicate name and continuation pairs were removed. The remainder includes 6,183 Arabic-classified and 1,366 Persian-classified opportunities. The same work can contribute multiple different labels. The most frequent, الله, contributes 4,649 windows, so the comparison weights label rates equally. Each shuffle reassigns whole value and inventory packages among active labels in bands sorted by value. Overlaps, ordinary expressions, transcription differences and uneven name frequencies limit the exchangeability of the assignments.

The CSV uses one-based positions within a normalized paragraph. A path appears once for each screen passed and several paths can make the same words. A ten-row inventory result covers seven opportunities. An independent implementation checked the seven resulting readings and compared the optimized search to complete enumeration on 60 test cases. Four readings used a different group of words from every BB source example for that set. None of those four gave positive weights to both word transitions. A zero hit count does not rule out the family of explanations.

## Calibration and limitations

The first 120 donors were selected from hash class 1. Each triple was cut from inside a paragraph, outside training, and excluded as a complete reading from the Báb’s candidate list. The separate carrier paragraphs came from class 2. This procedure was repeated for the wider test after excluding all first-round donor and carrier IDs. Repeated wording is still possible. Answer and prediction offsets are zero-based inside the carrier. Donor paragraph and first-word numbers are one-based. The second generator’s original passage is reconstructed locally for comparison and is not included in the published key.

In the wider test, 69 of the target triples were absent from all eligible training paragraphs. The number alone recovered 21 of these. Adding the no-repeat restriction recovered 51. Three correct letters or the complete set recovered 60. The BB inventory list recovered 11. In the full sample, the three-letter and full-set conditions recovered the same 106 word triples. A candidate existed in 16 and two untouched carriers respectively. In one of those background cases the same words were already available in the carrier. A background match indicates that the method can yield a reading without deliberate insertion.

The optional subset check evaluates every choice of one, two or three distinct letters from each planted answer. Each case has equal weight irrespective of the number of subsets. The resulting mean recovery rates are 82.4%, 84.9% and 86.5%. The corresponding percentages giving an answer in the original carrier are 40.7%, 24.7% and 14.0%. Repeated subsets of one target are dependent. The check with articles on the six names was also added after the original results.
