# Does a group of Tablets carry a reading order?

[Study index](README.md) · [The three numbered works and the reading test](nineteen.md) · [Protocol](sequence-plan.md) · [Transfer protocol](sequence-transfer-plan.md) · [Repeat the tests](#reproduction)

A real local order survives rearrangement in several catalogues. **We can recognize these groups much better than we can say which way to read them.** The strongest numerical hint resolved three ties in the expected direction. We tried that same rule on 8,831 other pairs with separate endpoints. It did not reliably recover the reported order there.

## What stayed together?

We compared 110 volumes or indexed series from manuscript and printed references in the [pinned Partial Inventory](../partial-inventory/snapshot.json). Of 18,179 indexed positions in those books, 16,035 retained an unambiguous available work. We left gaps for unavailable or ambiguous items, repeated families, marked extracts and partial citations. Five additional position strings failed to parse, four with compound folio letters and one with compound ranges. Missing catalogue records can still make two works look adjacent. An entry is the indexed start of a work, not a statement about page layout. A difference of four or less between start numbers was required for page-based items in the main test. The [source index](sequence/sequence-positions.json.gz) and [code](sequence_books.py) preserve the scope and losses.

For calibration, [INBA 34](https://afnanlibrary.org/inba-volume-34/) is associated with the Bombay edition. Its 230 works shared here with AQA 1 appear in exactly the same relative order. The two indexes preserve 223 adjacent pairs under the four-page limit, 228 without it.

Of 161 book comparisons with at least ten works in common, 107 had absolute Kendall rank correlation below .5. Even these differently arranged books shared **165 same-direction and 48 reversed adjacencies**. The total of 213 counts a pair again when it occurs in another comparison. For scale, the sum of expectations from randomly assigning common works to occupied slots was 30.49. Shuffling only within blocks of ten such slots gave a mean total of 62.05. We kept the observed set of book comparisons fixed, so these are descriptive. Book pairs share material and might derive from common copies. The results cannot establish who arranged the works.

| Two books with different overall order | Works shared | Rank correlation | Same / reversed adjacencies | Longest same-direction run |
| --- | ---: | ---: | ---: | ---: |
| INBA 49 and 92 | 85 | .018 | 15 / 1 | 12 |
| British Library Or 3116 and INBA 35 | 13 | .000 | 8 / 0 | 8 |
| British Library Or 3116 and Or 15710 | 29 | .241 | 12 / 0 | 7 |

These are all the same-direction runs of six or more works in this subset. No reversed run exceeded four. In each row none of the 9,999 whole or 9,999 local shuffles retained as many neighboring pairs in either direction. These rows were selected for long runs. The [full comparison ledger](sequence/sequence-comparisons.json.gz) includes all pairs, even zeroes, plus the sensitivity analysis with unlimited page gaps. That analysis gave 179 same-direction and 60 reversed occurrences.

## Could the words tell us the direction?

Suppose an attribute is very late in one work and very early in another. Try the order that brings these two occurrences together. For each shared spelling we compared the fractional distances of the last and first occurrences from the join against those for the reverse order. We used word centers to avoid a built-in asymmetry. Then we allowed one averaged extra contribution per numerical value from titles that lack an exact counterpart. Separately we checked whether the distance between occurrences of an identical spelling, in words, equals its abjad value. The [191 spellings](volumes.py) are candidate forms. Some also function as ordinary nouns or adjectives.

The 213 occurrences reduced to 176 distinct unordered links. We set aside 43 with evidence in both directions, keeping 133. “Correct” below means aligned with the surviving catalogue order. This would miss an ordering deliberately different from all those catalogues.

| Rule | Correct | Wrong | Tied | Comparison | Holm-adjusted p |
| --- | ---: | ---: | ---: | --- | ---: |
| Same spelling | 41 | 52 | 40 | Reverse connected groups as units | 1 |
| Spelling plus equal value | 44 | 52 | 37 | Increment over spelling, 9,999 restricted alphabets | .0882 |
| Literal word distance | 0 | 1 | 132 | Same alternative alphabets | 1 |

The last test has only one informative case. Excluding earlier INBA benchmark works left 113 links. The first two split 37/43 and 40/43, respectively, among decisions. In the other, more similarly ordered comparisons, 1,312 nonconflicting links unique to that group gave 537/520 and 540/526. Thus even the sign of the small improvement varies between sets. [Votes, positions, conflicts and controls](sequence/sequence-direction.json.gz) · [Calculation](sequence_direction.py)

### The three changes

Two changes use a familiar equality. **المهيمن** and **الاقدم** both total **176** in the written-letter convention. An earlier [different rule](readings.md) found examples running backward. The present rule uses the locations of the words. Here are all three newly resolved pairs, plus the one additional change after lifting the page limit. Each position is counted from the beginning of its own text, with standalone *wa* attached to the following word.

| Catalogue direction | Earlier work, last occurrence | Later work, first occurrence | Margin favoring recorded order after adding values |
| --- | --- | --- | ---: |
| BH06582 → BH07674 | المهيمن 106 of 107 | الاقدم 3 of 110 | +1.9174 |
| BH09794 → BH10551 | المهيمن 2 of 81 | الاقدم 1 of 66 | +.0219 |
| BH10808 → BH10821 | الابهي 21 of 48 | الحي 2 of 51 | +.7953 |
| BH00457 → BH01207, wider screen only | الاقدم 877 of 1,419 | المهيمن 34 of 595 | +.1656 |

Only the first pair actually places a name within the last ten words and its counterpart within the first ten. See [INBA 49, p. 70](https://afnanlibrary.org/d/inba_v049/?page=72) and [the second index location in INBA 92](https://afnanlibrary.org/d/inba_v092-dark/?page=160). In the second pair both words are in headings, so the small margin reflects position within a heading and document lengths. The third equality is 49. The last row reverses a previous wrong direction. It adds two points under correct-minus-wrong scoring, while a tie resolved correctly adds one.

The gain of three gave unadjusted p = .0294 against substitute alphabets. With the wider screen the gain of five gave p = .0056 descriptively, but the combined vote still returned 48 correct and 56 wrong. An alphabet comparison asks whether numerical coincidences from these particular letter weights help more than substitute coincidences. Keeping the weights and reversing connected groups instead gave p = .12406 and .06232 for the respective gains. We needed different texts to tell whether the three changes would recur.

## A transfer test with every previous endpoint excluded

We excluded 1,821 work families from the 1,639 distinct shared links across both screens, in both similar and dissimilar books. We then checked the remaining adjacencies in the same catalogue. Eleven more pairs had conflicting directions. The texts are familiar across the broader project. The separation here concerns endpoints of earlier comparisons. [Every change and 176 contribution](sequence/sequence-transfer.json.gz) · [Code](sequence_transfer.py)

| Unambiguous links | Pairs | Spelling correct / wrong | With values correct / wrong | Decisions changed | Net gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two or more books | 26 | 9 / 7 | 9 / 7 | 0 | 0 |
| One book | 8,805 | 3,180 / 3,270 | 3,205 / 3,285 | 129 | +10 |

The replicated-book set has little power. In the larger set there were 47 wrong-to-correct flips, 42 correct-to-wrong flips and 40 one-point changes that cancelled. Holm-adjusted p was .8274 against substitute alphabets and .5646 for connected group reversals. The **176** class contributed on 84 links. Including it changed 24 votes and *reduced* the net score by four (adjusted p = .8274 for improvement). The literal distance rule had 61 correct against 64 wrong in the larger set. These results give little reason to use 176 or this fractional-distance rule to select the next Tablet by itself.

## What came out when the order was supplied?

Taking the conserved order as given is generous. The augmented rule correctly oriented only 2 of 11, 3 of 7 and 1 of 6 joins on the three respective long runs. In the six attempts to extract immediate neighbors of matching names along them, three stopped at a missing shared name and two at a paragraph boundary before six words. The sole complete row began in BH03361 in the 12-work run.

> العلي العلي الاقدس العلي رضوانك انت

Both masked AI readers judged this a succession of titles and other words with no connected clause across the row. The procedure supplied no second full six. The [merged reading ledger](sequence/sequence-readings.json) shows positions and both votes, including outward, reversed, scrambled and intact examples. We tested the [numbered sections](nineteen.md) separately, where the identity of the next unit is explicit.

## Reproduction

From this directory prepare the pinned PI checkout, original.tsv and related.tsv as in [the input guide](reproduction.md). Use the Python environment described there. The additional input is the [official original-language volume](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/tablets-bahaullah/tablets-bahaullah.xhtml), SHA-256 `9b3d17b2647e96b765ec8ddff158ab6c719ef1557e8e7b4ef4f78b35892eea3b`.

```sh
curl -fL https://www.bahai.org/fa/library/authoritative-texts/bahaullah/tablets-bahaullah/tablets-bahaullah.xhtml -o "$WORK/tablets-bahaullah.xhtml"
python3.12 -B verify_sequence.py "$WORK/original.tsv" "$PI" "$WORK/related.tsv" "$WORK/tablets-bahaullah.xhtml"
```

[The verifier](verify_sequence.py) rebuilds the numerical results in temporary storage. It regenerates the masked sheets, attaches the recorded votes by opaque ID and recomputes agreement. It cannot recreate an independent judgment, historical collation or contextual classification. Ledger entries use PI identifiers, a paragraph number or BRL anchor, one-based joined word number, inclusive start and end in the normalized but unjoined paragraph, then the normalized word. Arrays of section words follow the labels in the ledger. These results are separate from the earlier verification suite.
