# Audit of the two blind reading phases

## Finding

**No original path met the primary standard, and nothing favours the original step order over its permuted rival. The project has not shown that the 9,257 openings contain no unfamiliar language.** Sensitivity to such language is not identifiable from these data. There is no positive control for it.

What the results do argue against is narrower: more than a handful of original openings whose last eight words are as easy for these readers as an uninterrupted stretch of ordinary prose.

The second plan says later words cannot rescue a failed opening for the primary test. The primary result for the originals is therefore already settled, whatever the continuations show. I was not given continuation results and say nothing about what they contain.

## Basis of this audit

I read the plans, prompts, two scripts and all the summary files, and searched the row-level votes. The folder has no quotations, glosses, word positions, step values, family keys, decks or raw ballots. I could not judge any reading, verify a hash or cluster the results.

I could not run code. Counts below come from the files or from searches of them. Intervals and p-values were worked by hand and are approximate. `check.py` recomputes them, but **it has not been run**. If it disagrees with a figure here, use its figure after checking why.

I am also a Claude model, the label on most of the first-phase packets. This audit was not blind to arm, and is not independent of that reader's habits.

## Completeness and duplicates

| Check | Result |
|---|---|
| Packets | 128 of 128 present, no missing ballots |
| Roles and cards | 20,434 roles on 20,374 distinct cards |
| Second phase | 428 rows, two marks each |
| Original and rival on the same card | None |
| Flagged path cards used in more than one role | None of 67 |
| Second-phase calibration sites reused from the first 640 | None of 32 |

Incomplete reading is not a visible problem. Two gaps remain:

- **Replaced sessions.** The plan keeps the "first usable" answer. The folder does not list unusable ones or say why a reader was substituted.
- **Bare rejections.** A first-phase N carries no reason. That covers 18,445 of the 18,514 path votes, which cannot be reviewed for cause.

The 60 extra roles repeat a vote already counted in `roles.csv`. None touches a flagged path, so the effect on the comparisons is negligible. Exact duplicates are a small part of the dependence, however. Near-identical openings, shared paragraphs and shared step sequences are not marked in these files.

## What was observed

| Stage | Original | Rival |
|---|---:|---:|
| First screen, Y or U, of 9,257 | 29 | 38 |
| First screen, Y | 1 | 0 |
| Second phase, both Y, of 65 pairs | 0 | 4 |
| Second phase, both at least U | 6 | 13 |
| Second phase, any Y | 3 | 10 |
| Second phase, any Y or U | 13 | 25 |

The single first-screen Y (route 9088) was marked U and N on rereading. The four rivals marked Y twice are routes 1364, 3621, 5263 and 6737. These are counts **before** the gloss check the second plan requires. No result of that check is in the folder, and `confirm.py` does not perform it.

The four rivals matter as a benchmark. A deliberately rearranged step order can yield endings that two AI readers accept. They are controls, and calling one a discovery now would change the hypothesis after seeing the result.

## Are the paired comparisons defensible?

**Original against rival: yes, for one narrow question.** Does the original order of steps read better than one permutation with the same endpoints and the same unit steps? Selection for the second phase was symmetric, since a flag on either arm brought in both.

| Comparison | Original only | Rival only | Sign test, two-sided |
|---|---:|---:|---:|
| First screen, Y or U | 27 | 36 | about 0.31 |
| Same reader label on both arms | 19 | 33 | about 0.07 |
| Second phase, both Y | 0 | 4 | 0.125 |
| Second phase, both at least U | 6 | 13 | about 0.17 |
| Second phase, any Y or U | 11 | 23 | about 0.06 |

These rows overlap heavily and are not separate confirmations. I would not interpret the lean towards rivals. The p-values treat sites as independent, which they are not.

The net first-screen difference is −9 routes, with a naive 95% range of about −25 to +7. If clustering doubled the variance, the upper end would be about +13. The true inflation is unknown.

Limits on this comparison:

- **It does not measure readability.** Two readable arms count as a tie.
- **One rival per route is a coarse reference.** Only 63 discordant pairs carry information, not 9,257.
- **The same step values always receive the same permutation.** This is fair, but it repeats one accident of rearrangement across sites.
- **Readers differ between arms.** In 2,067 pairs (22%) the arms were read under different model labels.

**Original against its rearranged blocks: not as a fair pair.** The original and rival arms were selected because one looked promising. The block versions never passed that screen, so regression to the mean favours them looking worse. Use them descriptively.

**Continuation, original against rival: weak.** Of the 22 pairs sent on, 15 qualify through the rival and seven through the original. In 20 of the 22, both readers had already marked the other arm N on words 5–12, which the 18-word question also requires. A further failure there would say little about the continuation. The more informative comparison is the real next six words against the same six reordered, after the same opening.

## Shared families

The plan reports 47 supplying families, with BH01964 supplying 5,794 starts and BB00005 another 2,470. If those counts describe the 9,257, two sources supply 89% of the routes. Weighting by share gives an effective number of about **2.2** families. Route numbers run to 14,723, so the counts may describe a larger table. The authors should say which.

Under the first reading, this is mainly a study of two sources. A family-level test would have little power, and results should be shown by family. Nothing here supports a general statement about the writings of either author.

About 70% of routes (6,440) have no language label. Separate conclusions for Arabic and Persian are not supported.

## Differences between readers

**Three sessions produced half the flags.** Packets p002, p009 and p020 hold 2.4% of the cards but 34 of the 67 flagged paths. No path was flagged in 99 of the 128 packets.

| Source of flag | Both readers at least U on rereading |
|---|---:|
| p002, p009, p020 | 2 of 34 |
| All other packets | 17 of 33 |

These sessions apparently used a looser threshold. Yet one of the four double-Y rivals (6737) came from p002. A stricter session might have passed over it, though one case cannot establish a rate. Leaving out pairs that touch the three packets gives 13 against 17, so the paired conclusion stands. I chose this split after seeing the counts.

**The reader labels differ in sensitivity.** On intact eight-word endings, `claude` accepted 539 of 557 (97%) and `sol` 66 of 83 (80%). `sol` read about 12% of the originals. The mixed order of the cards makes this comparison reasonable, but the reason for each assignment is not recorded.

**Rereading is not independent confirmation.** `claude` appears in both phases, and `sol` gave every second mark in the second phase. `alternate`, whose identity is not given, supplied 134 of the 428 first marks. Shared training could produce shared blind spots. That is a reasonable concern, not something these files demonstrate.

**Readers may join too freely.** The first four words of each partly intact control came from the mixed text. Of 605 accepted endings, 226 claimed a span reaching into those words, and 35 claimed all twelve. Some joins may be legitimate accidents. The cards would have to be examined.

## Secondary choices made after the first counts

The second plan states openly that it followed the counts, card numbers and spans. It preceded the selected passages, according to its authors. Three choices need labels:

1. **Both readers must give Y.** The first plan did not say whether U would suffice. Report both versions: 0 against 4, and 6 against 13.
2. **The wider set of 22 pairs** is exploratory. It cannot support the primary claim.
3. **The exemption for the single first-screen Y** was written when that Y was known to be an original. In practice it helps only that arm. Route 9088 enters solely through it.

Route 9738 also needs separate treatment. It came from the 16 randomly chosen unflagged pairs, so it stands for a far larger group than a selected pair does.

## What can be bounded

**1. A product, not a sensitivity.** With zero double-Y originals among 9,257, and treating sites as independent:

> share of readable openings × average chance of detecting one ≤ about 0.032% (one-sided 95%)

The data cannot separate the two factors. Many readable openings with very low sensitivity fit as well as none at all.

**2. A conditional limit for ordinary-looking endings.** The first screen accepted 605 of 640 intact endings (94.5%). The second phase gave two Ys to 19 of 32 (59%). Together these imply 54–59% detection on such material. *If* a readable path were equally easy and detections were independent, zero successes would leave room for about **3** such originals. Using the lower confidence limits and the least favourable overlap gives about **7**.

That transfer is an analogy. The control endings are consecutive words from existing prose. Nearly every selected path has no adjacent source words in its last eight.

| Assumed sensitivity | Readable originals still compatible with zero found |
|---:|---:|
| 25% | 10 |
| 10% | 28 |
| 5% | 58 |
| 1% | 298 |
| 0.1% | 2,994 |
| 0.03% | all 9,257 |

No row is an estimate. A blind spot shared by all readers would void the table, because the misses would not be independent.

**3. A limit from rereading rejected paths.** This asks only what similar AI readers would accept on a second look. Among the 16 randomly chosen unflagged originals, none got two marks of at least U. The one-sided 95% limit is **17%**, or roughly 1,575 originals. Among the matching rivals, one of 16 did (9738). A first-phase N is therefore a weak rejection, and this sample is far too small to certify the rest.

Including the unflagged originals reread for other reasons gives 0 of 54 and a limit near 5%. Most of those were chosen because of their partners, so this figure needs an extra assumption.

### What cannot be inferred

- The chance that these readers would recognise unfamiliar syntax, vocabulary or ideas. Any value from 0 to 1 is possible.
- The number of readable paths among those marked N.
- Whether any sense begins after word 5, spans fewer than eight words, or appears only beyond word 12.
- Anything about routes with fewer than 18 available words, other starting rules, editions or operations.
- False-positive rates for paths from the mixed prose. Mixed cards were accepted far more often (15 of 640, 2.3%) than paths (0.3–0.4%). Shuffled neighbours keep local vocabulary and are not equivalent to widely selected words.
- Human judgment, intention, authorship or religious authority.

## New writing or extraction?

There is no evidence of new writing here. The files cannot settle the lesser question of what the accepted endings are. Four cases should be kept apart:

| Case | Evidence needed |
|---|---|
| Existing clause copied intact | Consecutive positions |
| Existing clause with words skipped | Small gaps within one sentence |
| New wording from separate sentences | Large gaps, source sentences and grammatical joins |
| New idea | The above, plus comparison with the source and known parallels |

In 81 of the 83 reread pairs, none of the last eight words was adjacent in the source, so those endings are not intact copies. The second case remains open. A "jump" means any gap over one, so omitting two particles from an existing sentence satisfies the two-jump rule. That would be **extraction**. `judgments.csv` gives the number of jumps but not their sizes.

Even a well-joined result in the third case would be new juxtaposition of existing words. It would not by itself be a new thought.

One caution on the same column: `confirm.py` counts only forward jumps. Its values for rearranged blocks and mixed controls are too low and should not be compared with those for paths. No decision used them.

## Recommended next steps

1. **State the primary result as null for the originals**, with the limits above. Keep all continuation work under a secondary heading.
2. **Release keys without quotations:** supplying family, receiving paragraph, step-sequence identifier, positions, deck and replacement log. Then report by family and repeat the paired test with whole clusters exchanged.
3. **Reread a random sample of unflagged originals and rivals.** Zero double-Y results in 299 originals would put the limit near 1%.
4. **Build the missing positive control.** Have human readers of the register approve passages with rare syntax and sound joins across omitted words, with little chance of prior exposure. Finding 29 of 29 would support at least 90% sensitivity *for that kind of passage*, and 59 of 59 at least 95%.
5. **Cross the readers.** Give one shared set of cards to every model and to several sessions of each, including cards from p002, p009 and p020.
6. **Show the four rival endings and six stronger original near misses with source sentences and gap sizes.** Complete the gloss check before discussing meaning.

## Suggested wording

> In 9,257 selected openings, AI readers found no original path that met the primary standard, and no advantage over rearranged step orders. The first screen accepted 633 of 640 intact ordinary passages. Its sensitivity to unfamiliar but readable language across skipped words was not measured. The result does not exclude such language and provides no evidence for it.

Run the checks with `python3 -B check.py`. The script only reads the CSV files in this folder.
