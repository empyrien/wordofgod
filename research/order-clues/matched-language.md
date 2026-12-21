# When a missing clause still makes sense

[Four source comparisons](araf-margin-plan.md) · [Sealed sheets and positions](margin-packets.json) · [All 288 judgments](margin-votes.json) · [Selection and grading](margin_read.py) · [Spelling rule](matched-language-plan.md)

The shortest and longest readings of [al-Aʿraf](four-ranks.md) can both be followed as Arabic. A possible jump across matching words leaves a fluent reading. This experiment tests what that observation means for a search for new language. It uses four documentary cases, 24 different comparison families, and controls with ordinary or shuffled words. Each version received two blind readings in separate sessions of the same AI model. Readers did not see the alternative versions or know which join mattered.

### What survived?

| State in the 24 comparisons | Both readers crossed the seam | Both gave a fragment or clause across it | Both accepted the whole span, including lists |
|---|---:|---:|---:|
| A. Intact | 24 | 18 | 18 |
| B. Remove third row | 24 | 17 | 20 |
| C. Remove second row | 24 | 18 | 22 |
| D. Join the beginning of row two to the end of row three | 24 | 17 | 19 |

With an entirely different set of examples, 16 of 16 ordinary sequences crossed the designated boundary, compared with 0 of 16 word permutations. By that easy comparison the readers were excellent at identifying language. Yet none of the 24 engineered changes in D led to a break marked at the join. The corresponding average for the two whole-row omissions was 17.5 connected and 21 whole. A list can survive a real change of meaning.

The four documentary cases had four versions each. All 16 passed both the full-span and crossing tests, including the artificial changes. The cases involve two locations in the Book of Names and two in a visitation for the first believer. They are demonstrations, chosen with knowledge of the readings. For example, a distorted clause in the first case can still be construed by taking an active or passive verb differently. In the last case, the [position of words from a margin](five-quotation.md) matters to the order even though the prayer is readable with the clause in several places. The numerical criteria classify acceptance. They do not establish unique or mutually identical meanings.

### Can an internal constraint catch the break?

We retained the two altered words in opposite rows, so both versions used the same vocabulary. We scored how many letters of each pair remained in their original order, normalized by the geometric mean of word lengths. This is a simple spelling measure with no translation. The first 24 cases helped define it. For the other 191, the primary comparison between the two middle units gave the following counts.

| Text | Prefer the original | Prefer the crossed pair | Tie | Two-test adjusted one-sided tail |
|---|---:|---:|---:|---:|
| Báb | 73 | 51 | 25 | .0589 |
| Bahá’u’lláh | 20 | 17 | 5 | .7428 |

Excluding four cases with twelve-word overlap in the Báb’s sample raised the adjusted tail to .1203. Exact adjacent pairs attested in other families favored the original 48 times and the changed order six times but tied **137** times. The next test [hides the direct pairings](unseen-joins.md).

In a second diagnostic, an unusual loss of similarity in the middle row of three detected the artificial mix of the beloved and worshipped clauses in the first rank. The 0.447 deficit crossed the threshold of 0.4. That example motivated the test. In the first 24 comparisons only two altered middles were flagged. In the next 191, ten altered middles were flagged, along with four B and three C readings with intact middle pairs. The seven false alerts involve six families. [What the manuscripts actually show](unbroken-pairs.md). This tool can prioritize comparisons. Most alterations escaped it.

[Program](matched_language.py) · [Results](matched-language.json) · [Case-level scores](matched-language-ledger.json.gz) · [Subsequent open experiment](two-streams.md)
