# Can changing only the dots sustain a second reading?

Arabic and Persian letters can share a basic shape. A change of points can turn الغرس, “the planting,” into العرش, “the throne.” A pair like this actually occurs in [two transmitted wordings](../bab-quoted/README.md). How far can a choice between shapes carry a reader in the original word order?

**We did not establish a second text.** The program found many ways to make familiar words occur together. The clearest result concerns ordinary grammar. Of 75 passages that reached the required score and survived the filters, only one paragraph still qualified when we disallowed grammatical substitutions. Its reading changed. Most of the invented comparisons now did at least as well.

## What was tried

Claude Code proposed and implemented the [experiment](plan.md) using Opus 5.6 at maximum requested effort. The supervisor reviewed the design, checked overlap with earlier work, specified additional controls and independently checked the calculation. All the letters came from a pinned public transcription. The [historical background](review-plan.md) motivates the question. We found no instruction to read this way.

- We searched 3,794,081 Arabic and Persian word positions from 8,213 records in 8,041 groups of related texts. The program left out the family of the text being read when establishing words and transitions. The 4,099 records reserved for this study stayed closed.
- A proposed reading had to change at least four different lexical items. The words could change their points under simplified letter classes. They had to stay in order. A frequent transition between neighbouring words contributed to the score. The program could leave many words untouched.
- We compared the real shapes with 99 invented ways of grouping letters. The planned test also included the Báb’s [known dotless prayer](../prayer-witness/dotless.md) and looked for pairs of compatible spellings unusually close together. We assessed intelligibility separately, without supplying a sentence to find.

| Question | Result | Decision under the plan |
|---|---|---|
| Does the dotless prayer support a reading? | No eligible positive score in the specified passage | Inconclusive |
| Is the best score extraordinary? | 107.6, with 8 of 99 invented groupings at least as high | Inconclusive, adjusted rank .27 |
| Are there unusually many qualifying passages? | 75, with 3 of 99 at least as high | Inconclusive, adjusted rank .16 |
| Are compatible words unusually close? | 870 near and 4,433 far pairs counted by family | Miss, unadjusted rank .76 |

The first three results are inconclusive because the detector missed too much genuine prose. It recognized **558 of 1,000 ordinary 24-word passages** in the calibration, below the 800 required. It recovered 18 of 20 strong planted readings. Even perfect local transitions in a 24-word passage cannot make its maximum score competitive with the strongest long comparison. The [full numerical report](report.md) explains this design limitation. It records what the author knew before the independent checks.

## Why the apparent excess shrank

The real shapes can change an ordinary verb prefix between ي, ت and ن. By design the invented groupings cannot. Comparing lexical opportunities alone missed this advantage. The [predeclared check](verification-plan.md) removed grammatical choices everywhere. The real count fell to **one** and 61 of the 99 comparisons equalled or exceeded it.

There is a second way to ask this question. Give every comparison exactly the same grammatical choices as the real shapes. Before filtering stock phrases and repetitions, the real grouping gave **143** paragraphs. The number of comparisons reaching 143 rose from **zero to 22**. The family count remained less common. See the [independent counts](review.md) for the different denominators and the exploratory status of this comparison.

## What could be read?

Two primary sessions returned no usable assessments. That entire exercise is missing. A [separate follow-up](readings/results.md), specified before the responses arrived, withheld six overlapping sets. It used different masked sessions and recorded every remaining comparison.

| Material | Both readers and the comparison of meanings accepted the original order | Both chose the next eight words when offered |
|---|---:|---:|
| Changes allowed by the actual shapes | 3 of 8 | 2 of 2 |
| Invented groupings | 4 of 9 | 1 of 1 |
| Genuine prose | 9 of 9 | 9 of 9 |

**The two correct continuations share their evidence.** The two Tablets use the same twelve words. The program turns them into the same twelve proposed words. Transitions inside that one formula supply 22.24 points in each example, against total scores of 22.14 and 23.38.

In one case we could reproduce the effect of a single dot in a different work. [One photograph](https://iiif-cloud.princeton.edu/iiif/2/9a%2F82%2Fc5%2F9a82c5f37a054d22a1dd0129671bf402%2Fintermediate_file/full/full/0/default.jpg) of the Báb’s *Book of Names* shows غلام where [another](https://www.bayanic.com/lib/scan/sacred/Point/Asma/ASMA305.jpg) appears to show علام. Substituting this one alternative spelling in the reference data for the study changed the continuation score at [a passage by Bahá’u’lláh](https://portlandiator.github.io/PI_browser/?id=BH02713&paragraph=3&lang=original) from **+2.55 to −3.45**. The first part still qualified. The program’s preference across the join depended on one rare sequence in its reference material.

Read [the photographed difference and the full experiment](facsimiles.md). The photographic readings need a human check. This result identifies a dependency of our method. It cannot tell us which early spelling is original or whether the two authors intended a connection.

## Why the controls matter

Three invented groupings contributed 344 of 483 control passages. [Claude’s follow-up](mechanics.md) found that removing one possible final-letter change reduced 344 to four. The letters ك and ه occur in endings such as “your” and “his.” The [independent check](review.md) confirmed that the isolated link gives just 17 passages. Other changes and their context matter too. This particular change is unavailable to the true shape classes.

The main tests remain inconclusive or negative. The method leaves open rare vocabulary, longer contexts, other rules and the role of manuscript spelling. [Outstanding work](#what-remains-open) includes consulting direct witnesses and comparing decisions after holding out whole recurring phrases as well as related records.

## Check the tables in seconds

```sh
python3 -B research/opus-second/check_tables.py
```

This verifies the saved ranks, corrections, reading counts, omissions and transition sums. It needs only the checkout.

## Reproduce the evidence

Read [START_HERE](../../START_HERE.md) for the [pinned public collection](../partial-inventory/snapshot.json). In these commands `.work/collection` holds its 17 verified archives. Use Python 3.9 or 3.12 with the standard library and an unused scratch path. No service or new model response is required.

```sh
python3 -B research/opus-second/replay.py .work/collection .work/replay
```

The replay checks synthetic cases, reruns the search, reconstructs both reading packets, reattaches the saved judgments by ID and recomputes the verdict. It also rechecks the individual paths, catalogue positions, controls and proximity counts. To reuse the numerical run in another scratch folder, add `--existing .work/replay/run`. The [INBA 29 frame count](spelling/inba29.csv) is optional. Supply the [specified text export](../names-photographs/README.md) with `--inba29`. The [facsimile readings](spelling.md) require separate inspection.

| Stage | Record |
|---|---|
| Before exposure | [Original plan](https://github.com/empyrien/wordofgod/blob/13dafd0cb0d8696c6c615fbb027a44137494b417/research/opus-second/plan.md), [review](review-plan.md), [checks](verification-plan.md), [programs before access](https://github.com/empyrien/wordofgod/tree/d07bac626510d0eaff9d54796c0ac82856f7cf56/research/opus-second) |
| Numerical search | [Four outcomes](evidence/tests.json), [calibration](evidence/calibration.json), [positions](evidence/runs.csv), [matched maps](evidence/selected.json), [751 checksums](evidence/files.csv) |
| Independent review | [Scope and results](review.md), [recount](verify.py), [distance calculation](neighbors.py), [alternative readings](rivals.py), [equal grammar](shared-grammar-plan.md) |
| Reader exercise | [Protocol](readings/protocol.md), [availability](readings/availability.md), [follow-up](followup.md), [judgments](readings/followup/), [assessment](readings/results.md) |
| Parallels | [Coordinates](positions/), [five source locations](spelling-plan.md), [photographs](witnesses.csv) |

The original packet build exceeded the expected time and memory. It was resumed and completed. Two additional starts in the original log record the supervisor’s calls to open the run object for the grammar check and follow-up after numerical scoring. The independent replay reproduced the 745 numerical files and six packet files byte for byte, including across Python versions. It uses a faster [two-path calculation](two_paths.py), checked against the original and exhaustive enumeration. File verification excludes timestamps. New readers might reasonably disagree with the saved judgments.

## What remains open

1. **Direct sources.** Locate the specific British Library copies of BH01421 and BH02713. Collate the passages, and ask a specialist to read the three *Kitáb al-Asmá’* images independently. The machine readings give no basis for amending any text.
2. **Blinded human reading.** No qualified human panel has assessed these passages. Anyone who has read these results is unblinded. A future panel should include readers who have seen neither this report nor its examples. The unavailable primary AI judgments remain missing.
3. **A stronger control for another study.** Establish a new candidate rule on separate material. Before scoring, withhold formulae wherever they recur across unrelated records. Equalize the grammatical changes and the lengths of comparisons. Check whether genuine short passages can win the whole test, including its correction for multiple comparisons. Confirm any decisive pair in more than one unrelated reference family and check its boundaries and spelling. This is a proposal for future design. Nothing in this report authorizes opening the reserved panel for the present rule.
