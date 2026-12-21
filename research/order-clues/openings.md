# Can the number nineteen tell us which name follows?

The conventional opening بسم الله الرحمن الرحيم contains 3 + 4 + 6 + 6 written letters under [our conventions](reproduction.md). Could a change to the first name predict a change in the second? Given five letters, for example, should we expect seven? **There are such examples. The rule did worse at predicting the exact next word than using word frequencies alone.**

[Plan](nineteen-openings-plan.md) · [Counts and predictions](openings.json) · [Additional controls](opening-control.json) · [Source images and hashes](opening-readings.json) · [Check of 876 published texts](official.md)

## The two planned comparisons

For the primary test start at the first word of the first available paragraph. Look for بسم الله followed in the same paragraph by two words of 4 to 13 letters beginning ال. Exclude a third consecutive ال word. Remove the four records that suggested the test and the three familiar pairs الرحمن الرحيم, الامنع الاقدس and its reverse. These are text filters. There are more first lines than there are naturally bounded invocations, and titles can displace an invocation beyond the first line.

| Group | Distinct pairs that give 19 | Expected | Upper tail | Of those starting with a length other than six | Expected | Upper tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bahá’u’lláh, primary | 70/97 | 69.67 | .50210 | 0/17 | 1.22 | 1.00000 |
| The Báb | 26/42 | 22.19 | .06701 | 1/14 | 1.52 | .82435 |

We kept all the first words fixed and shuffled the second words across distinct pairs 99,999 times. Each planned primary threshold was .025. All 70 successes for Bahá’u’lláh are **6 + 6**. If every random assignment has to retain distinct pairs too, a chain of two-pair switches reaches at least the observed total in 9,696 of 20,000 samples for Bahá’u’lláh and 1,337 for the Báb. These are correlated samples. Only two distinct pairs meet the primary filters for ‘Abdu’l-Bahá (one success) and none in the ten OpenITI controls. Those two comparison corpora tell us little about this opening.

With repeats, the first 19-letter openings account for 381/473 and 36/55, respectively. Returning the excluded records and familiar pairs gives 439/531 and 268/287. Permitting longer lists then gives 569/777 and 277/305. The distinct pair totals for **17, 18, 19, 20, 21** in the primary samples were **1, 11, 70, 11, 4** and **3, 4, 26, 3, 6**.

## Can it choose the word?

Hide each record in turn. Predict the most frequent second word given the first among the remaining records. Fall back to the most frequent second word overall, resolving ties by Unicode order. Apply the same procedure requiring either the length that makes 19, or simply two equal lengths. An abstention earns no credit. This is retrospective. The wording of familiar invocations is already known.

| Records | Frequency | Require 19 | Require equal lengths |
| --- | ---: | ---: | ---: |
| Bahá’u’lláh, 473 | 223 | 177 | 177 |
| Disagreements between frequency and 19, 81 | 46 | 0 | 0 |
| All copies of the test pair excluded, 473 | 11 | 1 | 1 |
| The Báb, 55 | 17 | 13 | 13 |
| Disagreements, 18 | 4 | 0 | 0 |
| All copies of the test pair excluded, 55 | 0 | 0 | 0 |

There are 79 Bahá’u’lláh cases and 17 Báb cases starting with other lengths. Frequency gets 46 and four, the total-length rule zero in both. The equal-length rule abstains once in the Báb sample. The harder test can only recover a pair by backing off to other first words. Keeping the common pairs raises all scores, e.g. 261 vs 215 of 531 and 249 vs 245 of 287.

## Why the other peaks are deceptive

* In the Báb’s **later paragraph openings** 199 of 254 different pairs reach 19 against 175.13 expected, with none of 9,999 shuffles as high. But **190** of the pairs use the very same word twice. The Book of Names accounts for 481 of the 649 occurrences. Restrict the test to unlike words and repeat it. Now 27 of 64 reach 19 against 24.81 expected, p = .2831. Only four of the full 254 balance unequal lengths, against 3.22 expected, p = .4021. Leaving out BB00003 and BB00005 and requiring unlike words gives 25 of 55, p = .1282.
* The Báb’s first openings also favor **21 letters** in the unrestricted shuffle, six pairs against 1.90 expected, p = .00039. This was one of several secondary totals. Five of six have seven letters on both sides and every pair starts with المـ on both sides. For instance المتفرد المتقرب. After leaving out identical words and preserving the first letter after the article in both slots, 3,392 of 9,999 shuffles still reach the five remaining hits. Only nine pairs can move in a way that changes length in that test. Finer spelling controls can leave no informative swaps. Most of the apparent precision comes from how the words are formed.
* For Bahá’u’lláh, using the same first name after an initial هو gives 58.85 expected successes across 82 matched pairs against 57 observed after بسم الله. After a noninitial هو the analogous comparisons are 56.60 vs 52 of 76 for Bahá’u’lláh and 19.41 vs 18 of 28 for the Báb. The other three comparison phrases and samples of four-word paragraphs are in the output. Those paragraphs give 63/86 and 198/255 for the two authors. The same repetition problem applies.

## Check the words in another source

The [forecasts](letters-opening-plan.md) came after inspecting PI and before checking the following readings. The Báb’s familiar invocation is a strong spelling cue even without counting. A mark in a printed edition can repeat an earlier editorial decision. Each row counts once.

| Inventory reading or observation | What another source shows | Consequence |
| --- | --- | --- |
| BB00195, الرحميم | [INBA 40, p. 198](https://www.datocms-assets.com/74307/1659043373-inba_v040.pdf#page=200) and [INBA 67, p. 191](https://www.datocms-assets.com/74307/1659042201-inba_v067.pdf#page=193) support الرحيم | Predicted word supported. One less م, 20 → 19. |
| BB00087, الامنع الاقد followed by a space and س | [Princeton 3, f. 61r](https://iiif-cloud.princeton.edu/iiif/2/fc%2Fd5%2Fa2%2Ffcd5a206505d4a37ab99a83f1889a62f%2Fintermediate_file/full/full/0/default.jpg) has what reads as the usual الرحمن الرحيم at the left of line three before the same opening words of the body in line four. The catalogue begins its reference at line four. | Prediction الاقدس unconfirmed. Rejoining the inventory’s س would give 19. So does the alternative opening. The attachment of the heading to the work needs care. |
| BH01924, الرؤف | [Library](https://www.bahai.org/r/338044145) and [INBA 34](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=78) retain the short form and add a separate ص on the following line | Predicted الرؤوف unconfirmed. The invocation remains 18. [Full test](official.md). |
| BB00559, الفرد المعتمد | [Printed text](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar070.gif) retains both words | Confirms 5 + 7, the one distinct exception for the Báb at the very start. |
| BH00838, الغني المتعال | [Kharman, PDF 11](https://web.archive.org/web/20251101213444id_/https://bahai-library.com/pdf/k/kharman_adab_honar_complete_7.pdf#page=11) prints both under a title | Confirms 5 + 7. The first-paragraph rule missed this real opening. |
| BH07515, الأظهر الأظهر | [INBA 18, p. 369](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=186) retains both, with the same visible continuation to الرحمن الرحيم | Expected repetition confirmed. I see no basis here to shorten 104 to 100. |

## How far away is the first الرحمن الرحيم?

In 950 works of Bahá’u’lláh and 153 of the Báb that begin بسم الله without the ordinary ending immediately present, 54 and seven have that pair later in the record. Count from بسم through the first such الرحيم, including both. The two words of the ending have to be together in a paragraph. The search may cross paragraph boundaries between opening and ending. The output includes distances to the beginning of the pair too.

Of the preselected 19, 38, 46, 57, 76, 95, 100 and 114, only **57** in BH04297 is exact. Within five letters either side there are also 43 (BH03395), 54 (BH09628), 103 (BH07506), 104 (BH03070 and BH07515) and 116 (BH08189). Count 43 once even though two windows overlap. None from the Báb lies in these windows. This gives no consistent interval for choosing later words. The [numbered epistles](letters-opening-plan.md) pose a different question, whether a single sequence constrains its own choices.

## Reproduction

Use the normalized TSVs and ten original control texts in [the setup](reproduction.md). Store the comparison outputs outside the source tree.

```sh
python3 openings.py "$bb_bh" "$ab" "$prayers" openings.json
python3 opening_control.py "$bb_bh" "$ab" "$prayers" opening-control.json
```
