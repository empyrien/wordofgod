# Two words recovered in the Báb’s Book of Five Modes

The [digital text at ¶1290](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1290&lang=original) reads **الشمخ المتشامخ**. The [next short line, ¶1293](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1293&lang=original), reads **البهج المتباهج**. In both places a familiar Arabic pattern suggests a word between the two. We wrote down both predictions before looking at the corresponding pages of the printed edition.

| Digital pair | Predicted middle word | Where to compare |
|---|---|---|
| الشمخ المتشامخ | **المشتمخ** | [Printed p. 370, second line from bottom](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj373.jpg) |
| البهج المتباهج | **المبتهج** | [Printed p. 371, first line](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj374.jpg) |

Both predicted forms appear in the scans on our reading. The images are small and individual dots can be hard to distinguish. The evidence concerns two differences between texts. The print could be a source of the digital version. The scans do not establish which words appeared in the Báb’s original manuscript.

## How the predictions work

The Báb varies three related words after قل ما شاء الله من ذلك. For example, [¶1273](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1273&lang=original) gives القرب المقترب المتقارب. Take the three letters ق ر ب after the article and place them in the Arabic patterns المفتعل and المتفاعل. For ب ه ج the same procedure yields المبتهج and المتباهج. The last word in the digital pair was already visible. Only the middle word was predicted.

The rule was in our [initial plan](protocol.md) as a baseline before reading the continuation. We then selected the only two short lines there and [recorded the two predictions](gap-protocol.md) before checking the print. The plan files are local records of the order of work, without independent time stamps. The selection was deliberate. The two hits do not estimate success for arbitrary omissions.

In [¶¶1221–1300](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1221&lang=original), 73 of 80 openings have exactly three written letters after ال. The simple rule reproduces **both following words in 55 of 73** digital passages, counting the two incomplete lines as misses. In the earlier sixteen examples the figures were 13 of 15 eligible. This descriptive comparison uses written letters, ignores special spelling and assimilation rules, and makes no claim to identify every root. The 80 passages continue a series of 96. The closing pair [¶¶1299–1300](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1300&lang=original) moves from distance to nearness, then tells readers to reflect on the two.

## What failed

The Báb mentions deriving similar expressions with سبحان الله and الحمد لله in [¶1199](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1199&lang=original). We expected both formulas to introduce new runs of the sixteen endings in ¶¶1205–1220. Neither begins a paragraph in ¶¶1221–1304, even allowing an initial قل. Both predictions score 0 of 16. There are no aligned openings for the conditional comparison. No complete ending or last word from that list recurs as a paragraph ending anywhere in the window. The passage supports a way to form new words. It does not specify where a new list will occur.

## A count one short of sixty

In the same section [¶1197](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1197&lang=original) says عدد السین twice, once for each kind of invocation. The letter س has the abjad value 60. The spelling سين gives 60 + 10 + 50 = 120. Since the text names each series separately, sixty per series is the more direct reading.

| Opening | Counts by printed page | Total |
|---|---|---|
| بسم الله | [p. 364](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj367.jpg) has one then eighteen rows of three. [P. 365](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj368.jpg) adds three and two. | 60 |
| بالله الله | P. 365 has one then sixteen rows of three. [P. 366](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj369.jpg) adds three rows of three and one. The count statement follows on lines 4–5. | 59 |

The two series total **119**. [¶¶1194–1196](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1194&lang=original) give the same totals if one instance each of باله الله and بالله ا لله counts with the second formula. No invocation has been added.

Our [earlier prediction from the scans](count-protocol.md) put القريبات in position 52 of the second series between القروبات and المقربات. It missed. The digital reading there is المقربات. It has القریبات in position 50 and القیروبات in 51. The first series has three consecutive القروبات at 48–50, the second just two at 48–49. Repetition explains the local difference in length in this transcription. It does not tell us which spelling or number of repetitions is original. We also initially misread the handwritten count phrase. The digital wording is عدد السین.

## Sources and reproduction

The [printed index](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj003.jpg) places الأقرب on day 14. [The appended register](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj457.jpg) and the opening on p. 364 support that identification. The [older working list by Stephen Lambden](https://faculty.ucmerced.edu/slambden2/03-THE%20BAB/HAYKAL-BAB/K-PANJ-SHA%27N.htm) instead lists *akmal* at p. 365. The printed index marks the preceding day’s *akmal* unavailable. [Denis MacEoin, pp. 93–94](https://bahai-library.org/pdf/m/maceoin_sources_babi_history_proofed.pdf#page=105) discusses the five missing groups in this edition, the daily register and the repetitive use of Arabic roots. We found no earlier discussion of these two specific differences in the sources checked.

Run [check.py](check.py) with Python 3 and the path to PI_browser/data/collection/original-0.tar. The default uses the neighboring PI_browser checkout. The program reads only BB00005, numbers nonempty lines, and reproduces the digital counts and word predictions. Check the print visually at the links above. The BB00005 file used had SHA-256 `75fa7b59dd750c833e3fbb8249f83db5e5a892daf3b31867ef30182f742406cb`.
