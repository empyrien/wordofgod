# Recognizing a word pairing without seeing it in training

[Design before scoring](unseen-joins-plan.md) · [Code and mask checks](unseen_joins.py) · [Full results](unseen-joins.json) · [Case ledger](unseen-joins-ledger.json.gz) · [Open reading](two-streams.md)

Two rows of a repeated passage differ at two or more places. Keep the first two differing places. We know the four words but hide **every direct connection between the two left choices and the two right choices**. Can we recognize which word in one column went with which in the next? A different question is whether the passage contains a hidden meaning.

A candidate link from A to B can gain credit if A is followed by Y elsewhere, some X is also followed by Y, and X can be followed by B. The three links use the same distance as the original. We discount highly frequent words and normalize after removing the possible direct links. The test compares the sum for the two original pairs against the sum for the two crossed pairs. Both use exactly the same words. Training used 3,592,994 words in 65,804 unique paragraphs of other catalogue families. Eight more paragraphs were excluded for sharing twelve consecutive words with a test passage.

| Sample | Original preferred | Crossed preferred | Tie |
|---|---:|---:|---:|
| Báb, new three-row windows | 59 | 33 | 8 |
| Bahá’u’lláh, new three-row windows | 148 | 69 | 3 |
| Earlier 24 four-row examples | 15 | 7 | 2 |
| Other 191 four-row examples | 96 | 62 | 33 |
| Of those, the 137 formerly tied | 60 | 47 | 30 |
| ‘Abdu’l-Bahá and earlier prayers | 38 | 30 | 9 |

For the new three-row comparisons the one-sided sign tails after correction for two collections were .00878 and 8.66 × 10⁻⁸. With half credit for ties the scores are 63.0% and 68.0%. Keeping just the first family per overlap component gave 58/32/8 and 148/68/3, with adjusted tails .00805 and 5.45 × 10⁻⁸. The pooled counts are 181/80/4 at adjacent positions and only 26/22/7 at larger spacings. Previous and overlapping samples must not be added together.

**The important limitation.** We removed known edges. That is easier than handling relations so uncommon they never occurred in the first place. In 106 cases none of the four direct pairings occurred before masking. There the preference was 55 to 40 with 11 ties, an unadjusted one-sided tail of .0753. In the 76 such cases with every individual word known it was 47 to 29. Those are nested diagnostics. These results support one way to screen ordinary word order. They do not demonstrate reliable recognition of genuinely new propositions, which is why the [follow-up](two-streams.md) required unprompted language judgments and tougher controls.

A code review found that the secondary first/last-letter representation in the initial run grouped words of length eight and above together with six and seven. The rerun separates the four specified bands. Comparing the files showed that only the secondary representation changed. The primary counts, the direct controls and the spelling comparison all stayed identical.
