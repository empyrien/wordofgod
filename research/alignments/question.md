# A candidate name for the circle of the question and answer

[Manuscript plan](question-plan.md) · [Numerical plan](fifteen-plan.md) · [Earlier worked example](../order/anagram.md) · [Code](fifteen.py) · [All 13 comparisons](results/fifteen.json)

**The Báb describes extracting a reply from the letters of a question.** A disputed word may name the circle used by practitioners. One copy suggests a connection with four places of number. This reading needs an experienced manuscript reader. Even on that reading, none of the tested arrangements reproduced the worked reply.

### Start with the sentence

In [Book of Names XIX.13, ¶5285](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5285&lang=original) the Báb describes people obtaining the answer from the question without adding or losing a letter. This is a report about practitioners. In the surrounding discussion He mentions multiple ways of proceeding, including a figure associated with هو. Read the [full context](https://oceanoflights.org/bab-kitabi-asma-19-13-ar/) before drawing conclusions about the religious standing of the methods. It cautions against making such means the criterion of truth.

The issue in the [earlier report](../order/guidance.md) was what immediately follows the word for circle. We tried to recover the inventory’s reading نضعية. Here is enough detail to check it without relying on our interpretation.

| Place | Visual check |
|---|---|
| [INBA 29, PDF 294](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=294), left, written p. 586, lines 7–11 | The online text and inventory give something like نضعيه. The image is difficult. I cannot establish the name independently from this scan. |
| [Bayanic E 71](https://bayanic.com/lib/scan/sacred/Point/Asma/four/ASMA-E-071.jpg), left, line 6 | I see the several uprights of الا before a tooth with a low point. This could be bāʾ. There are marks above the loop and a heavier medial stroke. I would not silently supply the dots. The following passage includes او يزيد حرفا where the inventory has و يزيد حرفا. |
| [Other manuscript, scan 452](https://archive.org/details/Kitabul-Asma/page/n451/mode/1up), line 15 | After the uprights there is a short lower bar, a loop with points above, a thick wedge, then another low bar and a terminal letter. I tentatively read **الايقغية**. The mark over the putative ghayn is especially uncertain. Compare the hand’s بغير on scan 455, line 11. |

[Frame 70](https://bayanic.com/lib/scan/sacred/Point/Asma/four/ASMA-E-070.jpg) reaches material corresponding to ¶5274. E 71 resumes near ¶5284. This jump does not tell us where or when an omission occurred. [E 72](https://bayanic.com/lib/scan/sacred/Point/Asma/four/ASMA-E-072.jpg) carries ¶¶5286–87, and [E 73](https://bayanic.com/lib/scan/sacred/Point/Asma/four/ASMA-E-073.jpg) has the next gate. Scans 450–451 of the other manuscript include intervening text and 453 has gate fourteen. Check by local words and headings. The order of the collection as a whole is different.

AI readers given the handwriting without the proposed solution did **not** independently give the full conjecture. Two noted the yāʾ and qāf shapes on 452. Alternatives included a division like الا يقع and a reading involving يقين. The E readings included الابقنية, الافقية and الابقية. The INBA reading was also unsettled. These are competing impressions from the same photographs, not independent textual witnesses. **Do not change the edition on this evidence.**

### Why test that reading?

The four letters ا ي ق غ have values 1, 10, 100, 1,000. [BB00047 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=11&lang=original) gives the places. Compare [the Cambridge-based edition](https://oceanoflights.org/bab-camb-21-044-060-ar/) with the inventory’s ايقع and the division الا يقع nearby. Also see [BB00067 ¶¶18, 22, 26](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=18&lang=original) and [BB00288 ¶6](https://oceanoflights.org/bab-camb-21-060-063-ar/). Such variation gives a reason to look closely at the disputed word. It cannot resolve it.

Those four values have 15 nonempty subset sums. We already had a question and reply each containing exactly 15 letters. There is **no instruction in this paragraph** assigning the letters to these sums. The following is an explicit test of that proposal, with the answer already in view.

| [Berlin, folio 137v, lines 6–8](https://content.staatsbibliothek-berlin.de/dc/1737970457-0278/full/full/0/default.jpg) | Reading restored from [BB00506 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=11&lang=original) |
|---|---|
| Question | متی یکون موت ا ق اس ی |
| Answer | یموت یوم کان یقاس ت |

Count the final ت. The total of each is 1,154. Repeated letters allow **96** mappings that produce exactly this answer when there are no restrictions on the permutation. We asked whether a simple geometry would give one of them.

| Order or relationship | Best result | Mean best on shuffled letters | Tail including ties |
|---|---:|---:|---:|
| Permute the four coordinates, 24 ways | 5 of 15 letters | 4.25 | .3876 |
| Every invertible binary linear map, 20,160 ways | 8 of 15 | 8.57 | .9676 |
| Preserve neighbors differing in one coordinate, best of all 96 | 14 of 28 pairs | 11.42 | .1021 |
| Preserve neighbors on a 3-wide grid | 10 pairs | 7.90 | .1390 |
| Sort by abjad, all allowed starts and directions | 4 of 15 | See file | .9940 |
| Sort by groups of decimal places instead | 5 of 15 | See file | .7561 |

The binary maps are modern comparisons. Each of 9,999 shuffles keeps the letter inventory and gets the same opportunities to maximize. Every one of the thirteen Holm-adjusted values is 1. No rule here earns a test on unknown prose. The broader scan found eight paragraphs with forms of the group and 22 loose question-and-answer matches, including [BB00032 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=8&lang=original) and [Bahá’u’lláh, BH01733 ¶5](https://portlandiator.github.io/PI_browser/?id=BH01733&paragraph=5&lang=original). These did not supply a second worked alignment or a route for moving the letters.

### A separate calendar check

The numerical portion from يوم to the final ت gives 698. If the question concerns Ḥájí Mírzá Áqásí, if the end is [1 August 1849](https://bahai-library.com/chronology/1849), and if the interval is in solar days, the question should date to **3 September 1847** or **4 September** counting inclusively. See [Quinn’s biography](https://bahai-library.com/pdf/q/quinn_bahai_encyclopedia_haji_aqasi.pdf#page=2) and the less precise dating in [Encyclopaedia Iranica](https://www.iranicaonline.org/articles/aqasff-ujuli-mnsz-adras-ivxni-ca/). I have no independent date for the question. This is a check someone can falsify, not confirmation of a prediction about the minister.

A useful next contribution would be an image from a different transmission, with the disputed word and enough of the same hand’s writing to distinguish bāʾ from yāʾ and ʿayn from ghayn. Another mathematical rearrangement would leave that uncertainty untouched.
