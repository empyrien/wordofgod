# Prayer witnesses and the reused Tablet of Wisdom passage

The December 25, 2026 local runs tested the procedures proposed in [insert.md](insert.md) and [choice.md](choice.md), including their independent checks. They found no earlier independent prayer witness under the thresholds and too few independent wording comparisons to test the proposed address effect. The original plans describe how the scripts work. The counts below come from their subsequent local execution.

## Prayers

[Word-run search results](evidence/insert-results.json) and the [independent letter-stream check](evidence/verify-summary.json) agree that the first prayer window has no detected copy. The instruction in the second work includes a paragraph classified as prayer but has a substantial match of uncertain independence.

| Window | Word-run search | Independent check |
|---|---|---|
| BH00085 ¶38, notice | 69 words; best shared run 11, no copy | 255 letters; no copy |
| BH00085 ¶¶42–58, prayer | 821 words; best shared run 11, no copy | 3,052 letters; no copy |
| BH00018 ¶¶73–76, instruction | 274 words; best shared run 95, one text elsewhere without recovery conditions | 961 letters; one copy within its own family, one partial match in that family, one partial match in a masked other family |
| BH00018 ¶¶77–81, following window | Outside the original target definition | 1,510 letters; no copy |

The original search found 4,122 embedded prayer candidates, 18 announcements with a subsequent prayer and 647 predominantly prayer records. It classified 13 separate prayer matches as ten texts elsewhere and three linked copies, and zero recoveries. The announced-versus-unannounced comparison had only two matched sets (zero matches among the announced group and six controls), below the minimum of 20 sets. Synthetic detection was 100/100 after 5% alteration, 99/100 after 10% and 79/100 after 15%, with correct starts in 100, 92 and 66 cases respectively. All 16 initial checks passed.

The independent letter method read 8,260,110 words across 23,220 records (nine without words), with no paragraph-length discrepancies. Its ten initial checks passed. The known overlap was detected and each supplied window's thinned control was recognized, with zero shuffled-word matches. Among the 14 sampled prayers from multiple-record families, 11 had copies, ten only within their own family and one visible under the original scheme. Among 40 prayers from single-record families, two had copies and both were visible. The original boundary rule accepts only 6.1% of word positions in BH00085, 5.48% in BH00018, and 8.78% in the open BH/BB records. These checks limit how strongly to interpret a negative search. The letter-method split summary records only 0 and 1 as open. No masked match coordinates are retained here.

## Address variation in reused passages

[The corpus summary](evidence/choice-summary.json) records the outcome `TOO_FEW`. Of 641 passages found, 68 were eligible and 30 independent, from the Báb (20) and Bahá’u’lláh (10). The planned comparison requires at least eight from each group and six informative trios.

| Test | Denominator | Result |
|---|---:|---|
| Across passages | 5 address-change cases, 25 unchanged | Mean differences −0.0562 and −0.0264; contrast −0.0298; one-sided p=0.6445 and 0.3561; too few |
| Across passages excluding prayer words | 3 changed, 18 unchanged | Contrast −0.0178; exploratory sensitivity only |
| Within trios | 0 eligible/independent trios | Too few |

[The independent alignment](evidence/known-trio-summary.json) of the motivating case found 36 of 36 words in BH00223 ¶16 equal to the BH00653 ¶11 recitation. In BH00475 ¶11, 32 words were equal, three were firmly replaced and one lay beyond the matched range. Neither comparison found address changes or isolated additions or omissions. The scores were 432 and 366 against reversed-text scores of 18 and 18 respectively. The alignment comparison returned `AGREES`. This supports common written material; all three remain one descriptive example. The broad test includes the catalogue splits and is exploratory.

## Reproduction

From this directory, use the pinned inputs described in [READING.md](../../READING.md) and [the study README](README.md). Use a locally prepared RAW directory containing the original catalogue and record/form files. Output directories must be outside RAW and new or empty as required. The commands reproduce the original and check results, with the letter method retaining its original masked defaults.

```sh
python3 -B insert.py RAW OUT_INSERT
python3 -B verify.py RAW OUT_VERIFY
python3 -B choice.py RAW OUT_CHOICE
python3 -B check.py RAW OUT_KNOWN OUT_CHOICE
```

Only nontext JSON summaries are preserved. The known-trio summary omits the catalogue rows and split labels. Raw phrases, word-level variants and reader packets stay outside this archive. The checks use the same electronic collection, so the results cannot decide manuscript independence, composition date, or the origin of a variant.
