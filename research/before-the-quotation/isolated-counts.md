# Isolated literal words around quotations

None of the ten directional comparisons in the [sensitivity plan](isolated-plan.md) reaches the adjusted threshold. The smallest unadjusted work-level probability is 0.3862. All ten adjusted probabilities are 1.

| Reference | Panel | Qualified sides | Tested sides | Own-side hits | Opposite hits | Distant hits | Other own-side windows, expected hits | Informative works | Work-mean difference | Raw *p* |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bible | BB | 11 | 0 | 0 | 0 | 0 | — | 0 | — | 1 |
| Bible | BH | 63 | 59 | 1 | 0 | 0 | 0.98 | 1 | +0.00758 | 0.5031 |
| Bible | AB | 36 | 28 | 1 | 1 | 0 | 0.43 | 2 | 0 | 1 |
| Bible | SA | 13 | 5 | 0 | 0 | 0 | 0.00 | 0 | 0 | 1 |
| Bible | SK | 10 | 0 | 0 | 0 | 0 | — | 0 | — | 1 |
| Qur’an | BB | 1,047 | 1,047 | 12 | 14 | 10 | 5.91 | 8 | -0.00040 | 0.5357 |
| Qur’an | BH | 386 | 386 | 1 | 5 | 2 | 1.63 | 5 | +0.00049 | 0.5013 |
| Qur’an | AB | 297 | 297 | 2 | 1 | 2 | 0.92 | 3 | +0.00512 | 0.3862 |
| Qur’an | SA | 1,368 | 1,368 | 18 | 18 | 12 | 6.95 | 15 | -0.00725 | 0.7849 |
| Qur’an | SK | 1,494 | 1,494 | 13 | 13 | 12 | 7.20 | 18 | -0.00326 | 0.6247 |

The Báb’s Qur’an citations give 12 own-side hits against 5.91 expected from the other citing contexts. They also give 14 opposite-side hits and 10 distant hits. Eight works contribute a nonzero difference after averaging within work. Bahá’u’lláh’s Qur’an citations give one own-side hit and five opposite-side hits. Four works lean to the opposite side and one leans to the own side. The equally weighted work mean is +0.00049. [Full comparisons](isolated-tests.csv)

Relaxing the reach requirement adds 78 tested sides across all panels. In the Báb’s Qur’an panel it adds one opposite-side hit and leaves the own count at 12. Removing the flagged overlaps and adjacent verse continuations leaves 968 tested sides for the same panel, with 12 own-side hits and 13 opposite-side hits. The highest raw probability in the four Qur’an BB runs is 0.6208 and the lowest is 0.5179. Across 555 one-work deletions, the smallest unadjusted probability is 0.1202. Some work-mean differences change sign when one work is removed. [Short-window and exclusion comparisons](isolated-tests.csv) · [One-work deletions](isolated-deletions.csv)

The own-side Bible hit in Bahá’u’lláh occurs within wording that continues the same verse with variants. In BH00012 ¶12, **البحر** appears nine words after the exact match to Luke 21:25, in **وتحدث علي الارض ضيق الامم من هول صوت البحر**. The own-side Qur’an hit in that panel comes from the word **ولهم** in a following scriptural passage. In BH01176 ¶10, after a quotation and discussion of Q 2:7, the clause **ولهم اعين لا يبصرون بها ولهم اذان** corresponds to Q 7:179. An isolated literal match can therefore come from continuation or from a neighboring verse even after the strict checks. [Positive records](isolated-positive.csv)

## Fixed rules

- Keep the same five-word winners, the same source sections and work exclusions, and the same protected quotation boundaries. A discarded winner has no replacement. The main comparison requires a nonempty omitted side, at least 24 words before and after the citation, and 72 words of reach on the same side. Use the original strata based on reference, panel, omitted side and omitted size. At least five sides must qualify in the stratum.
- Keep the nearest twelve omitted words. A word can count if it is a literal normalized token at least three letters long, occurs in at least two reference verses and falls outside the 100 most frequent forms. Suppress words also present in the protected quotation, including its exact adjacent-verse continuation. Conjunctions, articles and suffixes remain attached.
- Read each comparison window outwards from its own edge to measure distance. A point requires exactly one distinct eligible word in positions 9–24, no eligible word in positions 1–8, and no adjacent pair from the source omission anywhere in the window. Both words of a source pair enter the veto even if one is short, frequent or present in the quotation. Use natural reading order for pair detection on either side. Repetition of one distinct eligible word at permitted distances still gives one point.
- Apply the same scoring and vetoes to the opposite side, the distant window on the original side and every donor from a different citation in the same stratum. The distant window starts at position 49 from the quotation, so the first position that can score is 57. The donor means exclude the original citation. Distant donor means in the shorter-window runs use groups with at least five actual distant windows.
- Subtract the opposite score from the own score for each tested side. Average the available side differences first within citation and then across the citations in each work. Average the resulting work means with equal weight. The one-sided sign-flip test uses 9,999 draws with seed 4614 and the plus-one correction. Groups with too few observations and exactly zero observed work differences receive a comparison probability of one. The Holm calculation includes all ten primary panels. Direction counts show own-only and opposite-only hits and distinguish works that lean each way or contain discordant sides.
- In the short-window sensitivity, require 24 words in both directions and use the subset with full distant reach for the distant control. In both reach settings, rerun after excluding candidates flagged for overlap or an exact adjacent continuation. For the directional deletion check, remove each represented work in turn and reapply the minimum stratum size before recalculating the work averages and sign flips. The deletion table gives the Holm result when replacing that test’s raw probability in the original family.

The search has no sensitivity to synonymous paraphrase with no repeated token. The eight-word buffer, binary score and adjacent-pair veto deliberately omit many real uses of a verse. Repeated formulas and nearby citations can still furnish positives. The comparison measures use of a normalized source word across the fixed windows. A match alone gives no evidence of a second message.

## Audit

[Tests](isolated-tests.csv) gives the main result and three sensitivity runs. [Strata](isolated-strata.csv) records group sizes, discordant side counts and off-diagonal expectations. [Positive records](isolated-positive.csv) gives the source token index, citing paragraph and token coordinates, and relative distances for every hit in an eligible window. It includes positives in sparse strata and specifies the runs in which each side entered the test. Positions start at one after the original normalization and joining. The source and quotation fields refer to the focal verse run. The context windows account for exact adjacent continuations.

Use the same four pinned inputs and Python environment as the [original comparison](counts.md).

```sh
python3 -B isolate.py "$collection" "$school_docx" "$quran_json" "$bible_usfm_zip" "$output"
python3 -B verify_isolated.py "$collection" "$school_docx" "$quran_json" "$bible_usfm_zip"
```
