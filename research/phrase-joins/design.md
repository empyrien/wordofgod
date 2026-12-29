# What would a longer construction have to show?

Several unrelated pieces can read as connected. To count for more, a longer sequence needs an order chosen without knowledge of the outcome, new joins read after that order is fixed, and an advantage over exchanged pieces whose joins have equal support from familiar phrases. Trying all 24 orders of the same four pieces helps describe how easily they combine. It cannot turn a sequence selected for reading well into a test.

This plan was written without seeing the corpus, the cards or the individual votes. `audit.py` has not been run. Figures below are arithmetic, or come from [the protocol](protocol.md), [the extension plan](extension-plan.md) and the code. Items marked *illustration* are not estimates.

## What the present packet can support

* One of 32 digest-ordered sequences received two clear marks. The exact 95% interval for that rate is 0.08% to 16.2%.
* The digest assigned the order without regard to the words. That order therefore has no claim to be better than the other 23. A 24-order test of card 84 would check the instrument, not a message.
* Each fixed order is already a random draw from its 24. On average, the number of passing orders per set is 24 times the fixed-order rate. One success in 32 corresponds to 0.75 passing orders per set, with an interval of 0.02 to 3.9. More orders improve precision within a set. More sets are needed to narrow this range.
* The reversed control shares none of the original three joins. Winning against it compares one group of three joins with another.
* `test.py` checks whether an eight-word join is absent from split 2. Because each piece was already required to be rare, absence is weak evidence of new expression. A familiar two- to four-word phrase can still cross the join.
* The intact prose and the long part of each graft do not have the rarity limit applied to candidate pieces. They may be easier to recognize.
* In `extend.py`, controls begin at paragraph openings. Crossed cards have one artificial join, while the candidate has five. The eight crossed endings come from the same eight works as their openings, so these are not eight independent pairs. The code does not exclude the candidate's six source works from the controls.
* Even perfect results on eight controls would leave a one-sided 95% limit of 31% for missed intact passages. The same limit applies to false acceptance if the eight crossed cards are treated as independent.

## What the 24 orders contain

Four pieces have 12 directed joins. Each occurs in six orders. Compared with any chosen order, 11 others share no join, nine share one, three share two and one is the order itself.

If acceptance depends only on independent joins, each with probability *p*:

* A set has 24*p*³ passing orders on average.
* Once one order is known to pass, the other 23 supply 3*p* + 9*p*² + 11*p*³ further passes on average.
* *Illustration.* If 1/32 were *p*³, then *p* = 0.315. Selecting one success would lead us to expect about 2.2 more among the other orders. The 24 results would carry about as much information about the pass rate as 9.6 independent ones.

Pieces that connect easily make this dependence stronger. An opening *and*, for example, may improve six orders at once.

For readers, four orders cover the same local evidence: **ABCD, BDAC, DCBA, CADB**. Together they use every directed join once and put every piece once in every position. The packet already has the first and third. All 24 are useful for a different question: whether whole orders depart from the sum of their joins. That model uses 12 free values and leaves 12 for the departure.

## Choosing a success and testing it

| Procedure | What its comparison must do |
|---|---|
| Fix one order before reading | Compare that order. Its rank can be at best 1/24 for one set |
| Read 24 orders and keep the best | Let every exchanged set keep its best of 24 |
| Keep one success from 32 sets | Let the comparison choose from 32 sets, or start again on unused pieces |
| Extend a success | Freeze it, then score only the new joins |

A rank of 1/24 has no such meaning for a sequence selected because its original order passed. Among 32 unrelated sets we would also expect 1.33 fixed orders to rank first by chance, before ties.

The two withheld joins are fresh evidence, but limited evidence. *Illustration:* with *p* = 0.315, both pass by chance about 10% of the time. Fresh joins needed to bring that below 1%:

| Chance per join | 0.20 | 0.315 | 0.40 | 0.545 |
|---|---:|---:|---:|---:|
| Fresh joins | 3 | 4 | 6 | 8 |

The last column uses the upper end of the interval above. These are minimums because they assume equal, independent joins. Selecting a success favors permissive pieces and readers. *Illustration:* if *p* varies between sets as Beta(0.6, 1.4), its mean is 0.30. After three successes the next join passes with probability 0.72. Do not multiply join rates unless the continuation rate among selected controls supports it.

Direct calibration avoids that assumption. Zero passes in 32 independent exchanged sequences gives a one-sided 95% limit of 8.9%. Reaching a 1% limit takes 299 with no pass.

## The executable question

**In works outside the reference, do short phrases from other works support the written order of new passages more often than the same pieces exchanged among works?**

Run `python3 -B audit.py RAW OUT`. It uses normalized word IDs, writes no words and makes no reading judgment.

1. **Reference and test.** Splits 0, 2 and 4 form the reference. Splits 1 and 3 are two separate tests. Only main records are sampled. The candidate generator did not draw from 1 or 3. The later controls could, and earlier research may have.
2. **Passage.** Draw one 24-word run per work by digest, within one paragraph. Divide it into six pieces of four.
3. **New joins.** Drop a passage if a piece occurs in more than three reference families, or if the six words centered on any join occur in the reference. Report every exclusion. The exchanged joins receive the same six-word check and a count.
4. **Exchange.** Group six works of the same author and language label. Take piece one from one work, piece two from the next, and so on. Both arms then contain identical pieces in identical slots. Every piece appears equally often on each side of each compared join.
5. **Support.** A join is supported when a phrase of at least three words crossing it occurs in at least two reference families. At this length successive joins use different words. Results for two and four words are descriptive.
6. **Orders.** Count supported orders among all 24. Separately record the fixed order, its rank with ties divided, the 11 orders sharing no join with it, and joins 4–5 and 5–6.

**Primary comparison.** For each block, subtract the fixed-order support rate of the exchanged sets from that of the written passages. Combine Bahá’u’lláh and the Báb. The block of six works is the unit. The result holds only if the 95% interval is above zero in both test splits, with at least 20 blocks in each.

**Secondary comparison.** Let each exchanged set use its best of 24 while the written passage keeps its fixed order. The gap between the two comparisons measures the cost of selecting on success. Author, language and other phrase lengths are reported without separate claims. The ‘Abdu’l-Bahá panel stays outside both decisions.

| Result | Meaning |
|---|---|
| Written and exchanged fixed orders are similar | These phrases do not detect genuine order. Their absence cannot count against a construction |
| Written exceeds fixed exchange, but not its best of 24 | Support may help when the order was set in advance. It cannot validate a selected order |
| Written exceeds both | Local phrases recover information about genuine order. Finding that order alone does not show sustained understanding |
| Later joins pass more often after a supported opening | Local ease carries over. Multiplying the separate rates understates chance |

The output compares observed supported orders with two calculations. One treats all joins as independent at the pooled rate. The other keeps the number of supported joins in each set and places them at random. Together they separate generally permissive sets from unusual arrangements of joins.

## Can local formulas explain a reader's success?

The audit cannot answer this alone. It can identify sets for a fair reader test. `same_support` gives an upper count of written and exchanged pairs with the same support at all three opening joins, including pairs with no supported crossing phrase. `sets.tsv` supplies their coordinates.

If enough pairs remain:

1. Match author, language and support at all five fixed joins. Choose pairs by a new digest and use no work twice. Restore the written forms.
2. Show each reader one arrangement of a set. Record the first 16 words before revealing the last eight. Ask what governs what at every join and whether the text is recognized.
3. Count a pass only when two separate readers give compatible relations at all five joins. Compare written with exchanged within pairs. At least six differing pairs, all in one direction, are needed for a two-sided sign test below 5%.
4. Give the 12 two-piece joins of each opening to different readers. Compare passes on the four listed orders with those predicted by their joins.

An advantage at equal support would mean that crossing phrases of up to four words do not fully explain the readings. Recognition, topic and longer grammatical patterns would remain possible. If readers do not separate these controls, a pass or a miss on a candidate says little.

## Evidence to require from a new construction

* A source-based rule fixes the pieces and order. Every attempt is counted.
* Unread joins continue the sequence. Their number is set from the selected-control continuation rate, using its upper limit.
* It exceeds exchanged sequences with equal local support under the same selection.
* Readers independently state the same relation between nonadjacent pieces. That reading weakens when the distant piece is replaced by another with the same edge words. Count suitable replacements before promising this test.
* The unchanged rule succeeds on another work.

The first four concern a connected construction. The last concerns the rule. None establishes intention, a new idea or authority.

## Limits

Phrase support is an analogy for local ease of joining. It is not grammar. A new join may be excellent Arabic or Persian without support, and a supported one may fail in context. Two families can contain copies of one text. The copy check can miss short or respelled quotations. Normalization hides some written distinctions, and language labels are approximate. One passage per work gives short works the same weight as long ones. Dropping common and copied passages limits the result to less formulaic prose. Published passages can test sensitivity, but AI readers may already know them.
