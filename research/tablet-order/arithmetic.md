# Equal values in Persian and Arabic invocations

Some invocations differ by a single word while preserving their abjad total. Abjad assigns a number to each letter, and the value of a word is the sum of its written letters. The clearest Persian example occurs in four different formulas. An Arabic example occurs in two epistles of the Báb. Each equality works in either direction. The tests below asked whether further features of the texts could supply an order and whether reading in that order yielded a sustained passage.

## Two Persian headings worth 1,216

The final words in **بنام خداوند توانا** and **بنام خداوند بیهمتا**, “In the name of God, the Powerful” and “In the name of God, the Peerless,” both give 458. The printed collection *Áthár-i-Qalam-i-A‘lá* has the two headings at nos. 70 and 374, on printed pp. 93 and 702. Further instances appear in BH08143 and BH08124. The latter also appears in the Bahá’í Reference Library. [AQA no. 70](https://bahai-library.com/bahailib/567.pdf#page=132) · [AQA no. 374](https://bahai-library.com/bahailib/567.pdf#page=741) · [BH08143, INBA 41 p. 146](https://www.datocms-assets.com/74307/1659043431-inba_v041.pdf#page=148) · [BH08124, INBA 57 p. 88](https://www.datocms-assets.com/74307/1659042325-inba_v057.pdf#page=90) · [Reference Library](https://www.bahai.org/r/566007058)

| Written word | Addition in letter order | Value |
|---|---|---:|
| بنام | 2 + 50 + 1 + 40 | 93 |
| خداوند | 600 + 4 + 1 + 6 + 50 + 4 | 665 |
| توانا | 400 + 6 + 1 + 50 + 1 | 458 |
| بیهمتا | 2 + 10 + 5 + 40 + 400 + 1 | 458 |

Remove one **ت** and one **ا** from each epithet, the full set of letters the two written forms share. The remaining **وان** and **بیهم** each total 57, or 19 × 3. The equality of the remainders follows from the original equality. The complete headings each give 1,216, or 19 × 64. The unchanged word **خداوند** gives 665, or 19 × 35. Writing the opening as **به نام** adds five and gives 1,221. [Rule and spelling convention](nineteen-plan.md)

The 458 pair can also fill the last slot after **بنام دانای**, **بنام خداوند دانای** and **بنام یکتا خداوند**. The resulting totals are 617, 1,282 and 1,647 respectively. The witnesses for the 1,647 formula include BH06039 with **توانا** and BH10003 with **بیهمتا**. [BH06039, AQA no. 413](https://bahai-library.com/bahailib/567.pdf#page=879) · [BH10003, INBA 18 p. 220](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=111)

In the study of 1,081 eligible Persian openings representing 228 formulas, the 1,216 pair was the sole case in which both the complete heading and the positive remainder were divisible by 19. [Frame counts](frames.json) · [All one-word substitutions and totals](nineteen.json)

We chose the divisibility test after seeing the pair. Across 99,999 restricted rearrangements of abjad letter values, 319 gave at least one qualifying pair in the full Persian opening set, giving a simulation tail probability of 0.00320 with the standard add-one correction. Allowing wider rearrangement within the units, tens and hundreds bands gave 0.00314. When the test allowed any common divisor of at least 19, the restricted comparison gave 0.04988. These comparisons measure the rarity of the selected feature under those rearrangements. They do not account for all the choices that led to examining this pair and this decomposition. The same condition yielded zero matches in the Arabic transfer sets from Bahá’u’lláh, the Báb and ‘Abdu’l-Bahá. The Persian transfer sets contained zero eligible openings by the Báb and six by ‘Abdu’l-Bahá. [Comparison counts and exact conditional calculations](nineteen.json)

Among the 15 works headed **بنام خداوند توانا** or **بنام خداوند بیهمتا**, the first eligible Persian body paragraphs yielded eight title occurrences under a fixed rule. Three values tied in pairs, leaving two works with unique positions. The rule required six before reading. In a separate test across 219 headings with a variable slot, one formula furnished six works with distinct values. Taking the first word of the paragraph after each heading, in increasing order of those values, gave the row below. The two masked readers found fragments in different positions. Both found the same three-word fragment in the shuffled control. [Body test](nineteen.json) · [Six source positions](frames-records.json.gz) · [Full rows and blind judgments](persian-readings.json)

<div dir="rtl" lang="fa">اينمظلوم كتب پاك مكتوب انشاءالله يا</div>

## Two epistles with headings worth 469

In the series printed by Labíb, the Báb’s fifth epistle (BB00448) begins **بسم الله الاقدم العزيز** and the sixteenth (BB00339) begins **بسم الله المهيمن العزيز**. With the article, **الاقدم** gives 1 + 30 + 1 + 100 + 4 + 40 = 176 and **المهيمن** gives 1 + 30 + 40 + 5 + 10 + 40 + 50 = 176. Each complete heading totals 469. The pair is the sole one-word equal-value substitution among the first 18, first 19 or full series of 20, whether the comparison uses the complete invocations or their first four words. [Labíb no. 5](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=25) · [Labíb no. 16](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=39) · [Dawn-Breakers facsimiles](https://bahai-library.com/books/dawnbreakers/preface/illust.html) · [Epistle counts](epistles.json)

Neither four-word formula appears in the surveyed Bahá’u’lláh texts. The two epithets share the shorter pattern **الله … القديم**, with one word on each side, in three texts. The official text of BH00295 provides the instance with **المهيمن**. Of the twenty complete epistle invocations, only nos. 1, 6 and 15 appear verbatim in the Bahá’u’lláh corpus, each in multiple works. The epistle sequence therefore supplied no unique successive positions for a reading. [BH00295](https://www.bahai.org/r/642535435) · [Exact transfer and positions](epistles.json) · [Matching locations](epistles-records.json.gz)

## The broader Arabic test

Across 6,494 Arabic openings of Bahá’u’lláh, 15 distinct pairs of words could fill the same slot while preserving the total. The comparison across 99,999 rearrangements of letter values averaged about six pairs. The count includes **في** and **من** and five pairs at the single value 142. Collapsing anagrams among the definite terms gave 11 pairs, against 5.39 in the rearrangements. A follow-up kept the abjad table intact and reassigned definite words among roles matched by written length and grouped by the number of formulas they could occupy. The broad definite-word test gave 14 pairs against 8.15 expected, but 16 shared formulas against 16.04 expected. The three pair comparisons had Holm-adjusted probabilities from 0.128 to 0.181. A separate search for six consecutive titles with the same numerical signature in two works, including a literal anchor and two distinct non-anagram substitutions at different values, yielded zero eligible alignments. [Opening comparisons](nineteen.json) · [Word reassignment tests](slots.json) · [Ordered title tests](aligned.json) · [Test plan](epistle-plan.md)

The invocations establish exact relationships between spellings and totals. The continuation and transfer tests provide no reproducible direction through the Tablets and no sustained Arabic or Persian reading from these equalities. [Other ordering and reading results](README.md)
