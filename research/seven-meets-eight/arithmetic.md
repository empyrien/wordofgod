# How much of 1, 2, 4, 8 follows from multiplication?

We asked about [224](https://github.com/empyrien/wordofgod/blob/ccd6d378220390959c1d4675f2477ff0c0195787/research/seven-meets-eight/plan.md) before we saw the ordered starts, then asked about [three rows](https://github.com/empyrien/wordofgod/blob/279ece1f64efeadf6aeaec1df198cfbe9d99e56f/research/seven-meets-eight/three-rows.md), [doubling](https://github.com/empyrien/wordofgod/blob/521eaa89f3504362e40bc3d404d87496f4e9c361/research/seven-meets-eight/doubling.md) and [leaving out cells](https://github.com/empyrien/wordofgod/blob/c1ce0eeb970179cfeea9138afd2fad838af6f4a4/research/seven-meets-eight/withhold.md). These are follow-ups to a pattern found while exploring this table.

## Count all the pairs

A cell is a position within a figure. A pair means equal numbers at two cells in different figures. The six missing inventory cells in figure 10 are not paired. For the ideal grids we use all 209 positions, with the relevant transcription’s actual letter sums alongside. An agreed pair requires the two words to sum separately to the very number in the pair.

| Source | All pairs | Agreed | Adjacent | Agreed adjacent | Adjacent boundaries with a pair | With an agreed pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ocean of Lights | 77 | 66 | 16 | 15 | 9 | 9 |
| PI, both groups reversed | 72 | 47 | 16 | 15 | 9 | 9 |
| PI, direction by block | 72 | 62 | 16 | 15 | 9 | 9 |
| PI, both groups direct | 72 | 4 | 16 | 0 | 9 | 0 |
| Products from first Ocean numerals | 102 | 39 | 15 | 11 | 10 | 6 |
| Products from first Ocean words | 122 | 55 | 18 | 14 | 9 | 7 |
| Products from first reversed PI numerals | 122 | 50 | 18 | 14 | 9 | 7 |

The [inventory](cells.csv) is linearized. The first five numerals correspond better to the reversed order in figures 1–10 (41 matches versus 10) and to direct order in 11–19 (35 versus 7). That change accompanies the ordinal ending والعشر. The lower six give 87 reversed and 0 direct matches in 108 present positions. The primary fixed reversed reading gives 135 matches in 203 available cells. The previously reported [direction by block](../machine/between.md) gives 163. The unambiguous [interleaved record](https://oceanoflights.org/bab-japa-11-16-fa/) gives 165/209. These are alignment checks. Rearranging within a row cannot change its set of numerals.

In the interleaved table, the **only** common number across 7–8 is 224. Across 8–9 and 9–10 it is 320 in each case. Removing 9.5 breaks both adjacent links. The unaltered products do have other links at both boundaries (288 and 864, then 360), but the recorded words do not support them in those positions. The nine later boundaries give no adjacent pairs. [Each pair](cross-row.csv) · [All boundaries](adjacent.csv) · [All spans](spans.csv)

## Why three starts are easy

The eleven starting values are **28, 58, 32, 40, 36, 48, 60, 72, 84, 96, 108**. Use the sum of letters at 1.3 and the [commentary](../constraints/commentary.md). Using the printed 33 there instead loses the first run and the predicted 224 at 7.3.

For a run beginning at row *r* with 48 as the middle base, the outer bases must be 48 + 48/*r* and 48 − 48/(*r*+2). The middle total is 48(*r*+1). The list supplies both neighbors exactly for 1, 2 and 4.

| Start | First base | Middle base | Last base | Common total |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 96 | 48 | 32 | 96 |
| 2 | 72 | 48 | 36 | 144 |
| 4 | 60 | 48 | 40 | 240 |
| 8, if continued | 54 | 48 | 43.2 | 432 |

Neither outer base for 8 is present. The actual run uses a **different identity**. The three bases 40, 36 and 32 are four times 10, 9 and 8. The outer products are both 4 × 8 × 10. The middle product is 4 × 9². Since 9² − 8 × 10 = 1, the difference is exactly four. This identity works around any middle integer. A shift of −4 on line 3, for example, could make a run of 252 starting at **7** from the bases 36, 32 and 28. It would damage other agreements.

A fifth unaltered run from row 16 would have to be a multiple of 2,448, the least common multiple of 16, 17 and 18. Row 16 stops at 1,728. The outer pairs at 576 and 1,728 have no middle term. The [photographs](witnesses.md) give no affirmative case.

## How special is a shift of four?

One altered position suffices for 8–10 only when the other two rows already agree. Before the alteration the intersections are {288, 864} for 8–9, {320, 480} for 8–10 and {360} for 9–10. Each leaves eleven possible cells in the third row to change. Among the 55 choices, **9.5 from 324 to 320 is the unique smallest change**. Next is 10.1 from 280 to 288. This is arithmetic on a model. No manuscript was emended. [All one-cell differences](one-cell.csv)

| Constant shift tested | Settings | Any new start | Exact starts 1, 2, 4, 8 | Start at 16 |
| --- | ---: | ---: | ---: | ---: |
| Line 5 from 6, −36…36 | 73 | 3 | 1 | 0 |
| Line 7 from 7, −60…60 | 121 | 2 | 0 | 0 |
| Both ranges together | 8,833 | 503 | 119 | 0 |
| Any one line from 6, nonzero within one base | 1,324 | 23 | 5 | 0 |
| As above, first affected row 2–19 | 23,832 | 222 | 38 | 2 |

The last panel gives 32 settings with exactly one total at each of the four starts and six with the four observed totals. No setting adds 16 to all four. Several start rows can affect exactly the same positions of interest. Without the one-step bound, +504 on line 5 also makes the four starts, ending in 864, even with +20 on line 7. Leaving line 7 unchanged also permits +156 and a final 480. A bare list of starts would not determine a numerical rule.

At −4 in the first panel, **19/73** settings do as well on adjacent boundaries, **12/73** on adjacent pairs, **4/73** on newly created triples and **4/73** on triples overall. Only −4 equals or exceeds its own score on each of the three measures requiring agreement of the written names. In the line 7 panel all 121 shifts tie or beat +20 on each measure. The words and numbers are related by construction. [Offsets](offsets.json) · [All tests](doubling.json) · [Qualifying shifts](settings.csv) · [Unbounded alternatives](one-cell.json)

## Cover the twelve cells

Keep the eleven bases and the addresses of repeated words elsewhere. Neither the spelling’s numerical value nor a number written next to a word enters the fit. For each pair require the two adjusted products to be equal. Maximize satisfied comparisons, then minimize changed lines, with at most two constant steps in distinct lines. For two unknown steps the equations can only fix a step directly or its difference from the other. A best fit fixing only the difference could always keep one line unchanged. Thus testing all intersections and the simpler models suffices. The [code](leave.py) restores every tied start after grouping equivalent equations.

| Comparisons omitted in PI | Satisfied / available | Tied models | Give −4 | Apply by 9 | Exact runs and totals | Also fit both extra checks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 42/49 | 8 | 8 | 8 | 5 | 3 |
| The three 320s | 41/48 | 13 | 13 | 8 | 5 | 3 |
| All twelve cells | 37/44 | 13 | 13 | 8 | 5 | 3 |
| Their repeated spellings anywhere | 37/44 | 13 | 13 | 8 | 5 | 3 |
| All cells in 8–10 | 27/34 | 16 | 16 | 8 | 5 | 3 |
| All cells in 1–10 | 8/15 | 540 | 464 | 232 | 130 | 63 |

For example, outside all four runs **رتح** appears at 17.5 and 19.3. Ordinary multiplication gives 612 and 608. **ترف** at 11.7, 17.4 and 19.5 would give 660, 680 and 684. One adjustment of −4 on line 5 and another of +20 on line 7 reconcile both sets. The ten-row exclusion is a useful warning that this alone does not force the best fit when other lines can also change.

All thirteen models after removing the twelve cells start the shift on line 7 at row 7. They start the shift on line 5 anywhere from **2 through 14**. The [inheritance scale](../machine/fifth.md), linked explicitly with [figure five](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1459&lang=original) and recounted in the [Aqdas](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#155557124), places 180 in row 5 and rules out starts before 6. The [manuscript 284 at 8.5](witnesses.md) rules out starts later than 8. All three remaining starts give 320 at 9.5. Those extra observations are separate from the fit and were known before this check. With all first ten rows excluded, using them would reintroduce information from that region.

The Ocean comparison gives the same model counts, with one extra agreement in the first four fits. The inventory pairs were reconstructed afresh and checked against [the earlier pair list](../machine/stock-links.json). The interleaved pairs use the recorded normalized spellings and locations in that list. The two representations share text and editorial decisions. This is retrospective reconstruction of one object. The fraction of settings is **not a probability of intention**. [All masks](held.csv) · [All optimal models](models.csv) · [Evidence on line five](fifth-line.csv)
