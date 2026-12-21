# What is 602 doing here?

Two prayers by the Báb use **rising place** and **setting place** in opposite orders. Both put **holiness** first and **self-subsistence** second. We found a numerical link to the first attribute. It depends on the form of the word in a *different* prayer.

![The setting place is worth 1242, the rising place 640. Their difference matches the sixth petition only when the preposition is included.](measure.svg)

## Check every letter

| Written word | Working gloss | Values in reading order | Sum |
|---|---|---|---:|
| مغرب | setting place | 40 + 1,000 + 200 + 2 | 1,242 |
| مشرق | rising place | 40 + 300 + 200 + 100 | 640 |
| قدوسيتك | Thy holiness | 100 + 4 + 6 + 60 + 10 + 400 + 20 | 600 |
| بقدوسيتك | by Thy holiness | 2 + 600 | 602 |
| بقيوميتك | by Thy self-subsistence | 2 + 100 + 10 + 6 + 40 + 10 + 400 + 20 | 588 |

Read [the two clauses side by side](../petition-words/two-names.md). Then see [BB00038 ¶27](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=27&lang=original) and [Princeton 3, folio 194v](https://iiif-cloud.princeton.edu/iiif/2/af%2Fb6%2F36%2Fafb636c4884f4173a4d6b6ea1fda6127%2Fintermediate_file/full/full/0/default.jpg), right page, lines 16–17. The sixth group twice uses **بقدوسيتك**. Readers agree on the prefix. The two rising and setting passages both have **قدوسيتك** without that preposition. There is no numerical difference between those two copies of the noun. It is the two *place words* that differ by 602.

This is the one matching word in the [nineteen groups](litany.csv) with their prepositions. None matches without. A small number of manuscript uncertainties elsewhere in the list leave that result intact. The [written-letter convention](plan.md) counts each letter once. Doubling both consonants marked with shadda in بقدّوسيّتك would produce 616. The preposition has a grammatical purpose in the litany. Importing it into a computation is an interpretive choice.

## How surprising is the number?

The question changed while we were looking. The difference first came to our attention because we were studying the two images. A narrow calculation overstates the case if the same attention would have gone to any of nineteen words, to different pairs of images, or to the word either with or without its grammatical prefix.

We shuffled the abjad values together across *all* words, 99,999 times in each column. Each column below also includes the ordinary alphabet once. Read downwards to see the effect of allowing more choices. These are sensitivity checks under artificial alphabets. They do not measure the probability of chance composition or the Author's intent.

| A match in 100,000 assignments | Shuffle all 28 values | Keep ب ي ت ك fixed |
|---|---:|---:|
| The one observed comparison | 19 | 20 |
| Any of 19 petitions against that difference | 435 | 757 |
| Any of those petitions against any of the chosen contrasts | 1,173 | 2,060 |
| Also allow the noun without the preposition | **2,877** | **3,999** |

The last row is still narrower than the full search that suggested this study. [Contrast values, seeds and example assignments](comparisons.json) · [Raw values for all eight examples](eight.csv)

## Which equations are independent?

* **Singular and plural.** مشارق and مغارب each add the same alif. Their difference is identical under every assignment. [Bahá’u’lláh uses these plurals](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=20&lang=original) with other attributes. Neither supplies the proposed fit.
* **The sun and 400.** Remove the shared م and ر from the two place words, then cancel ب against the preposition. The equality reduces to **غ − (ش + ق) = قدوسيتك**. The middle sum is 400. In the ordinary alphabet [the Báb gives 400 for the sun and for ت](../when-four-hundred/README.md). Substitution gives 1,000 − 400 = 600. Calling 600 six times the value of the initial ق points out an interesting property of the sixth term. It does not make another successful prediction.
* **An earlier 602.** The [Book of Names X.4](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4093&lang=original) gives an expression involving *witr* and a deduction. Counting وتر minus the letter د gives 606 − 4 = 602. Counting **دال** in full gives 571. Keeping the article in الوتر yields 633 or 602. The [earlier comparison](../alignments/witr.md) documents both the textual basis and the ambiguity. [X.5](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4120&lang=original) has rāʾ and bāʾ, 202. In the 602 reading the difference follows immediately. Subtracting ر + ب from و + ت + ر − د leaves ت because 6 − 4 − 2 = 0. Neither address specifies the place words.

Subtraction has historical precedent in [chronograms](https://www.iranicaonline.org/articles/abjad/). A [different reading of *witr* in a commentary on the Qayyūm al-asmāʾ](https://hurqalya.ucmerced.edu/node/161) concerns 11. An especially close [prayer of the Báb](https://oceanoflights.org/bab-japa-11-10-fa/) mentions a dawning place, a setting place and later the prefixed word for holiness. It uses **مطلع** rather than **مشرق** for the first image. See also [the sequence starting in ¶1003](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1003&lang=original). In the indexed Arabic, Persian and English sources checked we found no explicit earlier statement of the precise equality. That leaves priority open.

## Does the relation travel?

**Seven further groups exchange the first words in different works. None repeats the fit.** We required a match in a distinct pair of works involving Bahá’u’lláh to support the proposed rule. The only cross-author change swaps the two attributes while keeping the first words in place. The four Bahá’u’lláh groups in the first row are grammatical variants of an acknowledgment formula.

| What changes between works | The Báb | Bahá’u’lláh | Between the two Authors |
|---|---:|---:|---:|
| First words only | 4 including the original | 4 | 0 |
| Following attributes only | 6 | 2 | 1 |
| Both | 7 | 5 | 0 |

A second **602** in [a different prayer of the Báb](https://portlandiator.github.io/PI_browser/?id=BB00206&paragraph=7&lang=original) deserves attention. Here holiness is *second* in the calculation and there is a whole intervening clause. Its number depends on where we draw the phrase boundary. A further observation in a prayer of Bahá’u’lláh uses [a different number and a different rule](../the-middle-number/plan.md). All the individual cases, including the weak ones, are in the [comparison notes](exchanges.md).

This is a link between words we can already read. We have no instruction here for finding their order or recovering additional language.

## Reproduce

Use Python 3.12, the [pinned PI Browser collection](../partial-inventory/snapshot.json) and the repository files. From this directory run `python3 -B verify.py /path/to/PI_browser/data/collection`. The program recreates eleven data files in a temporary directory, compares them byte for byte and checks the primary comparisons by direct enumeration. The test was set down [before counting the alternatives](https://github.com/empyrien/wordofgod/blob/2463842f627b510215d38e489dd26180a5a5f51a/research/measure-of-rising/plan.md), after noticing 602. Two independently written implementations agree on the counts.

[Petition arithmetic](values.py) · [Search](exchange.py) · [Tests](verify.py) · [Counts](counts.csv) · [Exchange groups](groups.csv) · [Every pair of coordinates](exchanges.csv) · [Every isolated fit](matches.csv)
