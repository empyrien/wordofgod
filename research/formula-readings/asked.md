# Does the question pick out a second reading in the answer?

**No sustained reading emerged.** A brief Arabic phrase in one selection makes good sense. The source shows how little of it the numbers had to find.

| In [BH03636 ¶84](https://portlandiator.github.io/PI_browser/?id=BH03636&paragraph=84&lang=original) | 60–63 | 64 | 65 | 66 |
|---|---|---|---|---|
| Original in reading order | ان یسقیک من کأس | فضله | سلسبیل | عطآئه |
| Selection L25 | ان یسقیک من کأس | | سلسبیل | |

The four consecutive words mean roughly “that He give thee to drink from the cup.” The next word in the selection is Salsabíl, the name of a spring. The intervening word means “of His bounty.” The attractive five-word fragment depends on one new join. The [blind reader](data/asked-judge.csv) found no continuous thought in either part of this 41-word selection. This is an example seen after ranking. It illustrates why we separate the links between distant words from phrases the source already supplied.

## A question, a report, and two differences

Claude Code [wrote a procedure](asked_shift.py) prompted by a change of definiteness. Adding the Arabic article ال adds 31. Removing a final ی subtracts 10. Take every word of a reply with either numerical relationship to **any** word of its question, in order, without requiring the same root. Use each position once. The motivation is linguistic. We have no textual instruction to use these two differences in this way.

* [Formal questions](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8) from the Kitáb-i-Aqdas gave a median of zero selected words. Only one of 103 gave at least twelve. The first arm stopped there. We had only one qualifying source exchange in the Báb's inventory. [Original rule](asked-shift-plan.md) · [first counts](data/asked-yield-size.csv).
* The second arm takes a report followed by a quotation in a longer letter. These are existing [editorial divisions](../voices-in-letters/README.md). A report need not be a question, and it can name the topic of the reply. We also tried just the last 50 words of the report and the first 200 of the quotation where possible.
* The first spelling table lost 999 of 1,287 complete exchanges. One unvalued word excluded the entire pair. We found 4,012 instances of the high hamza and two of ھ in the audit. We [fixed two mappings before reading](asked-high-plan.md), preserved the earlier counts and checked both counting and ignoring the high hamza. All previously usable selections stayed unchanged. [New counts](data/asked-high-size.csv) · [positions and spelling sensitivity](data/asked-high.csv).

## Compared with what?

We applied a [fixed language test](asked-order-plan.md) to 1,500 readings of at least 12 words. They overlap. We estimated associations between successive words from a separate collection of ‘Abdu’l-Bahá's writings. At the level of a group we scored **only new joins**. We averaged first within a work, then over works. Higher scores mean better associations.

| Selection | Readings | Works | Observed | Reorder intact stretches | Choose words in similar grammatical contexts |
|---|---:|---:|---:|---:|---:|
| Full | 1,067 | 370 | −2.300 | −2.552 | −2.198 |
| 50 and 200 | 433 | 233 | −2.454 | −2.560 | −2.279 |

The difference between the two comparisons matters. At both lengths, the real order beat every one of 999 rearrangements. But every one of 999 sets of words sampled in comparable contexts did **better**. For example, a run of words after a vocative could be replaced with words after another vocative. The effect persisted on excluding direct affix echoes and on keeping just the first word of each stretch. Even the wrong report, chosen by length in another work, did a little better than the real one. [All variants](data/asked-summary.csv) · [separations](data/asked-gaps.csv) · [individual exchanges](data/asked-panel.csv).

## A single good passage could still have passed

Each case needed at least six words and two runs in each part. We required an opening to pass all three comparisons at 1 in 30,000, then a separate continuation at 1 in 100. Many cases cannot distinguish that many orders. **None passed the opening.** For BH50.BH00177.3 the alternate spelling prompted an extended check. Its first-part tails were .00224, .00565 and .00046. The underlying selection was identical in the two spellings. The difference between initial screens was sampling noise.

| Test | Enough distinct orders for both parts | Passed both |
|---|---:|---:|
| Complete reports | 899 of 1,067 | 0 |
| Fixed lengths | 418 of 433 | 0 |
| Intact prose placed at the full selections | 86 of 100 | 54 |
| Intact prose at the fixed lengths | 99 of 100 | 34 |
| Every other word replaced, both lengths | 185 of 200 | 0 |

The half-disrupted trials measure sensitivity to damage. The shortened test missed about two-thirds of eligible intact passages and failed the planned power check. Even the stronger test missed many ordinary passages. These checks measure recognition at prescribed positions. They say little about the probability that the two differences would find a real passage. [Results by case](data/asked-test.csv) · [eligibility](data/asked-test-size.csv).

We [took four leading cases at each length](asked-blind-plan.md), including the case checked more closely. In four new sessions Claude Code saw 32 items without ranks, sources or a key. It judged all eight genuine comparison passages connected across the cut and none of the eight selections, eight grammatical comparisons or eight rearranged passages connected. These were scores by a model on the strongest of the unsuccessful candidates. [Identities and coordinates](data/asked-blind.csv) · [decisions](data/asked-judge.csv). Y and N answer whether the left part, right part and transition made sense. P indicates ordinary prose and D disconnection.

## Keep equal values together

Claude pointed out an important defect in the comparison. When five words have the same value, the rule must take all five or none. A comparison sampling individual words might break that constraint. For the [next check](asked-tied-plan.md), we kept all equal values together, froze the first 60% of the **quotation**, and used up to five prior selected words to evaluate each new choice in the rest. We included all 1,287 full pairs regardless of earlier eligibility. We held direct spelling echoes fixed and matched on how often each value occurred and which kinds of word it represented.

Of these, 943 pairs from 349 works allowed at least 100 choices, with 45,589 scored links in the actual reading. The table gives the fraction scoring at least as high, including the observation. A low fraction in all three comparisons was required.

| Alternatives | All eligible | Leave out the seven works in the reading panel |
|---|---:|---:|
| 999 draws preserving equal values | .416 | .357 |
| 99 sets of similar reports from other works | .52 | .47 |
| 99 different pairs of numerical differences | .45 | .39 |

The real reports and the proposed differences place close to the middle. This is an exploratory follow-up using familiar texts. The alternative reports and differences need not be exchangeable with the original reports or cover the same cases. Treat the table as relative ranks under the stated models. [Cases](data/asked-tied-cases.csv) · [50 comparisons per report](data/asked-tied-matches.csv) · [other differences](data/asked-tied-offsets.csv) · [ranks](data/asked-tied-summary.csv) · [coverage of each trial](data/asked-tied-distribution.csv) · [affix counts](data/asked-tied-affixes.csv).

## What an independent audit caught

Claude reviewed the scoring code without the result tables. The comparisons preserve the order of the reply while changing the positions selected. They test associations with the report. A single value in a report can select two groups in the answer. Our first randomization need not keep these two groups together. The comparisons with other reports and offsets apply the numerical rule itself. None of the three ranks supports an advantage. They share data and assumptions.

There are other limitations. Repetition of the same word, differences in how far apart occurrences lie, unequal selection weights, a zero score when a simulation has no links, and the varying set of eligible replies can change the comparisons. For a substitute report there are at most 49 comparison reports, against 50 for the real one, and there can be another from the substitute's own work. Counting possible sets is an upper bound on effective support. We checked the design for missing links. No eligible **actual** reading lacked links. The reader and the authors of the code did not interpret any change as a new reading of a Tablet.

The earlier array bound provided for subtractions up to 25. The maximum in the study was 19. A larger subtraction could exceed the buffer in a future run. We now compute that bound from the specified offsets. Repeating the calculation on all 1,287 pairs gave a byte-identical result file.

## Reproduce

From this directory use the [prepared corpus](../partial-inventory/README.md), the [complete official XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml) as BOOK and a separate PRIVATE directory. The study used the XHTML with SHA-256 `5ce725c72ffa07947c725cdea956a178917e158bfd3d803bd1f667b353b8c80d`. The reading judgements are fixed observations. The commands regenerate the stimuli and the numerical comparisons. Use Python 3.12 and NumPy 2.3.5. The local files include source text, numerical arrays and reader prompts.

```sh
mkdir -p "$PRIVATE/inner" "$PRIVATE/tied"
python3 -B asked_yield.py "$RAW" "$BOOK" data
python3 -B asked_high.py "$RAW" "$BOOK" data
python3 -B asked_panel.py "$RAW" "$BOOK" data
python3 -B asked_test.py "$RAW" "$BOOK" data "$PRIVATE/selections.csv"
python3 -B asked_blind.py "$RAW" "$BOOK" data "$PRIVATE/inner"
clang++ -O3 -Wall -std=c++17 asked_tied.cpp -o "$PRIVATE/tied/run"
"$PRIVATE/tied/run"
python3 -B asked_tied.py "$RAW" "$BOOK" data "$PRIVATE/tied" "$PRIVATE/tied/run"
```
