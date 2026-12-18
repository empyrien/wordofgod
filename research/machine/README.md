# When does a letter count twice?

**Across Tablets.** [Do repeated names identify the next work?](../tablet-order/README.md) A test of the Báb’s ordering rule and alternative readings in Arabic and Persian.

17 December 2026 · [Fixed plan](https://github.com/empyrien/wordofgod/blob/f003630c4bcb8808b3c303fcf51224f2e8f38a20/research/machine/plan.md) · [Supplementary checks](checks-plan.md) · [Measurements](screen.json) · [Source audit](audit.json)

**Reassembling the nineteen figures.** [Covering every figure number](inverse.md) leaves two best orders. The opening name distinguishes them. The reverse calculation explains why the stated limit matters.

**Taking stock.** [How one repeated name connects three figures](stock.md). The shifts of −4 and +20 can be reconstructed from the placements of identical names. A separate test of seven word distances yielded no connected reading.

**Follow-up on the counting rule.** [When does “all things” become nineteen?](switches.md) The tradition quoted in BB00045 ¶21 does say “without repetition.” I missed that wording in the first report. The worked example uses four different letters, so it leaves open whether to omit repeated groups or repeated letters. The new study separates the two and checks the proposed switches in Bahá’u’lláh’s Writings.

The Báb gives readers instructions that change what counts as a number. A particularly revealing one asks the reader to disregard repeated letters. In a pair of Qur’ánic openings cited together by Bahá’u’lláh, this changes the contribution of the second from **271 to 200**. The two together then give **361**. This is a proposed reading of a known tradition. The source does not explicitly apply the instruction there.

A separate test asked whether memory can select additional Arabic or Persian prose. It produced one intelligible but incomplete fragment in a masked sample. It did not continue across a restart. The historical grouping showed no reliable advantage over other groupings.

## A small grammar grounded in examples

We can model the operations below. Choosing which instruction applies requires context. The sources do not give a general-purpose program for reading an arbitrary Tablet.

| Operation | Information to retain | Check on the reading |
| --- | --- | --- |
| Read a named letter | Whether the reference is to a letter or to its spelled name | In [Persian Bayán VIII.14](../value-pointers/README.md), ذ contributes 700 to a recitation count. The three letters of ذال would give 731. |
| Set the word boundary | Whether the article is included | [VII.10](../value-pointers/README.md) distinguishes مستغاث, 2,001, from المستغاث, 2,032. In another example [BB00005 ¶1421](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1421&lang=original) specifies including ال in المتكبر. The article adds 31 in each example. |
| Measure against a multiple | A reference size and the excess or shortfall | In VII.10 the reference is اللهم, 106. At 19 copies the two names above fall 13 short and run 18 over. Automatically discarding the sign would lose the distinction. |
| Move up a decimal place | Current digit and place | [BB00016 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=12&lang=original) and [BB00247 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=7&lang=original) give the succession of units, tens, hundreds and thousands. For digit one, lookup gives ا → ي → ق → غ in reading order, worth 1, 10, 100 and 1,000. |
| Form permitted sums | Active places, row digit and upper bound | The [Tablet of Letters](https://oceanoflights.org/bab-japa-11-16-fa/) supplies nine rows. Ascending nonempty subsets of those four places scaled by the digit, capped at 2,041, give the [75 transcribed entries](../fourteen/cube.md). The four-bit counter is a modern representation. |
| Count first appearances | A set of letters seen since the start of this particular calculation | [BB00005 ¶1530](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1530&lang=original) and the [Tablet of Letters](https://oceanoflights.org/bab-japa-11-16-fa/) connect the unrepeated disconnected letters with المتكبر. The fourteen give 693, the same as this seven-letter name. |

Two checks in Bahá’u’lláh’s Writings were known before this study. In [BH00020 ¶46](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=46&lang=original), [the commentary](https://oceanoflights.org/bahaullah-st-145-ar/) actually names the four letters. The ordered cue search for alif, tens and hundreds found that one passage among all 11,414 BH family representatives, including the prefix variant. This checks the lookup but gives **no second instance** under that wording. In [BH00132 ¶¶27–31](../constraints/commentary.md) Bahá’u’lláh explains the eleven lines and the shortfall of 11 between nineteen copies of 108 and المستغيث. Checking the row digit totals with the two given starting values gives 662, or متكبر before the article. [Calculated rows and cue locations](grammar.json)

## A result worth checking against other witnesses

The [Báb’s commentary, BB00045 ¶34](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=34&lang=original) lists seven groups. [INBA 98 p. 41, lines 2–3](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=43) shows the sequence. Below, a zero means that the machine has seen every letter of that group already.

| Qur’án sura | Opening | Ordinary value | New letters | Cumulative value without repeats |
| ---: | --- | ---: | --- | ---: |
| 2 | الم | 71 | ا ل م | 71 |
| 3 | الم | 71 | 0 | 71 |
| 7 | المص | 161 | ص | 161 |
| 10 | الر | 231 | ر | **361** |
| 11 | الر | 231 | 0 | 361 |
| 12 | الر | 231 | 0 | 361 |
| 13 | المر | 271 | 0 | 361 |

Three different questions give three answers.

* Count all seven opening groups in full and get **1,267**. This is the [previously discussed chronological calculation](https://hurqalya.ucmerced.edu/node/3351/). Its interpretation requires a starting date. The arithmetic alone supplies none.
* Count each distinct *group* once and get **734**.
* Count each distinct *letter* once and get **361**. The same happens with just المص and المر. Count the first group as 161. In the next group ا ل م are already in memory. Only ر adds 200. These five letters also occur in the seven groups, with no others.

The two groups appear in an older tradition cited in [Bahá’u’lláh’s Commentary, ¶31](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=31&lang=original), in [BH01252 ¶4](https://portlandiator.github.io/PI_browser/?id=BH01252&paragraph=4&lang=original) and twice in [BH00151 ¶32](https://portlandiator.github.io/PI_browser/?id=BH00151&paragraph=32&lang=original). The latter quotes [Shaykh Aḥmad](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-023-ar/) as [¶¶29–30](https://portlandiator.github.io/PI_browser/?id=BH00151&paragraph=29&lang=original) make clear. In [the online commentary](https://oceanoflights.org/bahaullah-st-145-ar/) the second expression is بالمرا, versus بالمر in the other two PI records. We resolve it to the sura heading [المر](https://quran.com/13/1), removing the prefixed preposition. Retaining an extra final alif leaves the distinct sum unchanged, while retaining the bāʾ makes it 363. These quotations transmit the same tradition.

### Why pay attention to 361?

The Báb associates 19 × 19 with [“all things” in the Bayán](https://hurqalya.ucmerced.edu/node/1121/) and the [Book of Names](https://hurqalya.ucmerced.edu/node/3681). The conventional spelling كل شيء gives 20 + 30 + 300 + 10 + 1 with standalone hamza worth one.

In [BB00045 ¶25](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=25&lang=original) the Báb discusses the tradition and counting up to part of the last opening. In [¶26](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=26&lang=original) He discusses different levels of meaning of the Qur’ánic letters. The line ومنها يحصى فيه كل شيء can be read approximately as “and among them, [a level] in which all things are enumerated.” See [INBA 98 p. 38, lines 2–6 and 14](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=40). The PI string here is كلشيي ء. Its extra yāʾ would make 371 with the space ignored. The conceptual reference is firmer than the numerical spelling in that transcription. Neither this sentence nor the earlier count says to remove repeats specifically from this pair. The similar suppression quoted in ¶23 from an earlier commentator concerns **spelled names and repeated groups**. It should not be used as the Báb’s instruction for this calculation.

In [BH00151 ¶33](https://portlandiator.github.io/PI_browser/?id=BH00151&paragraph=33&lang=original) Bahá’u’lláh uses كل شيء twice immediately after the quotation, speaking of divine knowledge and power. These are conventional expressions. In the full BH cache the two phrase patterns occur in 24 and 911 paragraphs. The Báb’s phrase about enumerating appears twice in BB, including [BB00007 ¶56](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=56&lang=original). The broader expression occurs in only one paragraph each of BB00045 and BH00151 under the stated [spelling search](state_checks.py). It does not occur within one paragraph of the other two BH citations or of the Báb’s seven-group list. These observations followed inspection of some contexts. Paragraph breaks are editorial.

**The number cannot tell us where to stop.** The same set is complete at sura 10 and holds through the marked openings of [14](https://quran.com/14/1) and [15](https://quran.com/15/1). The verse cited after the seven groups is [16:1](https://quran.com/16/1). Do not equate the end of the seven with the immediately preceding chapter. Among 91 unordered pairs of different opening forms, three give 361. They are المص with الر, المص with المر, and المر with ص. They collapse to one of 75 distinct unions. Counting all 406 sura pairs with repeated types gives seven. Seven of the 2,002 possible five-letter subsets of the fourteen give 361. The three consecutive الر also give 693 when repeats are **kept**. Switching conventions after seeing a total makes these observations exploratory.

We found prior discussions of 1,267, 361 and 693 separately. Targeted Arabic, Persian and English searches did not establish priority for this particular comparison. A valuable next witness would explicitly connect the repeat rule to this tradition, distinguish letter repetition from grouping and fix a stopping point. A further occurrence of the quotation alone cannot do that.

## Can memory pick words from running prose?

The [fixed program](plan.md) groups the fourteen letters by the leading digit of their abjad values. It waits for all letters in group one, prints the completing word, clears the set and moves to group two. Repeat through nine groups, twice. Within a group, numerical addition adds no information beyond set completion. The test of the numerical idea is whether the **grouping and order** outperform alternatives. There is no identified instruction in either author to print those words or restart.

Of 269 distinct fourteen-letter subsets worth 693, 122 cover all nine digits. Complete coverage alone is weak evidence. The mechanical rule yielded nine words in 6,649 and eighteen in 3,130 of **11,414** family representatives. For paired scoring 1,455 works of at least 512 words completed both cycles under all 399 programs. Both halves use a corpus previously explored in other studies.

| Split | Works | First sum | First peak | Continuation sum | Continuation peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| Even | 721 | 38 / 103 | 25 / 25 | 141 / 146 | 101 / 110 |
| Odd | 734 | 76 / 123 | 100 / 120 | 52 / 111 | 63 / 68 |

Each cell gives upper ranks out of 200 against different orders and different partitions respectively. First place would be best. The required rank was five or better in both comparisons for the same statistic in each split and on continuation. None met it. The original first cycles beat the word scramble in 904 of 1,455 cases but beat the rule accepting **any** letter from the active group in just 635. On continuation these counts were 886 and 583. Beating disordered prose is an inadequate control for reading in source order.

### What two readers could make of it

Two separate masked AI readings per sheet agreed on a span of at least six words in **1 of 12** machine readings, **0 of 12** rearrangements, **0 of 12** alternative orders and **11 of 12** intact controls. These are intersections of marked grammatical spans. One intact control has a material difference in gloss. The sample included eight high scorers and four selected by hash. The one candidate was a high scorer from the even half. This is a sensitivity check with related models. Independent scholarly adjudication remains outstanding.

[Tablet BH01037](https://portlandiator.github.io/PI_browser/?id=BH01037&paragraph=2&lang=original) · [printed item 506, pp. 1004–05](https://bahai-library.com/bahailib/567.pdf#page=1043)

> مقر ذكر الهي نمايد وبانچه سبب ارتفاع حق طوبي
>
> قائما لك ولابيك امن من نسئل تعالي حين طوبي

The first eight selected words allow a tentative Persian reading, “May [someone] make [it] a place of divine remembrance, and to that which causes the exaltation of the Truth …” The second construction is open, with no verb supplied by the continuation. The first four positions are 15, 20, 25 and 30. The next three are 31, 32 and 33. **Four consecutive words came directly from the source.** In the printed text the clause continues with کلمة اللّه. The machine jumps to حق at 60 and طوبی at 144. On positions 6–14 the two fresh readings marked disjoint spans, 1–3 and 6–9 within that window. The latter interpreted امن as safety. Print has آمن in a context of believing. Neither reader connected the two cycles. The readings above are experimental selections and must not be quoted as the Tablet.

Only this work began with three steps of five in the paired set. That pattern occurred at least once under 70 of 199 alternative orders and 44 of 199 alternative partitions. Allowing any equal step gave 13 works and allowing four consecutive outputs anywhere in the first cycle gave 45. Separating می نماید as the page permits changes the opening positions to 15, 20, 26, 31 and leaves the selected words unchanged. Omitting the heading preserves the words and moves the first four to 9, 14, 19, 24. Keeping waw separate changes وبانچه to بانچه. Across 12 examples, 187 of 216 word selections survived separating waw with identical spelling.

Two shorter five-word agreements were checked against [item 445, p. 906](https://bahai-library.com/bahailib/567.pdf#page=945) and [the excerpt of BH00959, p. 101](https://adibmasumian.files.wordpress.com/2021/01/yia.pdf#page=97). In the former two verbs have distinct nearby subjects in the original. In the latter being contingent and the later paired verb forms belong to separate statements. No exact continuous six-to-eight-word segment of the main agreement or full five-word shorter agreement was found in the joined BB, BH and AB caches. Novel juxtapositions are an expected consequence of skipping words.

[First readings](blind-marks.json) · [Selection](selection.json) · [Continuation readings](join-marks.json) · [Positions for all attempts](locations.json.gz) · [Program scores and masked sample](screen.json)

### Reproduce

Use Python 3.9.6, NumPy 1.26.4 and SciPy 1.13.1 with the [pinned PI Browser collection](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection). From this directory run the following.

~~~sh
python3 -B replay.py /path/to/PI_browser/data/collection
~~~

The driver builds both local caches, verifies the checksums and the earlier AB-only model, reconstructs the masked sheets and nine data files, reuses the archived judgments and independently checks every emitted word and stop. Run [test_machine.py](test_machine.py) with the two local TSVs and two existing output folders to retain the measurements and private sheets. For any PIN, load its words with states.records(original)[pin] and print states.words(w, states.follow(w)). One-based positions count from the first joined word of the work. No English entered the extraction or the scoring.

The [ordered list of suras](https://en.wikipedia.org/wiki/Muqatta%CA%BFat) treats [42:1–2](https://quran.com/42/1-2) as one opening. The preliminary diagnostic trace placed عسق one sura early. The corrected trace adds ق on the 23rd marked sura. The fourteen-letter input, seven openings, all selected words and scores are unchanged. The blind continuation used five extra records as masking material, retained separately. The source images, judgments and proposed readings require human review. No correction was made to the PI words.

### Trace the memory by hand or in Python

[trace.py](trace.py) prints each group, the letters it contributed, the increment and the running total. It also follows a whole Tablet locally, showing which word supplied each new letter. The caller chooses the instruction. There is no automatic interpretation of Arabic verbs as commands.

~~~sh
python3 -B trace.py letters المص المر
python3 -B trace.py groups الم الم المص الر الر الر المر
python3 -B trace.py all الم الم المص الر الر الر المر
python3 -B trace.py shift ا ي ق غ
python3 -B trace.py tablet /path/to/original.tsv BH01037
~~~

The letter mode remembers individual normalized characters, the group mode remembers complete strings, and the all mode remembers only a total. A decimal shift returns null where the alphabet supplies no letter. For the Tablet mode generate the [original cache](../order-clues/reproduction.md) first. Only the Tablet mode needs a corpus.
