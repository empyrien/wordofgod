# When a second passage is a second copy

[Two doublings at the same chapter ending](endings.md) · [Page concordance for the Qayyúmu’l-Asmá’](order.md) · [Three readings checked in other copies](witnesses.md)

The first question was whether a prediction could look successful because the test text had already appeared under a different identifier. Finding related passages led to a separate textual question. In two manuscripts of the Báb’s *Qayyúmu’l-Asmá’*, a long address appears in chapters 50 and 53 and a shorter passage in 53 and 54. The copy reproduced in INBA 3 gives each once. Treat these passages as related in any future test. The evidence does not establish a cipher or settle which wording came first.

## Finding related records

The [plan](plan.md) specified whole-library comparisons in the [pinned inventory](../partial-inventory/snapshot.json). The [index](families.py) assigns an exact integer rank to each string of seven consecutive normalized words. It never counts a window crossing from one record to another. A paragraph break inside a record does not interrupt a match. The 12,312 records contain 6,155,977 words and 5,635,649 distinct seven-word strings. We excluded 780 strings appearing in more than 24 records from the shared count only.

| At least 15 shared strings plus this fraction | Links | Groups including singletons |
| --- | --- | --- |
| 30% of the smaller set | 283 | 12,034 |
| 60% of the smaller set | 183 | 12,130 |
| 30% of the larger set | 58 | 12,254 |

The primary rule finds 34 BB pairs, 243 BH pairs and six cross-prefix pairs. The largest group has 27 members. The known pairs BB00257 with BB00261 and BB00233 with BB00667 were linked. Use [group identifiers](components.csv) to withhold related texts together. Follow the [direct links](links.csv) when investigating why two records are grouped. An anthology can join unrelated extracts. Failure to link cannot prove independence.

### Checking an earlier result

The [address and rhyme study](../parallel-composition/README.md) used BH10972 in training and BH03587 in testing. Both link to BH00022. They share **zero** seven-word strings directly. Removing the test row nevertheless changes 11/93 correct suffixes to 10/92, with 2.045 expected and an exact upper tail of .00000422 under the original conditional comparison. The two stricter maps remove no rows. This [sensitivity analysis](results.json) concerns the rhyme result only. It does not independently replicate that study or recover a hidden sentence.

## Where the two bodies of writing overlap

A second screen with no frequency exclusion found [105 maximal exact stretches](cross.csv) of at least 21 words across 62 BB–BH pairs, spanning 24 BB and 30 BH records. BH00004 alone contributes 21 stretches, BH00005 thirteen and BH00008 seven. The longest spans 145 words of BB00365 from paragraph 3, word 145, and the quotation in BH00004 from paragraph 128, word 11953. Positions count from one within the **whole record**. Large quoted passages and familiar prayers are expected to overlap.

The [ten sites](gaps.csv) between two such stretches differ by at most eight words on either side. Row identifiers count data rows of cross.csv from one. [Direct comparison](readings.json) verifies the 21 words on each side of each gap. We [selected three pairs](witness-plan.md) after reading the digital differences. Those checks are exploratory. No probability is attached to overlapping windows, the subject matter of a quotation or a match to a known variant.

Run `python3 families.py "$COLLECTION"` using NumPy and the pinned PI_browser/data/collection folder. This rechecks the files and synthetic cases without rewriting the observations. See [reproduction of the manuscript comparison](order.md) for the remaining commands.
