# Do questions about named works receive later answers?

The December 25, 2026 local runs tested the [original proposal](response.md), [independent review](review.md) and [date parser](dates.md). Normalizing the catalogue dates corrected the unread-date failure. Both normalized runs still produced no eligible matched sets. Neither provides evidence of a systematic sequence from a question to a later explanation.

## Main and sensitivity results

| Run | Unread fraction among nonblank date cells used | Matched sets / titles / controls | Verdict |
|---|---:|---:|---|
| [Original response](evidence/original-response.json) | 9,208/9,225 (99.82%) | 0 / 0 / 0 | DATES_UNREAD |
| [Independent check](evidence/independent-check.json) | 7,235/7,247 (99.83%) | 0 / 0 / 0 | DATES_UNREAD |
| [Normalized response](evidence/normalized-response.json) | 246/9,225 (2.67%) | 0 / 0 / 0 | TOO_FEW |
| [Firm dates only](evidence/firm-response.json) | 152/5,592 (2.72%) | 0 / 0 / 0 | TOO_FEW |

The original response classification was identical on all three date inputs (10 explanations, 16 loose passages, 545 plain mentions and 21 reported questions; 10 temple-near and 15 self-reference passages set aside). No work entered its own-question outcome. The original threshold required ten sets and four titles.

The independent classification found seven question passages, nine answered, eleven directions, eleven explanations, 264 mentions and five other questions. Its same-text comparison found ten question passages (two explanation-after only, two before only, zero both), against 168 mentions (ten after only, eleven before only, one both). The two-sided p-values were both 1.0. Seven potential question cases were excluded as undated. It found no records with a borrowed date in the part it audited, two uses of a petitioner cue misread as questioner, and 17 fewer mention families after removing repeats (216 to 199). The independent check withheld split 4 (4,757 records), so those results cover the open part only. The original response script does not implement split withholding. Do not rerun the independent check on its withheld split based on these results.

## Date audit

The [date parser summary](evidence/date-parser.json) records 60 successful checks. The original catalogue has 11,907 BH rows with the following outcomes.

| Date classification | BH records |
|---|---:|
| Closed intervals | 7,776 |
| One-sided before | 966 |
| One-sided after | 10 |
| Blank | 3,119 |
| Unread | 34 |
| Calendar conflicts | 2 |

There were 3,500 approximate BH dates. Across authors, 83 families had several dates and 23 families had clashing dates. No repeated catalogue rows were found. Among pairs assessed for ordering, 84.89% of BH pairs did not overlap, and 75.93% were well separated. See [coverage by author, language and text length](evidence/date-coverage.csv) and [concentrations of common intervals](evidence/date-heaps.csv). These are aggregate estimates from the catalogue, not independent manuscript attestations.

The original run classified BH00018 relative to BH00085 as undated; the normalized run returned overlap, and the firm-date run again returned undated. None places the explanation demonstrably after the question. The unread fractions for both normalized runs exactly match the parser's predictions. Firm excludes approximate dates so its denominator is smaller.

## Reproduction

Use the pinned input procedure in [READING.md](../../READING.md). From this directory run the following with new output directories. The date parser writes the two locally prepared input variants; do not distribute those derived catalogues.

```sh
python3 -B response.py RAW OUT_ORIGINAL
python3 -B check.py RAW OUT_INDEPENDENT
python3 -B dates.py RAW OUT_DATES
python3 -B response.py OUT_DATES/published OUT_NORMALIZED
python3 -B response.py OUT_DATES/published_firm OUT_FIRM
```

The original and normalized response runs are exploratory because the original script reads every split. These archived results retain only counts, classifications and input hashes plus aggregate date coverage; no derived input catalogues, passage lists, or masked coordinates are copied. The date correction resolves a technical gate. The design still requires comparable titled questions, controls, and explanations on both sides of a question and supplies no denominator for an effect when these are absent.
