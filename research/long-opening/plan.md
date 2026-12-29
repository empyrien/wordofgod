# Can an ordinary opening, read as plain cumulative advances, reach into a whole long work?

[The structural weakness](../step-diversity/diversity-plan.md) · [Paragraph test](../number-readings/twelve.md) · [Whole-book 38-step test](../number-readings/wide.md) · [Language evaluation](../../READING.md)

The paragraph-bounded searches structurally favoured tiny step values. When every path had to fit twelve cumulative advances inside one receiving paragraph and six more inside the same work (at most a few hundred words), only words with small written abjad values could qualify as instructions. The [design diagnostic](../step-diversity/diversity-plan.md) reports the consequence: of **5,947,039** available starting words, only **186** beginnings could feed the old target paragraphs through eighteen steps, and only **19** of those looked like lexical prose under a rough rule. Letters, lone particles and formulae dominated because `ابجد`-order letters total 105 over twelve places while twelve ordinary whole words total about 724. (That arithmetic is the **analogy** that motivates this study; it is not evidence about any run.)

This page fixes one small follow-up. It gives ordinary-prose beginnings a fair chance by removing the single-paragraph ceiling: the words are counted straight through a **whole long work**, so large advances have room to land. It then presents the result as an **unranked, masked, paired display** rather than as a ranked winner. The script prepares the test and reports coverage; it reaches no conclusion about meaning. No part of this assumes the authors intended any count.

## Why this is not a repeat

* [The paragraph test](../number-readings/twelve.md) required the opening twelve inside one paragraph; that is the ceiling we remove.
* [The 38-step whole-book test](../number-readings/wide.md) allowed any start but ranked windows by a learned score, ran insertion and permutation contests, used the length 38 as two nineteens, and leaned on the Aqdas. Its best result came from a familiar invocation, not ordinary prose.
* [The whole-word test](../number-readings/whole-words.md) chose editor openings and then searched for their values; it did not read from fixed, intrinsically-motivated starts.
* Here the start is fixed in advance (**the first word of a long work**), nothing is ranked or chosen for reading well, the pairing order is unrelated, and the Aqdas family is excluded from both roles.

The question is narrow: once ordinary openings are allowed to compete on equal footing, do their selections read as connected language more than matched controls, and does any reading continue?

## The frozen rule

**Unit of inference.** One ordered pair of long works, *(S, D)*, with different catalogue families, both in the Báb (BB) or Bahá'u'lláh (BH) panels. A **long work** is a single record with at least **1000** normalized tokens. The **Aqdas family `BH00001` is excluded** from both roles because it was heavily studied.

**Instructions.** The steps are the full written abjad values of the consecutive words of *S* **from its first word**, taken from the cached `forms-index.tsv` values and never recomputed. A step whose value is not positive stops the run (as in the earlier screens).

**Reading.** Count straight through the whole of *D* from a zero before its first word. After adding step *k* the running total is the position of the *k*-th selected word; it must be at most the token count of *D*. **Paragraph boundaries inside *D* never reset the count.** Positions are strictly increasing, so no two selections collide.

**Lengths.** The reading unit is the first **12** selected words. The reserved continuation is words **13–18** (matching the earlier target length of 18). A further reserved continuation is words **19–24** where the work is long enough. A pair enters the display only if it reaches at least 18.

**Spelling and order.** Selections are shown in their delivered order in the original script with hamzas and other marks preserved, as quotations. Normalized folding is used only for classifying words, never for display or for values.

## The starts and the pairs

* The start of *S* is its first word. This is intrinsically motivated and is not chosen for fluency; the openings of long prose works are ordinary language by their nature, which is exactly the population the paragraph ceiling excluded.
* Each displayed pair is selected by SHA-256 digest, spreading over distinct sources and distinct destinations, after requiring only that *S* reach word 18 inside *D*. **No language score, subject, or wording enters the choice.** The pairing order is unrelated to any content relationship between the two works.
* At most **12** pairs are displayed to keep the reading burden small. Every viable pair is still counted in the funnel.

## Equal nuisance features: the four arms

For each displayed pair the destination, language, length and gross step structure are held constant across four arms, which differ only in what is being tested. The arms are shown together in a per-item shuffled order with no labels.

| Arm | What it is | What it isolates |
|---|---|---|
| **O** original | the real selections under the rule | the test |
| **R** reordered steps | the same step values, interior order permuted, first and last steps fixed | whether the cumulative **order** matters; same first/last word and same span |
| **W** shuffled words | O's exact selected words in a permuted order | whether O's **order of words** carries the sense |
| **P** intact prose | a contiguous real excerpt of *D* of the same length, start chosen by digest | sensitivity: ordinary prose should read clearly |

R and W are matched negative comparisons; P is a genuine passage planted among them. All four are split into the same 12 / 6 / 6 reveal so a reader judges the opening first and the reserved continuation afterward.

## The coverage funnel to report

The script reports the whole funnel, so the structural claim can be checked directly:

1. Available starting windows in BH and BB (the old denominator, near 5,947,039).
2. Long works after excluding the Aqdas family, by panel; how many openings look lexical under a rough content rule.
3. **Structural weakness, same population:** how many long-work openings have an eighteen-step sum small enough to fit the largest single paragraph observed (and the cited 436). This is expected to be very small.
4. **The fair chance:** how many openings reach words 12, 18 and 24 inside at least one whole long work, and how many of those are also lexical. The last number is the direct counterpart of the old **19**.
5. Candidate ordered pairs and how many reach 12, 18, 24, split by cross-panel and same-panel.
6. The content-word fraction of tokens in long works, as the rough chance that any selection is an ordinary word.

The cited prior numbers (5,947,039; 186; 19) are carried as **reference**, not recomputed here.

## What would convince us, and what would not

* **Evidence** here is limited to the counts and the prepared displays. A fair chance is shown if many lexical openings become viable over whole works where almost none fit a paragraph.
* A **reading** is a separate matter, decided later by blind readers working from `private/review.tsv` before any key is opened, each giving a literal rendering, marking the joins between distant selections, and saying whether the reserved continuation extends the sense. The script states no reading and leaves the translation blank.
* It would count **for** a lead only if original selections (O) read as connected language where the matched reorderings (R, W) do not, across several independent pairs, **and** a reserved continuation holds. Intact prose (P) that readers cannot read would show the screen is too weak for the proposed text.
* It would **not** support any claim of intentional authorship. A single fluent fragment, a familiar formula recovered out of order, or agreement on a topic without agreement on the relations between words is not enough. Counting copies of a work, or many pairs that share a source, as independent would overstate the evidence; family counts are the cautious ones.

## Evidence versus analogy

* Evidence: the funnel counts, the exact selections and controls, the reach distribution.
* Analogy only: the arithmetic that ordinary words carry larger values than letters; the judgement that a work's first word is a natural, unchosen start; the labels "lexical" and "content", which describe the kinds of words present, not whether a run is a sentence.

## Limits

* Paragraphs, word divisions and separate letters are editorial features of this inventory; another edition could change a length or a selection.
* Reaching word 18 from an ordinary opening needs a very long destination, so the viable pairs will concentrate in the longest works. The funnel makes that concentration visible; it is a real property of the rule, not a repair.
* Works in one family, copies, and overlapping passages remain dependent. The display spreads over distinct families but cannot remove this.
* The script prepares and counts. It does not judge language, request any model, or touch the network.

## Files

Run `python3 -B study.py RAW OUT` with a fresh `OUT`. Existing files are never overwritten.

| File | Contents |
|---|---|
| `funnel.json` | parameters, checks, the whole coverage funnel, reference numbers |
| `works.csv` | one text-free row per long work: identity, opening sums, lexical flag, reach as source, intake as destination |
| `pairs.csv` | one text-free row per displayed pair: identities, reach, length used, step sums |
| `arms.csv` | the masking key: item, slot, arm kind, length, positions |
| `private/review.tsv` | **contains source text.** Masked four-arm packets as quotations, with blank reviewer columns |

Nothing outside `private/review.tsv` contains source words. The key that says which slot is which arm lives only in `arms.csv`; reviewers fill `review.tsv` before opening it.
