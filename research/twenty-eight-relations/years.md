# A promising address and four more matches

What would it mean for **the address of a passage to select its arithmetic**? In the [Arabic Bayán](https://bayanic.com/lib/scan/sacred/Point/ABay/ABA027.jpg) and [Haykal al-Dín](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL25.jpg), the Báb draws attention to Qá’im and Qayyúm and mentions nine years. Both places are **unit 6, gate 15**. In the [calculation](fifteen.md) the amount left after removing the one uncertain letter is 15, and Bahá’u’lláh uses its shape to assign it 6 in the reading that gives 9. The location would have given us the two numbers without trying alternative values. I knew both readings and their location before noticing this.

**Test.** The [plan](fifteen-plan.md) predicted another case of a number of years equal to gate minus unit, or another marked numerical difference agreeing with that subtraction. I set aside VI.15 everywhere. Four more addresses work. All four occur in the Persian Bayán. I checked the words and chapter headings against the printed images. Page links below go to the PDF of [INBA 62](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf). The images check the readings, not the statistical design.

| Heading | Prediction | What is on the page | A reason for caution |
|---|---:|---|---|
| [IV.11](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=136) | 11 − 4 = **7** | [تا هفت سال](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=137), until seven years, near the foot of printed p. 133 | An allusion to the early reception of Islam which recurs elsewhere. |
| [V.10](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=169) | 10 − 5 = **5** | [خمس سنین](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=171), five years, then five months and successively shorter measures of time, p. 167 | The passage concerns the pentagram and circle. It discusses five on other grounds too. |
| [VI.11](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=220) | 11 − 6 = **5** | [قبل ان یبلغ خمس سنین](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=221), before reaching five years, p. 217. Also [Arabic Bayán ¶116](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=116&lang=original) | An age restriction. Five also figures in the law. In the Haykal the eleventh place actually bears the [label for **10**](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL24.jpg). |
| [VI.13](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=223) | 13 − 6 = **7** | [تا هفت سال](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=227), p. 223 | Again the early days of Islam. The chapter has several other year counts. |

There is a cost to seeing *any* number in a chapter as the solution. For example **VI.13** also refers to 1,270 years and to 23. Keep just the first qualifying count in each work at each address and we lose this fourth match. Omit the entire family of repeated references to early recognition (including its five, seven and nine variants), and we are left with **two** matches.

**The more specific prediction failed.** [Persian VI.15](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=234) discusses rising at the name Qá’im. In [¶¶1159–1169](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1159&lang=original) I found no corresponding Qayyúm, ninth year or instruction to use six. The passage is moving in a different way. It asks what it would mean to stand at the sound of a name yet fail to recognize the person.

## How surprising are four?

[All the chapter positions](gate-addresses.csv) · [Broad search](gate-candidates.csv) · [Year readings](gate-years.csv) · [All comparisons](year-controls.csv)

I grouped the books at the same address to avoid claiming three separate successes for the same precept. Any explicit number directly attached to a year noun or an age qualified. A passage with several such numbers can match any of them but gets at most one hit. The main count includes a grammatical dual, numbers written in digits and the explicit “one year”. An unnumbered singular and values inferred from names are separate. The coding of the candidates was by the investigator, aware of the proposed relation. The rule, rather than every detail of aggregation or conditioning, was specified in advance.

Across [all three](years.json), 50 different addresses after removing the seed have at least one qualifying count. The following are **exact one-sided reference frequencies** for obtaining at least the observed number. They are not probabilities of intention. The rows examine the same evidence under different assumptions.

| Which addresses can exchange their contents within a unit? | Observed | Average shuffled | Fraction at least as high |
|---|---:|---:|---:|
| Any gate present in at least one of the three works | 4/50 | 1.60 | .0662 |
| Same, keeping the order and rotating the series | 4/50 | 1.60 | .0704 |
| Only gates that also have a year count | 4/50 | 2.29 | .1572 |
| Only gates with at least one count in 1–18, the possible range of the result | 4/26 | 3.09 | .3481 |
| Any gate, omitting the repeated historical comparison as a family | 2/43 | 1.02 | .2705 |
| Persian Bayán alone, any gate | 4/43 | 1.34 | .0352 |
| Persian Bayán alone, only gates with a year count | 4/43 | 2.29 | .1575 |
| Arabic Bayán and Haykal together, any gate | 1/12 | 0.44 | .3736 |

Selecting just the Persian comparison and the most generous shuffle would make this look stronger. Restricting where the dates can move gives a fairer idea of how easy it is to get four. The Arabic comparison shares the one match it has with the Persian one. Expanding to include the named counts and indefinite single years gives 4/53 (.0893). For the same 50 addresses, gate alone gives zero, the unit two, their sum zero, unit minus gate zero, the reflected gate two, and absolute difference four. Direction cannot be determined from those four successes. No reported tail is corrected for the wider investigation.

## Source and method checks

* [addresses.py](addresses.py) gives paragraph ranges for 162 Persian gates, 190 Arabic gates and 147 openings in the Haykal. PI does not divide Arabic I into 19 separate chapters. The broad screen includes this material but the location test excludes it. The duplicate Arabic IX.10 stays together. The Persian divisions follow the running sequence even where the transcribed ordinal or unit is inconsistent. The Haykal's repeated VI.4 is treated as two successive passages. A separate test drops its anomalous labels. All four matches in the Persian edition have the expected headings. The three works share material, with differences in what occupies the same number. Pooling by address is a choice, not a claim that they always agree.
* [years.py](years.py) records the manual labels, with noun positions and two large uncertain numbers coded out of the feasible range. It never takes the last part of a larger numeral as a second number. An incomplete phrase such as ¶868 in the Persian book is left unfilled. Counts of days, span between dates inferred by subtraction, and years without a year noun do not qualify. This is a lexical screen of PI with visual checks on hits, not an exhaustive critical edition. 
* For a unit of size *n* we count placements of *k* nonconflicting hits, multiply each by (*n* − *k*)!, and invert the binomial totals to count permutations with exactly *k* hits. Multiply the resulting distributions across units. Every occupied slot's whole set of years moves together. Rotations instead preserve relative order in the eligible slots. Removing VI.15 excludes it from both destinations and sources. The union uses a common set of possible positions, even where one of the three works breaks off sooner.
* Of 112 broad token hits for فرق, تفاوت and فاصل many simply concern the Qur’án (فرقان). [Persian III.12 ¶502](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=502&lang=original) does discuss letters and number in comparing بكلّ شئ and على كلّ شئ. It gives no numerical difference of nine. With the same common ending and the written final ى valued as 10, the two prefixes differ by 108. I found no other explicit difference matching the prediction. Nor is the ordinary Arabic ordinal “fifth and ten” in another label evidence for the particular split 8 + 7. [Term locations](gate-terms.csv).
* The first comparison had earlier [witness checks](../two-counts/readings.md) including [INBA 86](https://www.datocms-assets.com/74307/1659041206-inba_v086.pdf#page=31). The wording about “all good” varies slightly. This does not alter the number.

**Verdict.** There are verifiable additional matches. Their concentration in a small number of subjects and their sensitivity to the comparison set make the proposed address rule too unreliable to select a numerical operation elsewhere.
