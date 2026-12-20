# The same two names in both orders

[Rule](https://github.com/empyrien/wordofgod/blob/ae48459/research/twenty-eight-relations/offices-plan.md) · [Forecasts with following names hidden](https://github.com/empyrien/wordofgod/blob/a52e47b/research/twenty-eight-relations/office-orders.csv) · [Scores](offices.json) · [Follow-up](mine-plan.md) · [What the errors led to](two-sevens.md)

**There is a local use of order that a sum cannot recover.** In Bahá’u’lláh’s [Ṣaḥífiy-i-Shaṭṭíyyih, closing passage](https://www.bahai.org/r/520510658), compare عليّا قبل محمّد and محمّد قبل علي. The first puts ‘Alí before Muḥammad, the second Muḥammad before ‘Alí. The base names give 110 + 92 or 92 + 110. The sum 202 cannot distinguish them. This calculation excludes the grammatical ending of عليا and the intervening word قبل. It is not a count of the printed strings.

## Does the order of the offices tell us in advance?

Two known passages supplied the idea. In [BB00096 ¶¶16–19](one-temple.md), prophethood then guardianship precede Muḥammad and ‘Alí (MA). [Bahá’u’lláh’s commentary on the disconnected letters ¶41](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=41&lang=original) gives the other order of offices and reads ‘Alí before Muḥammad (AM). The explanation of the letters and names is already [known in this project](../letter-meanings/README.md).

Take consecutive different offices in the specified vocabulary within 40 positions. Use the closest such pair predicting a given subsequent name pair within 150 positions. Require coordination or an overt before/after relation. [Adjacency alone](office-adjacent.csv) is recorded separately. The name order was masked at the forecast stage, although these corpora were already in use.

| Passage | Forecast | Found | Distance | What was being ordered |
|---|---|---|---:|---|
| BB00096 ¶16 → ¶19, example | MA | MA | 147 | Two names in a prayer |
| BH00020 ¶41, example | AM | AM | 4 | An explicit interpretation of letters |
| BB00001 ¶826 | MA | MA | 14 | Names in a discussion of five |
| BB00008 ¶59 | MA | AM | 4 | Two adjacent members of an ordered list of Imams |
| BB00014 ¶189 → ¶190 | AM | MA | 89 | The last two items of a longer office sequence, then the first two of seven names |
| BH00831 ¶8 → ¶10 | MA | MA | 142 | Different questions about different people |

Leaving out the examples gives **1/3 in BB**, against 2/3 for always MA or for the other records’ majority, and **1/1 in BH**, with no opposite case. At 40 positions the figures are 1/2 and 0 eligible. Accepting previous pairs as well gives 4/6 across four BB records, equal to always MA. [All cases](office-names.csv) · [Code](offices.py)

Among 136 BB office pairs, a preceding ascent or descent cue supplied 34 directional calls. Ascent → AM and descent → MA gave 17/34, against 22/34 for always MA. In BH, one of 19 could be called and it missed. No eligible nearby pair of triangle and square appeared in either author. [Cues](office-arcs.csv) · [Shapes](office-shapes.csv)

## Finding the Tablet referred to in the question

[The letter at BH00831 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00831&paragraph=10&lang=original) reports a question about **و محمد قبل علی معدن امر اللّه** near the end of a Tablet. With the express proviso that the copyist did not make a mistake, the answer identifies Quddús and mentions his martyrdom. The preceding question concerned the Báb. The letter bears the signature Khādim at ¶14. Treat this as reported explanation, with its caveat intact. [Kharman 11 p. 46](https://oceanoflights.org/file/Publications-01_11.pdf#page=46) and [Áyát-i-Iláhí II p. 267](https://bahai-library.com/bahailib/13.pdf#page=98) include other parts of this record, respectively material from ¶9 and ¶6. Neither provides a second text of ¶10. The inventory points to British Library Or 15732.309. That manuscript has not been checked here.

The search found exactly one **other** BB or BH inventory record containing the full phrase with this name order. It is the [Tigris passage](https://www.bahai.org/r/520510658), BH00394 ¶17. The two orders start at positions 85 and 94. معدن follows at 97 with 65 words remaining in the record. This meets the predicted final 150 positions and misses the stricter 40. The exact phrase and location make it a strong candidate for the passage meant. The predicted additional title or place of martyrdom is absent there. The Reference Library copy is the same work. The identification of the Báb and Quddús is already in [Stephen Lambden’s discussion and translation](https://hurqalya.ucmerced.edu/sites/g/files/ufvvjh1056/f/page/documents/bsb_3-1_0.pdf#page=29).

There are [67 AM and 228 MA explicit before-constructions in BH](before-names.csv). [Four local pairings](both-names.csv) put AM first and MA second. Two use vocatives at BH00606 ¶¶9/12 and BH00828 ¶¶11/13. BH01669 ¶¶7–8 also mentions the names. None of those three has the qualifying phrase. In BB00107 ¶16, محمد قبل على قبل محمد overlaps at the middle name. This gives two opposite three-word patterns from a single five-word chain. These occurrences cannot all be labelled with the Tigris referents. [Phrase inventory](mines.csv) · [Code](people.py)

The errors of the office test were useful. One gave a traditional sequence of twelve, the other a short list of fourteen. Together they made it possible to [specify one word and its place in other copies](two-sevens.md).
