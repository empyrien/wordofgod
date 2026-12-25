# Can we read alternate clauses as a continuous text?

**Too little material.** Claude Code proposed finding a pair of alternating two-word phrases, keeping one side intact and testing whether its sixth clause follows its first five. The [plan](plan.md) requires at least 24 works. Nine passed the structural screen and four remained after checking for shared wording. None was by Bahá’u’lláh. We did not run the choice test. The “5 correct” in the program output for four passages means even a perfect result would miss the one-sided threshold.

The [complete inventory](eligible.csv) is useful for a different reason. Among 18,228 catalogue records searched, the longest chain had **360 intervals**. There was no filter for 19 or 361. Its two markers were **قل الله** and **من احد**. Both appear 361 times. Why the difference of one?

```text
Start 1      Start 2                       Start 361
   |— gap 1 —|— gap 2 — … — gap 359 —|— gap 360 —|
```

The code measures the distance from one “Say, God…” to the next, with a second formula appearing once between. There are only 360 such intervals. [The first start](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=47&lang=original) is word 2 of paragraph 47, and the last is word 5 of [paragraph 425](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=425&lang=original). The last marker still has a partner. The work is the **already known** [Summary of the Kitáb-i-Asmá’](../alignments/title-copies.md#the-361-places). This checks that the procedure retrieves a real numbered arrangement. The selection shares a sequence of at least 12 words with BB00005, so the program excluded it.

Three more matches are the [green, white and yellow prayers](../paired-petitions/README.md). The first selected passage from each of white and yellow shares at least twelve words with green. That tells us how similar their frames can be, without deciding whether the prayers are copies of each other. Green also supplies 26 of the Báb’s 52 repeated joins in a [separate study of petitions](../open-petition/reserved/positions.csv). Those are 26 readings from one highly repetitive work. That distinction matters if we try to generalize a finding across authors.

The three other retained works are BB00002, BB00015 and BB00004. The lengths reflect alternating phrases, not necessarily divisions marked by the author. In particular, 19 intervals between **السموات و** and **قل و** in a long work do not identify 19 numbered verses. Only a subset of seven intervals in each chain had to meet the variation criterion.

## Reproduce

Use the original-language files from [the preparation script](../number-readings/prepare.py) at the [pinned checksums](../number-readings/prepared.json). Run from this directory with a fresh output folder.

```sh
python3 -B study.py "$RAW" "$OUT"
cmp summary.json "$OUT/summary.json"
cmp coordinates.csv "$OUT/coordinates.csv"
python3 -B context.py "$RAW" > "$OUT/eligible.csv"
cmp eligible.csv "$OUT/eligible.csv"
```

The [additional script](context.py) records the boundaries of the *entire* alternating chain and the formulas, start of the seven-round sample and earlier overlaps. The [original results](summary.json) concern the selected samples. The exclusion list names twelve records. One, BH00018, is a secondary record. Eleven main records were excluded by name. The study searched none of the 4,703 remaining records in split 4.
