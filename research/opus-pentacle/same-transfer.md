# Does the equality sum recur in another prayer?

**No in all six eligible pairs.** A different test of the *length* of a list in a third copy of the prayer for Mūsā ibn Jaʿfar succeeded. A prediction about its wording failed. That disagreement helps distinguish two kinds of variation.

## Four prayers of light

The [observed relationship](same.md) has two parts. Of 28 words in a prescribed order, fourteen match a second list in place. Giving the matched places the values of the corresponding Eastern abjad letters yields 1,000. The [plan](same-transfer-plan.md) and [clarifications](same-transfer-notes.md) fixed both requirements before computing the following six comparisons. The individual words were already available in [prior work](../nineteen/lights.md).

| Prayer A | Prayer B | Same place, same word | Sum |
|---|---|---:|---:|
| Red | Green | 16 | 3,913 |
| Red | Yellow | 15 | 3,358 |
| Red | White | 20 | 4,582 |
| Green | Yellow | 13 | 3,058 |
| Green | White | 19 | 5,288 |
| Yellow | White | 12 | 3,448 |

The order is Red [BB00227](https://portlandiator.github.io/PI_browser/?id=BB00227), Green [BB00181](https://portlandiator.github.io/PI_browser/?id=BB00181), Yellow [BB00212](https://portlandiator.github.io/PI_browser/?id=BB00212), White [BB00254](https://portlandiator.github.io/PI_browser/?id=BB00254). The [words and locations](light-words.csv) reproduce the four sets of 28. Restricting equality to words ending in ك has no effect here. One near count in each direction (15, 13) has a sum more than 2,000 away from the target. Even allowing **any two** yes/no decisions about equality to change, [no primary pair](light-pairs.csv) can hit both targets. This bound also covers single substitutions at these positions. A displaced or missing line could affect many positions. The references locate the prayers in a common source, Cambridge F.14. I have not checked those folios against the inventory.

The [other orders](light-offsets.csv) give 0/1,344 jointly, counting six pairs, both orientations, 28 offsets and four value orders. These are controls, not 1,344 independent tests. None of [99,999 shuffles](light-null.csv) could produce 14 matches because the counts were held fixed. The proportion attaining at least the observed number of joint successes (zero) is one. Within one of the count and five of the total, 46 shuffles had a qualifying pair, or 49 with the first six positions frozen. The actual comparisons had none.

In the [15-prayer check](light-eligibility.csv) BB00681 supplies one more complete 28. Comparing it to the four colors in the order above gives 5, 8, 6 and 8, with no joint hit. BB00141 and BB00664 have missing words. Even the incomplete BB00141 versus BB00681 with 14 matches totals 3,714. No interpolation.

## Another twenty-eight

The [wider search](same-screen.csv) covered 650 further Báb records and 11,661 Bahá’u’lláh records. One other maximal consecutive list of 28 possessives passed the mechanical screen in the first set and none in the second. The alternating variants yielded none. That leaves **zero** eligible independent pairs for the [wider test](same-candidates.csv). Empty opportunity does not count against the hypothesis.

The list is in [a prayer for Mūsā ibn Jaʿfar](https://portlandiator.github.io/PI_browser/?id=BB00451&paragraph=2&lang=original), the [seventh Imam and ninth of the fourteen holy figures](https://al-islam.org/brief-history-fourteen-infallibles/ninth-infallible-seventh-imam). It comes between مظهر and اذ انك. The name identifies the person. The ordinal depends on which series is being discussed.

The [two earlier images](../paired-invocations/witnesses.md) differ. Before looking at [Princeton 3](https://catalog.princeton.edu/catalog/99131595489406421), I [predicted](kazim-plan.md) that one of those readings would recur in full. I got the count and the absence of قضائك right, then missed both words after قدرتك.

| Copy | Number | Between قدرك and اذنك | Two after قدرتك |
|---|---:|---|---|
| [INBA 58, pp. 109–110](<https://www.datocms-assets.com/74307/1659042403-inba_v058.pdf#page=111>) | 28 | — | قوتك · شأنك |
| [Collection 3, p. 77, right](<https://bayanic.com/lib/scan/sacred/Point/Collection3/Collection_3.pdf#page=42>) | 29 | قضائك | قولك · مسائلك |
| [Princeton 3, f. 76v, right](<https://iiif-cloud.princeton.edu/iiif/2/7e%2Fc5%2Ff0%2F7ec5f01815c345178c9f7ff6d61737a4%2Fintermediate_file/full/full/0/default.jpg>) | **28** | — | قولك · مسائلك |

Read the last five lines of p. 109 and the top of 110, the lines around 7–8 of p. 77, and lines 20–24 on the right of Princeton image 81. Spellings in the table are normalized. The first pair means approximately “Thy strength, Thy affair” and the second “Thy speech, Thy questions.” The latter pair also supplies the names of [months 14 and 15 of the Badíʿ calendar](https://www.bahai.org/library/other-literature/publications-individual-authors/bahaullah-new-era/13). See the [calendar and stage comparison](kazim-copies.csv). Twenty-six entries agree across all three when the extra word is given its own space. One cannot infer the reading of either disputed place from the other one. The genealogy of these copies is unknown here.

The Princeton series has **all nineteen month names in order**, with five extra terms following Will and four more after Loftiness. The insertion is recognizable from the [seven stages of creation](../paired-invocations/joint-plan.md). The sequence starting at Will in Collection 3 has all seven. The two shorter copies have six. The calendar comparison in the table labels the correspondences, leaving the extra place blank where a witness lacks it.

The [test preserving positions](kazim-tests.csv) never shifts a list or shortens the 29. The two 28s agree at 26 places worth 5,695. The inventory matches INBA 58. Both shorter lists agree with the first column of the original prayer at places 1–6 (21) and the second at 1–7 (28), as one would expect of a common opening. Replacing an editorial spelling in the second column changes neither answer. Only the comparison of the two columns used to form the hypothesis reproduces 14 and 1,000.

### Replay

Use the pinned collection and the working directory of this study. The [three transcriptions](kazim.py) are normalized readings from the images, without conjunctions or diacritics. No image is distributed. The [source hashes](kazim-sources.csv) identify the files read.

```sh
python3 -B light_sum.py ../../.work/collection ../../.work/light-replay
python3 -B more_lists.py ../../.work/collection ../../.work/light-replay
python3 -B kazim.py ../../.work/comparison-replay
```

The last script reads the checked-in [search result](same-extents.csv) and [slots](waw-slots.csv). Compare them to a fresh extraction before relying on the transcription. The image check and the shared terminology are evidence about the structure and transmission of these prayers. Neither specifies how to read an additional sentence.
