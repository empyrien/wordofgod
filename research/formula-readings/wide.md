# When numbers and the words on either side disagree

**This rule usually made the choice worse.** Widening the vocabulary gave it many chances to succeed. In Bahá’u’lláh's works the numerical rule changed 6,909 decisions. This corrected **24** errors and spoiled **1,159** correct readings. In 5,726 other changes it exchanged one wrong word for another.

[Plan and decision criteria](wide-plan.md) · [Python calculation](wide.py) · [Compiled independent count](wide_counts.cpp) · [Six comparisons](data/wide-summary.csv) · [All choices](data/wide-choices.csv) · [999 alternative numberings](data/wide-random.csv)

## What was hidden

We chose one position mechanically per paragraph of at least five words. No words from that paragraph contributed to the baseline model. It could choose **any** word found in the other paragraphs of the same work. Across 25,791 locations that gave 12,566,336 choices. Each work was the longest qualifying member of a family outside the [earlier set](four-values.md).

The first choice came from how often a word appeared after its left neighbors and before its right neighbors. The other choice gave priority to an outside passage with the same **three abjad values**, in the same order. The Báb's prepared long works were the outside source for Bahá’u’lláh, and conversely. All three spellings had to differ from their counterparts. Ties kept the better linguistic estimate. When neither choice could supply a word absent elsewhere in that work, the miss still counted.

| Author | Works | Locations | Word available | Context correct | With numbers | Reverse direction | New hits | Hits lost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bahá’u’lláh | 1,284 | 17,510 | 9,919 | 2,924 | 1,789 | 1,801 | 24 | 1,159 |
| The Báb | 243 | 4,217 | 2,891 | 1,427 | 876 | 897 | 4 | 555 |
| ‘Abdu’l-Bahá | 352 | 4,064 | 2,086 | 628 | 361 | 390 | 2 | 269 |

For Bahá’u’lláh the net change was −1,135, with a 95% whole-work resampling interval from −1,217 to −1,056. The whole-work gains for the other two groups were negative too. With the central three-word phrase absent from the remaining paragraphs, the direction remained negative in all three. The ordinary table failed to outperform the alternative tables. The upper tails for improvement were .978, .920 and .956 before adjustment. No inference about a signal in the opposite direction was planned.

The two counters agreed on every winning index and its support for the conventional mapping. Letter counts and reversed order offered no rescue. This argues against **maximizing the number of unrelated numerical triples** to identify a word in a gap. Choosing from a single specified manuscript by a fixed pointer remains a different test. The failure does not put bounds on meanings in these texts.

## What happened to the earlier gain of 536 words?

The [preliminary one-word rule](missing-plan.md) had beaten a simple pooled-frequency guess. The [closer comparison](data/missing-interval.csv) multiplies the two contextual counts, with half a count added on each side. This rewards support from both sides while permitting one-sided answers.

| Bahá’u’lláh | Decisions | Strict intersection | Pooled | Product | Difference vs product, 95% interval in percentage points |
|---|---:|---:|---:|---:|---:|
| All qualifying | 7,968 | 3,935 | 3,399 | 3,915 | +0.25 [−0.27, +1.29] |
| Unseen central triple | 4,610 | 1,431 | 1,288 | 1,436 | −0.11 [−0.53, +0.87] |

The 536 additional words become **20** against the stronger baseline, and **five fewer** on the unseen subset. The Báb's works show 49,478 right of 77,447 against 48,486 for the product, changing to 5,183 against 5,234 for unseen triples. The standalone count for the Book of the Spirit is already included in the Báb's results. The additional rule dividing by raw frequency favored rare words too heavily and lost substantially. All of these comparisons are exploratory. Some works have thousands of correlated prompts.

The [rival implementation](rivals.py) retested [every decision](data/missing-rivals.csv), checked a prompt directly by full search in each of the 372 contributing works and resampled all eligible works including those producing no decisions. Numeric zeroes in its upper-tail column denote rounding at twelve decimal places.
