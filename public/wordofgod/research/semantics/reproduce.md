# Reproduce the masked reading scores

[Report](README.md) · [All prediction rows](forecasts.md) · [First protocol](protocol.md) · [Follow-up protocol](retry.md)

## What was hidden

Two readers had access to the Báb and Bahá’u’lláh originals respectively. They located the examples and prepared answer files, then supplied descriptions with no answer lists to the forecasting side. One forecaster saw the subject and a separate forecaster received the ordered letters or expressions and grammatical task alone. Two further forecasters tried the mixed local clues. These were separate AI contexts. The forecasters' inputs were different by design, and their judgments can differ independently of the cues. The later forecasts followed review of the first answers. The historical texts themselves are public.

The first forecast commit was [e9c6cb0](https://github.com/empyrien/wordofgod/commit/e9c6cb057211b290710a099d9db7768cb068bd6c). The second was [f45db6c](https://github.com/empyrien/wordofgod/commit/f45db6cee994f9b1babbfe4ef5d32f3c6172720b). Each was pushed before the corresponding answers were unmasked to the forecasters. The commits preserve human-readable forecasts, prompts and hashes of the selectors’ working files. The hashes identify those files. They cannot rule out prior knowledge. The published [answer index](targets.json) contains only the target words and their locations. It omits the long excerpts and working notes, so its hash differs from the selectors’ files.

## Run the checks

Use Python 3.9 or later, this research directory and the original collections from [PI Browser at the pinned revision](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection). The [inventory reader](../partial-inventory/inventory.py) checks the collection archives against the saved checksums. From this repository root, with PI Browser checked out alongside it, run

```sh
python3 research/semantics/score.py ../PI_browser/data/collection
```

The script reads each answer by its one-based paragraph and one-based position after [normalization](../blind/predict.py), verifies it, and independently recalculates ranks and summary counts. It also checks the allocation of local subjects and recomputes the two frequency lists. It compares both outputs to the saved files. Add `--write` only to regenerate those two outputs. The arithmetic is reproducible. The original language-model guesses are fixed inputs.

| Material | Files |
| --- | --- |
| First forecasts | [Cues](cues.json) · [With subject](theme.txt) · [Without subject](letters.txt) · [Mixed subjects](paired.json) |
| Additional forecasts | [Cues](retry-cues.json) · [With subject](retry-theme.txt) · [Without subject](retry-letters.txt) |
| Frequency comparison | [Program](usage.py) · [Predictions](usage.json) |
| Verification | [Program](score.py) · [Locations](targets.json) · [All scores](results.json) |

## Reading the evidence

The source links in [the comparison tables](forecasts.md) open the original language. English glosses in the report are working summaries. These are transcriptions with possible variants. Two passages were also checked against manuscript images, B1 in INBA 69 and R2 in INBA 67. The scoring text remains the pinned transcription in every case. Arabic and Persian letter forms can differ visually after removing vowel marks. The spelling policy does not collapse related roots or ignore the definite article. The written ligature in S8 position 27 counts as a single label in the prompt. We keep even unusual transcription forms, including نبوه in S3 and الحيات in B6.

The three observations about the initials in B6, the wording in the paragraph preceding R2 and the later occurrence of the R2 guesses followed inspection. They do not alter the scores. The analysis does not supply missing-word totals from the answer key. It measures the contribution of a proposed semantic constraint under the supplied letter and grammar conditions.
