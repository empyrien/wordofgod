# Does a prayer’s first call tell us its last?

**No in this sample.** Claude Code noticed that [Q 10:10](https://quran.com/10/10) specifies a first call, a greeting and the last part of the call in paradise. A prayer could follow the same order without quoting the intervening words. [We fixed the endings, comparison and stopping rule](call-plan.md) before identifying any of the matching openings.

| First words of the entry | Distinct texts of Bahá’u’lláh | End in الحمد لله رب العالمين | Within one word edit | Same ending with 1–4 words after it |
|---|---:|---:|---:|---:|
| سبحانك اللهم | 24 | 0 | 0 | 0 |
| سبحانك followed by anything else | 7 | 0 | 0 | 0 |

The text itself supplies the targets. The prediction concerned the layout of the prayers, independent of any new passage. No ending was close enough for the planned manuscript check. The single-word greeting check also returned no match in the 31 entries. The directional prediction failed, with no variation on which to base an informative comparison.

These are catalogue boundaries in the [original-language inventory](../partial-inventory/snapshot.json). A matching prayer beginning after a heading, included within another text, or ending with more than four extra words could escape us. The criterion did not allow moving the boundaries. The two formulas are independently familiar, so even a match would call for more evidence before identifying an allusion.

[Counts](data/call-counts.csv) · [Every eligible record](data/call-sites.csv) · [Program and test cases](call.py)

Run `python3 -B research/formula-readings/call.py "$RAW" "$OUT" "$PRIVATE"` from the root with the prepared inventory specified in [the earlier comparison](five.md#repeat-the-index) and empty output folders. No Qur’án file is needed for these fixed words.
