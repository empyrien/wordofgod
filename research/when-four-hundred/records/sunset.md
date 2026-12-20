# When the first two words equal the nineteenth

[Two records](README.md) · [Plan](sunset-plan.md) · [Forecasts before scoring](https://github.com/empyrien/wordofgod/blob/1065554b1eb061d369d4ae3b5b4d08420a20fc6f/research/when-four-hundred/records/sunset-first.md) · [Answers](sunset-answers.csv.gz) · [All lengths](sunset-lengths.csv.gz) · [Exact counts](sunset-chances.json)

The Báb’s two records led to a striking **retrospective** reading in Bahá’u’lláh’s Tablet to Siyyid Mihdíy-i-Dahají, [original p. 48](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/tablets-bahaullah/tablets-bahaullah.pdf#page=48), [English p. 69](https://www.bahai.org/library/authoritative-texts/bahaullah/tablets-bahaullah/6). In BH00587 ¶19 the words beginning at .3 give the following partial diagram.

| Position | 1 | 2 | 3–14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|
| Word | شمس | بیان | … | ملکوت | بیان | و | جبروت | تبیان |
| Value | 400 | 63 | | 496 | 63 | 6 | 611 | 463 |

**شمس + بیان = تبیان** in value. The change between 16 and 19 is also 400, literally the first letter of the last word. Those are two descriptions of one equality because the second word repeats. The 19-word total is 4,220. The span begins inside a sentence and ends before its close. When و joins the next word, the last word lands at 17. The earlier [pair table](../../sea-and-pearls/echo-pairs.csv) already listed the nouns. We noticed this count after seeing them.

## An open prediction

At every other bare sun with enough room, keep its next word X. Try the same initial ت after a possible article. The second rule removes an existing ت instead. Accept **any** actual nineteenth word and score the sum, spelling, and five final words separately.

| Test in BH other than the discovery | Opportunities | Both values available | Correct sum | Correct word by the direction rule |
|---|---:|---:|---:|---:|
| All | 2,140 | 1,689 | 1 | 0 |
| First per work | 1,330 | 1,020 | 1 | 0 |
| No previous target flag | 1,798 | 1,430 | 1 | 0 |
| One of the two original nouns with or without article | 61 | 56 | 0 | 0 |
| Conjunction attached throughout | 1,797 | 1,389 | 0 | 0 |

No position passed the stricter paragraph and work screen. The 50 possible removals supplied no exact alternative. The unconditional insertion got zero too. Copying X got 10, and guessing the Báb’s usual word after the actual eighteenth word got 222. The latter has extra information. The five-word proposal got none, including its reversed option. In the sole additional BH case with X repeated at 16 and و at 17, [BH00517 ¶15, p. 167](https://bahai-library.com/pdf/p/phelps_inventory_vol_82_Writings-of-Bahaullah-in-Akka-year-1304-A.H.-%281886-1887%29-part-III.pdf#page=182), the words are ظهور then طور. The two exact readings in the Reference Library are the discovery **twice**, in different volumes. None in BB, AB, INBA, SA, SK or ET.

* [BH04789 ¶4.31](https://portlandiator.github.io/PI_browser/?id=BH04789&paragraph=4&lang=original) gave امل instead of تبيان. BH00113 ¶82.36 gave و instead of بيان. BH00580 ¶4.70, first among the additional records, gave ان instead of تعنايت.
* The one price match, [BH00146 ¶13.20–38, p. 319](https://bahai-library.com/pdf/p/phelps_inventory_vol_71_Writings-of-Bahaullah-in-Akka-year-1300-A.H.-%281882-1883%29-part-II.pdf#page=338), has شمس وجهك = 400 + 34 = 434 and بآياتك = 434. The predicted spelling was توجهك. Sharing the total did not identify the word.
* Two cases missed by just one. In [BH02532 ¶3](https://www.bahai.org/r/289240804) and [PI p. 139](https://bahai-library.com/pdf/p/phelps_inventory_vol_44_Writings-of-Bahaullah-prior-to-1873-%281290-A.H.%29-part-II.pdf#page=156), شمس التبيان led to البيان (94) as a forecast. The end word منه has 95. The expected البيان occurs **two positions earlier**, in the clause about the whole Bayán as a gift. The Reference Library agrees on the ending هدية منه. In [BH09792 ¶2, p. 305](https://bahai-library.com/pdf/p/phelps_inventory_vol_60_Writings-of-Bahaullah-in-Akka-year-1297-A.H.-%281880%29-part-I.pdf#page=324), معاني gave 571 as the target, but المتعال gives 572. Keeping both readings is preferable to emending either source. The other small signed differences were +3 at BH00004 ¶597.118 and −5 at BH00212 ¶19.64.

## Does nineteen matter?

At lengths 18, 19 and 20, the additive matches number **1/2,181, 1/2,140, 0/2,106**. At 39 there are four. All four also occur in the common group of 1,381 starts with enough room for every length 5–40. A terminal word of the right value alone gives no reason to select nineteen. In the backward test with the sun and X at 18 and 19 there were 0/2,053 exact words, one numerical addition and two numerical subtractions. [The addition led to the next experiment.](mirror.md)

The exact conditional check [groups](sunset_score.py) sun cases by article and the final two letters of X, holding the observed endpoints in each group fixed. Outside the discovery no reassignment can produce a spelling success. With it included, one group of 36 can change the answer. The probability of at least one is 1/2. For the two realms, only one group of 60 can vary with the discovery included and the corresponding figure is 1/20. Neither comparison is an independent discovery probability.

## Does the broader shape help?

* Dropping the sun, in the same five-word construction with those two realm names, **0/99** signed numerical matches (58 comparable) and no literal matches. Replacing the heads while keeping a Bayán or tibyān complement gave 10/1,447 exact changes, all increases, versus 2 copies and 90 from the Báb’s common next word.
* For any M X … P X و R followed by the missing word, preserving the specified lengths, **1/397** additive matches, 312 comparable. [BH00134 ¶12.25–43](https://www.bahai.org/r/383564643) gives لدى الله → على, 44 + 66 = 110 with both final alifs read as yāʾ. None of 21 available letter insertions worked. Allowing short words gives 3/662, including الى الله → سبيله and و له → لهو. The spelling and [normalization](../reproduction.md) matter here.
* None of the [five strict positions](sunset-first.md) had the sum. In BH09553 ¶4, حسبك الله called for 156 and الصله. The actual word was و. BH02130 ¶5.20 in the alternate-head comparison returned از for تبيان.

[All numerical matches and close cases](sunset-equalities.csv.gz) · [The further 494 comparison](mirror.md) · [Reproduce](../reproduction.md)
