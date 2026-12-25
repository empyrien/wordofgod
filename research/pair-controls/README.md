# Six well-formed pairs

**In an exploratory calibration of 23 passages, the written card was favored in 12 of the 12 that differed, which reaches the original line. The planned trial of 24 was not completed.** The control measures how consistently four AI readers recognized the genuine continuation of eight consecutive words when a comparison combined those same words with two distant pairs from the same work.

The [original plan](test.md) could fill only 23 of its 24 places, as recorded in [locked.json](locked.json). The [amendment](amend.md) preceded the readings and preserved the selection settings and original thresholds. The [audit](audit.json) identifies the empty place as slot 8, Bahá’u’lláh, Arabic, familiar, split 3. No second passage in that cell was matchable even before other families were removed. There were 46 distinct cards and 92 readings at each stage. The four fresh AI sessions, in reader order, used gpt-6.2-sol, gpt-6.1-sol, gpt-6-sol and gpt-6.1-terra at low effort. Readers 1–2 and 3–4 formed separate panels, with one panel seeing the written continuation and the other seeing the matched placebo. There were no missing ballots.

## Primary outcome

| Matched outcome | Passages |
|---|---:|
| Written alone passes | 12 |
| Placebo alone passes | 0 |
| Both pass | 0 |
| Both fail | 11 |
| Total | 23 |

A card passes only when both readers enter C and independently give the same nonzero attachment positions for both ending units. The original two-sided exact sign test requires at least 10 of 12 differing passages to favor written. All 12 favor written (p = 0.00048828125). If a hypothetical 24th passage favored placebo, the amendment's descriptive robustness line is 11 written-favored passages among the present 12. This is also met. The observed difference is +12 passes out of 23.

## Planned descriptive results

| Measure | Rare written | Rare placebo | Familiar written | Familiar placebo |
|---|---:|---:|---:|---:|
| Strict pass | 8/12 | 0/12 | 4/11 | 0/11 |
| Both verdicts C, irrespective of links | 8/12 | 0/12 | 8/11 | 1/11 |
| Strict pass, excluding flagged passages | 7/9 | 0/9 | 3/9 | 0/9 |
| Both C, excluding flagged passages | 7/9 | 0/9 | 7/9 | 0/9 |

No reader reported recognizing a card in either stage. All five passages noted in the [custodian's pre-reading checklist](checklist.md) are treated as marked for the exclusion table (2, 9, 11, 15 and 24). This deliberately includes all minor uncertainties recorded there. Two placebo cards received B, one vote each (cards 104 and 119). No written card received B.

The written pass rate was 12/23 (52.2%) and the placebo pass rate 0/23. The amendment's line for missing more than half the genuine prose does not apply because even if the empty place failed, 12/24 would pass. Eleven genuine cards still failed. Written cards led in both familiarity tiers. The rare advantage of eight reaches the descriptive five-pass line within that tier, while the familiar advantage of four is unresolved given the possible outcomes for the missing passage. Comparing rare with familiar directly, the written-pass gap is four if the missing familiar card fails and three if it passes; the placebo-pass gap is zero or one. Neither gap consistently reaches five. Zero placebo passes in 23 leaves the pre-specified rounded upper 95% limit of 15%. No additional significance tests were run.

## Agreement on what was said

Seventeen cards received two C verdicts (16 written, one placebo). The lone placebo, card 213, had similar glosses of an invocation involving divine knowledge, witness and will. Its readers chose different first attachment points, 8 and 4, so it failed the strict rule.

A qualitative comparison of the archived English glosses flagged card 107 as clearly expressing different propositions. Reader 1 asks why the beloved changed his face, while reader 2 states that he did not change it. The attachment votes also disagree. Three further cases merit caution. Card 105 differs in active versus passive creation but agrees on protective purpose and a subsequent fight. Card 202 differs in the referent of praise but agrees that speaking truth aims at elevation of religion. Both passed. Card 204 differs in statement versus purpose-clause readings of the taking action and failed the strict rule. The other 13 C/C cards broadly agree on the thought, with some lexical, temporal or syntactic ambiguity. This post-reading audit did not change any score and is based on the archived glosses. It is not an independent check of Arabic or Persian grammar.

## Scope

These AI readers detected genuine continuity more consistently than the matched placebo continuations in this draw. The two uncertain glosses among passing written cards illustrate the distinction between identical reported attachment positions and agreement on every feature of meaning. Four models can share training and systematic reading errors. The source audit found some uncertain word division, register or voice and changes of address. Written ending words were slightly shorter on average than placebo ending words in both tiers, which was recorded before reading as a possible clue. The study also favors matchable, non-repeated prose and may miss authentic fragments that cross sentence boundaries.

The 23 matched passages preserve the main comparison, although panel 1 received 12 written and 11 placebo cards and panel 2 the reverse. The missing example was not randomly lost, and individual design cells cannot be analyzed. This exploratory calibration cannot select a candidate or its reading rule, establish replication, or supply evidence about a second text. The opening was authentic consecutive prose in every card, so its results cannot be directly extrapolated to passages assembled entirely from separated units. A confirmation requires a new fixed draw and new readers. The scores do not establish novelty, deliberate encoding or religious authority.

## Recreate the result

From this folder, run Python 3.9 or later using its standard library:

```sh
python3 -B score.py > summary.json
```

[score.py](score.py) checks completion and order of every ballot, pairs the cards through [KEY.tsv](KEY.tsv), applies the fixed thresholds and produces [summary.json](summary.json). The JSON includes card-level votes and decisions, input digests, all original significance lines and amended thresholds, the descriptive tables, and the qualitative gloss audit. The [opening ballots](first/) and [ending ballots](later/) remain as archived. The original corpus and selection scripts are unnecessary for scoring the archived votes. The original 24-passage trial remains incomplete.
