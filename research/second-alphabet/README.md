# When the alphabet includes a place for lām-alif

An earlier [comparison of prayers](../nineteen/lights.md) counted 28 letters. The count depends on the series. In [BB00180 ¶¶24–30](https://portlandiator.github.io/PI_browser/?id=BB00180&paragraph=24&lang=original), the Báb’s prayer has a petition for **lām**, then later a distinct petition with **lām-alif** between hā and yā. A reader who expects only 28 positions would lose a whole petition here. Applying a 29th position everywhere would also produce errors.

## A check on the additional petition

In [Bayanic Miscellaneous B, image 4](https://bayanic.com/lib/scan/sacred/Point/Misc-b/MISCB004.jpg), read the right side first. It gives the ordinary label لام. On the left, find واو, then هاء, **لاء**, and the beginning of the final petition. [Image 5](https://bayanic.com/lib/scan/sacred/Point/Misc-b/MISCB005.jpg) starts with the label ياء on the right. The middle word on the left of 4 reads **بلاهوتيتك**. The inventory has بلاهويتك. A reader working without the [predictions](further.md) also read the extra tā and a separate hamza after the lām-alif. The precise marking of the hamza is less certain. The same reader read بياقوتيتك in the next line, another possible extra tā. That was not predicted.

This is a historical spelling order. [Al-Dānī on the letters of the alphabet](https://islamweb.com/ar/library/content/242/8/باب-ذكر-القول-في-حروف-التهجي-وترتيب-رسمها-في-الكتابة) places lām-alif before yā. See also [Cook and Hirtenstein on the alphabet](https://ibnarabisociety.org/wp-content/uploads/PDFs/jmias-52-cook.pdf#page=25). The position alone does not establish a special use of the negative particle or an instruction for reading another work.

## Where the prediction failed

The inventory lists INBA 6007C under [BB00178](https://portlandiator.github.io/PI_browser/?id=BB00178&paragraph=29&lang=original), [BB00127](https://portlandiator.github.io/PI_browser/?id=BB00127&paragraph=29&lang=original), [BB00177](https://portlandiator.github.io/PI_browser/?id=BB00177&paragraph=29&lang=original) and [BB00141](https://portlandiator.github.io/PI_browser/?id=BB00141&paragraph=4&lang=original). Page numbers here are written numbers. Both explicit three-label forecasts in the [first plan](plan.md) failed the strict test.

- On p. 280 of BB00178, the petitions for wāw, hā and yā lead directly into the difference between fire and light. There is no separate intervening petition for lā. An independent reading agreed. The inventory includes one.
- In BB00127 the middle petition is present on p. 286, with بلاهوتيتك. The label looks like لام, even though لام occurs on p. 285 too. Record this as a doubtful label. In BB00177, p. 83, the same middle attribute stands between the hā and yā attributes without separate explicit labels. The end of BB00141 on p. 89 refers to 28 letters.

## Predicting actual words

Twelve other prayers supplied votes. Of eight complete attributes **two were confirmed exactly** on the strict reading, both in BB00177. Six were needed and the two-order rule also had to beat each alternative. Imposing the 29-position order everywhere also gave two, Eastern abjad everywhere gave zero and matching immediate neighbors gave one. The initial after the prefix ب fits in seven places with an eighth disputed. An illegible or doubtful form counts as zero for the full word. These are conservative scores for one copy.

| Passage | Page | Forecast | Reading or problem |
| --- | ---: | --- | --- |
| BB00141 ¶4 | 85 | بجباريتك | Dots allow more than one reading of the initial |
| BB00141 ¶26 | 88 | بذارئيتك | بذاريتك, hamza unclear |
| BB00177 ¶4 | 80 | بتوابيتك | Confirmed |
| BB00177 ¶10 | 81 | بذارئيتك | Possible additional alif |
| BB00177 ¶12 | 81 | بزارعيتك | Confirmed |
| BB00177 ¶28 | 83 | بهدايتك | Hā visible, ending unclear |
| BB00178 ¶3 | 276 | بباذخيتك | Probably ببارئيتك |
| BB00178 ¶25 | 280 | بمالكيتك | Probably بمنانيتك across the line |

Neither of the two predicted predicates matched. The separate forecast باء at the beginning of p. 277 fits, with ذات above the line. **Correction to the plan.** BB00141 ¶16 already prints بسبوحيتك without اني. It agrees with the divided word on p. 87 and cannot count as a restoration. Independent image readers checked difficult places without the word table. The inventory sometimes reflects different wording. We cannot determine which version came first from these checks.

## Reproduction

[Forecasts and votes](forecast.json) · [Readings and uncertainties](readings.json) · [Prediction code](forecast.py) · [Scorer](check.py). Use the [pinned collection](../partial-inventory/snapshot.json). From the repository root run

```
python3 research/second-alphabet/forecast.py ../PI_browser/data/collection
python3 research/second-alphabet/check.py
```

SHA-256 of INBA 6007C is `59f0f444e12b31721365a81812f9ddb1c1cf9c2a42263d0f881053cf39a5eb72`. The two Bayanic JPEGs are `9a4a6f54f41aefad059ec6b873f7b3fdc49cbf84c055c9c287d9ebedb57c26f2` and `6aeaaeabc9d624dddbfac5bf09be5227f9c3c08b2bad84d30526899e9d8c97d1`.
