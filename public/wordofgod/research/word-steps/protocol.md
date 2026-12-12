# Does the word just read point to the next word?

Freeze this plan and the per-record choices before opening the second agent’s answers or measuring any unaltered path outcome. Only the first 228 words per interior segment can enter the choice. The public originals have been available to earlier projects. This is a fresh computation on previously studied material.

## Direction and numerical conventions

At a selected position i in the normalized record, sum the written Eastern abjad values of that word to give A. The next position is i + A. The five shorter alternatives advance by the positive remainder 1 + ((A − 1) mod m) for m in 4, 7, 10, 19 and 106. Thus 1 gives the immediate next word and a multiple gives the full modulus. These are experimental conventions. Nothing is inserted, reversed, wrapped or moved into another work. A heading counts if present. An unvalued word stops further steps. Include the final word reached.

Use the [existing letter values](../fourteen/counts.py) and [normalization](../blind/predict.py), the pinned [inventory](../partial-inventory/snapshot.json), the two existing [word-pair models](../fragments/learn.py) and their [record split and language filters](../fragments/sample.py). Earlier controls have not modified the source archives. The language score is local pair familiarity with no thematic or theological input. The training records have hash class zero. All checks below use other identifiers.

## Fixed openings

Take records with at least 475 normalized words and an Arabic or Persian classification on the first 475. Run each of the six rules from the first word up to 25 words, within the entire record. Count all starts, short paths and full paths. At least five selected words are needed for scoring. This variable-length criterion keeps the large literal jumps testable. Report completion separately. Keep the two author groups separate. Within each author, pool the two language scores with equal weight per scored record and give the language counts. Use the first eligible BH identifier in lexical order that completes the units path for a worked example.

## A rule and start inferred inside each text

Independently of any opening result, take words 1141 through 1615 of nontraining records wherever this segment has an Arabic or Persian classification and all 475 words are valued. This is past the earlier fragment study’s extraction windows. For each segment consider 19 starts and four bases (4, 7, 10, 19). Choose the highest sum of the eleven pair scores in the first twelve selections, including ordinary neighbors. Break ties by smaller base then earlier start. Even the longest candidate prefix ends at segment position 228 or earlier.

For unaltered text continue from this selection using the same rule until the first word past segment position 228. Score 13 consecutive selections starting there, wholly beyond every candidate prefix. The first selection is at most position 247. The thirteenth is at most 475. No further choices are allowed. The starting point 1141 is a testing boundary with no claimed textual significance.

## Two outcomes and a matched comparison

The main score per path is the mean trained pair weight for steps **greater than one**, rounded to millionths. This removes the direct benefit of reading ordinary adjacent words. Assign zero if none. Keep a descriptive score that includes neighbors. For each path compare the main score to 99 shuffles of its own successive step lengths (Python Random seeded from the string step-v1/condition/rule/PIN). Keep the original at index 0 alongside these 99 alternatives. They have identical start, end, length and counts of each jump. The comparison disrupts which word specifies which gap. It need not imply exact exchangeability in natural prose.

For each author and each of six fixed rules plus the separate interior test, take the mean of the main scores. Independently select one of the 100 scores for each record 9,999 times with seed 66371, records sorted by identifier. Use the fraction at least observed with a plus-one correction. Also check whether even a single work stands out using the maximum across all records in that group on each draw. Apply Bonferroni across **28** tests (two authors, seven rules, two statistics), threshold .05/28. Report the languages and number of steps to show the limits of each comparison. Results in discovery records and short paths should be interpreted cautiously. These tests concern this spacing family and language score only.

## Blind calibration

A different agent made altered copies of the same 475-word segments using a secret base from the four short rules and a secret start among the first 19 positions per copy. Each copy contains a 25-word run from inside a paragraph in a different nontraining record outside the carrier set. The agent wrote each word before calculating the next distance. Commitments for the two files are

- challenge.json `c8ff43909f43b10c0dc7ef82dff46eb2b3d13e2c66a6c9431e68a1e246f53c3b`
- key.json `043d2f71c1977bb55ebfcc14c0590053ed47c5fa665d1bbe581ea9857b91badd`

Use the same 76-way choice on these altered segments. Count exact rule, exact rule and start, full 25 words and final 13 words. Also count exact positions for the final 13 selections. Paths that start differently can merge. A competing prefix may traverse words from the true continuation, so this benchmark concerns recovery under a secret key. The natural validation past 228 has a stricter separation. As a sensitivity check, compare the known 25-word inserted paths with the same shuffled-jump procedure. This control is distinct from evidence about the original records.
