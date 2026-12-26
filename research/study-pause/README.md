# Earlier checkpoint after the one-volume comparison

Work resumed. The [next comparison and handoff](../reading-followup/README.md) supersede this historical checkpoint. The following notes describe what was known at the pause. Read [the manuscript study](../one-volume/README.md) first. It gives the proposed identities, another explanation, image links and reproducible checks. The strongest established result here is the way a scribe actually placed two writings together. The instruction itself does not name their openings. **No additional sustained text has been recovered.**

## Evidence ready for review

- [Full editorial comparison](../one-volume/divisions/summary.json). Equivalent normalized text can have very different paragraph divisions. Check this before testing any position based on paragraphs.
- [Last words of paragraphs](../cadence/README.md). No connected reading. The reader sensitivity gate failed too.
- [How an accidental opening can make sense](../phrase-joins/README.md). Test the next material and the entire proposition, including agency and negation. See the independent recount and the dependence caveat.
- [The Báb's description of ten epistles](../epistle-labels/witness.md) and [the two separated lines of a poem](../two-verses/README.md). Both are source comparisons. Neither establishes an additional message.

## Pilots with unresolved checks

These files preserve runs and negative evidence without promoting a preliminary score to a finding.

- [Direct references](../explicit-reference/pilot-result.json) and [names](../address-evidence/pilot-results.json). Keep extracts, printed editions and complete manuscript witnesses separate. Do not equate Uskú’í with Iṣfahání. The [itinerary](../itinerary/pilot-results.json) recognized both names and the places but failed its instruction check. The conditional verb in BH00383 ¶6 needs a separate review. [Forty years](../forty-years/pilot-results.json) had too few dated cases.
- [Other shared details](../shared-details/pilot-result.json) had no qualifying place. Its split-work calibration also found no fits. The first attempt used a family as though it were a text and missed BH00018. The corrected comparison retains its family for rarity estimates. The [argument sequence](../argument-sequences/pilot-summary.json) had too little material.
- [Witness order](../witness-order/pilot-summary.json) needs family and codex verification before any historical interpretation, especially for multiple copies, fragments and indexed beginnings. The two reproductions of INBA 39 illustrate the problem.
- [Repeat commands](../read-again/packet/summary.json). Two readers saw eight masked items in opposite orders and wrote [first](../read-again/packet/early0.psv) and [second](../read-again/packet/early1.psv) judgments before reading the continuations. Neither identified a specific continuation correctly in advance according to their own [later](../read-again/packet/late0.psv) [reports](../read-again/packet/late1.psv). The [holdout](../read-again/packet/holdout/tests.json) was too small. The custodian saw part of its key before reader assignment. This is exploratory.
- In BH00653 ¶11, the instruction to recite again is followed by a substantial parallel starting at BH00223 ¶16, with [83 consecutive normalized words](../one-volume/overlap/matches.csv). The [printed collection](https://bahai-library.com/bahailib/567.pdf#page=765) divides this inventory record, with the relevant passage in item 384, pp. 726–727. Verify the boundaries and recipient before treating the entire inventory item as a single one. [Voice changes](../voice-changes/pilot-summary.json) and [three-way comparisons](../two-recitations/pilot-third.json) use different definitions allowing gaps. Do not conflate their match lengths with uninterrupted runs.

## Drafts saved before the pause

The following Claude Code proposals parse as Python. They have **not** been tested on the collection or accepted as evidence. Review their input checks, budgets, independence assumptions and output paths before use. Some were interrupted after writing the draft. No additional search or inference is implied by this list.

| Question | Draft |
|---|---|
| Is there an earlier address about the safekeeping of Tablets, as the last part of BH00383 ¶6 says? | [Custody](../custody/custody.md) |
| Do the two inserted prayers have earlier witnesses? | [Prayer comparison](insert.py) |
| What is stable across the three retellings of the passage from the Tablet of Wisdom? | [Comparison](choice.py) |
| Which explicit titles receive later answers? | [Chronology](../questions-by-date/response.md) |
| Do phrases resume after a genuine interruption? | [Resumptions](../return-seams/seam.md) |
| How reliable were the command boundaries? | [Repeat review](../recitation-review/review.md) |
| Does one variable word from each litany clause make a continuous reading? | [Variable words](../litany-columns/source.md) |

For the scripts expecting `catalog.csv`, obtain the one CSV member of the pinned `metadata.tar` under the [collection instructions](../../READING.md). Save those unchanged bytes alongside a separate copy of the four prepared record and form files. Raw books and unmasked packets stay outside Git. The idea to check references to ink, color or marginal text was interrupted before it produced a script.
