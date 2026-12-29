# How far can a report restore the order of its replies?

**When given two genuine passages and told where the two introductions are, the combined rule sets them in their documented order 77 times, reverses them 27 times and ties six times.** That association survives an exact sign test. It does not establish that the grammatical component adds reliable information to ordinary shared words. The much harder search for an unknown set of Tablets failed.

## One test, three separate questions

1. **Order with membership given.** Remove the bodies in a report, retain their introductions and reassign the bodies without replacement. Compare the first two positions once per family. One win means the sum for the two correct assignments strictly exceeds the swapped sum. A single identifying term can solve both positions by elimination.
2. **Membership unknown.** Offer the same place hundreds or thousands of possible texts. Check the proposed matches, then remove the true answer and count false endorsements.
3. **New language.** Where a whole order was restored, read the end of one reply against the beginning of the next. Does one need the other to complete a thought? A series of readable individual replies is insufficient.

The [pre-scoring plan](plan.md) uses Claude’s [fixed agreement features](../notice-replies/agreement.py) (G), a separate measure of distinctive shared words (C), and their sum (J). A notice is up to 60 preceding words, stopping at earlier masked material and conventional closing markers. The reader sees neither the target nor a neighboring masked answer. Candidate edges are the first 80 and last 40 words without double counting. G uses 13 notice and 14 document expressions. **Implementation detail.** The frozen code doubles hits in the *first* 20 words of the supplied notice. Some earlier prose described the last 20. We used the code unchanged. C gives a distinct shared word a larger weight the fewer documents contain it. Names and topics can help. The methods share source words, so their apparent agreement does not give two independent probabilities.

## Results

[Inputs and exclusions](samples/counts.json) · [masked slots](samples/slots.csv) · [first pairs](ranks/pairs.csv) · [whole assignments](ranks/groups.csv) · [all totals](ranks/summary.json)

The familiar benchmark contained 70 positions in 26 reports, 68 positions in 25 family representatives. The new ordering comparison began with 780 marked passages between a formal introduction and a stop. Removing the prior families and examples left 570 candidates. Of these, 426 belonged to 110 multi-passage reports, one per family. These may be quotations as well as separate Tablets. They are held out for this comparison within a frequently studied archive.

| First two positions | Right | Tie | Wrong |
|---|---:|---:|---:|
| G, transfer reports | 56 | 22 | 32 |
| C, same reports | 67 | 20 | 23 |
| J, same reports | 77 | 6 | 27 |
| J, subset with both notices located in the same order | 30 | 2 | 9 |
| J, familiar benchmark | 18 | 2 | 5 |

* J against exchangeability of the first two positions gives **p = 0.000000485** among 104 untied reports. The test asks about matching supplied passages to supplied introductions. Ordinary topic, register and a single shared name can all do this. The family filters limit duplication but cannot ensure historical independence.
* J gained 13 uniquely right pairs over C and lost 3, treating ties as failures. The paired one-sided **p = .010635** misses the fixed .005 threshold. [41 reports](loc/sequence.csv) have both notice locations in the expected order in the 49 companion transcriptions. Five gains and zero losses there do not meet the ten-difference minimum. Location of notices alone cannot certify the inserted texts.
* A unique complete order was right in 42/110 by J, 36/110 by C and 27/110 by G, with the first six used for longer reports. The J results by size were **28/41 pairs, 11/31 triples, 1/12 fours, 1/8 fives and 1/18 sixes**. The 42 include the 28 simple pairs.

**Open search.** The [decision](ranks/retrieval.csv) required a unique J winner by at least one point with positive G and C. With 10,861 possible BH texts in the benchmark, G, C and J each placed the correct body uniquely first **0/68** times. J endorsed three wrong answers. With just the 115 benchmark candidates it endorsed four, one right. In the 570-candidate transfer pool it endorsed 23 of 426, seven right. With correct identities withheld it still endorsed 17. No group was fully restored by this procedure. Do not use it for new attributions.

**Language.** We tested every join in the fourteen unique successes containing three to six blocks. Each left half contained 24 words. Readers saw the documented right side, the best alternative from a competing assignment, or a shuffled right side, all masked. Two sets of readers recognized a dependency in 14/14 intact internal controls. They agreed on **0/34** documented joins, **0/34** rivals and **0/34** shuffles. The outcome is all ties. No new connected statement passed. [Plan](joins-plan.md) · [instructions](reader.md) · [232 judgments](judgments/) · [scores](graded/summary.json).

## The apparently perfect six

Only [BH00101](https://bahai-library.com/inventory/BH00101/) won in the six-way comparison. The winner scored 9.748367. Interchanging the first and fifth gave 9.721453. Lower the weight of G by about 4.45% and the two tie. Removing any one of six expressions from the 27, or either of two among 59 shared terms, also eliminates the unique win. The first notice contributes zero to its proper pairing.

Open [INBA 18, pp. 129–146](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=66). There are three more introduced passages. Check [ʿAlī Pāshā on p. 136](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=69), [Asadabad on p. 139](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=71) and [the passage after Siyyid Bahlūl on pp. 145–146](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=74). Restoring a three-word invocation alone preserved the six-way success. [Including all nine](all-nine.md) changed it dramatically.

| Assigned passages | Rank of documented order | Best order |
|---|---|---|
| Six selected | 1 of 720 | 1 2 3 4 5 6 |
| Same six with invocation | 1 of 720 | 1 2 3 4 5 6 |
| All nine | Tied 67th of 362,880 | 7 2 3 4 1 9 5 8 6 |

Numbers denote positions in each respective source list. They are not numerical instructions. The first screening rule favored separable long quotations and missed some short and inline material. This prompted [a second test using all parsed quotations](../complete-quotations/README.md).

**Page check.** At slot eight five possible starts in the companion tie on the first 100 normalized letters. They lie between offsets 97,919 and 97,924. The notice ends at 97,923. Taking that point to 99,197 gives 65 letter edits for the full body. This is a contextual choice, not a unique machine match. Compare the uncertain typed opening at companion paragraph 637 with **یا رحیم** at the [foot of manuscript p. 142](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=72). Both electronic snapshots agree. [Anchors and ties](nine/locations.csv) · [omissions](nine/drops.csv) · [assignments](nine/scores.csv) · [sensitivity](nine/summary.json).

## Replay

Use the [prepared inventory](../number-readings/prepare.py) as `RAW`, the first 33 and further 16 typed volumes in `DOCS` and `MORE` as in the [source guide](../witness-additions/README.md), and both local inventory downloads as `BASE` and `NEW`. The reader scripts check the stored judgments. The experiments contain source positions rather than redistributed manuscripts. Run from the repository root in a fresh directory.

```sh
D=research/notice-order
O=$(mktemp -d)
python3 -B "$D/material.py" "$RAW" "$O/samples"
python3 -B "$D/anchors.py" "$O/samples" "$RAW" "$DOCS" "$MORE" "$O/loc"
python3 -B "$D/ranking.py" "$RAW" "$O/loc" "$O/ranks"
python3 -B "$D/transition.py" "$RAW" "$O/private" "$O/packet"
python3 -B "$D/review.py" "$RAW" "$O/graded"
python3 -B "$D/nine.py" "$RAW" "$DOCS" "$BASE" "$NEW" "$O/nine"
```

The masked reading and sensitivity programs refer back to committed tables. Compare the regenerated tables before reuse. External judgments can differ. The observed rankings and all grading arithmetic are reproducible from the saved inputs.
