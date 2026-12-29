# Can a stream of numbers carry a new thought past the first twelve words?

**No passage survived the full reading test.** A first reader saw a possible ending in 29 of 9,257 original selections. A matched rearrangement produced 38. In the closer examination, none of the original openings got two clear readings. We still tried the next six words for 22 pairs, including the most promising near misses. Both readers rejected all 44 extended selections.

This tests one rule on a previously explored inventory. It leaves open other ways of reading and the possibility that the screen misses difficult language.

## What the readers saw

Take consecutive words from one source. Add their full written abjad values starting from zero at the beginning of a different work's paragraph. For example, advances 5, 6 and 4 mean reading words 5, 11 and 15. Keep every selection in order. The first twelve must fit in that paragraph. Continue counting into later paragraphs of the same work, without restarting. The [eligible addresses](../number-readings/paragraphs/sites.csv.gz) were already fixed. Here we required room for eighteen words and used **no language ranking**. Several of the previous tests overlap this one.

For the comparison, keep the first advance and the positions of all unit advances. Rearrange the remaining advances in the opening twelve. This gives the same first and last word, the same contiguous runs by length, and **exactly the same next six words**. Even an ordinary phrase in those next six must connect to the right opening to count.

| Question | Original steps | Rearranged steps | Ordinary prose | Words shuffled | Last eight intact |
|---|---:|---:|---:|---:|---:|
| One reader saw a clear ending of at least eight words | 1/9,257 | 0/9,257 | 614/640 | 1/640 | 420/640 |
| Including one doubtful connection | 29/9,257 | 38/9,257 | 633/640 | 15/640 | 605/640 |
| Two new readers both clear on the screened pairs | 0/65 | 4/65 | 28/32 | 0/32 | 19/32 |
| Two clear through all six added words | 0/22 | 0/22 | 16/22 | 0/22 | 14/22 |

The last two rows are different sets selected in stages. Each round mixed in checks. The prose and shuffled controls are unselected. The partial check preserves the end of a genuine passage. In the extended round this includes its continuation. The 65 pairs comprise 27 flagged only in the original, 36 only in the alternative and 2 in both. The [second plan](second-plan.md) also includes two earlier endings and sixteen unflagged pairs for diagnosis. The extension rule was deliberately generous. We kept the sole clear first-screen original even after disagreement. [First counts](counts/roles.csv) · [Both readings](second-scores/tally.csv) · [Extensions](extend-scores/tally.csv)

## What came close?

* **A Persian sentence fragment.** [BH01964 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01964&paragraph=3&lang=original), from word 4, supplied the advances into [BH00502 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00502&paragraph=11&lang=original), route 9088. After two loose words, one could read something like “for they have indeed been a servant of the station”. The next words can momentarily suggest “from the Master and from their cup”. The remaining selections do not supply a shared grammatical reading. The second panel voted doubtful and no, the third twice no.
* **Why we need the rearrangements.** On route 3621 the rearranged advances into [BH00087 ¶47](https://portlandiator.github.io/PI_browser/?id=BH00087&paragraph=47&lang=original) gave و قل تاللّه قد انزلنا العباد من الأنام, approximately “And say, by God, We have sent down the servants from among mankind.” Both readers agreed on this syntax. A later singular relative pronoun lacks an agreed antecedent. This is an assembled comparison, never a quotation to attribute to the author.
* **Four apparent successes in the comparisons.** The first count uses the recorded votes. On review, 3621 and 5263 support broadly similar readings. In 1364 the two glosses disagree about what shines. In 6737 one rendering depends on a preposition outside its recorded span. Thus at most two still look persuasive to the reviewer. No continuation survives even counting all four. [Ten closer cases with coordinates and steps](groups/closest.csv)

## Exactly 30, 30, 5, 1, 30, 1

The six advances occur somewhere within 81 original openings across 15 receiving works. **All 19 that begin with the six were rejected.** The only tentative opening containing the pattern started one letter earlier. All 81 draw on [the same inscription](../alignments/circles.md), so these are not 81 independent discoveries. See [all positions and first readings](inscription/six.csv) and the earlier [Library search](../number-readings/library.md).

On route 88, begin at the fourth displayed letter of [BB00381 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=8&lang=original). At [the beginning of ¶29 of the Kitáb-i-Íqán](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan/2#374826422) count forward as follows.

```text
advance       1  30  30   5   1  30   1 100   4  60   1  30  |   1  70  30  10 | 102  66
word offset   1  31  61  66  67  97  98 198 202 262 263 293  | 294 364 394 404 | 506 572
```

The near miss involves گویا آن نفس بر شمرده‌اند. One reader understood “as though that person had enumerated [them]”, the other “apparently they have enumerated that soul”. They disagree on who is counting. Word 13, تزویرات, might supply an object, “deceptions”. Neither reader could attach words 14–16 unforced. All 35,753 token forms in the inventory and the pinned Reference Library text agree under the same tokenization. This cannot rule out an error shared by the editions.

There is a separate **source** problem. After the sixteen remaining letters of that band, the inventory repeats the formula in ordinary words. Thus 102 and 66 come from an expansion, not an additional pair of letters on the object. We have kept the original score. [A separate test](../inscription-strips/plan.md) omits expansions and also tries the radial alignment. [Word coordinates and Reference Library anchors](inscription/route88.csv)

## Uncertainty and coverage

The 9,257 sites have only 161 distinct twelve-step openings, 47 supplying families, 965 receiving works and 4,237 receiving paragraphs. Two families supply 8,264 sites. For the difference of nine first-screen flags, flipping the paired signs would give a two-sided probability of .314 if sites were exchangeable, or .50 if flipping each supplying family as a unit. Neither comparison establishes a difference. [Group sensitivity and leave-one-out ranges](groups/groups.json) · [Independent audit before continuations](audit.md)

The 20,434 roles became 20,374 distinct initial cards. AI sessions returned all 128 packets, 112 by Claude Code and 16 by Sol where Claude returned no usable marks. Missing answers never counted as rejections. On 480 cards separately repeated by Sol, 22 reached the threshold for both models, 18 for Claude alone and none for Sol alone. On close review 11 of 16 decks had Claude and Sol and five used two fresh Sol sessions. All eight continuation decks had both models. These are repeated model readings, not a panel of independent scholars. A clean prose control does not tell us how often readers recover unfamiliar syntax. [A separate calibration](../reading-calibration/plan.md) takes up that question.

## Reproduction

From this directory, use the [pinned inventory preparation](../number-readings/reproduce.md) and, for the edition check, the three files for [the witness comparison](../number-readings/whole_editions.py) with [these digests](../alignments/volumes.json).

```sh
python3 -B check.py
python3 -B verify.py "$RAW" "$VOLUMES"
python3 -B verify.py "$RAW" show 88
python3 -B verify.py "$RAW" show 3621
```

Omit the volume argument to skip only the edition check. The verifier rebuilds the cards from the sources in a temporary directory and checks the recorded coordinates, digests, judgments and counts against the saved ballots. It does not request new AI readings. [Initial plan](plan.md) · [First prompt](read.txt) · [Second](second.txt) · [Continuation](extend.txt)
