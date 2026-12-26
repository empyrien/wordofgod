# Reproduction and statistical audit

Run from this directory using Python 3.9 or newer:

```sh
python3 -B audit.py ../../.work/raw "$(mktemp -d)/audit"
```

The audit reads the two previously saved trial tables as well as the prepared raw files. It reconstructs the record, family and split index, fits the original model on splits 0–1, uses split 2 to recover the original weights, builds the frozen model on 0–2 and re-extracts each reported opening and ending. The frozen word classifier and scoring table implementation is imported from `contrast.py`; the interval calculations, extraction of scored terminal pairs, four-way arithmetic, scope checks, counts and comparison to the saved results are separate. The output is aggregate JSON without words or record identifiers. This is an implementation and statistical audit, not a fully independent language model.

## Main panels

Wins, losses and ties below refer to whole exchanges, each consisting of two original and two swapped joins. The rate assigns ties half credit. The other author's panel (AB) is descriptive only. Every panel's panel-level counts and estimates are in the machine-readable output.

| Split | Language | Arm | Wins | Losses | Ties | Half-credit rate |
|---|---|---|---:|---:|---:|---:|
| 3 | Arabic | Next | 371 | 148 | 4 | 71.32% |
| 3 | Arabic | Gap | 316 | 289 | 3 | 52.22% |
| 3 | Arabic | Recall | 442 | 12 | 190 | 83.39% |
| 3 | Persian | Next | 194 | 109 | 3 | 63.89% |
| 3 | Persian | Gap | 139 | 156 | 3 | 47.15% |
| 3 | Persian | Recall | 202 | 15 | 107 | 78.86% |
| 4 | Arabic | Next | 381 | 143 | 9 | 72.33% |
| 4 | Arabic | Gap | 301 | 296 | 7 | 50.41% |
| 4 | Arabic | Recall | 444 | 14 | 187 | 83.33% |
| 4 | Persian | Next | 190 | 131 | 1 | 59.16% |
| 4 | Persian | Gap | 148 | 167 | 3 | 47.01% |
| 4 | Persian | Recall | 219 | 7 | 104 | 82.12% |

The held-out Arabic next results exceed the predeclared 55% lower-bound requirement in both splits (66.90% and 68.02%). The Persian lower bound declines from 57.76% to 53.02%, which fails the frozen replication criterion despite remaining above 50%. BH supplies most of the deciding data. BB alone has 37 and 39 Arabic next exchanges and just one and two Persian next exchanges. The AB next results are directionally similar but were never part of the decision. Individual calibration fails in both languages and both splits. The calibration checks a single orientation from each exchange and uses the split 2 reference pool. Its failed sensitivity means that none of these findings provide a valid method to classify a single join.

The main arms contain different matched exchanges. An opening and its paired endings are always reused in the four scores of one exchange, so any purely additive opening or ending score cancels. The reported difference-of-means uncertainty between next and gap assumes that these arms are independent, although some families occur in both arms. The audit also reports a conservative lower bound for this difference, allowing arbitrary covariance between the two means under their marginal variance estimates. These bounds do not account for possible dependence between different families or selection effects. The normal intervals are also unreliable for very small individual-panel counts; some are wider than the probability scale.

Topic matching requires at least two distinctive stems in common, no shared four-word run in the wider windows, and no common content stem or two-word run between the opening and ending sides of any of the four joins. The code searches at most 400 eligible-other-family candidates in a shuffled cell, then chooses the greatest weighted normalized shared-vocabulary score of the successful candidates scanned. It does not establish the globally closest partner. The wide-crossing topic control checks whether greater weighted shared vocabulary on the unaltered sides could explain the result. This uses the model's approximate stems and does not exclude semantic or syntactic confounds. For Arabic the lower bounds in the neutral-or-adverse vocabulary subset are 68.17% and 69.83%, and for Persian 60.53% and 52.53%.

The punctuation gate is uninformative about the original editions. Both frozen runs report zero punctuation marks in the prepared forms, so all next rows in both deciding languages qualify as punctuation-free. The equality of matched punctuation codes can be checked in the prepared corpus; punctuation may have been stripped upstream. Neither the marks control nor the model can establish that effects are independent of punctuation in the original texts.

The global forms dictionary is read before the partition-specific model is built. Its inventory includes spellings from the held-out splits, while fitted frequency, class association and pair counts use only the allowed training records. This means the holdout is strict for training associations and weights but is not a sealed vocabulary inventory. The present audit opens both already reported evaluation splits for checking. It makes no claim of independent discovery from a previously untouched corpus.

## Verified run

The final audit checked all 23,220 raw record headers. There were zero families crossing splits, zero within-arm family reuses, zero incorrect panels or cuts, zero known terminal pairs in the unseen arms, and zero disagreements in channel scores, total scores, credits, wide-topic scores, or reported intervals. The independent forms-file cross-check found all 10,900 distinct selected paragraphs, with exact agreement at all 958,491 prepared token positions. No listed punctuation appeared anywhere in those form tokens.

On split 3, 2,853 families appear in both next and gap. On split 4, 2,927 are shared. The covariance-bound lower limits for the Arabic next-minus-gap difference are 10.15 and 13.07 percentage points; the Persian equivalents are 4.15 and −0.24 points. The Arabic locality conclusion remains robust to this particular uncertainty adjustment. The Persian replication already fails its frozen primary threshold, and its reserved locality contrast is also inconclusive under the conservative covariance bound. There is still no individual-join validation.

The audit output is `audit.json` in the requested fresh output directory.
