# The marks before adjudication

The [inspection plan](ink-plan.md) and [change of premise](ink-update.md) precede the marks. This is an interim field notebook for a recount of the [British Library drawing](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf#page=2). It contains mistakes, duplicates, misplaced line ends and questions to resolve. It is useful because an editor who already knows the printed totals can be tempted to adjust uncertain readings to agree with them.

## Locating a recurring word

Read in the ordinary direction. A typical occurrence of **الارض** next to the heavens has a short ascending group, a gap and a distinctive curved ḍād. I first identified [27 word shapes](models.csv) by eye, ten on the viewer's right, six on the left and eleven in the middle. The shape comparison in [locate.py](locate.py) uses the filtered darkness of a small rectangle around each point. A peak near a trained point owes its high value to selection. No scores here are probabilities. I used nearby shapes and inspection of strips as further aids, including a separate ranking by mean similarity to the eight nearest provisional examples at three window sizes. The purpose is to find possible locations. The question is always what the shapes and neighbouring words say.

The first comparison gives 4,753 local maxima after excluding close duplicates. [Screen](screen.csv) retains all 151 provisional selections made from that ordering. Stage 1 means recorded in the first list only, 2 retained at the second look, 3 retained through both subsequent checks. Stage 1 or 2 is not a denial that such a word could occur there. For example I removed `6_38` at (631,1513) because it appeared to be في in a different expression. A final census must account for words missed by this ranking and for lookalikes in the retained set. Use [locate.py](locate.py) to repeat the first ranking locally. No learned parameters, third-party images or inventory text are distributed with it.

## Reading the central rows

[Strip notes](strip-notes.txt) are approximate horizontal locations in the order inspected from the right. They record the early inspection even where the same writing was assigned two different heights in neighboring sweeps. The first number is an approximate y-coordinate. The other numbers are x-coordinates. Each is a place to look on the original image at three or four times its native scale. A question mark means doubtful already at the first look. All rows need checking. The letters mark these parts of the phrases on [slide 8](https://bahai-library.com/pdf/a/aqiqi_lawson_bab_haykal.pdf#page=8):

| Tag | Cue |
|---|---|
| L | beginning ولله |
| S | end of السماوات |
| E | الأرض, often just the last character |
| D | يبدع, one marker of the longer version |
| B | possible direct connection of بينهما to إنه |
| Q | قديرا |

The written lines rise and fall as they turn around one another. At the left edge near (461,1077) I see والـ with an uncertain continuation. The two occurrences below it have long terminal strokes. The middle near (950,1190) has intervening short strokes and a crease at about y = 1230. Numbers near those lines are especially unreliable. There is no assumption here of who added the marks or when. Near (939,931) I suspect the shorter form even though the published reference locates the five short verses “in the middle”. At (745,1245) the direct connection looks substantially clearer. Check these alongside the lower end of the central chamber. Count a trace of يبدع separately from verifying the rest of the addition. Mere non-recognition cannot identify a short formula.
