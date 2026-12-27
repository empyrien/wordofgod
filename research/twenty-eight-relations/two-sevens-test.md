# A test on the words after “unseen” and “seen”

**Further evidence for the numerical assignment.** A [table published in 2020](../formula-readings/seven-pairs.md) supplies a comparison outside the original test. All four positions that distinguish the two orders agree. In the second seven, two separate cells qualify the result. The source behind this publication remains to be checked.

**Later collation.** [The same seven in a second work](../one-more-ali/README.md) helped predict another manuscript reading. The exact internal order in BB00657 depends on the source. [A quotation in print](../one-more-ali/sources.md#the-competing-ending) ends the visible seven with Muḥammad then Ḥasan, where the inventory gives Ḥasan then Muḥammad. Both preserve the exchange of groups.

[Why use these groups?](two-sevens.md) · [Plan for names](seven-people-plan.md) · [Plan for numbers](seen-plan.md) · [Fixed test on prose](https://github.com/empyrien/wordofgod/blob/dc0caec/research/twenty-eight-relations/two-sevens-plan.md) · [Second test with context](https://github.com/empyrien/wordofgod/blob/daa5e3f/research/twenty-eight-relations/seams-plan.md)

**The groups can be identified in the Báb’s lists. We did not find a reliable signal for applying the same rearrangement to Bahá’u’lláh’s prose.** Even when the output reads well, the words that make sense together may have been together to begin with.

## First look for the same people

In 651 BB and 11,661 BH inventory records, keep the names in order, including repeated names. Project onto the seven given names within 150 positions and record also the 40-position subset. Count only consecutive projected hits. Keep one extra or missing name separate. These are transcriptions, excerpts and variant copies, not independent works. See [dictionary and procedures](people.py), [hits with coordinates](seven-hits.csv), [seven different names](seven-distinct.csv), [counts](people.json).

* The twelve Imams occur in order three times in BB, including the example used to set the test and BB00128 and BB00138. The traditional fourteen occur strictly in BB00019, BB00067 and BB00076. There are 31 windows giving the seven different names in the specified order and none in the exact reverse. Overlapping windows and repetitions are allowed.
* The full two lines in the opposite order R F occur in the inventory reading of BB00657 ¶28. Splitting the exposed join in BB00047 supplies F R in ¶23. Neither internal reversal preserves those matches. In BB00014 the inventory is short by one name, as the [copy comparison](two-sevens.md) shows. No corresponding BH match, even for the seven different names in order. The isolated R sequence is too permissive, especially if one name is omitted. In particular, علي can stand for the preposition على.
* Ignoring fathers after بن or ابن raises the count of traditional lists from three to eight. Even that filter misses the prayer in BB00011 ¶47, which repeats a preposition approaching a name. We read that list directly. A failed string search is not proof of absence. [All extended hits including labelling words](seen-orders.csv) · [Code](seen.py)
* In the examples that distinguish F R from R F, the labels accompany the groups or occur later. We did not find an advance instruction with **both** labels in the right order before the entire passage. One can describe the arrangement without having predicted it.

## Could the numbers identify the people?

The proposed second line was 1001, 1010, 1011, 1100, 1101, 1110, 1111. The first four entries in the PI number sequence after 1000 at BB00047 ¶23 fit, but the remainder there reads 1111, 111, 1111. The parallel online version has question marks. We cannot reconstruct all seven assignments from that evidence. The other predicted continuation at BB00067 ¶17 goes from a first list to a general statement about another seven. It does not name those seven there.

In BH the run of numerals in [BH00132 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original) reaches 10, 11, 100, 101, 110, 111, with an initial 1 outside this series. It does not map them to these people. BH01378 ¶4 refers to a thousand lira. In BH01893 ¶6 the address 1111 and the Muḥammad 24 words later have different referents. Checking word values separately gave 412 maximal pairs and one triple in the scan. The triple, 1000, 1001, 1010 in BH02691 ¶6, concerns harm. The nearby علي is a preposition. No numerical assignment survived reading in context. [Written digits](seen-digits.csv) · [Word values](seen-values.csv) · [Totals](seen.json)

## Is the pattern copied with other words?

A list can resemble the prayer at three levels. It can have seven distinct words, have the same counts (4, 4, 2, 1, 1, 1, 1), or repeat **the same words in precisely the same places relative to each other**. The last comparison allows seven completely different words. Windows overlap and must fit inside a single paragraph.

| Text and normalization | 14-word windows | Seven distinct | Same counts | Same repetition positions |
|---|---:|---:|---:|---:|
| BB, normalized words | 1,305,547 | 11,262 | 264 | 0 |
| BB, also strip conjunction and article | 1,184,058 | 7,854 | 260 | 2 |
| BH, normalized words | 3,603,041 | 1,496 | 57 | 0 |
| BH, also strip conjunction and article | 3,193,723 | 454 | 17 | 0 |

The [two exact cases](seams-exact.csv) are the same traditional roster. The mechanical alternative skips isolated و and strips one initial و and then ال, even where this can damage a word. Among all seven-distinct windows, **no changed F R, R F or full backwards reading** recurred intact in another record of its own panel, with either normalization. [Results](stable.json) · [Cross-record matches, header only](stable-cross.csv.gz) · [Code](stable.py)

## Can a new sentence be read?

This is a different test. It does not require that a recovered sentence already exist elsewhere. Take consecutive opposite labels غيب and شهادة, allowing the forms in [the dictionary](seen.py), at most 40 positions apart. Use the **next** 14 words in the same paragraph. F R, predicted for unseen then seen, moves positions 8 and 9 ahead of 6 and 7. R F, predicted for seen then unseen, additionally swaps the two resulting lines of seven. Neither reverses the words within a line. No main BH candidate had exactly seven distinct words, so only the fixed positions could be tested here.

For a check independent of the target, count word pairs in the ‘Abdu’l-Bahá panel. Use mean log probability of the next word, with 20 prior observations distributed by smoothed unigram frequency. Compare the prediction with the other direction, original, backwards and 99 shuffles of the same words. Of 113 BH passages, keep the first in each direction per record, 105 passages in 101 records.

| Comparison | Predicted order scored higher |
|---|---:|
| Average of 99 shuffles | 102/105 |
| Backwards | 100/105 |
| Other grouping order | 28/105 |
| Actual passage | 12/105 |

Most original neighbours stay together, so beating a scramble is easy. F R and R F share **twelve of thirteen** internal joins. The distinction rests on just one. After removing four records with both directions, 94 and 3 remain. The one-sided label permutation gives p = .5764 with 9,999 shuffles. Enumerating **all** choices for the three minority labels using the stored scores gives 86,064/147,440, or p = .58372. See [the independent check](audit.py). Both calculations ask the same question. The minority fails the preset minimum of five. This comparison cannot establish a directional rule. [Rows](stable-text.csv.gz) · [Summary](stable.json)

The first example each way and the largest gain were specified in advance. BH00002 ¶75 breaks لا يشغله شأن عن شأن. In BH00049 ¶17 the line begins with غمام فضل سحاب فيض and displaces the connection to و الشهود. BH00196 ¶3 uses شهادة in the sense of martyrdom near a different expression for unseen and seen. Its improved score moves من قلمك away from the words it qualifies. These are review judgments.

## Keep both ends of the passage

For the positive control, start with a genuine line, apply the inverse of the assigned operation and see whether the model prefers the restored line over the alternative. It succeeded only 52/105 times. In an exploratory rerun, include up to seven words on either side and the initial word probability. Recovery improved to **80/105**, with 11 ties. On the actual examples only 11/105 scored above the original, including 9/84 with a full seven words after the passage. [All joins and scores](seams.csv.gz) · [Script](seams.py) · [Counts](seams.json)

A stricter expression requires an actual coordinating و and adjacent terms. Of 94 records only [BH01069 ¶7](https://www.bahai.org/r/170507577) has the less frequent order. It belongs to a longer enumeration, اهل السر والشهادة والغيب والظهور. Moving the words disrupts it. Among the 94, one changed line beat both alternatives with every new pair attested in training. Allowing شهود as well yields 797 records and six such lines, including the first. Only one record still has the less frequent order.

| [All six under this broader, adjacent rule](seams-supported.csv) | Reading at the change |
|---|---|
| BH00682 ¶12 | Moves عليه away from the balanced عليه و علي. The resulting change of attachment is possible but ambiguous. |
| BH02472 ¶3 | Breaks the second كم من عبد and separates شهد و انكر. |
| BH07780 ¶1 | Changes the order of علي من في الامكان to في الامكان علي من immediately before بان تجعلني. |
| BH08502 ¶2 | Separates بر from اقبال and leaves بر before the following در. |
| BH08711 ¶2, also the only strict result | Breaks the Persian pair لازال بوده و خواهد بود by inserting و امتحان. |
| [BH09668 ¶2](https://portlandiator.github.io/PI_browser/?id=BH09668&paragraph=2&lang=original) | A fluent alternative. It exchanges only the places of grace and mercy. |

In the last case, compare بايادي **فضلك و رحمتك** و عطائك with بايادي **رحمتك و فضلك** و عطائك. The prayer continues naturally into معرفتك ثم اكتب لي من قلمك الاعلي because the words immediately before the continuation were untouched. No new continuous statement emerged. For a future test, require the **changed connections themselves** to carry meaning into the next unit, and seek more genuinely opposed examples before fitting any switch.
