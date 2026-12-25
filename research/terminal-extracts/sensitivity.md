# Do the main numbers change when repeated wording is removed?

Status: `sensitivity.py` is written but has not been run. There are no results here, and I make no forecast of their direction.

`python3 -B sensitivity.py RAW OUT`

## What is being checked

I take the "main calibration numbers" to be the primary comparison in `audit.py`: how often all three opening joins of a set are supported by phrases of three or more words found in two reference families. This is given for written and exchanged sets of Bahá'u'lláh and the Báb, in splits 1 and 3. If you meant other numbers, this file does not answer the question.

Two points about the figures you quote:

- **35 of 1,092** counts works that match *another work in the sets*. It does not count works that match the *reference*, which is where support comes from. The script reports both.
- **0 of 168** describes the excerpts shown: 24 words from one work, or four words from each of six. It does not describe the works they come from. The 168 excerpts belong to 24 *pairs*, so 48 sets.

## Definitions

**Bridge.** A passage of 20 words or more in two catalogue families, as `membership.py` finds it. Exact passages have 20 identical normalized words. Near passages allow up to three unmatched words between identical runs of five or more. I include both because, as I read `membership.py`, your 35 and 0 of 168 include both. All five splits and all three panels are searched.

**Text group.** Families connected by bridges, directly or through a chain of other families.

## The five versions

| Version | Test sets | Support counted by |
|---|---|---|
| `audit` | The audit's own | Catalogue family |
| `local_sets` | Drop each block holding a work that matches another work in the sets | Catalogue family |
| `local_words` | Same as `local_sets` | Catalogue family, with every repeated word in the reference hidden |
| `disjoint_works` | Built again from works whose whole text group lies in their own split, one work per group | Catalogue family |
| `disjoint_groups` | Same as `disjoint_works` | Text group |

`local_words` is the local analysis, limited to actual matches. `disjoint_groups` is the transitive one: no bridge is left between a test work and any other split, between two test works, or between two units of support. Splits 0, 2 and 4 together form one reference. They may still share passages, but families that do so count once. The other two are steps on the way, so that a change can be traced to its cause.

A whole block is dropped in the local versions because its six works supply each other's exchanged pieces. Blocks that stay are not altered.

No family is moved to another split. Moving one would change what was held out after results were seen. Works are removed from the test side, and the reference keeps its text. In the transitive version, 'Abdu'l-Bahá's works are not used as test works, but his records remain in the reference and can form bridges.

## How to read the output

| File | Content |
|---|---|
| `summary.csv` | Checks, group sizes, matches, rating pairs, decisions, memory |
| `numbers.csv` | Every main number for each version and split, beside the audit's, with the change |
| `yardstick.csv` | The change in the main difference, beside ordinary variation |
| `works.csv` | One row for each of the audit's works: its matches, group and use |

1. **Resolve any `RESOLVE FIRST` line before using a number.** The script rebuilds your 1,092, 35, 168 and 0, and compares them. Also compare the `audit` rows with your `audit.json`; they should be equal.
2. Read `written_minus_exchanged_fixed_order_mean` for each split, with its interval.
3. Compare the change with `yardstick.csv`. For `local_sets`, `random_sd` is the variation expected if the same number of blocks were dropped at random. For `disjoint_works`, the works are drawn at random 1,000 times from the audit's pool, with the same number from each split, language and panel. `share_as_far` is the share of draws at least as far from their mean.
4. Look at `largest_group_share_of_all_words`. If one group holds much of the corpus, `disjoint_groups` is too strict to be informative: many separate works then count as one.

`local_words` and `disjoint_groups` can only remove support from a set, never add it. A lower support rate there follows from the method and is not a finding. The *difference* between written and exchanged sets can move either way.

**Reporting.** Give all five versions for both splits, whatever they show. If a split has fewer than 20 blocks, the audit's rule gives no decision, and "too few blocks" is the result. An interval that now includes zero may only reflect fewer blocks, so report the change as well.

## Checks in the script

- Sets, support and intervals come from `audit.py`'s own functions, so versions differ only in their input.
- After the transitive selection, a second search with a different method looks for any 20 identical words left between splits or between test works. It should find none. The same search checks the exact matches among the 1,092.
- The faster count used for the random draws must reproduce the audit's result in every block.

## Constraints

- **The second search covers exact passages only.** Near passages rest on `membership.py` alone, which limits common seeds, so some altered copies will be missed. "Every bridge" means every bridge this method can find.
- **Shorter repetition remains.** Formulas and quotations under 20 words are untouched and may be what supports many joins.
- **Removal is selective.** Works with bridges may differ in length or genre from the rest. The random draws match split, language and panel, not length or genre. `summary.csv` gives median lengths before and after.
- **`local_words` is strict.** It hides all copies of a repeated passage, including the first, and any phrase touching one. Some independent support is lost with it.
- **The versions share most of their data.** They are not five separate confirmations.
- **Ratings cannot be recomputed.** They are not in this folder. `works.csv` gives the pair number, so you can repeat your summary without pairs whose works lie in a group that crosses splits.
- **Memory and time are not measured.** Large tables are built one after another and then released. The script prints its peak and warns above 1,500 MB, but does not stop itself.

## Evidence and analogy

The evidence is limited to repeated words at listed positions and the change in the counts. Keeping related texts out of both sides of a test is a practice borrowed from other fields. It is a reason to run the check, not evidence that repetition affected these results. A bridge does not show who wrote a passage, which copy is earlier, or whether both quote an older source. Support by a repeated phrase is not a judgment that a join is grammatical or meaningful.
