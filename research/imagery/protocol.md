# A blind test of imagery, vocabulary and order

December 11, 2026. In the [previous study](../semantics/README.md) we guessed three theological terms that occurred later in a paragraph. The Báb’s immediate glosses instead concerned a tree, a link and fire. The preceding paragraph had supplied that image. That example suggested two separate hypotheses.

1. The preceding image predicts which Arabic words occur, regardless of order.
2. Given those words scrambled, the preceding theological subject predicts their order beyond what their usual sequence predicts.

All judgments about the test design, lexicons, topic labels and weights are human or model choices. The forecasts themselves follow fixed calculations. No hand-picked alternative spellings or synonyms receive credit.

## Independent roles and two samples

Two readers located six sequences each, supplied only the [safe descriptions](cues.json) to the analyst and sealed the answer files. They saw the answers. The forecasting procedure had access to the preceding context, the prompt labels and the length and broad grammar of each set. The order task alone also received the correctly spelled terms sorted by Unicode. The forecast file thus reveals the word sets in its order columns. It is generated and committed unopened before inspecting targets or scoring.

The cases include one scriptural interpretation, analogies, prayers and a proclamation. They are purposive, not a random set of twelve interpretations. B1 is the closest direct case. B2 belongs to an earlier cited work and will be separated from the fresh cases. All other selected records were absent from the previous written reports. None of the earlier 126 targets is eligible. The readers’ working-file SHA-256 digests are in [the forecast code](fit.py). The source archive and public coordinates are the reproducible reference, rather than the readers’ extended excerpts.

**Larger comparison.** A separate automatic screen starts with records whose first hexadecimal digit of SHA-256 of `img-v1/` plus the inventory identifier is below 8. Remove the [prior records](prior.txt) and selected works. Keep the first qualifying series in each record. The [frozen filter](sources.py) looks for exactly three distinct forms beginning with ال, linked by separate or attached و, in one paragraph. The conjunction itself is removed. Require at least ten preceding tokens, a concrete marker within 60, a theological marker within 120, and no listed Persian function word within 60. Context stops at the beginning of the preceding paragraph. These are spelling rules. They do not identify language, metaphor, or a theological interpretation with certainty. We checked only aggregate counts during development. After finalizing the lexicon and removing repeated unordered triples by first record in identifier order, 207 remain. This sample tests transfer to ordinary coordinated lists. It cannot stand in for direct interpretations.

## Forecasts from other works

Train on the remaining records outside the held-out split and reader selections. Remove an entire training record if it shares any ten consecutive normalized words with a test case’s preceding 60 tokens. Divide each training record into nonoverlapping blocks of 64 words, dropping final blocks shorter than eight. Pool both authors. No training decision uses a target word or target order.

The reader prompts are mapped to fixed [image and subject classes](fit.py) before seeing the answers. The automatic test uses the nearest three distinct classes of each kind, or fewer if unavailable. The vocabulary screen requires at least three letters and occurrence in at least three training blocks. Common function words and spellings with specifically Persian letters are filtered. Each model receives the same broad article or suffix restriction in a case. No grammar tagger is assumed.

**Predict the set.** Let N count training blocks, a the blocks with the candidate word, and b the blocks containing both the word and any supplied image class. Rank by

`(N × b + 20 × a)² / a`

This is a squared smoothed co-occurrence score divided by background frequency. Twenty is a fixed smoothing weight. Break ties by frequency, then Unicode. Take as many distinct spellings as there are target positions. The neutral rank uses a alone. Score the size of the multiset intersection with the actual words. Also report exact set matches, literal image reuse as a simple comparison, and how many hits were absent from the entire preceding 60-token window. An unfilled slot is a miss. The spelling convention is the [project normalization](../blind/predict.py).

**Predict the order.** For each pair of distinct supplied words, count which first appears earlier in each training block containing both. The neutral score gives each block weight 1. In the theological model, a block sharing at least one named subject class receives weight 5 and all others weight 1. The signed vote is the weighted difference divided by one plus total weight, rounded to millionths. Sum the votes for the implied pairs in every possible sequence. Select the maximum. Break ties by lowest SHA-256 of the space-joined sequence. Count an exact match only if every position is correct, and report tied maxima separately. Also score the full pipeline by applying that ordering rule to the words predicted from imagery alone.

**Abjad check.** Independently calculate the [Eastern sums](../fourteen/counts.py) of the visible image tokens in the preceding 60 words after removing one leading definite article. Keep other attached letters. Restrict the image ranking to words of the same values, excluding words identical to a cue after that article removal. This asks whether another word of equal value follows. No target total, offset or choice among alternative hamza weights is supplied. This is an exploratory comparison.

## Decision rule

The twelve reader selections are descriptive. For the 207 automatic triples, the two primary statistics are total exact words recovered without regard to order and number of completely correct orders given the true bag. For each statistic require improvement over its neutral model and a one-sided probability below .025 (Bonferroni for two questions, family .05). Permute image sets or subject sets among whole records within author, keeping answers and grammar fixed. Use 9,999 reallocations with Python Random(20261211), the same allocations for both tasks, ties counted against the hypothesis and one added to numerator and denominator. Conditioning on the correct bag is essential for the second test. For order, each displaced subject is applied to the original case’s bag. The randomization assumes the clues can be exchanged within author under the null. Shared genre or quotation can also produce association. Neither a small probability nor recovery of a published reading would establish intentional encryption.

The first commit preserves the inputs, all forecast words and orders, and this rule. Later inspection of successful examples, overlaps, blind spots and spelling variants cannot change the primary scores.
