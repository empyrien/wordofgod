# Can one more word finish the thought?

**Yes, almost everywhere.** The readers could supply one last word at 61 of 63 changes of wording. They could do the same in 60 of 63 matched cases where both versions continued identically. Being able to finish a clause does little to distinguish the places where a quotation changes.

This question came from Claude Code session 652 after two examples in [Different introductions to the same words](other-cues.md). Both seemed to change where a word might complete the clause. We set those examples and their work families aside. [The plan](closing-plan.md), [first instructions](closing-reader.md) and [second instructions](closing-prefix.md) preceded the respective measurements.

## Two readings, two different tasks

The first task required **the actual continuation**. We looked for four words shared by two different work families. At least one context had to include a form on the short list meaning “he said”, “his saying” or “he says” in the preceding ten words. The passages could be from the same author or different authors. We did not require a named or recognizable source.

Of 46,246 marked four-word strings, 11,593 admitted a pair. We took one random pair per string, removed overlapping passages and obtained 3,273 disjoint pairs. In the fixed random sample of 600, eighteen agreed through all fifteen following words. The remaining **582** went to two sets of readers. They were shown the shared text, the first difference, ten preceding and fifteen following words where available. They were not told that a second set of readers would study clause endings.

| Reading at the difference | Claude Code | GPT-6.2 Sol |
|---|---:|---:|
| A version of the utterance continues with a change | 63 | 63 |
| The quotation ends on at least one side | 100 | 98 |
| A formula, prose or coincidence | 380 | 383 |
| Spelling or spacing | 39 | 37 |
| Unable to decide | 0 | 1 |

The classifications agree on 561 of 582 pairs, including **58** classified as changes by both. The same row totals mask five different choices on each side. The readers are models and sometimes agree about a familiar expression for the wrong reason. [All first decisions](data/closing-first.csv) · [Reader batches](data/closing-coders.csv).

The second task required **hiding the continuation**. For each of the 63 primary changes we drew another pair of passages that agreed for at least one word longer. The new readers saw only the four shared words and any further shared words up to the matched point. They did not see the two versions, the source or whether the next word differed. We required one plausible single-word example for a positive judgment. Merely finding a possible ending does not recover the historical reading. The examples stay outside the published text.

## The comparison

| One word could finish a clause | Ordinary comparison yes | Ordinary comparison no |
|---|---:|---:|
| Change yes | 59 | 2 |
| Change no | 1 | 1 |

The two independent assessments of the 126 fragments agreed on 111. A third blind reading addressed the other fifteen. The table requires two positive votes. Only the off-diagonal entries distinguish the two sets. The difference is **1/63** or 1.59 percentage points. At least two successes in three fair comparisons has one-sided probability **0.50**. The agreed-change set gives 56 versus 55 of 58 and the same three discordant pairs. Removing every pair with a recognized fragment on either side leaves only ten pairs, **9 versus 9**. The predefined test fails. The result also shows how the nominal sample size can mislead. Only three pairs distinguish the arms.

The first set of completion readers (Claude Code 701–703) marked 123 of 126 as possible, the second 112. Individual results, recognition and disagreement are available in [votes](data/closing-votes.csv), [the pairing key](data/closing-key.csv), [the decisions](data/closing-decisions.csv) and [all sensitivity comparisons](data/closing-study.csv). The key distinguishes sampling labels W from reading labels P. [The source coordinates](data/closing-sample.csv) use one-based positions. Value 16 for k means that all fifteen subsequent words agree.

## What survived checking the actual words?

The inventory passages were re-read in original spelling. There were 84 distinct family labels across the 126 occurrences in the change arm alone. One broad family accounts for 24 occurrences. Language, formula and speaker are not independent across the selections. A mechanical [alignment audit](data/closing-audit.csv) found 20 of the 58 double endorsements with at least two immediately matching words **after** the single substitution. Allowing a one-word insertion or a one-versus-two replacement raises this to 31. These are follow-up descriptions. A resumed alignment by itself does not establish how a text was transmitted.

* **W0011 and W0029** hit the very same point in [Q 18:46](https://quran.com/18/46) in **four different works**. A pair of words recurs in opposite arms of the two samples. See the [word for station](station-plan.md). Counting those as two unrelated sources would be misleading.
* **W0266** pairs [BH01736](https://portlandiator.github.io/PI_browser/?id=BH01736&paragraph=1&lang=original) with [BH00946](https://portlandiator.github.io/PI_browser/?id=BH00946&paragraph=2&lang=original). They quote the same Persian poet and appear to reverse the order of rising and setting. A [manuscript check](cities-plan.md) is crucial before assigning that difference to the original author.
* **W0283** has “in the heart” after the wind of love in [the Friday passage](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=73&lang=original), before the same verb found without those two words in [the other Báb work](https://portlandiator.github.io/PI_browser/?id=BB00645&paragraph=13&lang=original). One of the passages names the *Miṣbāḥ*. This is an insertion or omission. It cannot sensibly be treated as a free-standing replacement word.
* **W0388** gives an explicit seven-part list [in one account](https://portlandiator.github.io/PI_browser/?id=BB00042&paragraph=19&lang=original) and [the same order in another](https://portlandiator.github.io/PI_browser/?id=BB00022&paragraph=7&lang=original). A short “by seven” and a longer “by these seven qualities” introduce the list. The phrase after the difference can preserve the order even when word alignment fails. The [independent test requiring single-word substitutions](changes-plan.md) can miss this kind of example.

The direction worth pursuing is **a constraint that leaves very few alternatives**. This test set too low a bar. Even the chosen controls almost always allowed a plausible continuation.

## Check the result

Use Python 3.12 with the [prepared inventory](README.md#replay) in `RAW`. The output directory includes private excerpts for checking against the sources. Keep these local.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/closing.py" "$RAW" "$O" "$O/private"
python3 -B "$D/closing_match.py" "$RAW" "$O" "$O/private"
python3 -B "$D/closing_count.py" "$O"
python3 -B "$D/closing_audit.py" "$RAW" "$O" "$O/private"
for f in counts sample key decisions study audit
do
    cmp "$D/data/closing-$f.csv" "$O/closing-$f.csv"
done
```

All six generated tables are checked byte for byte. The supplied reader votes are observations. Rerunning the software does not generate new readings. The pre-existing pair data in this directory are needed for the exclusions. No text from an invented completion enters the corpus.
