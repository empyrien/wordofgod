# When does a prayer switch from a name to its description?

**All five predictions failed.** A prayer can follow a name with its description. In BB00660 ¶6, words 27–31, رحمتك اوسعها and كلماتك اتمّها put mercy beside breadth and words beside completeness. Two lists can thus match [the same passage](data/column-near.csv), as in paths 5 and 7.

## The test in the Kitáb-i-Asmá’

The [first comparison](second-column-plan.md) used partial knowledge of IX.4. Would section III replace five nouns from section II with forms of their usual descriptions?

| Position | Predicted | BB00003 ¶3549 | Word |
|---|---|---|---:|
| Before completeness | وساعية | رحمانيّة | 64 |
| Before رضائيه | نفاذية then طوالية | علاميه then قدّاريه | 84, 88 |
| Between nobility and height | دوامية then فخارية | سلاطيه then ملاكيه | 104, 108 |

All five retained the noun roots. Elsewhere the switch does occur. At row 7, كلمات in ¶3544 gives way to تمامية in ¶3549. The [four fixed orders](two-columns-plan.md) compare the nouns in II (A), the mixture in III (B), and the nouns (C) and descriptions (D) of the shorter Ramadan prayer.

The [section results](data/column-focus.csv) give 21 successive matches for A in II and 18 for B in III. B skips row 11. Its row 20 expects منّ, while ¶3549 word 116 reads قداميه. The [forecast for IV](two-columns-plan.md) required six matches including a pair distinguishing B from A. Section I reached two. [Section IV, ¶¶3553–58](four-qualities-plan.md), fell below the table’s minimum of two consecutive matches.

## How often does the order recur?

The [search](columns.py) allowed [related forms](forms.txt) under [fixed spelling rules](boundaries.md). Each match had to follow within eight word positions, skipping no reference entry. Each of 999 shuffled orders also got its best run across the [whole collection](data/column-summary.csv).

| [Longest runs](data/column-tests.csv) | A | B | C | D |
|---|---:|---:|---:|---:|
| The Báb, excluding BB00003 | 19 | 12 | 11 | 8 |
| Bahá’u’lláh | 3 | 3 | 4 | 3 |
| ‘Abdu’l-Bahá | 4 | 4 | 4 | 4 |
| Earlier authors combined | 4 | 4 | 4 | 4 |

Only the Báb’s four results exceeded every [shuffled maximum](data/column-null.csv). Each had a Holm-adjusted p of .016 across 16 tests. Familiar devotional lists can explain this recurrence.

Outside BB00003, [eleven works of the Báb](data/column-maxima.csv) reached twelve matches. The same eleven qualified within single paragraphs and separately after dropping ambiguous من, which shortened four runs from 13 to 12. Longer forms alone gave a maximum of five.

## What follows the names

The [33 paths](data/column-chains.csv) include overlapping choices in twelve inventory works and one manuscript parallel to BB00096 in INBA 58, p. 125. The [test](echo-plan.md) took the next word after each match, skipping one free-standing و or ف. Each position had to be distinct, within the paragraph and outside the list vocabulary. Four paths qualified. Allowing other list words raised that to 24. Nine still landed on selected names.

The [scoring program](echo.py) compared forward and reverse word-pair frequencies outside the participating families, then tested each order against 19,999 shuffles of its words. **[None passed](data/column-echo.csv)** the Holm correction across 66 planned comparisons. The smallest unadjusted p was .0721. At the initial threshold of .05/66, [ordinary 14-word passages](data/column-controls.csv) passed in 16 of 20 Arabic and 15 of 20 Persian cases. None of 40 shuffled passages passed. The nine misses limit what this test can exclude.

## Where the searches stopped

The separate [letter test](night.md#can-we-read-the-letters-without-their-names) failed on the known night prayer. With letter names hidden, [98.3% and 98.4% of comparisons](data/zone-foils.csv) equalled or beat the opening under the two masks. The [plan](zones-plan.md) required at most 1%, so the wider search in Bahá’u’lláh and ‘Abdu’l-Bahá stopped there. At fixed boundaries, [17 of 19 rotations](data/zone-rotations.csv) equalled or exceeded the observed count.

Follow the [replay instructions](README.md#replay) for [zone_gate.py](zone_gate.py), [columns.py](columns.py) and [echo.py](echo.py), in that order. The five readings above were checked against the inventory transcription. The tables give no separate print collation.
