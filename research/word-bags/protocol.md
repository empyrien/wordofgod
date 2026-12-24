# Recover four words from their values when the order is unknown

Can an independent search predict the first word of a real passage from an unordered list of word values? This is a blinded retrieval benchmark. We supply the numbers experimentally. The Báb's attested use of numerical word values, contextual restrictions, and named verse boundaries motivates the benchmark. It does not establish that a prayer supplies such lists. [Number and context in the Persian Bayán](../value-pointers/README.md) · [The verse identified across two Bayáns](../bayan-boundaries/README.md)

A separate researcher mechanically selected four consecutive words, positions 20–23, on each fifth manuscript page from p. 140 through p. 230 of INBA 49. These pages follow the earlier project's search, which stopped on p. 127. The shared input is 19 labelled multisets of four abjad values sorted smallest to largest. The researcher withheld the words and committed to answer-file SHA-256 `9cd2f120c70b3a0d40c54f45c8e8b0de1e5141778122bc3d7dd7c66bd7ef6177`. The scoring program must not use the known page/offset to select or rank any word. No access to the sealed answer file until predictions are publicly committed.

**Three searches.** Read all consecutive four-word windows in (1) the entire INBA 49 transcription, (2) the same volume withholding all 19 source pages together, and (3) the Bahá’í Reference Library’s 875 *Additional Tablets*. Never cross manuscript pages or reference-edition paragraphs. Use the published INBA 49 page parser and the published commentary experiment's abjad and collection parsing. Group by the four sorted numbers. Keep all distinct normalized word sequences, without rearranging the text itself, discarding inconvenient words, ranking by frequency, or choosing by meaning. For each bag, predict the ordered four words if there is exactly one different sequence. Predict just the first word if all matching sequences start with it. Otherwise abstain on the relevant outcome. Also record how many candidates would survive if the correct first word were later supplied.

The complete-volume case measures the ability to recover a known present passage. Removing the pages measures how much repetition and coincidental agreement remain in the same book. The comparison collection measures transfer to a different compilation, which may overlap with the original volume. We will report coverage and exact hits, wrong guesses and abstentions in all three. A unique candidate in a different source can be wrong; scores use the withheld spellings, not a reader's impression.

**Decoys.** For each of the 19 challenge rows, combine its smallest value with the second-smallest from the following row, third-smallest from the row two ahead and largest from the row three ahead, wrapping at 19. Sort and search these 19 new bags by the identical rule. Mark any duplicate of a real query. These decoys preserve the marginal values in each rank; they do not approximate every possible authorial encoding. No p-value is prespecified. Publish all alternatives and all decisions before opening the answers. No passage from this exercise constitutes new guidance.

## Post-hoc decoy audit (2026-12-09)

The original protocol is reproduced above. Its rank-preservation claim holds for the four intermediate slots before sorting. In the actual search inputs, sorting changed the slot order in 12 of the 19 decoys and changed the value multiset at each of the four sorted ranks. The pooled multiset of all 76 values was preserved. The mean within-bag spread (largest minus smallest) rose from 627.63 in the challenge bags to 693.42 in the decoys.

A synthetic fixture with four disjoint rank ranges preserves the exact value multiset at every sorted rank. The historical index and predictor recover all 19 known-present synthetic sequences and find zero matching sequences for the 19 synthetic decoys. Exact rank matching and zero decoy hits can therefore coexist in a known-present setup. The historical 15/19 result remains a known-present retrieval result in the full-volume condition.

Run the [verification script](check_decoy_ranks.py) using Python 3 from the repository root. It reads the public challenge numbers and runs the historical index and predictor on synthetic text.

```sh
python3 -B research/word-bags/check_decoy_ranks.py
```
