# What survives when the same eight sayings are quoted elsewhere?

In his [Naw-Rúz letter of 110 BE](https://www.bahai.org/fa/library/authoritative-texts/shoghi-effendi/letters-shoghi-effendi/7#623368792) Shoghi Effendi gives eight extracts from the Báb in the course of explaining the ninth year. They make a good test of **source order** because the writer tells us where the quotes divide. The same pair of sayings can occur in two orders. **No additional witness met the forecast of three later sayings in his order**, even with some changes of wording allowed.

The numbers here are our labels for the eight sets of quotation marks. They have no suggested significance of their own.

| No. | Subject | Exact after normalization | Additional close copies |
| --- | --- | ---: | ---: |
| 1 | All good in the ninth year | 5 | 1 |
| 2 | Attaining the presence of God | 8 | 0 |
| 3 | A matter after Ḥín | 3 | 0 |
| 4 | The difference in the two titles given as nine | 0 | 1 |
| 5 | The new creation after gestation | 1 | 5 |
| 6 | The Bayán now, and when its fruit is gathered | 0 | 1 |
| 7 | Watch the difference between the two titles, then the ninth year | 1 | 5 |
| 8 | The promise to ‘Aẓím, ending with a blessing | 2 | 6 |

Those are **39 places** in the prepared corpus. A repeated quotation and its transcriptions are separate places. The high match count does not indicate how many independent witnesses there are. The search included [the short excerpt](short-promise.md). Only its last sentence cleared the matching threshold.

## Which order?

| Witness | Sequence found in the direction of reading |
| --- | --- |
| [*Kitáb-i-Badí‘* ¶224](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=224&lang=original) | 5 4 · 7 · 8 |
| [Tablet to Sarráj ¶¶23–25](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=23&lang=original) | 5 8 7 |
| Companion 35 p. 196 and 76 p. 12 | 5 8 7 |
| Companion 73 pp. 206–207 | 8 7 |
| [*Epistle to the Son of the Wolf*](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/epistle-son-wolf/4#349729354) | 1 2 8 … 5 3 |
| [To Zaynu’l-Muqarrabín and others, ¶¶35–36](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=35&lang=original) and [¶¶86–92](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=86&lang=original) | 1 2 8 … 5 3 |
| [BH06517 ¶8](https://portlandiator.github.io/PI_browser/?id=BH06517&paragraph=8&lang=original) and BH00048 ¶57 | 1 2 |
| [BH04119 ¶2](https://portlandiator.github.io/PI_browser/?id=BH04119&paragraph=2&lang=original) | 2 1 |

The dots in the first row mark changes in the introduction. Ellipses in the longer rows are intervals of more than 600 words. There are only **two** matches to any of the later six sayings in ascending order in a single additional witness at best. The same limit holds on reversing the order. The earlier [shared passage study](../products/route.md) already connects the *Epistle* and the long Tablet. This is an example of Bahá’u’lláh returning to material in a familiar order. It does not show the sequence in which the Báb wrote those lines.

In the *Kitáb-i-Badí‘* the words for 4 start **immediately after** 5. This is the opposite of the order in the later letter. The only one-letter difference in 4 is the additional yá’ in **الكينونيات** at that place. No other text here gives both. A source for 6 is the [Persian Bayán II.7](complete-plan.md). For 7 the [Arabic Bayán VI.15](../two-counts/readings.md) is a close match. My forecast of four shared final words between 7 and 1 **failed**. Only **کل خیر تدرکون** is common at the end because one version has **انتم**. The wider meaning is similar. There is no second promise about the presence of God within that matched Bayán passage.

## The tiding

Searching for four fixed expressions within 25 tokens found [three cases](list/centenary-tiding.csv). In the *Epistle* ¶206 the tiding comes right after 8, under the same introduction. In BH00008 ¶37 a similar statement follows the promise with separate introductory words, 139 positions from its start. In ¶92 of that same work a shorter variant follows 3 by 22 positions. The first two use a form of لم and mention God as the exception. The third uses لن and lacks that exception. There are **two contexts** for much the same ending. The lines between those contexts in the source remain unknown. This is a practical reason to require more than a matching end phrase before filling in a gap.

## Check the test

[Advance questions](centenary-plan.md) · [Fingerprints and per-saying limits](list/centenary-keys.csv) · [All matched positions](list/centenary-found.csv) · [All order comparisons](list/centenary-order.csv). From this directory run

```sh
python3 -B centenary.py "$RAW" "$PREPARED" "$OLDER_TSV" list "$LETTER_HTML" "$QURAN_JSON"
```

Use the HTML of section 7 of the letter collection linked above. The paragraph ID is 623368792. Strip spaces and normalize letters. Count the minimum number of single-letter edits to a continuous passage starting at a word boundary. Exact strings inside a token also qualify. Keep the best overlapping copy of each excerpt, choosing the earlier start then end in ties. The search allows at most 15% of excerpt length and never more than eight edits. That automatically meets the 70% length floor. Each possible matching passage must preserve at least one of a division into one more piece than the edit budget. Test all possible displaced starts of those pieces. The routine checks 120 synthetic examples against independent dynamic programming. The earlier draft search stopped some windows too soon. That failed a check and was corrected before the source run.

The order statistic is the longest chain of distinct indices with non-overlapping matches in ascending or descending order. Other words and sayings can intervene. The 600-position limit applies to the first words. For the fresh comparison we omitted the five known records at the outset. Companion copies of those works still show up in the location list and cannot establish a new witness to the order.
