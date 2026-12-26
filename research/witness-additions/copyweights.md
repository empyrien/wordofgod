# Why abjad can appear to recover a passage

Suppose two scribes give us slightly different spellings. We have nineteen words in one copy. Which of several passages in another copy goes with those words?

Add up the letters and take the passage with the nearest sum. **Traditional abjad did better than most arbitrary tables in two samples.** A control that leaves just six letters untouched largely closes the gap. A table built simply by giving low numbers to letters that vary frequently does better still. These comparisons explain how a numerical success can arise in texts that already mean much the same thing.

## A small example

In the project's abjad table **ه** and **ة** each count for five. If a transcription changes one to the other, the sum stays exactly the same. A fully shuffled table usually destroys that equality. In 205 of the test queries the only change to the letter counts is an exchange between those two letters. This condition allows other differences in order. The conventional table scores **99.5%** in those queries. Shuffled tables average **51.3%**. Give those two letters the same value, selecting from the tied weights, and shuffle everything else. The mean rises to **99.8%**. This check was devised after seeing the main results.

The two letters illustrate part of the effect. In the broader test the six most variable letters were **ا ه ي ة ل و**. They accounted for 49.1% of the absolute changes in letter counts. The six were chosen on earlier material.

## Two stages

1. [The repeated formula test](refrain-plan.md) located intervals whose counterparts could be identified by text. In 45 families of writings of the Báb and Bahá’u’lláh, 507 paired intervals have different letter strings. Family-weighted credit for the nearest abjad sum is 74.73%, compared with 63.92% for nearest length and 67.08% on average for 999 random weight tables. The one-sided comparison gives .032, or .064 after adjustment for two tests. Using the value only inside length ties gives 71.03% versus 69.83% for random tables, adjusted .129. [Full results](refrains/results.json)
2. [Before testing different works](weights-in-copies-plan.md), we set aside the 269 marker records and their families, plus BH00729. We took blocks of 39 words, always using the central 19 as the query. The ten words at each side provide exact anchors. We required their nearest 18 letters to occur once each in the volume. A candidate had to be in the right direction and within 30% letter edits of the query. There had to be at least six aligned passages in sequence. This is a **favorable near-copy task**. Nineteen specifies a fixed window. No other window size competed against it.

Use the volume with the most matches, breaking ties by the lower volume number. Each changed query competes against **all** placed passages in that record including the unchanged ones. The number of choices varies, averaging 22.6 per scored record for the two authors. An exact tie among four gives a correct answer one quarter credit. We average by record and then by family, giving each family equal weight. The percentages below are mean scores. Read them as averages across families.

| Test panel | Queries | Families | Letter length | Traditional | Random table | Six fixed | Learned from variation |
|---|---:|---:|---:|---:|---:|---:|---:|
| Báb and Bahá’u’lláh together | 7,943 | 763 | 42.9% | **69.4%** | 58.8% | 67.6% | **79.3%** |
| Bahá’u’lláh | 7,534 | 742 | 43.0% | 69.6% | 59.1% | 67.9% | 79.5% |
| Báb | 409 | 21 | 40.0% | 62.5% | 45.7% | 58.2% | 71.7% |
| ‘Abdu’l-Bahá, comparison | 224 | 17 | 53.6% | 64.4% | 63.6% | 71.2% | 80.6% |

We already used text similarity to qualify the pairs. Within the selected panels the actual letter-edit distance retrieves every one. High retrieval of familiar text is a weak test of a means of finding unfamiliar language.

## Which control matters?

Each permutation assigns one weight table to **all** the queries and their candidates. All 34 entries are shuffled as a multiset, including the Persian additions and equal values. The score of the true table is compared with 999 tables under each rule. Ties count against it, with a one-count correction. The reported adjustments apply to these three primary comparisons only.

| Assignment of the shuffled table | Mean score | One-sided probability | Holm-adjusted |
|---|---:|---:|---:|
| Unrestricted | 58.76% | .041 | .123 |
| Shuffle within groups of similar letter frequency | 62.59% | .062 | .124 |
| Keep the six most variable letters fixed | 67.64% | .406 | .406 |

The primary comparison does not pass a 5% threshold. In the smaller Báb panel alone the first two give .036 each after adjustment within that panel, and the six-fixed comparison gives .163. These are subgroup results in just 21 families. No adjustment for searching across subgroups is included. The difference in denominators between authors is substantial. Reversing direction in the combined panel gives 69.8% versus 67.8% with six fixed. Using value only to break length ties gives 56.9% versus 56.7%.

## What the controls do and do not show

The learned table assigns the smallest available value to the letter whose **count** changes most often in the calibration pairs, the next smallest to the next most variable, and so on. It knows neither religion nor word meanings. It uses the same multiset of conventional values. All calibration pairs, including controls, inform that one table. The result is compatible with common spelling differences and transcription noise. We have not measured the reason behind any individual change. The fixed-six check does not exclude small remaining effects.

The [post hoc breakdown](variants/decomposition.csv) separately treats change in order with identical counts, exchange between the two forms of h, other changes confined to the six letters, and the rest. Those rows have their own family denominators. One cannot add their scores. The repeated run uses fresh permutations for the diagnostic conditions. For the 5,307 intervals in the last group conventional weights give 56.9%, the six-fixed control 53.4%, and learned weights 70.0%.

The second stage uses 52 volumes. All 26 volumes in the first numerical comparison occur again. There is no overlap in assigned families. Of 7,943 query strings, 7,932 are distinct, and 20 occur verbatim somewhere in the excluded families. This is a transfer to other records with common copying traditions. It cannot substitute for replication in unrelated manuscripts.

[Programs](copyweights.py) · [Held-out coordinates](copyweights/positions.csv.gz) · [Calibration](copyweights/calibration.csv) · [Score for each record](copyweights/scores.csv) · [All comparisons](copyweights/results.json) · [Diagnostic code](variants.py) · [Reproduction instructions](README.md#replay)
