# Does the second half continue the first?

**The measure looks only at the join. It asks whether the word forms on its two sides usually stand next to each other, and never whether this wording has been seen before.** `detect.py` has not been run. There are no results here, and no constant was fitted to the texts.

## Why the earlier splice was a hard case

Phrase support counts familiar phrases over eleven joins. In a splice ten of those joins are genuine, so one bad join barely moves the count. Two details of the comparison in `study.py` also matter:

* **The halves were not comparable.** Both halves of a splice begin where a run of known words begins, which is either the start of a paragraph or just after an unknown word (`study.py:222-225`). Genuine passages begin anywhere (`study.py:202-204`). If paragraph openings are more formulaic, the splice had a head start.
* **The halves came from two places in one work,** not from two works.

The 0.50 may therefore mix a weak measure with an uneven comparison. The new comparison removes the unevenness for both measures, so phrase support may score differently here.

## The measure

1. **Give each word a form.** The 150 words found in the most reference families of a language stand for themselves. Any other word becomes its opening and ending, such as الـ with ـات. The lists are in the script.
2. **Count which form follows which** in the reference families (splits 0, 2 and 4), at a distance of one word and of two. Arabic and Persian are counted separately.
3. **Score three pairs across the join:** words 6 and 7, 5 and 7, 6 and 8. Each gives log((observed + 5) / (expected + 5)), where *expected* is what chance would give. Add them. Zero is neutral.

With invented numbers: one form occurs 2,000 times on the left and another 3,000 times on the right among 1,000,000 pairs, so 6 are expected. If 30 are observed, the pair scores log(35/11) = 1.16. If none is observed, it scores log(5/11) = −0.79. A form never seen before scores 0, so an unfamiliar word is not penalized.

As a grammatical illustration, a noun in الـ readily follows في, while an imperfect verb does not. In Persian, را needs something before it. The program has no such rules, only counts.

Only two words on each side are read. The score is the same whether the halves have two words or twenty.

## The controls

Take two written passages of 6 + 6 words and exchange their endings. The same four halves appear in both arms, so a familiar opening, a rare word or a paragraph start cannot favor either arm.

| Comparison | Passages | What it isolates |
|---|---|---|
| `within` | One work, starting at most 200 words apart | Continuation, with work, author and nearby subject held fixed |
| `across` | Two works of one author and language, matched on the rarer words around each passage | Continuation together with belonging to one work |
| `same_work_only` | Neither arm is written continuously. One takes both halves from one work, the other from two | Subject and style without continuation |

Topic matching is approximate. The output gives vocabulary likeness for the matched pairs and for unmatched ones, so its success can be checked.

## The one test

For each work, add the scores of the two written joins and subtract those of the two exchanged joins. The test is an exact two-sided sign test at 5% on `within`, for Bahá’u’lláh and the Báb together, with one result per work. If the score knows nothing about which ending belongs to which opening, each sign is equally likely.

All other rows are descriptive and carry intervals without p-values. ‘Abdu’l-Bahá appears only in separate rows. A statement about Arabic or Persian should rest on that language's own rows. Rows under 20 are marked. `proposal.md` lists only eight Persian works by the Báb in the test splits, so that row will be too small.

**Baseline.** Phrase support is recomputed on exactly the same joins. Three figures are given for each measure:

* `exchange`: how often the written pair of joins wins, ties counting half
* `same_opening`: how often the written ending beats the other ending after one opening
* `single_join_auc`: how well one join is ranked alone

Use the last for a single new candidate. The first pools four joins and will usually look better.

## Formulae, leaks and order

| Concern | Treatment |
|---|---|
| Shared formulae | A word pair counts once per family, however often it is repeated. `not copied` drops exchanges in which any six-word run across a join is in the reference |
| Looking up the wording | In `unfamiliar`, no pair of words meeting at any of the four joins is adjacent anywhere in the reference. Phrase support must tie there, so it shows only what the new measure adds. Two-word distances may still have been seen |
| Frequent word pairs | لا اله and similar pairs are effectively recognized, because both words may stand for themselves. This is another reason to read `unfamiliar` |
| Family overlap | A test work is dropped if its family has any record in the reference |
| Copies under two catalogue numbers | `not copied` limits this. It cannot find reworded copies |
| Author's habits | `join_other_authors` repeats the score with the tested author's works removed from the counts |
| Edition | Vowel marks are not used, since spelling habits could identify an edition |
| Text order | One exchanged join runs forward in the work and one backward. `text_order` reports whether direction alone affects the score |
| Exchanges that are real text | Counted when the four words at the join occur in the source works. They stay in, which works against the measure |

## Reading the result

| Outcome | What may be said |
|---|---|
| Test passes, `unfamiliar` is above 0.5 and `same_work_only` is near it | Neighboring forms help identify a written join beyond known wording and shared subject |
| Test passes, `unfamiliar` includes 0.5 | The advantage may come from familiar pairs |
| `same_work_only` is well above 0.5 | The score also responds to subject or style. Discount `across` |
| `join_other_authors` falls to 0.5 | The measure does not carry over to an unseen author |
| Test does not pass | This measure has not solved the problem |

**Evidence** here means how often forms are neighbors in these texts, and how often written joins outscore exchanged ones. **Analogy** begins with the word *continues*. Two forms can fit while the thought does not, and an exchanged ending can read perfectly well.

## Limits

* A sentence may end exactly at the join. Grammar then says little, and genuine text can score low.
* The place of the join must be known. Searching a passage for its worst join would need its own calibration.
* The measure adds to phrase support and does not replace it. Shuffles and skips are not tested here.
* It was calibrated on continuous prose with one break. Words selected at a distance have a break at every step.
* Spelling is normalized, so distinctions such as a written hamza may be lost.
* The 150 words, the added 5 and the lists of openings and endings are judgments made in advance. After this run, splits 1 and 3 are no longer unseen. Any revision should be chosen inside splits 0, 2 and 4.

I read the summaries of earlier results in this folder. None set a value here. The splits, the 12-word length and the two-family rule follow the design of `study.py`.

## Running it

`python3 -B detect.py RAW OUT`

It reads `records.csv`, `records.tsv` and `forms-index.tsv`, and works through a few hand-calculated examples before touching the data. `detect.json` holds the test, every table, counts and settings. `joins.tsv` lists each join by record, paragraph and word, so the written forms can be found in `forms.tsv`. Neither contains any words of the texts.

CPU time and memory are printed but have not been measured. The script checks its CPU time between stages and stops without writing if it has passed 330 seconds. It has no memory limit of its own.
