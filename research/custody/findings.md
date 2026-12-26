# The earlier custody instruction mentioned in BH00383

The December 25, 2026 execution of [earlier.py](earlier.py) followed the proposals in [custody.md](custody.md). It returned `undated_candidates_to_read`. The dates do not establish which letter came first. No candidate has been identified as the intended instruction.

## Corpus result

All self-checks passed, and the five expected catalogue counts matched the actual inventory (11,907 BH rows; 9,210 with recipients, 10,318 with manuscript references, 8,788 with dates and 379 with titles). The target BH00383 is undated, and the catalogue recipient is Haydar Qabl-i-Ali et al. The relevant sentence was located at ¶6, words 91–98, with the automated reading identifying a plural object and earlier correspondence. There were no qualifying custody instructions elsewhere in the target.

| Candidate level | Places | Distinct wording fingerprints |
|---|---:|---:|
| A, same recipient absolutely earlier | 0 | 0 |
| B, same recipient undated or order uncertain | 2 | 2 |
| C, recipient uncertain | 0 | 0 |
| D, no recipient recorded | 11 | 11 |
| X, same recipient later | 0 | 0 |

The target has eight records to the same catalogue recipient classified as undated relative to it. That lack of ordering means an empty Level A is expected even if an earlier text survives. The two Level B places merit consideration but cannot establish which came first. An initial reading found instructions to keep a Tablet in both passages. Each has a personal address. Neither identifies the pair in ¶6. The project lead has seen both locations, so that reading is exploratory. Independent review remains open and the masked packet is kept separately.

| Comparison | Denominator | Result |
|---|---:|---|
| Similar recipients by surviving word count | 41 other recipients | 9 received a detected custody instruction (21.95%) |
| Other tablets with a custody back-reference | 4 tablets | 0 with detected earlier instruction; 2 later; one place without recipient or date; too few |
| ‘Abdu’l-Bahá | 14 families | 16 instruction places, 0.76/100k words |
| Báb | 9 families | 11 instruction places, 0.67/100k words |
| Bahá’u’lláh | 79 families | 88 instruction places, 1.95/100k words |

The [aggregate result](evidence/custody-summary.json) preserves the classifications and totals. Recipient spelling, date estimates, cue proximity and distinction between keeping and memorizing require source reading. Finding a parallel elsewhere is insufficient to identify a particular previous address, since similar-recipient custody instructions are present in this collection.

## Reproduction

Use the pinned catalogue and prepared record/form files described in [READING.md](../../READING.md). From this directory run:

```sh
python3 -B earlier.py RAW OUT
```

Keep the original reading packet and unblinded candidate lists locally. The archived JSON omits each candidate level's coordinate list. This preserves the result without opening any pending reader judgments. The outcome remains an unresolved source question.
