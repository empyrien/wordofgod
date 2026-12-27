# Can two fragments make a sentence we have never seen before?

A new sentence could consist entirely of familiar words. For this reason the [second program](slotjoins.py) never asks which sentence it should reproduce. It asks whether the transition from the end of one fragment to the start of the next behaves like ordinary Arabic or Persian. Claude Code designed and implemented the method. Codex set up the [test](joins-plan.md), [audited the program](joins.py) and ran the [controls with real texts](real-plan.md).

Consider a long series of short clauses with the same three-word introduction. Strip that introduction. A list of related things might make perfect sense throughout but have no grammatical dependence from one entry to the next. A continuous statement has a stronger property. The last word of the first fragment can help determine what follows.

## Why there were only two openings to score

| Step | Families |
|---|---:|
| Inventory, longest member by words including paragraph breaks | 22,933 |
| At least one short phrase in the required recurring format | 48 |
| At least 38 usable phrases in a run | 9 |
| At least 19 pairs after exclusions | 2 |
| Opening passed | 0 |
| Continuation scored | 0 |

We took groups of two to six words after the repeated introduction, recognizing a limited set of clause boundaries. We paired groups in order without overlap, rejecting repeated edges, shared words inside a pair, and four-word joins already present in either direction. For each retained pair we compared the forward and reverse joins and adjusted for how orderly the starting words and ending words already were. This is a statistical measure of local word order. It cannot judge a whole paragraph.

The word association score was trained on four other partitions, with complete families kept together. Vocabulary counts, clause boundaries and the filter on familiar four-word joins use the full collection. The continuation is reserved from this work's **test of order**. The opening scores were identical when calculated without supplying the reserve pairs and with each test partition called separately. Changing the order of one join can alter whether similar joins are admitted later. Filtering first and testing afterward does not model every search that could have been attempted.

| Work | Opening pairs | Positive contrasts | Worse tail of the two comparisons | Holm over openings |
|---|---:|---:|---:|---:|
| [BB00110](https://portlandiator.github.io/PI_browser/?id=BB00110&lang=original) | 13 | 8 | .35676 | .71353 |
| [BB00005](https://portlandiator.github.io/PI_browser/?id=BB00005&lang=original) | 29 | 9 | .92804 | .92804 |

Neither opening beat both reversing individual pairs and reassigning the second phrase among pairs. The reserve stayed closed. No work of Bahá’u’lláh was eligible. This test therefore says little about the main collection of interest. [Counts](data/joins.json) · [Scores](data/joins-tests.csv)

## Why a negative result needs a difficult positive control

The two stages passed in **40/40** artificial texts made from a model with strong transitions. No artificial test based on common topic alone (400 trials) or on alternating phrase types (400 trials) passed. On actual writing the same test was far weaker.

We removed 40 families, then broke 1,920 words of each into triples. Before each triple we inserted the same introduction and after each a conjunction. A noisy clause detector can truncate or lose individual triples. The program had to identify the sequence with the whole collection in the background. In a second run each work had its own triples in shuffled order.

| Passes | Arabic | Persian | Both languages |
|---|---:|---:|---:|
| Correct order, opening | 15/20 | 8/20 | 23/40 |
| Correct order, opening and continuation | **6/20** | **4/20** | **10/40** |
| Shuffled, opening | 1/20 | 0/20 | 1/40 |
| Shuffled, both | 0/20 | 0/20 | 0/40 |

Only 2,561 of 4,800 scored pairs joined exactly consecutive donor words at the boundary in the ordered controls. Four pairs did so in the shuffled versions. We checked that the chosen phrase really was the inserted introduction, used the same family order as the program and checked the number of opening and reserve decisions.

Providing the exact joins in a **different**, shorter experiment with 40 six-word groups from each donor, without the novelty filter, gave 8/20 and 2/20 through both stages. No permutation survived the first. Equal totals in these two experiments cannot isolate the cost of boundary detection, since the number of pairs and the input texts also differed.

We would require agreement about meaning in the original language, with no editorial rearrangement, before taking a successful score as evidence of a continuous statement. Neither this work nor the [parallel search](README.md) establishes one.

[Artificial controls](data/synthetic.json) · [Real inserts](data/ordered-controls.csv) · [Random order](data/shuffle-controls.csv) · [Known boundaries](data/direct-score.csv) · [Replay](README.md#replay)
