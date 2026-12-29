# Three other ways to let the positions decide

[Two texts](openings.md) · [Claude’s Persian proposal](persian.md) · [All results](README.md)

## A rule inferred from the actual cuts

A Persian opening could be made to say, in outline, “I hope He opens the door of His favour … by the Sun of Truth shining from the horizon of the prison …” It was the sole initial pass in 16 applications of a learned counting procedure. Both calls graded its extension 2. The text goes straight from the shining Sun to a reference to having no spare shirt. The [Library text, BH09559](https://www.bahai.org/r/293046518), uses an oath, supplies the transition into a recollection, and makes clear who lacked a change of clothing. The selection drops the word introducing the oath and also the link into the recollection. It cannot recover the point by preserving evocative nouns.

[Plan](switch-table-plan.md) · [Fit a table](switch_fit.py) · [Run it](switch_read.py) · [Locations](data/switch-targets.csv) · [Every sequence including Sfa1](data/switch-next.csv)

We tried working out a set of instructions from readable selections alone. A reader is either omitting words or retaining them, starting in omission. Add the abjad of **every** word consumed, including those left out. The remainder after division by nineteen is 0–18. For each state and each remainder, a table tells the reader whether to switch for the next word. Never reset the running sum.

A proposed edit can force the same table entry to do two contradictory things. Checking all such conflicts tests the full family of 2³⁸ tables without trying every table individually. We required the last span to be complete. Of 191 editorial choices, two fit some table, compared with two of 191 fixed alternative orders. Just one of the 88 readable edits fit. No five-span edit fit. We also checked [known, constructed switches](data/switch-calibration.csv) as a software test. [Summary](data/switch-summary.csv) · [Five spans](data/switch-five-summary.csv)

For the one readable fit, T20-1 in BH01050, here is the table that introduces the fewest switches.

| State while reading this word | Remainders that switch for the next word |
|---|---|
| Omit | 6, 15, 16 |
| Keep | 0, 13, 15 |

This opening never visited 17 of the 38 entries. **131,072** possible tables agree with it. The opening ends at position 28. The agreements determine what to do with words 29 and 30, including one kept word. Already the next decision depends on an entry never used. The editor saw through word 38. [Forced decisions](data/switch-forced.csv)

With the least active completion the edit failed to continue at either length. On 16 separate paragraphs, including Sfa1, it produced one readable opening and no complete successes. Shuffling the words and rearranging the instructions each gave none at either length. Unbroken prose passed 16/16 at both lengths. Even the apparent ability to fit one paragraph was ordinary. Repeating the whole fit and best-table selection on rearranged openings reached the same or greater support in 7,174 of 9,999 draws (p = .7175 with the observed case included). [Test](data/switch-test.csv)

**Limit.** The exhaustive part concerns compatibility with the edited openings. The forward reading uses the specified default for unknown entries. It does not test what every other table would say.

## Folding a paragraph

Claude suggested connecting a condition in one half of a paragraph with a consequence in the other. We tried it in the original Arabic. [Plan](fold-plan.md) · [Mappings](fold.py) · [Counts](data/fold-counts.csv) · [Selection](data/fold-selection.csv)

Set aside the first and last five words and a single middle word if needed. In the *Lawḥ-i-Ḥikmat*, two calls supplied candidate word positions in separately labelled halves without seeing the position numbers. There were 74 distinct six-word exercises in 16 paragraphs. Look at the three words on the left. Do the three on the right occupy the same positions, or the positions reflected about the center, restored to reading order?

| Alignment | Single word pairs aligned | All three aligned |
|---|---:|---:|
| Parallel | 12/222 | 0/74 |
| Reflected | 10/222 | 0/74 |

The parallel arrangement won under the planned equal weighting of paragraphs. In each paragraph we also shifted the right positions circularly by −10 to +10, testing the better of the two alignments each time. Combining [all 21¹⁶ possibilities](data/fold-exact.csv) gives a descriptive upper-tail fraction of .03254, close to .03270 in 10,000 draws. This compares individual coincidences against small local shifts. The editors' choices need not be uniform under these shifts. It is an exploratory result among many tests, and neither alignment recreated one entire triple.

For the *Lawḥ-i-Burhán* the editors had only the first half. Parallel positions produced one initially readable stretch in 16. Moving the right positions one place later produced two, one place earlier none, and reflection none. The **same six words scrambled** also passed in the one parallel success. Continuous prose passed 9/16. Across the 15 extensions to the next eligible paragraph, all the selection methods failed, including the scrambled readings. Unbroken prose passed 14/15.

The six words at work positions 338, 367, 370, 394, 423, 426 in [BH00336 ¶5](https://portlandiator.github.io/PI_browser/?id=BH00336&paragraph=5&lang=original) are ما نبذت ورائک فی حکم لک. One can take ما to mean “what” and arrive at something like “what you cast behind you in a ruling of yours.” In the original it precedes عاشرت and functions as a negative. The relation comes from the selection. It does not continue.

## Two outer letters at a time

[Plan](edges-plan.md) · [Counts](data/edge-counts.csv) · [Locations drawn](data/edge-chosen.csv)

Take 96 earlier readings and 96 fixed orders of the same jumps. Use the first and last letter of each consecutive source word as two abjad steps, with no reduction. Also try last then first. A one-letter word supplies the same value twice. An opening using an odd number of steps leaves the other letter of that word as the next instruction.

* Initial then final matched 16 editorial openings and 20 comparison orders.
* Final then initial matched 17 and 17.
* Thirteen selections could be displayed under the plan across eight target works. Adding six more words passed 0/13. Adding twelve passed 0/13. The permuted steps and scrambled additions also passed none. Unbroken passages passed 12/13 then 13/13.

These are exact matches of **indices**. In every case the test concerned the next actual words in their given order.

## The earlier fifty exercises

We retained the older [fifty abridgments of the Most Holy Book](earlier-plan.md) as they were, even if they begin immediately or have gaps beyond nine. Each uninterrupted run of words supplies one pair of numbers. Count from the start of the 52-word paragraph. No wrapping, no new paragraph. [All positions](data/earlier.csv) · [All 398 occurrences](data/earlier-places.csv)

Only eight edits and two comparisons were expressible under the small-count skip convention. Five edits matched in 56 places. None could supply all six further steps within the same target paragraph. One comparison had 342 matches of which three had room. This tells us about reach and available space. An inability to express an edit is different from evidence against its language.
