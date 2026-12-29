# Would we recognize a sentence if none of its joins were familiar?

This check uses published passages in which **no pair of neighboring words occurs in any other work**. It asks whether the earlier program, and separate readers, can tell the written order from other orders of the same words.

Neither file has been run. The plan was written without seeing the corpus or any counts from it. If too few passages qualify, the program reports the shortage and writes no scores or no sheets.

## Why another check is needed

The earlier ranker preferred ordinary prose to shuffled words in 93.3% of 5,000 comparisons, but preferred it to spliced passages in only 57.4% ([summary](../distant-grammar/summary.json)). Those passages were consecutive prose by ‘Abdu’l-Bahá. The report does not say how many of their joins were already familiar.

Readers accepted all twelve ordinary prose controls in series 53 and all sixteen in series 225 ([map](../landscape/map.md)). The map does not report the familiarity of their joins either. A sentence made by selecting separate words could consist entirely of new joins, so these successes may not carry over to it.

## The passages

Each test passage is a run of 12 words in one paragraph by Bahá’u’lláh or the Báb. If 12 is not feasible, the program tries 10, then 8. A passage qualifies when:

1. none of its joins occurs in another family, in any split, author or language;
2. every word occurs in at least three reference families, none repeats, and the only one-letter word allowed is *wāw*;
3. every word can be assigned a **different reference work** that contains it in the same written form;
4. no punctuation or digit is attached to a word;
5. at least 20 comparable orders exist.

Condition 3 means the passage could be assembled from single words in 12 separate works. The result would be identical to the published passage, so nothing is composed. **This is an analogy to a word-selection path.** It adds no evidence that such a path exists, and readers cannot see the difference.

Passages are chosen by digest, one per family and length. No score or reading affects the choice. The program examines up to 300 families per split at each length and scores up to 200. It reports every feasible length, but the decision uses only the longest.

## Separation

| Material | Use |
|---|---|
| Splits 0, 2, 4, all authors | Word familiarity, donor places, training the measure |
| Splits 1 and 3 | Two separate tests of the program. The sheets draw equally from both, and the reader result combines them |
| All other families | Checking that a join is new |

The program stops if a family falls in two splits. A second pass over the word stream repeats the check for new joins without using the first lookup table. Earlier studies may have used splits 1 and 3, so these texts are held out from this measure but may not be new to the project.

## The comparisons

The main control is the documented one: the same words in another order. Here it is restricted so that simpler explanations are shared by both versions.

| Possible explanation | How it is handled |
|---|---|
| Vocabulary, subject, language, spelling, donor works | Identical words in identical written forms |
| A telling first or last word | Both stay in place |
| Familiar word pairs | None in either version. A reordered join occurs nowhere, including the source work |
| Familiar pairs hidden by an initial *wāw*, *fāʾ* or article | Equal numbers in both versions, under a rough spelling rule |
| Leftover pieces of the original | No original join survives in either direction |
| Smooth neighboring word endings | On the sheets, the control is the order closest to the original in the adjacent score. The remaining gap is reported |

Series 39 and 169 warn that a random swap and mixed letters are weak comparisons. Two closer controls are therefore reported separately: exchanging one inner pair, and reversing the inner words. Exchanging words between works is not used, because it would change the vocabulary and could produce a new sentence.

## What the program measures

It retrains the earlier measure on the new reference. That measure uses first and last letters and distances up to eleven words, so it can respond to a pair it has never seen. Three scores are reported: neighbors only, longer distances only, and the documented combination.

**Primary result.** At the longest feasible length, the documented score is called sensitive only if the 95% interval for its paired win fraction lies above one half in *both* splits. Each needs at least 20 works. Everything else is descriptive.

* **Familiar passages.** A passage from the same work, with at least three quarters of its joins attested elsewhere, goes through the same comparison. The difference estimates how much familiar joins help. Word frequency is matched as closely as the work allows, and both values are reported. Here the reordered versions are not matched on joins that become familiar under the spelling rule.
* **Usefulness.** An average above one half can still be useless for a search. The report gives the share of passages that beat at least 95% of their own reorderings.
* **Distance alone.** The longer-distance score is tested against the control closest in adjacent score. The adjacent score is not tested there, because it chose that control.

## Reading sheets

Sheets are written if each split supplies at least six works. They use six to ten passages per split, which gives **24 to 40 cards**. Each passage appears once as written and once reordered, in different decks. Each deck has equal numbers of both.

1. Give each deck to at least two readers who work separately. No reader sees both decks. `read.txt` says that some lines are machine reorderings and must not be quoted.
2. Keep `private/key.json` from readers and from the person who compares their answers.
3. A card passes when both readers choose *connected fragment* or *coherent passage*, state the same main relation, and leave no more than two words unplaced.
4. After all judgments are fixed, someone who has not seen them checks each source paragraph. They mark whether the written passage is running prose, a list or something else. Report the pass rate for all passages and for running prose.
5. Report passes with and without passages that a reader recognized. A published passage can be remembered.

Two conditions must hold for the readers to be called sensitive:

* The lower end of the exact 95% interval for written passages is above one half. That takes 10 of 12 or 15 of 20.
* Written versions pass more often than their reordered versions in a two-sided sign test below 5%. At least six pairs must differ.

`results.json` gives the interval for every possible count and the number of wins needed.

To judge an earlier reading study, use that study's exact instructions and reader type. A result obtained with `read.txt` applies only to `read.txt`. Repeated calls to one AI model are not independent readers.

## What each outcome would support

| Outcome | Conclusion |
|---|---|
| Too few passages | The question remains open for this corpus and these rules |
| Program not sensitive in both splits | A low score should not count against an unfamiliar sentence |
| Program sensitive, few passages near the top | It responds to order but is a poor filter |
| Readers sensitive | They can recover relations without familiar pairs, in passages of this kind |
| Both versions pass at similar rates | The reading standard is too permissive |
| Readers miss written passages | Earlier failures to find a reading say little about such sentences. The sheets cannot show whether unfamiliar joins were the cause |

## Range of inference

The results apply to passages by these two authors that meet the conditions above, at the length used, with these spellings and this reading procedure. They do not extend to:

* **A sentence selected from separate places.** The test passages were written as continuous prose, often with a clear context. A selected sentence could have looser grammar, so success here may overstate sensitivity to one.
* **Typical prose.** Requiring every join to be new may favor lists, unusual subjects or passages with few common words. The census shows how many remain at each step.
* **Wholly unfamiliar language.** The words are known, and their endings follow patterns in the reference.
* **How often hidden sentences occur, or whether any exists.** The check describes the instrument, not the Writings.

A reader success of 15 in 20 is compatible with missing nearly half of such passages. Even 20 of 20 leaves a miss rate of up to 17% within the interval. Neither result concerns intention, novelty or authority.

## Known limits

* "New" means absent from the other families in this collection. Respelled or loosely quoted parallels can escape the check.
* Language labels are approximate, and a record may mix languages.
* A vowel mark that depends on the next word may look wrong after reordering. Readers should say when this decided their answer.
* Some reordered lines may make sense. Arabic and Persian allow several orders. These count as passes.
* Intervals treat families as independent. Related works can weaken that assumption.
* Donor places are the first suitable works in file order. They show availability only.

## Running it

`python3 -B study.py RAW OUT`

| Output | Contents |
|---|---|
| `census.csv` | Passages and works remaining at each step, by length, split, author and language |
| `results.json` | Feasibility, reasons for exclusion, scores, intervals. No original script |
| `sheets/` | `deck-a.txt`, `deck-b.txt`, `read.txt`, if feasible |
| `private/key.json` | Card identities, source positions, orders and donor places |

Read the feasibility section first. Do not change a threshold after seeing scores or readings. A changed rule is a new check and needs its own record.
