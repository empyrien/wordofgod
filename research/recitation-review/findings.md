# Recitation-command boundaries: development-only check

The ideas in [review.md](review.md) were generated before the corpus run. On December 25, 2026 the local execution of [compare.py](compare.py) returned no clear development commands to read again. Consequently there is no estimate of whether the command identifies a passage's start or stop.

## Development results

All self-checks passed. The script accounted for 8,260,110 normalized tokens and 23,220 records, with no unknown word IDs and all 772 requested written paragraphs aligned. Its lexical classification found five potential repeat-command locations across the collection, one from the Báb and four from Bahá’u’lláh, including the known example and the protected part. No protected coordinates are given here. One doubtful distant development marker was found, and six possible omitted commands were flagged (two marker cases and four polite Persian cases).

| Development edge-marker comparison | Families | Opening within 6 words | Closing within 100 words |
|---|---:|---:|---:|
| Again | 0 | 0 | 0 |
| Counted reading | 2 | 1 | 0 |
| Plain reading | 130 | 12 | 9 |
| Other | 976 | 62 | 61 |

All four opening/closing p-values are undefined because there are zero clear repeat-command families in development. There were also zero qualifying development commands in the exact-reuse boundary comparison. The local shortlist coverage estimate is based on one command, with a median share of 89.50% of preceding text covered by position alone. It therefore illustrates a design vulnerability rather than giving a general rate.

The known BH00653 ¶11 example contains one clear repeat cue, and five exact runs of eight or more normalized words are shared with the BH00223 family. The longest is 83 words. This is the motivating case and lies outside the development test. Exact overlap locates existing material but cannot demonstrate the intended stopping point. The comparison also does not establish whether the command itself helps the reader locate the boundary.

## Reproduction and limitations

Use the pinned collection from [READING.md](../../READING.md), with the original record and form files. From this directory run:

```sh
python3 -B compare.py RAW OUT
```

The script writes to OUT/compare-dev. See the [development summary](evidence/development-summary.json), which omits the full source paragraph but preserves all aggregate counts. The script scores only development (splits 0–2) and the known example after a command. Its holdout after-command text remains closed. Reader adjudication, title lookup and prediction of an interval with both edges remain untested.
