# Can a letter put two Tablets in order?

When a letter names two people and mentions two Tablets, can the names locate the individual addresses elsewhere in the book, in order? The search recovered a known pair. **Every case with both names near possible openings also offered the reverse order.** A further test using catalogue dates recovered only one of seven chosen words.

## From a count to a list

We searched Bahá’u’lláh’s original-language records in the Partial Inventory (BH identifiers) and typed transcriptions of 53 Iranian National Bahá’í Archives (INBA) volumes. The [search](dispatch.py) allowed Persian two through nine with “Tablet” or “Tablets”, Arabic three through nine with the plural, and Arabic dual forms. It allowed specified prefixes and changes of spacing, omitting digit counts. Joining words can turn a singular noun and a particle into an apparent dual.

Two readers saw shuffled extracts of up to 110 words before and 35 after each count, without source labels. The [251 distinct extracts](data/dispatch-sites.csv) include 170 from 151 inventory records and 81 from 24 volumes. Six have no recognized page marker. The flag `front` alone cannot establish their physical location.

[Reader A](data/dispatch-a.csv) identified six possible lists and [Reader B](data/dispatch-b.csv) identified 77, including all six. All were pairs. In the other 71 cases A found the allocation uncertain. The readers agreed on 171 classifications, including [26 extracts mentioning several Tablets for one recipient](data/dispatch-singles.csv). The six shared extracts give five distinct pairs of names. Two reproduce the same notice.

## Searching the rest of the book

The [original plan](dispatch-plan.md) required distinct addresses bearing the expected names. The [search](dispatch-pair-plan.md) used A’s wording for the six shared extracts and B’s for the rest, retaining titles. It located each notice by comparing 180 normalized letters before the count and 90 from its start with each book, allowing 54 single-letter edits. Both names had to occur at least 2,000 letters from the nearest edge of the passage. Matches could lie inside longer words but could never overlap.

| Stage | Extracts | Extract and volume combinations | Distinct ordered pairs of search terms |
|---|---:|---:|---:|
| [Notice located in a volume](data/dispatch-map.csv) | 51 | 82 | 29 |
| [Both names found at the required distance](data/dispatch-pairs.csv) | 25 | 38 | 15 |
| [Both names near possible openings](data/dispatch-names.csv) | 10 | 16 | 5 |

In the last row each name had to start within 36 letters of the paragraph opening or immediately follow یا (“O”). All 16 combinations allowed both orders, as did 35 of 38 at the broader stage. Multiple copies and repeated names inflate these counts. Establishing separate addresses requires checking the handwriting and the boundaries of the pieces.

* **T065 and T177.** The [known Qarabagh notice](https://portlandiator.github.io/PI_browser/?id=BH00356&paragraph=17&lang=original) occurs in INBA 32 p. 337 and INBA 19 p. 395. The names حاجي يوسف and ملا مميش occur in order on INBA 19 pp. 91–92. The closest pair in the table, just 49 letters apart, actually comes from two entries labelled p. 462. The typed version in volume 32 lacks the full second heading at pp. 84–85. The only shared-list result at the final stage is this previously known example in volume 19.
* **T016 and T190.** Neither notice could be located in a typed volume under the rule. **T104** mapped to volume 18 without a page marker. The generic ورقه occurs often, but none of the three distant occurrences of ورقه بديعه met the opening criterion.
* **T202.** The notice at INBA 41 p. 268 also appears as T243 in [BH00142 ¶23](https://portlandiator.github.io/PI_browser/?id=BH00142&paragraph=23&lang=original). The typed volume gives no distant match for ميرزا كبير. The [two-passage prediction](dispatch-two-plan.md) also failed.

### Which address follows the notice?

The notice names Mírzá Kabír and Muḥammad before Ṣád. In ¶23 the only کبیر belongs to that announcement. The closing words of the same paragraph introduce a text for ‘Alí. [Paragraph 26](https://portlandiator.github.io/PI_browser/?id=BH00142&paragraph=26&lang=original) introduces another for Mírzá Abu’l-Qásim. The calls inside the two speeches address the people of the earth and the Most High Pen. Neither [BH05841](https://portlandiator.github.io/PI_browser/?id=BH05841&paragraph=3&lang=original) nor [BH05781](https://portlandiator.github.io/PI_browser/?id=BH05781&paragraph=3&lang=original) supplies its predicted name. Paragraph 29 introduces Muḥammad before ‘Alí. The similar call یا محمّد قبل صادق in [¶38](https://portlandiator.github.io/PI_browser/?id=BH00142&paragraph=38&lang=original) belongs to a later passage.

The [original search](data/enclosure-hits.csv) included the next introduction in each apparent gap. A follow-up comparison grouped each invocation with its speech and counted single-letter edits against the entire short record. For BH05841, changing ¶¶24–26 to ¶¶24–25 reduced the distance from **67 to 6**. For BH05781, changing ¶¶28–29 to ¶¶27–28 reduced it from **104 to 12**. This helps locate the [textual boundaries](enclosures.md) while leaving the predicted recipients unsupported.

## Can the next words be predicted?

The [first forecast](dispatch-word-plan.md) failed on T190. [BH00046 ¶59](https://portlandiator.github.io/PI_browser/?id=BH00046&paragraph=59&lang=original) names ‘Alí and Báqir. The call یا علی was already visible. The prediction required **یا باقر** in a separate reply within 500 words after تجد (¶61 word 24). The window ends at ¶68 word 62. Its only باقر is in [the introduction at ¶63](https://portlandiator.github.io/PI_browser/?id=BH00046&paragraph=63&lang=original). After the invocation in ¶64, the first explicit call is یا حزب اللّه (“O people of God”) at ¶66 word 20.

The [additional forecasts](dispatch-clauses-plan.md) and [second reader’s wording](dispatch-second-plan.md) can be checked against the [paragraph and word positions](data/dispatch-phrases.csv).

| Extract | Result |
|---|---|
| [T188, BH00022 ¶¶18–25](https://portlandiator.github.io/PI_browser/?id=BH00022&paragraph=18&lang=original) | The predicted يا رضا occurs at ¶19 word 22. The second piece has محمد صادق at ¶21 word 6. Both يا محمد قبل صادق and the shorter forecast محمد قبل صادق failed. |
| [T148, BH00041 ¶¶53–56](https://portlandiator.github.io/PI_browser/?id=BH00041&paragraph=53&lang=original) | Neither امانت in the first piece and صداقت in the second nor the exact Arabic phrases الامانة و مقامها and الصدق الخالص passed. بالامانة in ¶54 and three instances of الصدق in ¶56 explain the thematic resemblance. |
| [T208, BH00013 ¶¶79–87](https://portlandiator.github.io/PI_browser/?id=BH00013&paragraph=79&lang=original) | No new name was predicted. يا مهدي occurs once in ¶82 and يا سليمان twice in ¶¶85–86, all before the notice in ¶87. |

## Can a shared date resolve the order?

The [date test](dated-order-plan.md) began with [BH00051 ¶63](https://portlandiator.github.io/PI_browser/?id=BH00051&paragraph=63&lang=original), represented by T002, T209 and T223. Two possible pairs of headings had already been identified. One belonged to a run dated 1302-02-11 in the catalogue, at INBA 19 pp. 106–107 and INBA 32 pp. 97–99. The discrepancy concerns **BH10837**. The inventory’s recipient field says “Aziz.” In [INBA 19, pp. 106–107](https://www.datocms-assets.com/74307/1663709923-inba_v019.pdf#page=56), the heading at the foot of the right page gives عزیز الله before یا الهی و سیدی. The next heading near the top of the left page reads **روح الله**, before طوبی لک انت الذی. [INBA 32, p. 98](https://www.datocms-assets.com/74307/1659043575-inba_v032.pdf#page=52), right page, puts the same two names over those two openings. Compare the [catalogued opening of BH10837](https://portlandiator.github.io/PI_browser/?id=BH10837&lang=original). This establishes a difference between a catalogue label and the two headings. The copies may share a source. The headings cannot date themselves.

The longer report in ¶63 already names ‘Azízu’lláh and Rúḥu’lláh in that order. This is a case where the report and both sets of headings are more informative than a field in a digital list. The comparison was already known before the next test.

The prediction added the names from the two flanking entries. [Only the known middle names](data/dated-names.csv), عزيزالله then روحالله, occur in the report. Neither جبار before them nor محمدباقر after them occurred anywhere. Both longer forms also failed.

The [catalogue table](data/dated-pages.csv) retains the earliest page and suffix per work in each volume. Of 5,214 work and volume combinations, 899 have an accepted day, month and year. Removing the entire example date left [three runs](data/dated-groups.csv). Each consisted of adjacent shorter works with a common date, after setting aside the longest work on that date in the volume as the potential report. Its catalogue length had to reach 650 words. Other intervening entries broke the run.

For each short work the [selection rule](dated_order.py) chose the rarest eligible word in positions 8–100, breaking ties by first occurrence. It required at least four letters, absence from the other run members and occurrence in at least two records outside that date, up to 1% of the BH catalogue. We sought its first exact occurrence in the report.

| INBA | Date label | Report | [Words recovered](data/dated-words.csv) |
|---|---|---|---:|
| 35 pp. 131–132 | 1292-05-19 | BH00466 | 1/2 |
| 35 pp. 135–137 | 1292-06-19 | BH01282 | 0/3 |
| 51 pp. 103–104 | 1292-06-19 | BH01282 | 0/2 |

The strongest test required a complete ordered run of three or more. The only eligible triple yielded no matches. The sole match anywhere, نداييست, occurs at [BH00466 ¶8](https://portlandiator.github.io/PI_browser/?id=BH00466&paragraph=8&lang=original). No run yielded even two positions to rank. The last two rows share one report, with 660 words in the catalogue and 637 in the prepared text. The dates may derive from the correspondence itself.

## Replay

To check just T190 and T202, run `python3 -B research/formula-readings/dispatch_verify.py "$RAW"` from the repository root. This [standalone check](dispatch_verify.py) uses Python’s standard library, the archived site and location tables, and the prepared `forms.tsv`. It verifies the masked inventory excerpts, prints paragraph and word positions and compares both sets of boundaries.

Use the [common inputs](README.md#replay) and [volume preparation](pages.md). From the repository root set `RAW` to the folder containing `forms.tsv` and `catalog.csv`, and `PREP` to the folder containing `witness-manifest.tsv` with working paths to the 53 DOCX files. Use Python 3.12, NumPy and a C++17 compiler. The fresh output directory holds the masked excerpts. Copying the two reader tables fixes the judgments for replay.

```sh
set -eu
D=research/formula-readings
OUT=$(mktemp -d)
c++ -std=c++17 -O3 "$D/page_seek.cpp" -o "$OUT/page_seek"
python3 -B "$D/dispatch.py" "$RAW" "$PREP" "$OUT" "$OUT/excerpts"
cmp "$D/data/dispatch-sites.csv" "$OUT/dispatch-sites.csv"
cp "$D/data/dispatch-a.csv" "$D/data/dispatch-b.csv" "$OUT/"
python3 -B "$D/dispatch_pairs.py" "$RAW" "$PREP" "$OUT/page_seek" "$OUT"
python3 -B "$D/dispatch_read.py" "$RAW" "$OUT"
python3 -B "$D/dated_order.py" "$RAW" "$PREP" "$OUT"
for f in "$OUT"/dispatch-*.csv "$OUT"/dated-*.csv
do
    cmp "$D/data/${f##*/}" "$f"
done
```

For the search table keep only rows with `places > 0`. Count either nonempty direction in `any_ab` or `any_ba`, then in `lead_ab` or `lead_ba`. A zero distance is a match. Count distinct `code` values and distinct ordered `(a,b)` identifiers separately. The [enclosure comparison](enclosures.md#reproduce) has its own replay.
