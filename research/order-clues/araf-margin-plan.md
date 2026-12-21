# Can a reader detect a missing line that still makes sense?

A [previous experiment](keep-seven-plan.md) removed three consecutive words selected by a language test. This follow-up uses places where the *manuscript tradition* supplies a comparison. The words under test are visible prose. The questions are which versions of a passage are intelligible, which readings are attested, and how to tell when a relationship between words survives a cut. There is no requirement to guess an unknown message.

## Three cases and one related comparison

The five-title invocation in [al-Aʿraf](four-ranks.md) has three lengths in rank I and two in rank IV. The [visitation for the First](../products/readings.md) contains two other relevant passages. The longer witnesses have three clauses after the reference to oneness in ¶14 that are absent from the short selection. In ¶20 the four body clauses on [p. 170](http://bluefin.live/wp-content/uploads/2023/05/INBA.6007C.pdf#page=85) are accompanied by a marginal clause. [Image 119](https://bayanic.com/lib/scan/sacred/Point/Misc-b/MISCB119.jpg) and the citations in two later tablets give the clause in second place. An additional AI transcription from the page alone put it last. This is a motivation, excluded from the blind results. Neither that suggestion nor the layout proves where the scribe intended the words.

We have seen these passages. They form four demonstration cases in two works, not a random sample or four independent confirmations. The four versions to be scored for each are as follows. Wāw is joined throughout. Use short context on both sides to make a damaged edge less obvious. Freeze each sequence by hash before issuing the packets. Document uncertain readings and experimental cuts separately. Only attested words in their received order may be attributed to any author.

| Passage | A | B | C | D |
|---|---|---|---|---|
| X.9 I | H, all five | N, three | H minus B and E as whole clauses, retaining the second ending | H with a 30-word interior cut pairing the second noun with the fourth verb |
| X.9 IV | H through the last إلا إياه | C to the same point | H minus the C and D clauses, retaining B's own ending | H minus 12 words, retaining its third ending after the first title and ending with D and E |
| First ¶14 | Longer form | Short selection | Three adjacent three-word units removed one unit earlier than in the short form | Three-word units removed with the same width but split between the act and its noun |
| First ¶20 | With margin in second position | Body only | Whole extra clause at the end, as suggested from its physical location | Same four words after the third title and before its complement |

Letters A–D in this table label test versions only. In the first two rows the names B, C, D and E inside the descriptions follow [the name key](araf-witnesses.md). Compare A and B as two documentary states in each example, C and D as artificial changes. B in the last row is a reading of only the body of a page with a marginal note. It is **not** a separate witness without the clause. Treat all completions as compatible with multiple histories of transmission. The pattern that led us to examine the manuscript is already known. Test how much, if any, of the difference is apparent to fresh readers.

## Matched comparisons

Seek 24 additional passages with repeated openings in 24 other families. Within each Arab-script paragraph of the BB and BH files, use every start with four consecutive equally long units of 4–12 words. The units must share at least their first two words, be pairwise distinct and have at least two columns after those first two words in which the middle units differ. Exclude the source families above, BB00525, BH00033 and BH00094. Treat this as an operational definition of a repeated unit. Require no manual decisions about syntax, topic or genre. Longer passages may be part of the context. Include up to three words at each end. Retain each family's lowest SHA-256 rank by pin, paragraph, start and width, using fixed salts for ranking, and take up to 12 BB and 12 BH with any shortfall filled from the other group. Record all denominators. Make four readings.

* A retains four units.
* B omits the third unit exactly.
* C omits the second exactly.
* D removes one unit's worth from the interior, starting just after the first differing column of the second unit. The new unit contains the beginning of the second and the ending of the third. Check D against A, B and C. A grammatical hybrid may result.

This sample is a stress test of whether a reader can see a break within a repetitive construction. A whole-unit deletion may simply shorten a list. Word count alone distinguishes the original here, so no question will ask the reader to select an original from alternatives. B, C and D are matched on length within each additional passage. Add four flanking control passages to each packet, two in ordinary order and two with all words shuffled within passage, at similar lengths from other families.

## Masking and decision

Prepare four counterbalanced packets. Each includes exactly one reading per family. In the two source works above give each reader one of the two passages per work, using two separate sets of four packets if needed to prevent one reading from revealing another. Rotate the treatment of additional passages across four packets. Seek two fresh AI assessments per version, no view of other readings, provenance or purpose, no references. Reading the same model twice measures consistency under masking, with no independence assumption. Preserve the actual reports. They are not scholarly endorsements.

Ask for the largest continuous intelligible span by word position, category, unresolved words, a literal reading, any discordance at a particular junction, and what is said of whom or what. Grade a list or formula separately from a proposition or meaningful connected fragment. Require agreement to cross the premarked comparison region (at least one word on each side of the new join) and no flagged break there. Count whole-passage acceptance separately. A further comparison asks whether readers who accepted a revised relation actually stated it, retained multiple readings, or silently supplied absent information. Report counts by version separately for the additional cases, and case by case for the manuscripts. Keep failures. Use the matched B and C mean against D in the same families as a descriptive comparison. Include both named and unknown joins in blind review. Do not generalize from these selected cases to error rates in manuscripts or the existence of a cipher.
