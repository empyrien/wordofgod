# Can the first word put four scrambled values back in order?

**Yes, if the numbers are genuine and the source words occur together in the book being searched.** An answer custodian took four consecutive words from each of 19 passages in Bahá’u’lláh’s prayers, converted each word to its abjad value, and sorted the four numbers. A separate decoder saw only the 19 lists of numbers. It recovered 15 complete passages in the correct order from the full volume. For the four remaining passages, supplying the correct first word selected the right sequence every time. [Public challenges and sealed-answer commitment](https://github.com/empyrien/wordofgod/commit/90a15c1) · [Guesses published before unsealing](https://github.com/empyrien/wordofgod/commit/e7e0a959273246bb2b1c4181c64f0a07b29299ce)

| Text available to the decoder | Correct first word from numbers alone | Correct four words in order | Correct four words when given the first | No matching sequence anywhere |
| --- | ---: | ---: | ---: | ---: |
| Full INBA 49 prayer volume | 15/19 | 15/19 | 19/19 | 0/19 |
| Same volume with the 19 source pages withheld | 2/19 | 2/19 | 2/19 | 17/19 |
| 875 *Additional Tablets* in the original languages | 2/19 | 2/19 | 4/19 | 15/19 |

When more than one answer fit, the decoder abstained. It made zero incorrect first-word or complete-sequence predictions in these 19 trials. Removing the source pages changed the result from 15 correct sequences to two. Searching a different compilation gave two correct sequences without a starting word and four with one. These are results for this small sample and these exact spellings. They show how corpus coverage limits recovery. They cannot estimate the proportion of all Bahá’í writings available or the prevalence of hidden messages. [Every prediction, alternative and location](predictions.json) · [Unsealed answers](answers.json) · [Scores](results.json)

## One ambiguity visible in the manuscript

On manuscript p. 175, a succession of parallel clauses includes **ما أعلى سلطنتك**, approximately “how exalted is Thy sovereignty.” The benchmark's four-word window includes the following **و** (“and”). Its sorted numbers are **6, 41, 111, 569**. The four possible readings below all occur in the same passage. The same ambiguity occurs in the Reference Library edition. [INBA 49, p. 175, PDF p. 177](https://www.datocms-assets.com/74307/1659043036-inba_v049.pdf#page=177) · [Additional Tablets, entry 433](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668525/1#218644705)

| First word | Four words actually found, in normalized spelling |
| --- | --- |
| و | و ما اعلي سلطنتك |
| ما | ما اعلي سلطنتك و |
| اعلي | اعلي سلطنتك و ما |
| سلطنتك | سلطنتك و ما اعلي |

The repetition makes the boundary ambiguous even when the right page is in hand. If an independent clue gives **ما**, one reading survives. In this benchmark we supplied that word *after* scoring the blind predictions. In a proposed decipherment the clue would have to come from the Writings or another independently established rule. The source selection used a fixed page offset, so some four-word windows, including this one, cut across a clause. The experiment measures exact word recovery. New guidance would require connected language with boundaries that the method predicts.

The most valuable contribution would be a passage where the Báb gives a number **and** identifies where the reader should go, or which kind of word belongs there. His reference to a verse by its first and last words and His arithmetic specification of a name give two examples to compare. An original-language excerpt and manuscript page would let another reader fix a prediction before opening the proposed destination. [Two verses with the same endpoints](../bayan-boundaries/README.md) · [A number restricted to names](../value-pointers/README.md) · [Contribute a source](https://www.empyrien.com/wordofgod/contribute/)

## What the test assumes

We also calculated the harder case you could face if each of the four words came from a different part of a book. Take every distinct written word with the right value and permit any order and repetition. Across the 19 queries, the median number of possible sequences in INBA 49 was **200,640**. Giving the exact first word still left a median of **4,704**. In the much larger *Additional Tablets* vocabulary the corresponding medians were **40,656,000** and **271,440**. Even after supplying the initial letter of each remaining word in its correct position, the median was 12 in INBA 49 and 136 in *Additional Tablets*. These are counts of spelling combinations before grammar or meaning is considered. They describe the search space, not the number of meaningful sentences. [Counts and examples](dispersed.json) · [Counting method and exhaustive check](dispersed.py)

The selection used words 20–23 on every fifth page from pp. 140–230. The decoder searched every four-word window by its sorted numerical values, without using a challenge's page or offset to choose an answer. It permits the four words to occur in any order, but requires that they occur together somewhere in the reference text. Four values dispersed across unrelated tablets allow many more possible readings. The results do not resolve that harder case. Search and answer generation used the same transcription in the full-volume condition. Even in a different compilation, a repeated prayer passage or liturgical expression can supply the same answer.

Nineteen decoys combined the four numerical ranks from different challenges. None matched in the full or shortened volume. One matched two distinct expressions in *Additional Tablets*, which gave different first words. The decoder abstained. This illustrates why all alternatives matter even with four exact values. The project had previously used INBA 49 through p. 127, and had used *Additional Tablets* for other tests. The 19 answers and all guesses were separately sealed and published. [Selection and scoring protocol](protocol.md) · [Numerical challenges](challenges.json)

## Reproduce

Get the [Afnan Library INBA 49 Word transcription](https://www.datocms-assets.com/74307/1662988866-inba_typed-bwc-049.doc) and [original-language Additional Tablets XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml). On macOS, convert the Word file to UTF-8 with `textutil -convert txt -stdout`. Use a new output directory. The scorer checks the original public answer and prediction hashes.

```sh
python3 research/word-bags/make_challenge.py vol49.txt --challenge challenges.json --truth answers.json
python3 research/word-bags/predict.py challenges.json vol49.txt additional-tablets-bahaullah.xhtml > predictions.json
python3 research/word-bags/check_answers.py answers.json predictions.json
```

[Challenge generator](make_challenge.py) · [Decoder](predict.py) · [Answer checker](check_answers.py)
