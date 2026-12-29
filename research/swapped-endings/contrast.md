# Does this ending belong to this opening?

Guide to [contrast.py](contrast.py). Both files were written before any data or result was available. The script has not been run or timed by its author. This page reports no findings.

## The idea

Readers accept spliced halves because each half is good prose. So take two passages, cut both, and exchange the endings.

**Invented example.**

| | Opening | Ending |
|---|---|---|
| Passage 1 | The gardeners who came at dawn | were carrying their own tools |
| Passage 2 | The lamp that hung by the door | was lit before the guests arrived |

The true joins are 1–1 and 2–2. The false ones are 1–2 and 2–1. “The gardeners … was lit” fails on agreement alone, although both halves are sound.

> score = (1–1) + (2–2) − (1–2) − (2–1)

Every half occurs once on each side, so anything that belongs to one half cancels: its fluency, its author, its frequency, its formulas. **Only the relation between halves can score.** Chance is 50%.

## The grammatical test

The model sees the last two words of the opening, the first two of the ending, and the nearest common word within five on each side. The 150 commonest words that are not divine or personal names stand for themselves. All others are reduced to a prefix and an ending, such as `ال~ون`. Arabic and Persian are learned separately, using the language of the words themselves.

It learns only from **once-only joins**, word pairs found in a single training family. A formula used in two or more families teaches it nothing. In the main test, no true or false join may occur in the training texts. The model must generalize, because it cannot remember.

Class tables come from splits 0–1 and four weights from split 2. The tables are then rebuilt on 0–2 with the weights fixed. Split 3 is the evaluation. The words of split 4 are not parsed.

## What is matched

| Possible shortcut | How it is blocked |
|---|---|
| Author, language, register | Both passages agree in all three. Register is a rough guess: prayer, address or other |
| Name frequency | Same number of listed names in each half (0, 1, 2+), and the same status at the join |
| Word frequency | Same frequency band on each side of the join |
| Topic | The partner is the passage sharing the most distinctive vocabulary, at least two word stems |
| Repetition, returning quotations | No content stem or two-word run may cross any of the four joins |
| Punctuation | Same written marks at the join. The model never sees them |
| Copies | Different families, with no shared four-word run nearby |

Each family is used at most once per comparison.

## Three comparisons and a self-test

| Name | Ending used as “true” | Purpose |
|---|---|---|
| `next` | The very next words, join unattested | The test |
| `gap` | Same passage, 24 words later | Same subject and author, but no grammatical join. Should fall near 50% |
| `recall` | The next words, attested joins allowed, scored by memory | **Positive control** on real text. Should be well above 50% |
| Self-test | An invented language with planted agreement, then its words shuffled | Planted must reach 70%. Shuffled must stay within 12 points of 50% |

## Stop rule, fixed in advance

Arabic and Persian are decided separately, on the Báb and Bahá’u’lláh only. The first condition that applies is the result.

| Result | Condition |
|---|---|
| CANNOT TEST | Self-test fails, fewer than 200 exchanges in any comparison, or the lower limit for `recall` is 55% or less |
| STOP: no usable signal | The lower limit for `next` is 55% or less |
| STOP: not local | `next` is not clearly above `gap`, or `gap` keeps more than half of the advantage |
| CANNOT TEST | Fewer than 80 exchanges in either subset below |
| STOP: topic or repetition | No advantage where wider shared vocabulary is neutral or favors the false joins |
| STOP: punctuation | No advantage where no mark is written at the join |
| PROCEED | None of the above |

Intervals are 95% across the two languages. The two subsets use a one-sided 95% limit. Thresholds do not change for a case already seen. After a STOP, a revised model is a new experiment, and split 3 can no longer serve as its unseen test.

## Is one join unusual?

`python3 -B contrast.py RAW OUT --candidates FILE`

One join per line, tab separated, without a header:

    label   tries   cut   word1   word2   ...

`cut` is the number of words before the join. `tries` counts **everything** searched to find it, including routes, spellings and windows. Give at least 12 words on each side where possible.

The join is ranked against up to 1,999 other endings for the same opening, and as many other openings for the same ending. The **worse** rank counts, so one attractive half is not enough. The threshold is 0.05 divided by `tries`.

A single verdict is issued only if the language passed and the method proves sharp enough on split 3: the lower limit for true joins reaching p ≤ .05 must exceed 15%, with no more than 7.5% of exchanged joins doing so. Four words may well carry too little information for that. In that case only the batch result in `summary.json` is usable. It assumes separate joins, so do not submit overlapping ones.

## What a result can and cannot say

| Question | Evidence here | Still needed |
|---|---|---|
| **Literary dependence** | `join_known` shows the pair occurs in the training texts | The source, its date, and longer parallels |
| **Editorial convention** | Written marks at the join, `marks` in `trials.csv` | Another edition or the manuscript |
| **Novelty** | An unattested join that ranks as unusual | A literal reading, and a search beyond these files |

An unusual join is **grammatically better fitted than matched alternatives**. It has not been shown to continue a thought, to be intended, or to carry any authority.

## Asking readers about the thought

The model tests grammar. Only readers can test whether a thought resumes, and the two comparisons separate the abilities:

1. Draw 40 `next` and 40 `gap` rows per language at random from `trials.csv`, ignoring `credit`. Someone who will not judge them extracts the written words.
2. Show one opening with both endings in random order. Hide coordinates and row type. Ask which ending belongs, and why in one literal sentence.
3. Success on `next` alone suggests readers use the join. Success on `gap` as well suggests they follow the subject or the thought. Failure on both means their acceptance of spliced halves carries no weight.

At 40 items, 26 correct is the lowest score with a one-sided exact p below 5%.

## Running and output

`python3 -B contrast.py RAW OUT`

OUT must be new or empty and lie outside RAW. It reads `records.tsv`, `records.csv`, `forms-index.tsv` and `forms.tsv`. The catalogue is not used, since it has no genre field and its dates may be estimates. As a check, two runs should give identical folders under `diff -r`.

| File | Contents |
|---|---|
| `summary.json` | Decision, estimates, controls, denominators, settings, file hashes |
| `trials.csv` | Every exchange, by coordinates only |
| `rules.csv` | Strongest learned attractions and repulsions. Read these to see whether they look like grammar |
| `joins.csv` | Candidate results, if supplied |

`BH00001:p3w40>w41` is an opening ending at word 40 of paragraph 3 and an ending starting at word 41. `p~3` means the paragraph number is a simple position because the files did not align. Common words and affixes appear in `rules.csv`. No passages are exported.

**Opening split 4.** Only on the supervisor's instruction: `python3 -B contrast.py RAW NEW_OUT --open-seal OUT`. The script refuses unless OUT holds a passing split 3 result from the identical script and files.

## Limits

* Prefixes and endings are guessed from spelling. Root letters are sometimes mistaken for affixes, especially in Persian.
* The lists of names, language markers and prayer words are short and were written from general knowledge. They affect matching, not the score, apart from which common words stand for themselves.
* Passages that mix Arabic and Persian within a half are often excluded, although this mixture is characteristic of the material.
* Requiring unattested joins favors rarer words. The result describes those joins, not all prose.
* Topic matching is approximate. The `gap` comparison is the real safeguard.
* Agreement across a long clause, rhyme and argument are invisible to the model.
