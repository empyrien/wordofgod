# Independent review of the comparison

Recorded after [the fixed design](https://github.com/empyrien/wordofgod/blob/6809a65d5fe66127683f47b53cf0f052a5860fbc/research/opus-studies/plan.md) and before the experiment program or scores were available. The original design and its decision thresholds stand.

For Arabic pieces A, B and C, the observed joins are A → B and B → C. Reassigning the right ends can produce A → C and B → B. A piece cannot follow itself at the same location in an ordinary linear reading. That may change the baseline in either direction.

## One sensitivity check

Keep the original scored join groups and their scores. For each, enumerate every permutation of the right ends. In the second calculation omit permutations where any left piece would point back to itself, identified by its original position in the same host. Repeated wording at different locations is allowed. Keep the identity permutation. Give all remaining permutations within each group equal weight. Compare the original mean difference with the difference using this new baseline, giving each join equal weight as before. Count groups with only one valid permutation and the fraction of joins they contain. If the output lacks sufficient coordinates, explain this and reconstruct the positions before scoring.

This is a check of the comparison, with no extra significance test or change to the original verdict. It cannot correct selection of language boundaries or the fact that the quotation filter was applied to the observed joins. A favorable contrast could still reflect a writer resuming an interrupted quotation, a conventional invocation or ordinary grammar.

## What the review must preserve

- Distinguish records in the input, hosts passing the filters, and independent groups used to set aside material. Assess sensitivity to the largest contributors.
- Verify the outcomes of all planted trials, the all-Arabic controls and the fixed support conditions. If a sensitivity or coverage requirement fails, retain the inconclusive verdict.
- Preserve written forms for readers and inspect the effects of dropping initial wāw, including on words where it belongs to the stem.
- Count a continuation as fresh only if it was withheld from selection as well as from readers. A low next score used to choose the end of a run would expose it. Report any such limitation before interpreting a reading.

## Results of the independent check

The arithmetic replay in a separate checkout reproduced **all eleven files byte for byte**, including the source hashes, selected positions, masked texts, answer key and continuation coordinates. [The independent program](review.py) then used the saved group membership and read the pinned collection again. It checked the source coordinates of all 13,071 scored joins and reconstructed their word counts, adjacent-pair counts and alternative pairing matrices without importing the experiment code. It reused Claude’s selection of boundaries. It cannot establish that the classifier identified each language correctly.

| Comparison | Average advantage of the observed order |
|---|---:|
| All permutations, as planned | −0.004339 |
| Exclude permutations with a self-join | +0.002943 |

The sign changed. Both contrasts lie close to zero on a scale where each join’s score runs from −3 to +3. In 3,038 of 3,241 groups the original shuffle could generate a self-join. Excluding these left only the observed assignment in 552 groups, or 1,104 of 13,071 joins (8.45%). Those groups contribute exactly zero to the second contrast. The registered comparison remains negative, with one-sided *p* = .65803. No significance test was specified for the sensitivity check. [Recount](review.json) · [Primary results](result.json)

The planted examples answer a narrower question. The test detected an **aggregate change** in each of 60 simulations, including all 20 where just 5% of eligible records were modified. The same detector located 59,750 of 91,131 planted joins exactly (65.6%) before grouping. Detecting a widespread tendency is easier than identifying one particular passage. These trials use artificial gaps and the sampling conditions described in [study.py](study.py). They do not put a numerical upper limit on rare natural examples.

Reproduce from the repository root with the [pinned collection](../partial-inventory/snapshot.json). The script prints JSON for comparison with [review.json](review.json).

```sh
python3 -B research/opus-studies/review.py "$PI"
```
