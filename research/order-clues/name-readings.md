# Two spellings predicted at three positions

An experiment on the [printed collection of the Báb’s epistles](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf) started with a failure. In the digital inventory we tested seven more places after fitting the rule to two letters. It missed **all seven**. Three differed by just one written letter. We [published three precise alternative readings](https://github.com/empyrien/wordofgod/commit/f974f4a) before checking the corresponding places in Labíb. **All three are there.** Two belong to one repeated expression.

This is a useful check on a transcription. It has limits. The formula misses most words, and in two cases the print differs from the inventory even in the clue. The two predicted forms can both be made by a familiar way of building names from three letters. We have no evidence that these changes encode an additional sentence.

## How to make a specific prediction

Start with الكبير. Set the article ال aside and keep ك ب ر in their written order. Relative to كبير, move the ي one place earlier and insert و just before the last consonant. The result is كيبور. Put the article back. In [epistle 7, ¶5](https://portlandiator.github.io/PI_browser/?id=BB00420&paragraph=5&lang=original), the preceding word المتكبر also supplies ك ب ر.

| First clue | Second clue | Three shared letters | Exact prediction | Reading in Labíb |
| --- | --- | --- | --- | --- |
| [5](https://portlandiator.github.io/PI_browser/?id=BB00448&paragraph=6&lang=original) المليك | المتملك | م ل ك | الميلوك | [26](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=26) الميلوك |
| [8](https://portlandiator.github.io/PI_browser/?id=BB00442&paragraph=5&lang=original) العلام | المعتلم | ع ل م | العيلوم | [29](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=29) العيلوم |
| [16](https://portlandiator.github.io/PI_browser/?id=BB00339&paragraph=5&lang=original) العلام | المعلم | ع ل م | العيلوم | [39](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=39) العيلوم |

In 5, PI reads المملوك, changing a م to the predicted ي in print. In 8, the letters of العتلوم and العيلوم would have the same medial outline without points. In 16, PI العلوم is missing a ي relative to the prediction. The two printed sequences both have المعيلم as their second name. In 20, that same second name **really does** precede العلوم in both readings. There is no license to change every such occurrence.

The mathematical constraint is modest but precise. Call the shared letters X, Y and Z in reading order. Insert ي after X and و after Y, yielding XيYوZ. Compared with XYيZ the value increases by six. Compared with XYاZ or XاYZ it increases by fifteen. The changes follow automatically from the spellings. No numerical search selected the answer. The experiment does not show that the number determines which form to write.

## What was known before each check

1. **One clue.** [Epistle 11](alphabet.md) has العزيز العيزوز. Across the nineteen remaining epistles, predicting the next word after الXYيZ got **3 of 65** in the paragraph-level PI data. Two repeat the example. The other is الكبير الكيبور in 7. The most common continuation from the remaining records got 17. With distinct consonants the rule got 1 of 26. Across the remaining BB and BH records the same rule got **0 of 5,718** and **0 of 47,206**. The reverse reading after the unusual spelling got 3 of 30 in the nineteen. [All directions, alternative vowels, permutations and distances](name-shapes.json)
2. **Two clues.** We [fixed](radical-context-plan.md) three simpler and four extended shapes, either order, with identical consonants. All three successes in PI occur in 4 and 7, the letters used in developing that test. In 7 the new example occurs a few words before the old one, القهار المقتهر القيهور. [Printed p. 28](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=28) agrees on both. The seventh plate is crowded. Its short lines and the repeated word endings are insufficient to settle every point. In 4, العزيز المتعزز العيزوز is on [printed p. 25](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=25).
3. **Only then were the seven misses compared.** A one-letter difference means one insertion, deletion or substitution after normalization. We already knew many of the forms, including parts of 4 and 7, and had used these same plates and pages for other purposes. The three near misses were selected by distance to the PI answer. PI also lists these editions among its sources. This was an advance forecast of particular variants in a second representation, with no guarantee of independent transmission.
4. **Other possible sources of the answer.** A check after the predictions finds الميلوك after الملك in [BB00034 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00034&paragraph=2&lang=original). In 4, PI has الملك المبلوك where Labíb also gives الملك الميلوك. This extra instance was seen during collation. It is excluded from the forecast count. Exact العيلوم with the article, allowing one prefixed و, was absent from the pinned BB and BH inventory texts. The rule can supply a spelling absent from that limited vocabulary.
5. The four farther misses all persist. The list below preserves them even when the source pair changes. The target in 12 changes between witnesses too.

| Letter | Prediction | PI actual | Printed actual | Printed pair |
| --- | --- | --- | --- | --- |
| 1 | العيزوز | المحبوب | المحبوب | المتعزز العزيز |
| 8, later | القيدور | السبوح | السبوح | القدار المتقدر |
| 12 | العيزوز | المتقدر | المقتدر | المتعزز العزيز |
| 15 | العيزوز | القيدوس | القيدوس | العزيز المتعزز |

## Check the entire edition

Changing three words in one data source while keeping the other, incompatible words would exaggerate the result. We extracted all twenty bodies anew from the print. Headers and signatures are excluded. The first pass only joins detached conjunctions. In the second, attached هو is separated before names throughout. The last pass also recognizes the new middle shape مXيYZ from the two places just checked.

| Same rule on the entire collection | Exact | One edit | Farther | Total |
| --- | ---: | ---: | ---: | ---: |
| PI continuous bodies, any of these passes | 3 | 3 | 4 | 10 |
| Extracted PDF words | 1 | 0 | 4 | 5 |
| Separate attached هو everywhere | 4 | 0 | 5 | 9 |
| Also use the new shape learned on 8 and 16 | 6 | 0 | 5 | 11 |

The last line is exploratory. All five other orders of the three radicals were tested. In the inventory, swapping the two identical ز letters in عزز gives the same answer as the original order. This is the one exact tie, not a second spelling. No reordered, different forecast had a one-edit or exact hit in the two-clue test in these bodies. No significance calculation treats repeated formulas or the new shape as independent trials.

## Did it transfer to Bahá’u’lláh?

[We fixed one precise call before opening the page.](https://github.com/empyrien/wordofgod/commit/329bace) In the [first letter of the Báb, ¶6](https://portlandiator.github.io/PI_browser/?id=BB00447&paragraph=6&lang=original) and [Labíb p. 21](https://adibmasumian.files.wordpress.com/2023/11/labib_epistles_of_bab_to_letters_of_living.pdf#page=21) the pair الظهار الظيهور is genuine. The catalogue record [BH11741 ¶1](https://portlandiator.github.io/PI_browser/?id=BH11741&paragraph=1&lang=original) ends its heading المتظهر الظهار الظهور. Should the final word have that same extra ي?

**The available scan favors الظهور as written in PI.** Use [NLAI BH1, PDF p. 332](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=332), manuscript p. 306, first line below the horizontal divider, at the far left. The catalogue’s page parameter 328 lands on 302. The writing before بسم in this line is also absent from the six-word transcription of the heading. No convincing extra letter or pair of dots appears between ظ and ه. Two AI readers shown the same image without the candidate readings also tentatively favored الظهور. They were uncertain about other words and are correlated readers of a single low-resolution image. Neither supplies paleographic certification. Score **no confirmation**, keeping the manuscript interpretation provisional.

| Paragraph-level PI test | Eligible two-word clues | Exact next word | One edit away |
| --- | ---: | ---: | ---: |
| Twenty letters | 10 | 3 | 3 |
| Remaining Báb records | 358 | 0 | 0 |
| Bahá’u’lláh | 1,389 | 0 | 1 |
| ‘Abdu’l-Bahá | 76 | 0 | 0 |
| Ten comparison books | 140 | 0 | 0 |

This includes article, bare and final-alif forms separately, each carried through to the answer. There were 1,973 single-answer calls without ambiguity. Of these, the narrower XYاZ then مXتYZ pair gave two in the series, one exact and one a letter away. All 64 others in BB, three in BH and one in AB missed. No variant was recovered by reordering the three radicals. A deliberately broad dot-insensitive pass merges بتثني even in final position and other dotted families. In 8 that admits the printed spelling, but it cannot distinguish ي from ت. It adds no exact next-word success outside the series.

Allowing an initial و added another close case [in the *Book of Names*, ¶5046](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5046&lang=original). [INBA 29, PDF p. 332](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=332), right, line 14 supports غياثا مغتيثا **غييثا**. Our forecast غييوثا failed. Here and in ¶¶5024–29 the common ending is XYيZ. The [previously studied first-mode triplets](../names-order/README.md) also commonly end that way. This is a competing grammatical pattern.

Finally, allowing **any** order across a six-word interval inside a paragraph found five agreeing pairs in the rest of BB. They represent only three target tokens. Two different placements of each repeated cue account for القيدوم and القيروب in [BB00005 ¶1091](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1091&lang=original) and [¶1195](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1195&lang=original). Compare the [five lists](../bell/counts.md). The other is يا حسين يا حيسون يا محسن in [BB00294 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00294&paragraph=6&lang=original). Compare [this copy](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba02.jpg) with [MKI 4511, PDF 19](http://bluefin.live/wp-content/uploads/2024/08/MKI-34-Ae-Arabi-4511.pdf#page=19), top half with final ن lifted at the line end. Taking both clues here requires already reading past the target.

[Original two-clue results](radical-context.json) · [Both full editions, every call](name-readings.json) · [Six-word and spelling controls](name-variants.json) · [Source hashes](alphabet-sources.json) · [Plate sources](letters-sources.json)
