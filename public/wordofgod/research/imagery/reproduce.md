# Reproducing the image and order tests

[Report](README.md) · [Selected cases](selected.md) · [Comparison sheet](comparisons.csv)

Use Python 3.9 or later. Check out the [PI Browser data at revision c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) alongside this repository. The [reader](../partial-inventory/inventory.py) verifies the source archives. From the repository root, run

```sh
python3 research/imagery/score.py ../PI_browser/data/collection
python3 research/imagery/epithets.py ../PI_browser/data/collection
python3 research/imagery/audit.py ../PI_browser/data/collection
python3 research/imagery/export.py
```

With these arguments the programs verify the stored files. The first two rebuild the forecasts, check the frozen bytes and score the same targets. The third checks disjoint source records, pair counts, the distribution of guesses and the extra comparison at paragraph ends. The fourth rebuilds the comparison sheet and the selected case tables. The analysis uses no downloaded language model and no alternative guesses after unmasking.

## What was fixed and what was seen

Two independent selection contexts inspected the originals and prepared answer files. Only the [descriptions and grammar](cues.json) were read on the prediction side before the first freeze. The [initial program](fit.py) verified the two private working-file digests, took their locations, and constructed the cases from the original texts. The published [coordinate list](coordinates.json) lets the same samples be recovered without the extended excerpts. Each entry gives the inventory identifier, the one-based paragraph, then one-based token positions after normalization. The program reading the corpus necessarily sees the original words. It passes only the allowed inputs to each forecast function. This is a computational masking procedure, not a claim that the documents were inaccessible.

| Stage | Files |
| --- | --- |
| Source filters | [Lexicons and extraction](sources.py) · [Earlier records](prior.txt) |
| First run | [Protocol](protocol.md) · [Forecasts](frozen.json) · [Scoring program](score.py) · [Answers and permutation counts](outcomes.json) |
| Second run | [Protocol](second.md) · [Program](epithets.py) · [Forecasts](second.json) · [Answers and permutation counts](second-results.json) |
| Later checks | [Audit](audit.py) · [Results](audit.json) · [Table export](export.py) |

The first git commit is [46695d8](https://github.com/empyrien/wordofgod/commit/46695d80e49a4bb05e507f5f5fcac7a16d2f48e5). The follow-up is [29724aa](https://github.com/empyrien/wordofgod/commit/29724aa4fbbdf937e25c7c07f96415bb7cf8c44a). The first prediction file has SHA-256 `af61a33c0114f0071bd82f242b89c454dc86c4bdff330344389729c5b6d8e05f`. The second has SHA-256 `8d184ada1734e61606bcb4d03fedfdf43d7962482a326439d49dab1032118c73`.

## Reading the comparison sheet

The sheet includes 12 selected readings, 207 distinct first-screen triples and all 783 eligible follow-up records. Filter the second study to **distinct** to obtain the 299 primary rows. Repeated word sets in that study remain visible. The earlier 53 duplicate first-screen sets were discarded during extraction.

Image and subject columns use the first Arabic marker in each class as its label. These labels can differ from the actual words in the preceding passage. The literal matching image terms and their abjad values are separate columns. Word guesses are ranked lists. Only the order columns receive the true bag of words. The complete prediction orders the model’s own image guesses. In an order column, a tie count above one means a deterministic hash picked between equally scoring orders.

The word forecasts use shared spelling rules. They do not resolve every Arabic clitic, distinguish each homograph or infer all Persian and Arabic constructions. Lexicon membership is a proxy for a concept. The prior record exclusion is based on cited identifiers and the earlier answer register. Selection, marker definitions, weights, grammatical filters and the later illustration were judgment calls. The final numbers come from the fixed programs.
