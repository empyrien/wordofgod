# What the word that changes can tell us

Take two Tablets in the same volume. When two words before a gap and one word after it agree but the middle word differs, keep the middle word in the first Tablet. Repeat for every eligible neighbor, reading in the first Tablet's own order. Claude Code proposed and wrote this [experiment](bound.py). The [rules](bound-plan.md) were recorded before the counts.

**There is enough material to try. The test detected partial readings better than it located intact sentences.** All results below are tests with introduced material. No natural reading has been scored here.

## How many words can we choose?

In the [39 manuscript lists](../ordered-followers/plan.md) 2,600 distinct families had an eligible Arabic or Persian record. A family can occur in several volumes. Use the volume giving most eligible words for that record. One result per family. [Volume counts](data/bound-volumes.csv) therefore cannot be added to recover the [family counts](data/bound-summary.csv).

| Words that have to agree | At least one slot | At least ten | At least twenty | Longest |
|---|---:|---:|---:|---:|
| Two before and two after | 1,704 | 95 | 32 | 88 |
| Two before and one after | 2,439 | 662 | 253 | 370 |

We needed 40 works for the controls, so the first rule stopped on counts. The second gave **233 Arabic families and 20 Persian**. Their manuscripts determine membership. The words come from the catalogue transcriptions. We have not established that every such word is in that particular hand. This is a study of texts bound together. Their sequence in the volume does not enter the score.

## Did we recover what we put there?

We substituted 20–30 consecutive words of real prose from another family into a random segment of each of 40 selections. We did the same with a jumble of the identical words. The association score cannot learn these passages from the two families. The reselection of the slots starts from scratch. A single change of word can make it resemble another copy and disqualify its slot or admit a nearby word that gets in the way.

| Test | Prose | Shuffled twins |
|---|---:|---:|
| Planted locations retained | 1,054 / 1,126 | 1,051 / 1,126 |
| A run of twenty successive planted positions could still be read | 13 / 40 | 13 / 40 |
| Best window beat the word-order threshold | 31 / 40 | 0 / 40 |
| Also beat all 99 alternative volumes | **28 / 40** | **0 / 40** |
| Also read twenty successive planted positions in its best window | **5 / 40** | **0 / 40** |

The first two lines count positions, including positions deliberately filled with shuffled text. The last three apply successively. Of the 28 passing windows, 12 drew all twenty words from the insertion, eight drew nineteen, six drew eighteen and two drew seventeen. Even a window with all twenty drawn from that passage may have skipped words inside it. The 28 included 25 of 37 Arabic and all three Persian trials. They met Claude's original screening criterion exactly. Our additional location check required intact readings of twenty consecutive words in the best window in 28 or more successful controls. Only 13 had even retained such a run. We stopped under that stricter rule. **This leaves the natural-text question open.** [Each trial](data/bound-check.csv) includes the donor work, paragraph index among nonempty paragraphs, one-based starting position, and numbers of words recovered.

## Audit

[Count](bound_count.py) builds a word index and compares the original program and the faster selection at every eligible record and a sample of shorter ones. [Score](bound_score.py) independently checks the two eligible family counts with the original selection code, keeps the random choices and adds the location audit. In the word-order test each trial maximizes over all possible windows of twenty. Words are shuffled only within consecutive blocks of eight, including a final shorter block. The 100,000-shuffle cutoff is .01 / 253. Early stopping after 20 exceedances is safe here because even 21 / 100,001 is larger than that cutoff. Estimates at early stops are for triage only. The 99 false companions in a passing case are different readouts from random sets of other Tablets, matching author and language and aiming for similar total length, rather than 99 independent manuscripts.

This test measures a continuous sequence selected inside one work by comparison with its neighbors. It says nothing about putting the Tablets in order and taking one word from each, which is [a separate question](../ordered-followers/README.md).
