# Refrains, positions and word values

17 December 2026 · [Overview](refrain.md) · [Readings protocol](../../READING.md) · [Image sources and checksums](refrain-sources.json)

## Two ways to select a word

The [plan](refrain-plan.md) was committed at [ed77fda](https://github.com/empyrien/wordofgod/commit/ed77fda286e8dc36ca13e743b7ce30956bf7c8d7) before extraction. The collection has prior exposure. The [sermon](crossing.md) inspired this design and was isolated. We had checked the capacity of alternative structural definitions. The arithmetic is a conjecture of this project.

BH, BB and AB identify records attributed in the inventory to Bahá’u’lláh, the Báb and ‘Abdu’l-Bahá respectively. The main comparison uses one representative per known text family, combining Arabic, Persian and mixed texts. Positions count from one within each record after joining normalized paragraphs and attaching a standalone و to the following word. The same [alphabet](../equal-names/partners.py) applies throughout, with high hamza worth one. We skipped whole records containing an unmapped word in the position test. In the later word-pair tests we skipped just the affected frames. See the selection files for exclusions.

Choose the two-word refrain giving the greatest number of qualifying intervals, resolving ties by its earliest appearance. Keep the interiors of intervals of at least three words between successive occurrences. Require at least four intervals. A word has a structural mark if the same neighbors surround a different word somewhere in the work. Its numerical mark requires an equal remainder modulo 19 for the sums on either side within its interval. The candidate contributes nothing to its own equation. The marks use different information, but language can correlate them.

For each interval, the baseline overlap is the product of the mark counts divided by the number of interior positions. Compare the sum of observed minus baseline to the same statistic for 999 random letter keys. The empirical upper tail includes ties and the observed key. Both BH sets had to reach .05.

| Set and trials | Works | Intervals | Structural marks | Joint marks | Baseline | Tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [BH first](refrain-first-keys.json) | 633 | 5,197 | 44,470 | 2,359 | 2,342.71 | .358 |
| [BH reserve](refrain-reserve-keys.json) | 572 | 4,720 | 42,346 | 2,185 | 2,218.93 | .796 |
| [BH00181](refrain-sermon-keys.json) | 1 | 25 | 33 | 0 | 1.18 | .832 |
| [BB](refrain-BB-keys.json) | 396 | 12,643 | 312,013 | 16,222 | 16,280.46 | .742 |
| [AB](refrain-AB-keys.json) | 447 | 3,114 | 16,991 | 895 | 904.31 | .642 |

The [sermon](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=22&lang=original) picked الا ان. The first 23 bodies are four words each between positions 1,401 and 1,536. The next two bodies span 1,539–1,891 and 1,894–1,955. They remained in the test. No earlier peacock sequence reappeared.

## The open reading

Take the last four joint selections before the planned midpoint and the first four afterwards. No word may be supplied, moved or dropped to bridge the break. The [first](refrain-first-sample.json) and [reserve](refrain-reserve-sample.json) sets yielded 50 and 53 eligible works. A fixed hash selected 12 from each. The rest are recorded, ungraded. The midpoint follows the count of intervals, so the two halves may span very different numbers of source words.

Six separate AI sessions received three masked sheets, two readers for each, with 32 items per sheet. No information about treatment, expected words or subject was given. Each extracted version went to a different pair of readers. A prose control could occur on the same sheet as a selection from its source. Two judgments from the same model family have correlated limitations and cannot replace human review. [Positions, overlap and sheet hashes](refrain-packets.json) · [All votes and glosses](refrain-votes.json) · [Mechanical tally](refrain-grade.json)

| Treatment | First, out of 12 | Reserve, out of 12 | Longest common span |
| --- | ---: | ---: | ---: |
| Structure and arithmetic | 0 | 0 | 4 |
| Same words reordered within halves | 0 | 0 | 5 |
| Structure alone | 0 | 0 | 5 |
| Eight consecutive source words from the first selected position | 4 | 7 | 8 |

This table tests shared span bounds only. The readers needed to accept at least three consecutive words on both sides of the join. No extraction reached the subsequent check for agreement in meaning. All 24 original selections had zero adjacent source pairs. All structural controls contained zero joint marks. The longest jointly accepted fragment among the joint selections, [BH00013](https://portlandiator.github.io/PI_browser/?id=BH00013&lang=original), item 5cfdcc44, covered positions 5–8 only. Both readers identified an unfinished Persian clause. Nothing connected it to position 4.

Only 11 of 24 ordinary controls cleared the required break, below the precommitted floor of 12. Seventeen had a common span of at least six anywhere. Counting those would change the rule. The result is inconclusive about sensitivity. The arithmetic showed no reproducible excess independently of this limitation.

## One exact balance

The [witness and search plan](refrain-gift-plan.md) followed inspection of the single BH equality. Across the two sets all 86,816 structural positions had different letter counts on the two sides, and 86,571 had different word counts. Random keys produced at least one exact equality in 257 of 999 trials (.258), or 237 (.238) when unequal lengths were also required. There were three BB examples and one AB example. [Every equality, 33 matching expressions and trial scores](refrain-exact.json)

In [BH00154](https://portlandiator.github.io/PI_browser/?id=BH00154&paragraph=12&lang=original) the interval runs from 1,121 to 1,127 across paragraphs 12 and 13, omitting word 1,125 from the sums. The later substitution at 2,086 in paragraph 23 has sides 76,880 and 11,654 in the interval 1,837–2,118. Of the BH representatives only this one has two examples of الكبري followed by one word followed by العظمي. Including و in the second changing noun gives 131 and 259, which also fail to double. No other BH representative or BB representative contains both exact first nouns. Four AB representatives contain both, without a matching frame.

### Witnesses and the size of the differences

The [translator’s introduction](https://adibmasumian.com/translations/bahaullah-prayer-first-day-of-fast/) identifies the prayer and addresses transcription. These are readings from scans, subject to correction by a specialist. We do not count a faint letter as exact support. A second copy of the same prayer supplies spelling evidence only.

* [INBA 38 p. 294](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=296), opening lines, supports the wording. The seat in the next word appears compatible with the inventory, with insufficient clarity to certify every mark. [Page 299](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=301) has the later parallel. The second term is faint.
* [INBA 49 pp. 159–160](https://www.datocms-assets.com/74307/1659043036-inba_v049.pdf#page=161), last and first lines. The demonstrative on p. 159 looks like هذا (706) in place of هذه (710). Compare the clearer هذه on p. 160. Two additional AI inspections did not yield a secure agreement. Taken alone the apparent difference gives **1,168** on the left. [Page 167](https://www.datocms-assets.com/74307/1659043036-inba_v049.pdf#page=169) supports the later المصيبة.
* [INBA 48 p. 8](https://www.datocms-assets.com/74307/1659043208-inba_v048.pdf#page=10) and [INBA 92 p. 266](https://www.datocms-assets.com/74307/1659040813-inba_v092-dark.pdf#page=132) support the expression. Marks relevant to the exact count remain uncertain.
* [Nafaḥát-i-Faḍl 5 p. 16](https://reference.bahai.org/fa/t/c/NF5/images/16.gif) appears to read اسألك, worth 112 under our rule, against اسئلك at 121. The right side falls to **1,163**. [Page 22](https://reference.bahai.org/fa/t/c/NF5/images/22.gif) supports the second set of nouns.

Giving the medial hamza a value of one regardless of its seat also reduces the inventory right side by nine. Counting final maqṣūra as one throughout these words lowers both adjectives by nine and the preposition على by another nine on the left, producing 1,154 and 1,163. These isolate spelling effects. None gets credit for restoring a score.

## Doubling elsewhere

The [original doubling plan](refrain-double-plan.md) excluded the entire family of BH00154 and the literal motivating pair. A close comparison kept the first, third and fifth words fixed, with two changing words beginning ال and وال. A broad comparison kept only the three-word frame. Comparisons require nonoverlap and use each unordered first-slot pair once per work, with the earliest eligible later start and then earliest earlier start. The planned direction was later equals twice earlier.

| Collection | Close pairs and hits | Broad comparisons | Works | Forward works | Mean under 999 keys | Upper tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BH | 2 and 0 | 9,916 | 1,990 | 3 | 3.39 | .408 |
| BB | 4 and 0 | 65,697 | 382 | 25 | 9.87 | .011 |
| AB | 1 and 0 | 4,523 | 351 | 2 | 0.90 | .158 |

[Results](refrain-double.json) · [All source pairs](refrain-double-ledger.json.gz). All three close comparisons have p = 1 and little coverage. The BB tail becomes .066 under a simple six-comparison Bonferroni adjustment.

The [direction check](refrain-direction-plan.md) found 25 BB works forward and 18 reverse, with 11 in both. The exact one-sided tail for 14 forward-only against 7 reverse-only works was .0946. Keeping ا and ل fixed and shuffling letter values only within magnitude classes gave .0378 for forward counts but .142 for the forward minus reverse difference. The 115 distinct unordered BB pairs with a doubling exceeded the mean 76.2 (.0184). [All authors and directions](refrain-direction.json)

The [vocabulary comparison](refrain-vocabulary-plan.md) held the actual key fixed. It shuffled the words occupying the observed pairs within each work, matching word length and bands of number of partners. There were 1,999 trials per comparison. BB then averaged 129.16 distinct doublings against 115 observed, and 22.65 forward works against 25 (.2435). BH averaged 9.16 distinct pairs against three and AB averaged 6.44 against seven. The BH deficit stood out after inspection, with zero trials at three or fewer. The registered direction was excess. Only one of the four actual BH doubling instances had a movable endpoint in this comparison. The procedure does not preserve grammar, meaning or editorial conventions. [All vocabulary results](refrain-vocab.json)

### A factor seen after inspection

The [three pairs](refrain.md) occur at BH00816 words 22 and 32, BH02675 words 119 and 229, BH00722 words 357 and 535, and BH00063 words 2,937 and 3,152. The last two share a lexical pair. The neighboring words are respectively في / ما, اكثر / نداء and لهو / الحكيم. A normalized spelling can conflate distinct senses.

* BH00816 is an inventory reading. British Library Or 15693.061 has not been inspected here. Treating the prefix as a grammatical article would remove the Tablets example.
* [INBA 34 p. 190](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=98) and [no. 345 pp. 652–653](https://bahai-library.com/bahailib/567.pdf#page=691) support the two contexts for lands and cities. The latter PDF bears the volume heading جلد سوم. The inventory’s other link to [volume 1 p. 54](https://reference.bahai.org/fa/t/b/Q1/q1-59.html) opens a different passage. The spelling المدائن gives the same result as the inventory المداين with ئ counted as ten. Counting it as one instead would make the former 127.
* [The Reference Library text](https://www.bahai.org/r/946819973) preserves العادل and الآمر. The latter becomes الامر in the normalized data. Counting the madda as two alifs removes the equality. BH00063 ¶47 includes an apparent quotation boundary. We count the same pair only once.

After noticing the common divisor and link we [fixed a descriptive check and a new test](refrain-seventeen-plan.md). Among keys with exactly three doubling pairs, 15 of 8,274 unrestricted keys and 3 of 4,105 restricted keys also had a link and a common divisor at least 17. Allowing **any** three doublings to qualify gives 928 of 49,999 and 2,274 of 49,999 respectively. These are different questions. Neither measures how often the whole investigation would notice something interesting. Divisibility of a doubled value follows automatically from that of its smaller partner.

The first transfer excluded all prior broad pairs and moved both matching words out one position. The only new doubling, الله and الاسم, occurred in BH00006 and BH00545 with opposite orders. No multiple of 17 qualified, p = 1. In 8,186 of 9,999 restricted trials the target also occurred zero times. [Counts and locations](refrain-factor.json) · [New pairs](refrain-factor-new.json.gz)

The [unchanged-neighbor check](refrain-editions-plan.md) used 876 Reference Library texts and 244 other inventory records from related families. The official collection reproduced the BH00722 pair at exactly the same indices. Removing both earlier pair sets left 543 different pairs in 618 comparisons, with zero doublings. Zero targets also occurred in 9,591 of 9,999 restricted trials, p = 1. Both tests were sparse and neither established transfer. Additional records and editions can overlap in content.

Ten [OpenITI books](prayer-sources.json) provided 38,772 distinct pairs and 62 doublings, one divisible by 17. In IT08 at 15,843 and 34,144 the frame is ثنا … عن. In IT09 at 1,501 and 48,053 it is عن … عن. Both change from الأعمش (442) to المسعودي (221). This is one shared pair. The books differ in genre, length and edition from the BH sample. The example shows a single qualifying doubling elsewhere, without reproducing the triple. [All editions and controls](refrain-editions.json) · [Positions](refrain-editions-ledger.json.gz)

## Reproduce

Use the [pinned collection](intact-reproduce.md) and Python 3.9.6, NumPy 1.26.4 and SciPy 1.13.1 with assertions enabled. Run from this directory. The optional helper fetches the [comparison files](reading_inputs.py) into a private directory. Only the ten comparison books and texts/brl.xhtml are needed in addition to the staged TSVs.

~~~sh
out=$(mktemp -d)
python3 stage.py "$collection" "$out/original.tsv"
python3 commentary.py "$collection" "$out/commentary.tsv"
python3 reading_inputs.py "$out" --download
python3 refrain_verify.py "$out/original.tsv" "$out/commentary.tsv" "$out"
python3 refrain_read.py "$out/original.tsv" . "$out/masked"
python3 refrain_read.py "$out/original.tsv" . "$out" --show > "$out/unmasked.tsv"
~~~

The [verifier](refrain_verify.py) regenerates 29 files in a temporary directory, compares uncompressed contents and checks both BH pair sets by a separate direct enumeration. The frozen judgments are inputs. The checks do not recreate the original readers or adjudicate manuscript images. Each compressed position file contains the record, length, midpoint and intervals. Each interval gives its inclusive endpoints, structural and numerical positions, and literal equality count. Intersect the position lists and keep source order. The packet builder can recreate the three anonymous sheets. Withhold the unmasked file and this report from new readers.
