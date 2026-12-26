# Do the quotations in a letter form a second continuous text?

A letter can speak in two voices. It reports that a question was presented, gives the words of a reply, then returns to the writer’s account. The [note introducing the Tablet of Maqṣúd](https://www.bahai.org/library/authoritative-texts/bahaullah/tablets-bahaullah/5) describes an instance in which Bahá’u’lláh dictated both voices. What happens if we set aside the reports and read the replies straight through?

**The order of the replies proved hard to recover.** Given three complete quotations, two model readers found the recorded order in 11 and 12 of 70 cases. A random choice among six orders would average just under 12. When given three pieces of a single continuous quotation, the readers recovered 23 and 24 of 24. Neither reader judged that any of the 70 sets of separate quotations needed both joins to make one statement.

## Why a smooth transition can mislead

Both readers got the order right for [BH00013 ¶¶36–50](https://portlandiator.github.io/PI_browser/?id=BH00013&paragraph=36&lang=original), an especially promising case from the first test. Read the intervening Persian and the occasion changes twice.

1. The first passage addresses the friends in Sísán. The writer sends them greetings in ¶40.
2. Paragraph 41 introduces a Tablet for the people who gathered at Muḥammad-Ḥasan’s house and for their host. The quotation blesses those who gathered to remember God.
3. Paragraph 45 opens **و در مراسلهٴ دیگر**, “and in another letter”. It introduces a Tablet for Ghulám-‘Alí that mentions the deceased. A [separately copied version in INBA 28, p. 251](https://afnanlibrary.org/d/inba_v028/?page=137) puts Ghulám-‘Alí’s name above **هو الأقدم الأعظم الأبهی**, the very opening of the third passage. [Comparison through p. 253](../manuscript-extension/README.md)

The report explains why these passages stand beside each other. Both readers allowed a change of order without loss of sense. [Read the other six cases and compare the copies](readings.md).

## Could readers locate the cut?

We looked for **قوله** or **وقوله** followed by words of praise, then **انتهى**, “end”. The rule separates quoted words from the letter around them. It can capture a quotation from another book or leave part of a praise formula attached. The names of the two streams describe where the words occur. A label alone cannot identify the speaker.

After excluding the outermost sections, short pieces, duplicate records and pairs without a continuous comparison passage, there were **378 joins between quotations** in 71 families and **366 joins between stretches of the surrounding letters** in 76 families. The Báb’s 651 records yielded one accepted opening and close in 1,639,670 words and no eligible join. The Bahá’u’lláh group had 1,322 accepted openings and closes in 4,516,307 words. The raw quoted join rates per million words were zero and 89.2 respectively. This rule gives us no comparable reading test for the Báb.

Two models read four shuffled lists of short extracts. Each side of the unmarked cut had 8–16 words. We compared the recorded order **R**, reversed pieces **C** and a continuous passage **I** from inside the longer piece, shown twice. The table gives the percentage of times the reader marked a break within one word of the target position. For I, that position is inside continuous text.

| Material | Paired readings | Recorded | Reversed | Continuous | Reversed minus recorded, 95% interval in percentage points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Quoted words | 734 | 4.22% | 3.00% | 0% | −1.23 [−2.72, 0.39] |
| Surrounding letter | 723 | 33.75% | 32.09% | 0.07% | −1.66 [−5.07, 2.05] |

The [advance test](plan.md) required a difference of at least **40 percentage points** between reversed and continuous passages before treating smoothness as informative. For the quotations the difference was just **3 points**. The two models differed sharply on the surrounding letter, detecting 9.6% and 54.9% of reversed cuts. Neither found a consistent advantage for the recorded order.

Of **251** assessable runs of three quotations, both readers explicitly accepted both cuts in 214 runs in the recorded order and 233 in reversal. They accepted **both directions in 207**. That leaves seven runs favoured only in the recorded order and 26 only in reversal. Even the count of distinct records went the wrong way, 63 against 65. We therefore asked readers to tackle the complete passages.

[Selection and counts](data/counts.csv) · [Reader instructions](readers.txt) · [Scoring rules](scoring-plan.md) · [All responses by category](data/tally.csv) · [Family resampling](data/comparison.csv) · [Run totals](data/successive.csv)

## Does the whole thought fix the order?

From 269 eligible three-quotation runs we selected one per family by a [fixed rule independent of the marks](dependency-plan.md). Two of the seven promising runs were already in the 70. The remaining five were additional checks. Each model received a separate shuffle and had to choose an order even if unsure. It also judged whether a single thought required both connections. The 24 continuous controls came from dividing one quotation into thirds, an easier task than ordering complete replies.

| Measure | First reader | Second reader |
| --- | ---: | ---: |
| Recorded order credited out of 70 | 11 | 12 |
| One correct adjacent pair only | 26 | 23 |
| First piece placed before last | 33 | 34 |
| Orders with 0, 1, 2, 3 inversions | 12, 21, 26, 11 | 12, 22, 23, 13 |
| Recognized or unable to assess | 6 | 0 |
| Control order credited out of 24 | 23 | 24 |
| Control order correct and both links required | 22 | 24 |

The first reader’s 12 exact orders include one marked as known or unassessable, scored as a failure. Each unadjusted upper binomial tail was above .50. Both adjusted values were 1. The models agreed on an order in 30 cases and both received credit in only four. Agreement between models is a poor substitute for a source. These are machine judgements, with recurring language and previously studied texts. The experiment cannot exclude a connection that a specialist could demonstrate in an individual case.

[Whole-passage instructions](dependency.txt) · [Individual scores](data/dependency-scored.csv) · [Counts and reference probabilities](data/dependency-counts.csv) · [Side-by-side results](data/dependency-joint.csv)

## Do other copies supply the missing connection?

We searched the three inventory groups for each proposed transition. Only **one** forward quotation join occurred even at four words on each side. It links a closing praise to a new invocation. In the matching record the addressee changes from **Ibráhím to ‘Alí**. [Inspect the eight words and the manuscript evidence](readings.md#the-eight-word-match).

No join in either direction or voice survived at six words on each side. No continuous copy spanned two successive joins with the entire middle passage and six words at each end, across 269 quotation runs and 250 surrounding-letter runs. Even permitting separate matches for the two shorter joins in one family gave none. The program recovered all 744 continuous 24-word controls in place. That verifies the search procedure where the words are known to exist. It says little about the survival of other copies.

A separate [test of words left out of quotations](readings.md#what-if-we-read-the-omitted-words) found only six qualifying pairs in one family and detected four of 59 natural controls. It fell far short of the required 20. This leaves the question of omitted material open.

[Exact-match plan](echo-plan.md) · [Matches and coordinates](data/continuity.csv) · [Counts by length and family](data/host-counts.csv) · [How to reproduce all four comparisons](readings.md#reproduce-the-comparisons)
