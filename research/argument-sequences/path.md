# Do two long Tablets take up distinct ideas in the same order?

**Status: plan and untested script. No result yet.** The corpus files were not in this folder, so [relay.py](relay.py) has not been run and neither full text has been read. The openings and catalogue details below come from the request.

## The question

BH00085 and BH00018 are described as two Tablets of about 1889, printed in the same two collections and copied under a similar rubric in one manuscript. That is evidence about how they were transmitted. It does not show that one follows the plan of the other.

| | Opening, as quoted in the request | Additional Tablets | Ishraqat |
|---|---|---:|---:|
| Expected BH00085 | یک تجلی از تجلیات اسم کریم | 210 | p. 85 |
| Expected BH00018 | الحمد لله الذی اظهر بسلطانه ما اراد | 221 | p. 2 |

The matching of IDs to openings is an assumption from the order in the request. The script checks it against the catalogue and both forms of the prepared text, and records the result in `identity.json`. It lists the codices the two works share. The inputs have no field for rubrics, so that detail needs the manuscript.

Two works by one author on related subjects will share vocabulary. The narrower question is whether, with shared wording removed, **separate ideas return in the same sequence across most of both works**, more closely than in comparable pairs.

Earlier work in this project is a reason for care. Repeated lists in Bahá’u’lláh usually keep their order, 74 of 79 in [series 143](../landscape/map.md), so order inside one passage is weak evidence here. Only order between distant passages counts.

## The rule

1. **Words.** Marks and letter variants are normalized. Common prefixes and endings are removed only when the shorter form is at least as frequent in the corpus.
2. **Remove shared wording.** Delete from both works:
   - any three consecutive stems they share
   - any two consecutive stems they share when both are rare (in at most 4% of text families)
   - any pair of 20-word windows with at least four content words, and at least half of the smaller window's content words, in the same order (a content word is in at most 20% of families)

   A word that occurs in a deleted passage is then ignored everywhere in that pair.
3. **Keep distinctive words.** A word must be uncommon across Bahá’u’lláh's text families, must not be on a fixed list of divine names, and must occur at **one place only** in each work. Repeats within 40 words count as one place. Nobody chooses which occurrence to match.
4. **Form ideas.** Words that lie close together in *both* works form one group. A group with at least two different words is called an idea. This is a working label for shared vocabulary. Only a reader can say whether an idea is really shared.
5. **Compare order.** Ignore the first and last 5% of each work, where conventional openings and closings fall. Divide the rest into twelve equal segments. Compare two ideas only if they are at least two segments apart in both works. *T* is the share of these comparisons in the same order minus the share in reverse order. One pair of segments can contribute at most three ideas.

**Invented example.** Six ideas stand in segments 1, 3, 5, 7, 9, 11 of one text and 2, 4, 6, 7, 10, 12 of another. One comparison is too close to count. The other fourteen agree, so *T* = 1. Exchange the third and fifth ideas in the second text and twelve agree while two disagree, so *T* = 10/14. The script checks both cases before it reads any data.

## Comparisons

| Alternative explanation | Comparison |
|---|---|
| Shared subject, no shared order | Shuffle the twelve segments of each work in turn. Local clusters stay intact. The weaker of the two results is used. |
| Usual course of a Persian Tablet | Hold each Tablet fixed and pair it with up to 40 works resembling the other. |
| Same period | Repeat the ranking with controls dated within five years, where dates exist. Descriptive only. |
| One striking passage | Remove each segment of each work in turn. |
| A test too weak to notice | Plant two-word ideas in control works, in order and scrambled. |

Controls are works by Bahá’u’lláh with the same language label, half to twice the length, and the nearest profile of 80 frequent words. Each text family supplies one record. **The word profile stands in for genre**, since the files have no genre field. If fewer than 19 works share the language label, the label is dropped and this is recorded.

Two settings are left open: how common a word may be (1, 2 or 4% of families) and how close the words of an idea must be (20 or 40 words). The script chooses among the six combinations by how often an order of twelve planted ideas is recovered in control works, considering only settings that leave at least 19 control pairs usable. If none does, it takes the loosest setting and says so. It does this before comparing the two Tablets. The other five, and divisions into 8 and 16 segments, are reported as sensitivity checks and cannot replace the main result.

## What would count

All of these are required for a **candidate**:

- at least six ideas, in at least five segments of each work, and at least 19 usable controls on each side
- *p* ≤ 0.01 when the segments of either work are shuffled
- a rank within the top 5% of controls, with each Tablet held fixed in turn
- *p* ≤ 0.05 after any single segment is removed
- a chain of at least five ideas in order, spanning at least half of each work
- confirmed identity of both works

| Outcome in `summary.json` | Meaning |
|---|---|
| Not testable | Too few ideas or controls. No conclusion about order. |
| Inconclusive | The checks were not all met, and the order of twelve planted ideas was recovered less than half the time. |
| Not supported by this rule | The checks were not all met, although planted order was usually recovered. |
| Candidate for blind reading | Distinctive vocabulary recurs in order. Shared ideas remain to be shown. |

The thresholds are judgments made without seeing the data. If they prove unsuitable, a revised rule should be tested on a different pair.

## Reading a candidate

`ideas.tsv` gives paragraph and word positions for the target and for up to four of the highest-scoring control pairs. Someone other than the readers should:

1. Extract about 40 words around each position, in the written forms.
2. Mix target and control passages, removing IDs, positions and scores.
3. Ask two readers of Persian and Arabic, working separately, what each passage asserts and whether the pair makes the same point, uses the same example, shares only a subject, or is unrelated.
4. Record recognized quotations and disagreements, then restore the order.

The candidate stands if both readers find the same point or example in at least five links, those links are still in order across half of each work, and no control pair does as well. Even then the explanation could be a common source, a customary sequence of topics, similar questions from recipients, or composition in the same period.

## Limits

- **Paraphrase in different words is invisible.** If one Tablet has بحر where the other has دریا, no link is made. A negative result therefore concerns shared distinctive words only.
- Dropping words that recur in several places removes central themes along with noise.
- Light affix removal will sometimes join unrelated words or separate related ones. Controls receive the same treatment.
- Planted examples are two inserted words. They measure whether the program detects order and may be easier or harder to find than real retelling.
- Control pairs reuse the same works, so ranks are descriptive comparisons and not independent trials.
- The prepared text may differ from the manuscripts. `summary.json` reports disagreements between its written and numbered forms.

## Running it

```sh
python3 -B relay.py RAW OUT
```

The script uses only the Python 3.9 standard library, with fixed random seeds. It stops if its output files already exist in OUT. Outputs contain catalogue codes, titles, dates, coordinates, vocabulary numbers and scores, with no source passages.

| File | Contents |
|---|---|
| `identity.json` | Openings, publication numbers, dates and shared codices |
| `controls.tsv` | Selected works, length, style distance, year |
| `calibration.tsv` | Recovery of planted order at all six settings |
| `pairs.tsv` | Scores for the target and every control pair |
| `sensitivity.tsv` | The settings that were not chosen |
| `ideas.tsv`, `removed.tsv` | Coordinates of links and of deleted wording |
| `summary.json` | Each check and the outcome |

## Record

| Field | Entry |
|---|---|
| Material seen before fixing the rule | The two openings and catalogue details in the request, and the notes in this folder |
| Main comparisons | One pair, one chosen setting |
| Outcome | |
| Blind reading | |
| Replication on another pair | |
