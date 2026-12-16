# A word in the middle of two prayers

Take [the fifth verse of the Fātiḥa](https://quran.com/al-fatihah/5), in which the speaker turns to God in worship and asks for help. In the Arabic text of two prayers attributed to the Báb the verse opens up in the middle. The closing request waits while a series of other actions takes place. At the center of each series comes **نرجو**, “we hope.”

The longer expansion has exactly **100 written letters**. The shorter one has **46**. Both have an unexpected numerical property that is easy to check. It gives us a concrete question about how the prayers were composed. So far it has yielded no additional passage of text.

## Read the Arabic

Each cell below is one address and one verb, in reading order from the top down. Spelling is normalized as in the [computational text](stage.py). A blank cell indicates a difference in length. The rows align the opening, center and close, without implying a physical grid.

| Role | [BB00299 ¶59](https://portlandiator.github.io/PI_browser/?id=BB00299&paragraph=59&lang=original) | [BB00413 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00413&paragraph=6&lang=original) |
|---|---|---|
| First half of the verse | اياك نعبد | اياك نعبد |
| First insertion | واياك نسجد | واياك نسجد |
| | واياك نقنت | |
| | واياك نخشع | |
| | واياك نخضع | |
| Middle | **واياك نرجو** | **واياك نرجو** |
| | واياك نسبح | |
| | واياك نقدس | |
| | واياك نوحد | |
| Last insertion | واياك نكبر | واياك نسئل |
| Second half of the verse | واياك نستعين | واياك نستعين |

Read down the first column of Arabic. The first and last groups contain 8 and 11 letters, together the 19 letters of the verse. Every intervening group starts with the same six letters واياك ن. That leaves three letters that can change. Nine groups of nine letters add 81. In the shorter prayer three groups add 27. We count just the material from اياك نعبد through واياك نستعين. The longer paragraph also has the introductory سبحانك اللهم, another 11 written letters. There is more text around the shorter passage too.

## Cut exactly in half

| Prayer | Count through the ن of نرجو | First three letters of the second half |
|---|---|---|
| Longer | 8 + 4 × 9 + 6 = **50** | رجو at 51–53 |
| Shorter | 8 + 1 × 9 + 6 = **23** | رجو at 24–26 |

**Where the cut falls is automatic.** With any odd number 2k + 1 of nine-letter inserts, half the total length is 14 + 9k. The opening eight letters and k full inserts leave six letters of the middle group. The same cut would work for virtually any four-letter verb here. What needs explaining is the choice of the verb.

In ordinary eastern abjad, the values of the two outside groups are 158 and 678. Their four words therefore average (158 + 678) / 4 = **209**. The three letters that start the second half have exactly that value. ر is 200, ج is 3 and و is 6. The **whole** verb counts 259. We have a reason to separate its initial ن here, since the ن stays the same throughout the series.

We looked up 209 among all four-letter forms starting with ن in the Báb’s material, with these two works and another comparable list left out. Among 498 distinct spellings, **only نرجو fits**. The same lookup in Bahá’u’lláh’s 625 spellings also returns only نرجو. Outside those vocabularies, 27 three-letter strings over 28 letters have this value. The word became unique because of the restrictions. Neither lookup shows that a reader could infer the restrictions unaided.

## What was actually predicted?

* [Before the longer passage was examined in detail](https://github.com/empyrien/wordofgod/commit/5483b34), two forms, نوحد and نكبر, were forecast from the preceding نسبح and نقدس and their spacing. Both were present. The run ending with these four actions is found elsewhere in the Báb's writings. This is how the longer passage came to our attention.
* [The first account](nine-by-nine-plan.md) gave all nine insertions as a forecast for another full-length example, including the middle word نرجو. No second expansion of that length turned up. [The mean was noticed while exploring the first example](nine-controls-plan.md).
* After finding a **three**-insertion case by its shape, [the shorter forecast](three-inserts-plan.md) specified نسجد نقنت نخشع. Only **one out of three** was right. One of the other pre-recorded rules placed نرجو at the center and also got one out of three. The recorded language prediction and the discovery of shared arithmetic are different claims. It would be misleading to call this a blind success of the mean.
* A related list in [BB00130 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00130&paragraph=10&lang=original) gave **1/8** exact forecasts. It has a different opening, 79 letters, and نحمد in the middle.
* [The test on different source phrases](nine-controls.md) found **no other example with the required structure**. Even with the structural restrictions relaxed, the 13 cases allowing an unambiguous word prediction in the Báb’s and Bahá’u’lláh’s collections yielded no hits.

There is an older verbal parallel. The order “we worship … we prostrate … we hope” occurs in [a qunūt reported by Ibn Abī Shayba, no. 31695](https://khzanah.com/books/333/text/ar/451), with different words between these actions. That gives the Báb a familiar devotional sequence to draw on. It does not require the calculation. We have no statement from the author prescribing a square or this arithmetic, no independent estimate of how often such a relation should arise in comparable prayers, and no basis to claim historical priority.

## Check the readings before interpreting a difference

* The long form is in [Phelps, volume 27, p. 152](https://www.bahai-library.com/pdf/p/phelps_inventory_vol_27_The-Bab-Misc.-works-of-the-Chihriq-period-%281848-1850%29.pdf#page=167). The PI Browser and the Inventory print here transmit the same unreviewed text. The cited manuscript is Cambridge University Library, Browne F.20, ff. 6r line 12 to 7v line 8. [Browne's catalogue, p. 61](https://bahai-library.com/pdf/b/browne_catalogue_oriental_manuscripts.pdf#page=81) describes the book. Its leaf and line counts cannot authenticate the word sequence. The actual leaves are still needed, particularly the two very similar verbs before نرجو.
* For the short form compare [Phelps, volume 15, p. 124](https://www.bahai-library.com/pdf/p/phelps_inventory_vol_15_The-Bab-Early-Writings-of-the-third-period-%28Maku-1847%29.pdf#page=139) with [Tablets, image 55, bottom](https://bayanic.com/lib/scan/sacred/Point/Tablets/taba55.jpg) and [Majmūʿih, image 66](https://www.h-net.org/~bahai/areprint/bab/M-R/majmuih1/athar066.gif). In both images I read the same sequence including نرجو. In [Qismatī, printed p. 15](https://www.h-net.org/~bahai/areprint/bab/M-R/qismati/as24.jpg) the continuation at the left is small and harder to read. I would not rely on the margin alone. These images check the wording. Their genealogy is uncertain. Each appearance still counts as the same prayer.
* The third list has a preliminary reading تسجد in [Phelps, volume 24, PDF p. 79](https://www.bahai-library.com/pdf/p/phelps_inventory_vol_24_Anticipation-of-He-Whom-God-Will-Make-Manifest-%28Chihriq-1848-1850%29.pdf#page=79). Changing the dots to give نسجد would align its first verb with the two prayers, leaving its different middle and the later misses in place. No change has been made.

Spaces, vowel marks and shadda are excluded in both counts. Counting the doubled yāʾ of each إِيَّاكَ twice would by itself add 11 letters in one example and five in the other. Expanding every other gemination would change the totals further. The square belongs to one convention of **writing**. A nine-by-nine array is a way of displaying those equal widths. There is no evidence that the manuscript was arranged that way.

Run [verify_100.py](verify_100.py) with Python alone to recount the long example. [Both sequences and the forecasts](three-inserts.json), [the searches, controls and close cases](nine-controls.md) and the [policy for differences in transmission](witness-tolerance-plan.md) are available for checking.
