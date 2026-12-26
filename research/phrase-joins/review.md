# Does phrase support pick out the written order?

I reviewed `audit.py` and `design.md` without seeing any result, and wrote `verify.py` without running it. The figures below are arithmetic, not findings from the texts.

**Main point.** The audit reports how often the written order ranks first, but attaches no interval to it and bases no decision on it. Its primary comparison sets passages from one work against pieces from six. A positive result could mean that pieces of one work join easily in any order. `verify.py` therefore makes the support test choose one order of the same four pieces, and asks how much of that choice goes to the written order.

I found no coding error that would change the primary comparison. The script tests that against the data.

## The added test

* **Score.** An order scores one point for each of its three joins with a crossing phrase of at least three words. This is the audit's own definition of support. The highest score wins.
* **Ties.** Tied orders share the credit equally. A digest also picks one of them, which gives a literal single choice for the exact tests.
* **Chance.** If support is indifferent to order, the written order receives 1/24, or 4.17%, however many ties occur.
* **Decision, fixed now.** Support favors the written order only if its share is above 1/24 **and** above the exchanged share, in both splits, for Bahá’u’lláh and the Báb combined. Each interval must lie above zero, with at least 20 blocks. The intervals use 2.093 in place of 1.96, which allows for 20 blocks.

This decision is additional. It does not replace the audit's primary result.

## Threats to validity

**1. Order and shared origin are mixed.** The written and exchanged sets differ in both. The forced choice holds the four pieces and their work constant. The audit's comparison with 11 disjoint orders comes closer than its primary test, but it is not part of the decision. It also uses different edges of the first and last pieces.

**2. The secondary comparison is uneven by design.** It gives the exchanged sets their best of 24 and the written passage only its fixed order. That measures the cost of searching. `verify.py` adds the best of 24 in both arms.

**3. Ties can look like success.** One supported written join, with nothing else, leaves six orders tied and gives the written order 1/6. Two leave two orders tied and give it 1/2. Under this score a single best order must have all three joins supported. Read `one_best_order_is_genuine` beside the average share. A raised average may reflect only one recognizable join.

**4. The audit's top share uses another score.** It adds strengths of 0, 2, 3 and 4, so two joins with two-word phrases equal one with a four-word phrase. I report it as a sensitivity check.

**5. Copy exclusion looks only at the written order.** A passage is dropped if the six words centered on a written join occur in the reference. Other orders are not screened. This removes support from the written order, so it works against a positive result and weakens a null one. A shorter or off-center quotation can still pass. One subset removes every set with a five-word reference run across any of its 12 possible joins, which treats all orders alike.

**6. Identical pieces.** Two identical pieces would make different orders the same text. The audit excludes them within and between passages. The script confirms this, and also counts sampled passages that share four- or six-word runs at other offsets.

**7. The written order may not be the only good one.** Lists and parallel clauses can often be rearranged. The test measures recovery of the published order. A different choice is not necessarily bad Arabic or Persian. `genuine_joins_in_choice` gives partial credit, with 0.75 expected by chance.

**8. Exchanged pieces keep their slots.** An opening formula stays first after the exchange, so these controls can carry information about position. If the exchanged share is above 1/24, slot alone favors the written order. This is why the decision requires the written share to exceed the exchanged share as well. The script reports support for all 12 slot pairs, and repeats the test on passages that touch neither end of a paragraph.

**9. Sign-test values print as zero.** The audit rounds to six decimals. From 22 blocks in one direction, the exact value falls below 0.0000005 and prints as 0.0. It is never zero. With *m* untied blocks the minimum is 2^(1−m). The script gives the value and its base-10 logarithm. The sign test also ignores the size of differences and drops tied blocks, so I add an exact sign-flip test for the primary difference and the forced choice.

**10. Few successes can make the interval unreliable.** Full support needs three joins at once. If most block differences are zero, rely on the counts and the exact test before the normal interval.

**11. Blocks are not fully independent.** They share one reference, and so do the two splits. Agreement between splits is therefore weaker than two separate replications. Related works may fall in different blocks. The script repeats the test without blocks whose passages share a six-word run, and reports how many different phrases lie behind the supported joins. It cannot detect relations outside the sampled passages.

**12. Retention limits the scope.** Works need 24 indexed words in one paragraph. Common pieces, copied joins and incomplete blocks are then removed. The script repeats the draw, counts each loss by author and language, and gives the forced choice for all drawn passages before exclusions. If that differs clearly from the retained sets, the result belongs to the retained kind of prose.

## What the script checks

| Check | Extent |
|---|---|
| Listed positions, consecutive pieces, exchange pattern, labels | Every row |
| Draw, exclusions and block assignment | Every test work |
| Support strengths recomputed from word IDs | Every listed join |
| Strengths by a second, word-by-word lookup | Up to 25 joins for each arm and strength |
| Primary and secondary comparisons | From recomputed strengths |
| Word counts in `forms.tsv` | Every sampled paragraph |

Look first at `problems` in `verify.json`. Every entry should be zero. If one is not, resolve it before using any result. `choices.tsv` lists each choice. Neither file contains words from the texts.

## Reading the outcome

| Forced choice | Meaning |
|---|---|
| Written share near 1/24 | Support does not identify order here, even if the primary comparison is positive |
| Above 1/24, but not above exchanged | Position may explain it |
| Above both, with few single best orders correct | Some joins are recognizable. The whole order usually is not |
| Above both, with most single best orders correct | A uniquely supported order is informative for passages of this kind |

A small *p* value shows only that the share differs from chance. Report the share itself.

## Evidence and analogy

A positive result would be evidence about published prose: three-word phrases crossing its real joins recur in other works more often than phrases created by rearrangement. That is expected of ordinary language, so it mainly calibrates the instrument.

Applying it to a constructed sequence is an analogy. Pieces from unrelated works have no written order to recover, yet the test will still return a best one. The exchanged sets show how often it returns a single, fully supported order where none was written. Compare any selected candidate with that rate. Support does not show that a join is grammatical, that a passage makes sense, or that anyone intended it.

## Limits of this review

* The check shares the audit's definitions of support, family and passage. It can find errors in applying them, not show that they are the best choices.
* The draw necessarily follows the audit's published digest rule. The other calculations were written separately.
* Works catalogued separately may still be copies, and two of them can count as two supporting families.
* Results by author, language and subset are descriptive. The ‘Abdu’l-Bahá panel stays outside the decisions.
* `format.csv`, `extension-plan.md` and `test.py` are mentioned in the materials but were not in the folder. I relied on the column descriptions supplied and did not check claims about those files.
* `audit.json` was not among the listed inputs. Compare its primary figures with those in `verify.json` directly.
