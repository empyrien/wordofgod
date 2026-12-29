# A peacock’s cry and the beat of wings

The [first search](birds.md) missed **تشهّقت** in the sermon itself, **تشهّق** in [BH00759 ¶¶20–21](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/days-remembrance/5) and **تشهیق** in a Persian passage. Widening the spellings brought out two different patterns. **The cry often identifies the bird. It tells us much less about the next line.**

## Three arrangements of five sounds or movements

The [second plan](wings-plan.md) fixed a [list of spellings](wings.txt) before counting. R stands for forms like رن, G for غن, K for كف, D for دف, S for شهق and P for صف. Attached و and ف are allowed. The letters identify written candidates, including homographs. [The program](wings.py) did not require a bird anywhere in the passage.

| Work | Order in the shortest span containing all five | Words including both ends |
| --- | --- | ---: |
| [Sermon of Salutations ¶21](https://iiif-cloud.princeton.edu/iiif/2/21%2F77%2F9e%2F21779e09a8bf43ffa8625b4e8d3023b2%2Fintermediate_file/full/full/0/default.jpg) | R G K D S | 40 |
| [BH11741 ¶2](http://bluefin.live/wp-content/uploads/2022/08/NLAI.BH1_.pdf#page=332) | S G K R D | 27 |
| [BH07539 ¶¶2–3](https://portlandiator.github.io/PI_browser/?id=BH07539&paragraph=2&lang=original) | S D K R G | 76 |

Only these three already known works qualify within 100 words, even when requiring just S, D and K in any order. BH11741 uses later occurrences of singing and ringing and depends on the disputed reading دفا. Within this limit the sermon’s full order occurs nowhere else. Only the Persian text gives **S D K P** in that order within the limit, in 22 words. Its copy in INBA 23 gives the same four in 22 and all five in 75. See [all spans](list/wings-sites.csv), [ordered searches](list/wings-ordered.csv), [minimum widths without the limit](list/wings-widths.csv) and [counts](list/wings-counts.csv).

In [INBA 23, p. 50, upper right](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=44), the repeated Persian **در** introduces action nouns. The peacock is in تشهیق (a separate reader saw تشهق), the birds in تدفّف, the houris in تکفّف and the nightingale in تصفّف. Later come the dove’s ترنّی and rooster’s تغنّی. The nouns distribute the movements among several performers.

## Why consider wings?

Compare the Báb’s [BB00155 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00155&paragraph=8&lang=original) in [INBA 98, p. 31](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=33) and [Princeton 2, image 168](https://iiif-cloud.princeton.edu/iiif/2/91%2F6f%2Fb8%2F916fb8c0be28420dba376ec65e1729ac%2Fintermediate_file/full/full/0/default.jpg). In **صاحت بما صاح ديك** the first verb is feminine. The rooster is the subject of the second verb. Later the peacock is the natural antecedent for both singular verbs in **إذا دف في جو الهواء واستكف في منطقة السماء**. The next image, **كلما يحرك جناحيه**, explicitly mentions moving its two wings. That makes a wingbeat plausible for دف here. The inventory spells دفف. The sense of استكف remains less certain.

INBA appears to have **في كل صف** where Princeton may have **في كل وصف**, a difference between a row and a description. A separate reading by Claude Code also distinguished these phrases. Even the apparent parallel with spreading wings is insecure. In this work the shortest span containing S, D and K is 329 words, rising to 350 with P. The image helps interpret a word without supplying the Persian sequence.

## Given the cry, what follows?

Outside the families that suggested the comparison, [the six-position search](list/wings-summary.csv) located S near 4 of 14 peacocks in Bahá’u’lláh, 1 of 22 in the Báb and 7 of 44 in ‘Abdu’l-Bahá. **All twelve immediately precede the peacock.** This was known before [the next forecast](cry-plan.md) asked how many *other* words follow تشهق. The target was at least half peacocks.

| Inventory | Peacock immediately after تشهق | After any S form |
| --- | ---: | ---: |
| Bahá’u’lláh | 3/5 | 4/10 |
| The Báb | 1/2 | 1/23 |
| ‘Abdu’l-Bahá | 6/6 | 7/11 |
| Combined | **10/13** | **12/44** |

Allowing an attached conjunction makes no difference here. Three of the ten spell peacock with one wāw and seven with two. The exceptions are **الأكوان** in BH10348, **أهل** in BH00144 and **من** in BB00074. The same letters need not be a finite verb. In [AB00529 ¶3](https://portlandiator.github.io/PI_browser/?id=AB00529&paragraph=3&lang=original), **أسمعهم تشهق الطاووس** means “let them hear the peacock’s cry”.

No S immediately precedes any of the 902 doves or 143 roosters in the remaining inventory material. By comparison, [the song forms G](list/cry-first.csv) immediately precede 114 doves and six roosters in BH, four doves and two peacocks in BB, and eight doves in AB. Restricting the comparison to [families with one bird type](list/cry-families.csv), the narrower spelling gives 2/8 peacock families against 0/528 other families in BH, 0/3 against 0/13 in BB and 2/36 against 0/90 in AB. The 53 transcribed volumes yield 2/5 occurrences, in volumes 28 and 98. The earlier collections of Shaykh Aḥmad and Siyyid Káẓim have no exact تشهق. Allowing the conjunction gives two instances of وتشهق, both in SK077, neither followed by a peacock. This small comparison leaves inherited usage entirely possible.

**The neighbouring song forecast failed.** In the 25 words on either side of the ten phrases only BB00240 and AB00007 give G or R. Adding forms containing غرد or دلع finds AB11879 and AB00723, still only four of ten. [BH01771 quotes BB00240](roles.md). Although the former was excluded, the latter supplied one of the ten matches. There is textual overlap with the material that suggested the test. The different copies leave the singer uncertain.

For checking individual readings see [all sites](list/cry-sites.csv), [following words](list/cry-after.csv), [bird comparisons](list/cry-birds.csv) and [totals](list/cry-totals.csv). Run [two_peacocks.py](two_peacocks.py) and [wings.py](wings.py) with arguments `RAW PREPARED OUT`, then [cry.py](cry.py) with `RAW PREPARED OLDER_TSV OUT`, using Python 3 and an existing output directory.
