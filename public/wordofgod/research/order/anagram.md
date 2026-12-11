# An answer made from the letters of the question

**The Báb gives a worked example.** Open [Berlin, Ms. or. oct. 3655, folio 137v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0278/full/full/0/default.jpg). In lines 6–8, He reports a question about a death, says that the answer came through *jafr* in the very letters of the question and explains how to count part of the answer. The [transcription, BB00506 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=11&lang=original), identifies the larger work as a reply to Mírzá Aḥmad-i-Azghandí. This is a report of a particular instance. It does not give a general algorithm.

| Part | PI transcription, with the boundary after الجفر restored | Without spaces |
| --- | --- | --- |
| Question | متی یکون موت ا ق اس ی | متییکونموتاقاسی |
| Answer | یموت یوم کان یقاس ت | یموتیومکانیقاست |

The question begins “When will the death of … be?” The answer begins “He will die on the day …”. The final ت matters. The following instruction refers to the count ending at that letter. We split the run الجفریموت after الجفر. No correction to any letter was needed. Removing spaces alone gives the same fifteen written letters on both sides, including repetitions.

| Letters | Multiplicity in each |
| --- | ---: |
| ی | 3 |
| ا ت م و | 2 each |
| س ق ک ن | 1 each |

Both totals are 1,154 under the project’s abjad convention. Counting from يوم through the final ت gives **56 + 71 + 171 + 400 = 698**. We have no independently verified starting date or time unit for this calculation. We draw no chronological conclusion from 698.

In the [*Book of Names*, ¶5285](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5285&lang=original), the Báb describes practitioners who extract the answer from the question without adding or subtracting a letter. [The next two paragraphs](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5286&lang=original) refer to the many methods of *jafr* and caution against making such skills proof of religious truth. These passages give a strong test of a candidate reading and good reason to distinguish it from a universal key.

See also [the manuscript of the Book of Names](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=294), left page, lines 5–11. A [closer reading](guidance.md) distinguishes the reference to a circle in this passage from another circle the Báb names elsewhere.

## What is still unknown?

The fifteen letters can be arranged in **13,621,608,000** distinct ways before inserting spaces. Even with both readings visible, we cannot tell which of the three identical yāʾs moved to which place in the answer. There are 3! × 2! × 2! × 2! × 2! = **96** compatible maps.

A simple convention sends each occurrence to its counterpart in the same order. Under that convention take the following one-based question positions to write the answer.

```text
3  1  6  2  |  4  9  8  |  5  11  7  |  15  12  13  14  |  10
```

The bars come from the known answer. They are additional information. The Báb did not specify this particular map. We retained all 96.

## Transfer to Bahá’u’lláh’s Questions and Answers

The [procedure was public before scoring](https://github.com/empyrien/wordofgod/commit/e025c53). We used the [Reference Library original](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/8), with headings and question/answer rubrics removed by the [existing parser](../abjad-weights/questions.py).

| Test | Result |
| --- | --- |
| Complete question and complete answer | None of the 103 pairs has equal length after normalization. |
| First 15 letters of each | 81 pairs long enough. None of the 96 maps works in any pair. |
| Full question anywhere in its own answer, on word boundaries | One unchanged repetition in 514 comparisons. |
| Whole-word spans of 15 letters on both sides | Eight unchanged repetitions in 2,593 comparisons. No rearrangement. |

The three openings with the same letter counts are [11](https://www.bahai.org/r/816158563), [12](https://www.bahai.org/r/816158566) and [36](https://www.bahai.org/r/575655958). All three repeat the opening wording. [Answer 94](https://www.bahai.org/r/635880653) repeats the question about places of worship. Pairing each question with the other answers produced six unchanged 15-letter repeats in 291,757 comparisons. The 51,822 whole-question comparisons against other answers yielded a five-letter rearrangement sharing a word. It failed the no-common-word criterion.

The first-occurrence map got 88 of 1,215 positions right. Of the 96 maps, 32 did at least that well. In 9,999 random orders the mean was 87.54 and the one-sided comparison including the observed order gave 0.4774. Leaving the positions unchanged got 161 right, consistent with shared wording. No evidence here supports carrying over the example’s position map.

## A wider search

We compared whole-word spans of 15–30 letters with at least three words, both in the same paragraph, non-overlapping and separated by no more than 20 words. We examined 17,632,841 spans from 4,516,307 normalized tokens in 11,659 BH records. There were 397 equal-letter pairs with changed order, including 77 of length 15. **Every one shared at least one complete word.** None met the stricter condition inspired by the Báb’s example. A planted example with the correct boundary recovered all 96 maps. The search does not split run-together words, cross paragraphs, allow word overlap or test different types of rearrangement. The Báb’s own example illustrates how important a word boundary can be.

## Can the numbers at least select the first word?

Subtracting 698 from 1,154 leaves 456 for یموت. We already knew the answer, the point at which to start counting, the word length and the initial. To see what each contributes, we counted possible first words whose letters can be taken from the question without overdrawing any letter.

| Requirements | Báb vocabulary excluding this reply | BH vocabulary |
| --- | ---: | ---: |
| Available letters only | 1,809 | 1,573 |
| Also length four | 494 | 422 |
| Available letters and value 456 | 8 | 2 |
| Available letters, length and value | 7 | 2 |
| Also initial yāʾ | 2 | 1 |

The BH vocabulary now singles out يموت. The Báb’s vocabulary also permits يومت. These are counts of attested spellings, without a judgment about their grammar. A numerical total can restrict a word once we know where a boundary falls. The total by itself cannot tell us that boundary or the internal order of the letters.

[Original plan](protocol.md) · [All 96 maps and 103 results](anagram.json) · [Wider search plan](adjacent.md) · [Wider counts](adjacent.json) · [Letters in the tablet for Mírzá Mihdí](README.md) · [Reproduction](reproduce.md)
