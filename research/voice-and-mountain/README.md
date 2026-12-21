# Can an image predict a missing consonant?

**The most informative reading came from one of the exceptions.** A letter of the Bayán descends on a mountain. The Báb and Bahá’u’lláh share two small additions to an older verse. The next words diverge. [Compare the three readings and their manuscript witnesses](mountain.md).

![The Qur’an says a mountain. The Báb and Bahá’u’lláh both add an oath and every mountain. Bahá’u’lláh changes what descends and the mountain’s response.](mountain.svg)

## A test the general rule failed

The [previous study](../the-two-bows/README.md) found a strong preferred order for two similar expressions when **both** appear. Could we choose between them when just one appears? We covered the letter ض or ش in each eligible spelling. Five older examples supplied the rules. Before measuring accuracy we [recorded the method](https://github.com/empyrien/wordofgod/blob/822442eb9bfaf3dd465ce30e57780103d885ddda/research/voice-and-mountain/plan.md), set aside the works that furnished pairs, and kept each first call separate from later repetitions. This is a new measurement in familiar collections.

| Nearest cue within three positions | Guess | Correct in the Báb | Correct in Bahá’u’lláh | Total |
|---|---|---:|---:|---:|
| Neck | ض | 1/1 | 77/77 | 78/78 |
| Voice | ش | 2/3 | No calls | 2/3 |
| Face | ش | 0/4 | 1/32 | 1/36 |
| Heart | ش | 1/2 | 5/12 | 6/14 |
| Mountain | ش | 4/4 | 2/6 | 6/10 |
| All | | 8/14 | 85/127 | **93/141** |
| Better constant for the same works | | 7/14 | 119/127 | **126/141** |

**Why a small probability can accompany a failed test.** All 15 actual ش cases fall within the 63 predictions of ش. Randomly assigning those 15 cases to the 141 positions would do this with probability C(63,15) / C(141,15), about 0.000002. But the rule raises 48 false alarms to find those 15. Choosing ض every time is 33 answers better. The study required a gain of ten percentage points over the better constant as well as a small tail. It lost 23.4 points. Repeated language also limits the randomization comparison.

* Of 11,668 remaining nonempty works of the two Authors, 670 had marked words. The rule called 154 of 855 positions, leaving 701 uncalled including two ties. In 529 of the 670 works it never made a choice. The first call per work yielded the 141 rows above.
* Keeping one first call per masked context gives 85/130 versus 119/130. Extending the radius to nine gives 101/182 versus 163/182. In the separate ‘Abdu’l-Bahá comparison it ties at 29/35 and loses 30 to 32 at nine. [Counts for every subset](totals.csv) · [Coverage](coverage.csv) · [Each cue](cues.csv)
* One reason “face” does poorly is grammatical. A prayer can describe someone bowing **before Thy face**. The face need not be what bows. The one successful face call, [BH11796 ¶4](https://portlandiator.github.io/PI_browser/?id=BH11796&paragraph=4&lang=original), is different. The reader is told that humility can be seen **in their faces**. Even a mountain can take the other letter, as in [BH00183 ¶17](https://portlandiator.github.io/PI_browser/?id=BH00183&paragraph=17&lang=original), «علی الجبل یخضع لاسم اللّه».
* [BB00076 ¶13](https://portlandiator.github.io/PI_browser/?id=BB00076&paragraph=13&lang=original) prints خضعت الاصوات. In [INBA 98, p. 179, lines 12–13](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=181) the short verb above the end of the line appears to start with a dotted bowl. We cannot confidently reconcile it with that reading. We retain the error and separately omit it. No proposed correction earns a point.
* A second diagnostic treats ة as ه when **excluding** works that contain pairs. This removes one scored work of Bahá’u’lláh, BH00137, and the lone neck error in the comparison, [AB04589 ¶4](https://portlandiator.github.io/PI_browser/?id=AB04589&paragraph=4&lang=original), where خاضعة خاشعه contains both expressions. The original filter misses the former because of ة. Removing both the questionable voice and the additional paired work still leaves 93/139 versus 124/139. [Sensitivity table](sensitivity.csv)

## Reproduce the study

Run `python3 -B verify.py /path/to/PI_browser/data/collection` with Python 3.12 and the [pinned inventory](../partial-inventory/snapshot.json) from this directory, retaining earlier sibling studies. The [primary script](images.py) reads the earlier pairs. The [supplementary script](variants.py) reads the saved first calls and runs the spelling and quotation checks. The [verification](verify.py) regenerates each output, compares bytes, checks scope and tests the probability by a second calculation. A separate implementation agreed on the principal results.

[First calls](first.csv) · [Every call](calls.csv) · [Works set aside](excluded.json) · [Additional exclusions](further-exclusions.json) · [Direct and near echoes](echoes.csv) · [Phrase locations](anchors.csv) · [Phrase totals](anchor-counts.csv) · [The mountain in context](mountain.md)

All coordinates are one-based within the normalized inventory. Direct echoes deliberately include the earlier works. The missing-space check, collation, search for shared changes and comparison of later clauses are descriptive follow-ups. Neither predicting one consonant nor finding a literary parallel recovers any new Arabic or Persian instruction.
