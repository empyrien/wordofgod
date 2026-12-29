# What comes after nineteen?

**Rule.** Take every word whose written letters total exactly 19. Read the *following* word. For example, **واحد** gives 6 + 1 + 8 + 4. Keep every repetition and stay in the same work. No expected sentence or topic was supplied. Test the original order first, then separately allow rearrangements.

**Result.** One sequence in the Báb’s commentary can be read as a full eight-word Arabic sentence. Its grammar has a source in the surrounding text, its wording is unstable across copies, and the stream breaks immediately afterward. Neither the Báb nor Bahá’u’lláh produced a sustained reading that passed the comparisons. This result applies to the exact rule and preparation below.

## The eight words

> الشيء المعلوم الاول ونوره اتحدا في جوهري الکريم

One possible reading is *The first known thing and its light united in my noble essence.* This is **an experimental assembly**, never a quotation from the Báb or an authorized translation. It takes the last part of **جوهري** as “my” and understands **اتحدا** as a dual. Test it directly in [BB00008](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=148&lang=original). The numbers are successive hits inside the work. The positions count the prepared tokens from one.

| Hit | Marker | Read | Paragraph | Position read |
|---:|---|---|---:|---:|
| 25 | ايجاد | الشيء | 127 | 7,861 |
| 26 | وجود | المعلوم | 135 | 8,307 |
| 27 | وجود | الاول | 138 | 8,503 |
| 28 | واحد | ونوره | 148 | 8,919 |
| 29 | واحد | اتحدا | 148 | 8,921 |
| 30 | واحد | في | 148 | 8,930 |
| 31 | واحد | جوهري | 149 | 8,972 |
| 32 | وجهه | الکريم | 154 | 9,177 |

**Continue without changing the rule.** Hits 33–40 are **وهو الشيء لا انما من معانيه من من**. No connected reading carries the thought through that stretch. A smooth stopping point after eight was noticed in follow-up. The first scored test asked for six plus six.

**Read the source.** All four middle words follow **واحد** in just 54 source positions. A passage discussing Muḥammad and ʿAlī already has a pair, a dual verb and a description of their unity. A closely related wording occurs in a tradition attributed to ʿAlī in [al-Bursī, p. 256](https://books.rafed.net/view/3507/page/256). See also the [discussion of the tradition](https://hurqalya.ucmerced.edu/node/2271/). Recensions differ. These sources help explain the grammatical material. They do not authenticate the attribution or establish a direct textual lineage. There was no exact consecutive three-word run of this extraction in the prepared inventory. A passage can lend grammar even when no such run is copied.

**Read the hand.** [INBA 69, p. 204, lines 1–5](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=206) shows **ونور** without the possessive suffix in the searchable reading. The final stroke of the verb resembles an undotted yāʾ. The source phrase **في جسد واحد جوهري** admits an adjectival reading of the last word. The typed companion separates the conjunction from the following noun, changing what the rule selects. The related [BB00010 ¶210](https://portlandiator.github.io/PI_browser/?id=BB00010&paragraph=210&lang=original) also varies. Compare [69, p. 103](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=105), [14, pp. 191–192](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=92) and [40, p. 68](https://www.datocms-assets.com/74307/1659043373-inba_v040.pdf#page=70). We did not harmonize the copies. [Coordinates and markers](shared/locations.csv) · [companion audit](shared/companion.csv) · [phrase matches](shared/phrases.csv).

**Hold the inherited clause fixed.** [After seeing the candidate](shared-source.md), keep hits 28–31 together. For the outer four, use only alternatives following the very same marker spellings in this work. There are 36 ordered choices giving 21 different strings. Two masked readers both graded the candidate a complete statement. They also did so for **4 of the other 20** ordered strings and **1 of 11** additional controls with order relaxed. This is a sensitivity check around a selected phrase, with only 2 of 8 ordinary extracts receiving that strict grade. It is not a probability of discovery. [Scores](eight/counts.csv) · [all decisions](eight/results.csv).

## The full experiment

[Original plan](plan.md) · [token totals and tests](stream/summary.json) · [coordinates](stream/coordinates.csv) · [fixed six-word groups](stream/clouds.csv)

| Prepared original-language data | Bahá’u’lláh | The Báb |
|---|---:|---:|
| Records, including three empty BH records | 11,661 | 651 |
| Words | 4,516,307 | 1,639,670 |
| Following words read | 4,514 | 2,788 |
| Records producing at least six | 86 | 60 |
| Family representatives with at least six | 83 | 57 |
| Family representatives with at least twelve | 19 | 32 |
| Ordered stream beats mean of shuffles | 33/83 | 24/57 |
| Ordered stream beats matched other number | 37/83 | 26/57 |
| Best of 720 orders beats best other-number order | 48/83 | 29/57 |

The word-pair score was learned on the separate AB texts. A family contributes its longest record, with ID breaking ties. The other number is selected in the same work by frequency, then distance from 19 and numerical order, before scoring. Every six-word rearrangement uses all six positions once. The six primary tests had a one-sided sign threshold of .005/6. None passed. Comparable ordinary text beat the shuffle expectation in 79/83 and 52/57. Rearranging the *next* six gave 15/19 wins for Bahá’u’lláh (diagnostic p = .0096) and 17/32 for the Báb (p = .430). There is no replication. A high pair score by itself does not establish meaning.

Four frequent [spellings](stream/triggers.csv) account for 71.5% of BH selections (وجود, احاط, واحد, وجهه) and 79.1% of BB selections (واحد, وجود, حيا, احاط). A final trigger in BH has no successor. There are 28 BH and 24 BB selections across a paragraph boundary. The main test keeps them. Restricting to the same paragraph gave 25 wins against 30 losses and 24 against 23 respectively.

### Reading without knowing which rule was used

1. **Six plus six.** In [182 lines read twice](graded/summary.json), both readers accepted continuation on 8/8 intact controls, 0/8 scrambled and 12/16 high-scoring ordinary passages. They accepted **0/51** rearranged after-19 pairs and **0/16** high-scoring after-19 openings in received order through the following six. Each competing stream had the same search opportunity. [Plan](reading-plan.md) · [rubric](rubric.txt) · [judgments](judgments/).
2. **All streams without score selection.** [A further check](sweep-plan.md) showed two masked sets of readers every qualifying stream, including related records. The 48-word blocks overlap by eleven so every possible 6–12-word passage appears in full. Readers nominate one strongest stretch per block. A shared six-word range requires at least six common positions considered readable by both. This is a screen, without a presumption of agreement about meaning.

| Source of lines | Six or more words in common | Eight or more | Twelve or more |
|---|---:|---:|---:|
| Exact 19 | 3/187 | 1 | 0 |
| Another number | 3/187 | 0 | 0 |
| Shuffled successors of 19 | 5/187 | 0 | 0 |
| Intact controls | 15/16 | 15 | 11 |
| Scrambled controls | 2/16 | 0 | 0 |
| Planted passage | 7/8 | 6 | 1 |

The other two after-19 ranges were BB00005 hits 40–45, a possible purpose fragment with a broken continuation, and BH00016 hits 2–7, on which the readings differ. The latter has only four outputs left. We inspected all 38 flagged lines including controls. [Lengths, distances, source overlap and remaining outputs](sweep/contexts.csv) include a single-reader alternative and all eleven joint experimental ranges. The 1317-position span of BB00008 concealed the tightest four-word source cluster among these candidates.

All three calibration thresholds passed, with scrambled examples exactly at the limit. Decisions are correlated across blocks and AI readers. No family comparison reached the prespecified ten differences required to compute a sign probability. In the subset with a Claude reading, six-word agreement was 1/119 after 19, 2/124 after another number and 1/106 shuffled, alongside 8/8 intact, 5/5 planted and 0/10 scrambled controls. [Reader assignments and exceptions](sweep/readers.md) · [1,202 judgments](sweep/judgments/) · [screen](sweep/screen.csv) · [comparisons](sweep/summary.json). These tests have limited sensitivity to rare or difficult language. They give no affirmative reason to elevate this rule.

## Replay

From the root use a new working folder, the [prepared inventory](../number-readings/prepare.py) as `RAW`, and the directory containing both the original and converted typed 69 as `DOCS`. The commands below read frozen judgments. Recreating the anonymous reading itself is a separate experiment. Keep all generated packets outside Git.

```sh
D=research/after-nineteen
O=$(mktemp -d)
python3 -B "$D/stream.py" "$RAW" "$O/stream"
python3 -B "$D/stream.py" "$RAW" --show BB00008
python3 -B "$D/packets.py" "$RAW" "$O/read" "$O/keys"
python3 -B "$D/grade.py" "$RAW" "$O/graded"
python3 -B "$D/shared.py" "$RAW" "$DOCS" "$O/controls" "$O/shared"
python3 -B "$D/read_eight.py" "$RAW" "$O/eight"
python3 -B "$D/sweep.py" "$RAW" "$O/blind"
python3 -B "$D/ranges.py" "$RAW" "$O/sweep" "$O/review.txt"
python3 -B "$D/nearby.py" "$RAW" "$O/sweep" "$O/context.txt"
```

The later scripts use the committed stream tables, so first compare the regenerated ones. The 12-word, eight-word and whole-stream panels reuse some of the same material. Their counts must never be pooled as independent replications.
