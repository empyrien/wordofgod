# Do the words that differ form a second line?

**Undecided.** Claude Code wrote a test that could recover an unfamiliar sentence. It did not need a list of possible answers. Two texts had to agree closely enough to mark each other's gaps. We read just the words in the gaps, separately for each version. The fixed rule found only **one** pair crossing from the Báb to Bahá’u’lláh, and its three words vary across copies.

## Where the rule led

Here is that pair, in order. Each row is a different reading of the passage about the two mirrors. Only the three places selected by the program are shown. The headings are glosses. Read the complete passage in each source before interpreting the words.

| Source | Attainment or rising | Wombs | Is reflected |
|---|---|---|---|
| [Báb, *Panj Sha’n*, printed p. 280](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj283.jpg), lines 2–3 | بلوغ | أرحام | تستعكس |
| [Princeton, Islamic MSS New Series 3, f. 105r](https://iiif-cloud.princeton.edu/iiif/2/47%2F68%2Fa9%2F4768a934c916430381367adf2d4a56e0%2Fintermediate_file/full/full/0/default.jpg), left, lines 14–17 | بلوغ | أرحام | تستعكس |
| [Attributed to Bahá’u’lláh, printed extract p. 210](https://bahai-library.com/bahailib/326.pdf#page=218) | طلوع | الأرحام | يستعكس |
| [Zaynu’l-Muqarrabín, cited in *Ẓuhúr al-Ḥaqq* VI, p. 210](https://www.h-net.org/~bahai/arabic/vol3/tzh6/6tzh0210.jpg) | بلوغ | الأرحام | يستعكس |

In the last row the first word agrees with the first two copies, the other two with the extract. **Which words would we keep if the comparison began with this copy?** The three positions would no longer qualify as a set. There are other differences outside this short alignment. For example, the first verb in the printed Báb passage looks like أجبناك, “We answered you”, though the inventory has احببناك. The extract is preserved here through Miṣbáḥ’s *Daftar-i Maʿání* in Vahid Rafati’s *Yádnáma-yi Miṣbáḥ-i Munír*. We cannot assign the changes to Bahá’u’lláh personally from this source. See [BB00005 ¶933](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=933&lang=original), [BH01771 ¶4](https://portlandiator.github.io/PI_browser/?id=BH01771&paragraph=4&lang=original), [earlier collation](../nineteen-rivers/two-times.md) and [the two mirrors](../twenty-eight-relations/mirrors.md).

The source name also matters. The last witness says **کتاب اسماء … در اسم جمیل** and immediately gives **بسم الله الاجمل الاجمل**. The passage survives in the fourth mode of the [eighth surviving pentad of *Panj Sha’n*](https://faculty.ucmerced.edu/slambden2/03-THE%20BAB/03A-The%20Bab/Kitab-i%20panj%20sha%60n.htm). The [1892 index printed by Browne, p. 657](https://bahai-library.com/pdf/b/browne_catalogue_manuscripts_two.pdf#page=22) puts **Jamál** ninth in the first unity of the *Book of Names*, but that unity is absent from the manuscript he describes. [Modern coverage chart](https://oceanoflights.org/table/bab-kitabi-asma-01-ar/). A shared reference to Beauty does not establish a second location for this passage.

## How much language was available?

[Claude Code session 674](data/changes-readers.csv) supplied the [complete program](claude_changes.py). We checked the program on its artificial examples before committing the [decision rule](changes-plan.md) at [6d6f7d51](https://github.com/empyrien/wordofgod/commit/6d6f7d51f30226f1ebad283f678f368bb7ff3f59). The [runner](changes.py) prepares the data, checks the code fingerprint and repeats the search with an exact index and a different spelling policy.

1. For each family keep the longest record. This gave **5,963,651 words in 12,034 representatives** from 12,312 records. Find stretches sharing five consecutive words seen nowhere else. Expand while staying in step and allowing isolated substitutions with two matching words on either side.
2. Of 113 stretches with at least three differences, drop 23 likely copies, five overlaps and 31 dominated by repeated frames. Of the remaining **54**, 36 were between Báb records, 17 between Bahá’u’lláh records and one crossed the panels. Thirty-nine yielded three words per side. The maximum was seven.
3. For each allowed step in a reading, look for the two selected words next to each other in at least two other works in the same direction only. Count +1 for forward, −1 for reverse. Use only steps with evidence stronger in this precise sense in one direction. Compare with the shared words one and two positions away, then with ordinary consecutive words of the same length.

| Selection | Forward | Reverse | Balance per informative step |
|---|---:|---:|---:|
| Nearby shared words | 74 | 61 | 0.096 |
| Differing words | 13 | 7 | 0.300 |
| Consecutive words | 130 | 3 | 0.955 |

Forty of 54 comparisons contributed **no informative step** from the divergent words. Neither did the cross-panel comparison above. On a scale where the nearby rate is 0 and ordinary prose is 1, the differing words scored **0.237**, with estimated standard error **0.236**. The cutoff was at least 0.25 and over three standard errors above zero. Even dropping the longest example left the outcome undecided. The data also fail to exclude a signal of the proposed size. The plan therefore stops before the blind second reading.

## Checks that matter

* **Did a short numerical index lose matches?** An exact packed index gave the same passages and counts. The same code correctly distinguished planted lines (0.591) from shuffled ones (−0.061) in 200 artificial comparisons each. Those tests use far more informative steps.
* **Are the 54 independent?** The 74 families form just **27** connected sets if a reused work links two pairs. That is below the minimum of 30. Even separate sets can cite one source.
* **What about exact inventory spelling?** Omitting the program’s extra spelling folds changes the set itself. It gives 71 comparisons, including three crossing the panels, and a score of **0.465 ± 0.196** (one standard error), still undecided. One sensitivity check **does** cross the threshold. Group the data by connections and remove the group with most divergent sites. This removes seven comparisons with three informative steps, two of them reversed. The remaining 33 groups score **0.638 ± 0.173**. With the group restored the error is 0.215 and the decision is again inconclusive. There are no grounds for discarding that group. We kept the original result. The spelling check led to a [separate investigation of the cup of water](cup-plan.md).
* **Did the longest example match corresponding places?** No. The prayers of negation and affirmation follow one another in Cambridge F.14. Each enumerates the letters. The algorithm placed [¶¶27–29 of BB00141](https://portlandiator.github.io/PI_browser/?id=BB00141&paragraph=27&lang=original) over [¶¶24–26 of BB00144](https://portlandiator.github.io/PI_browser/?id=BB00144&paragraph=24&lang=original), **three letters apart**. Repeated grammar let it compare unlike petitions. The inventory even prints صاد in a position where the attribute starts with ض. [Browne, pp. 457–458](https://bahai-library.com/pdf/b/browne_catalogue_manuscripts_one.pdf#page=26) · [Earlier treatment of alphabetic prayers](../second-alphabet/README.md).

[All exclusions by reason](data/changes-coverage.csv) · [scores](data/changes-scores.csv) · [all retained places](data/changes-sites.csv) · [ordered word positions and fingerprints](data/changes-positions.csv). The two arms are separate textual versions. Neither constitutes a new quotation.

## Check the result

Use Python 3.12 with the [prepared inventory](README.md#replay) in `RAW`. The output directory includes private excerpts for checking against the sources. Keep these local.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/changes.py" "$RAW" "$O" "$O/private"
for f in coverage scores sites positions
do
    cmp "$D/data/changes-$f.csv" "$O/changes-$f.csv"
done
```
