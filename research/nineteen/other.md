# Can the bodies of nineteen prayers identify their letters?

The Báb’s [nineteen prayer openings](../prayer-witness/README.md) explicitly name successive letters of بسم الله الامنع الاقدس. Does the language after the opening identify the letter once the clue is removed? Neither primary test met the threshold set in the [protocol](protocol.md).

We removed each opening through the first letter marker, the remaining standalone letter names and words found in ten or more of the nineteen passages. We compared the 18 pairs assigned the same letter with the other 153 pairs. To keep nearby prayers relatively close together, we shuffled the actual labels within consecutive groups of five, five, five and four, 49,999 times. Both primary tests had an upper-tail threshold of .025. The answers were known in advance. This is an association study.

| Measure | Local shuffle p | Unrestricted p |
| --- | ---: | ---: |
| Average similarity of words, letters, endings and remainders | .04730 | .08670 |
| Share of each prayer’s own named letter | .64518 | .77100 |
| Remainders alone, exploratory component | .00312 | .01812 |

Five of the 13 prayers with a repeated letter had the same label as their nearest neighbor. [Measurements](prayers.json)

## Why the small p-value merits caution

For each remaining word we divided its abjad value by 19 and counted how often each remainder occurred. We used cosine similarity to compare the resulting profiles. Same-letter pairs were on average .08452 more similar. This was one of several components. We selected it after the primary tests missed.

- [Additional comparisons](challenge.json) gave .00688 when labels were shuffled among prayers of similar length and .00540 when each pair’s shared words were excluded. Keeping the frequent words in the original local test gave .00750. Of 10,000 mappings including Eastern abjad, 196 matched or exceeded its result. One of 19 rotations did so. Dividing by 25, 35 or 39 gave larger raw differences than 19.
- Sixteen of the 18 same-letter pairs involve **alif or lám**. With their nine positions fixed, 2 of 126 assignments of five alifs and four láms gave at least the observed separation within that subset. [Letter-by-letter breakdown](diagnostics.json)
- The [follow-up](challenge.md) assigned two possible nineteen-letter formulas to the first nineteen numbered *Kitáb al-Váḥid* epistles. Neither assignment is stated in the source. The local permutation results were .46184 and .24408. Scrambling the alphabet gave .4349 and .1312. Neither analogy transferred.

The component is worth testing again in a separately attested sequence of letter prayers. It currently supplies no dependable way to predict an unknown letter.

## Looking nineteen words ahead

The [distance comparison](lag.json) used complete 19-token blocks in paragraphs of at least 190 tokens. The score is the rate at distance 19 minus the mean rate at 18 and 20. The second comparison excludes identical words and requires abjad values for both words. These differences are proportions. We kept one copy per normalized text and required usable comparisons at all three distances.

| Records contributing | Identical words | Equal remainders for different words |
| --- | ---: | ---: |
| Báb, 79 | −.031124 | −.001525 |
| Bahá’u’lláh, 414 | −.000524 | +.000446 |
| Two nineteenth-century Arabic prose comparisons, separately | −.003203, −.001296 | +.001627, −.001809 |
| Ṣaḥīfa Sajjādiyya, Arabic prayers | +.000093 | +.003421 |

Among the 414 Bahá’u’lláh records, 206 had a positive remainder difference and 205 had a negative one. Three tied. The comparison texts illustrate variation in ordinary texts. They are a small set and cannot control for genre or period.

**A local result was much clearer.** The largest positive contribution for identical words in the Báb’s records came from BB00116, with 298 matches at 19 versus 3 at 18 and 105 at 20 over 1,022 starting positions. Its sixth paragraph alone accounted for 296 of the 298. [Following that lead](README.md) uncovered the paired assurances and led to the [Friday prayers](friday.md).

[Testing the contribution of abjad to word choice](../choice/README.md) · [The previously described dotless prayer](../prayer-witness/dotless.md) · [Reproduce](reproduce.md)
