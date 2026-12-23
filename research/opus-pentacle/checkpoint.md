# Five, nine, nineteen and the shape of a prayer

**Interim findings, 23 December 2026.** We can describe some of the Báb’s choices of words and placement. We have no reliable rule for reading a further sentence. This study records the visible compositions first. All references to paragraph numbers use the [Partial Inventory](../partial-inventory/README.md).

## One word boundary changes the answer

Read [BB00004 ¶¶426–430](https://portlandiator.github.io/PI_browser/?id=BB00004&paragraph=426&lang=original) of the Báb’s *Kitáb al-Jazá’*. Treat each ولله as a beginning and attach isolated conjunctions to the words that follow them. Here is the [count in the catalogue](reckoning-cadence.csv).

| Statements | Words in each | What changes |
|---|---:|---|
| 1–12 | 12 | After the subject come the two words في ملكوت. |
| 13–17 | 10 | Those words drop out for لاهوت، جبروت، ملكوت، ياقوت، ناسوت, five terms with the same sound at the end. |
| 18–24 | 12 | Two words return near the **end**, ذا and a form of the subject. |
| 25 | 14 plus 5 or 6 | The close expands, followed by a second وكان الله clause. |

Thus **nineteen of the first twenty-four have twelve words**. In the first band, the extra words are near the beginning. In the last band the same space is taken up at the other end. That is the more useful observation. It depends on how we count conjunctions, and the three bands have distinct grammatical forms. It does not require the last statement to have nineteen words.

The [original forecast](reckoning-plan.md) got three of four lengths and two of four exact subject echoes right. The exceptions include شئونات → شئون and دلالات → دلائل. The striking totals were seen *afterward*. In [a different prayer, BB00296 ¶40](https://portlandiator.github.io/PI_browser/?id=BB00296&paragraph=40&lang=original), the same five terms recur in order. The [follow-up](reckoning-follow.md) matched 38 of 50 positions, **zero of five pairs of closing words**. See [positions](five-terms-paths.csv) and [other orders](five-terms-orders.csv). In Bahá’u’lláh’s [Súriy-i-Haykal §22](https://www.bahai.org/r/944369815) the five terms occur in a different order, with ruby describing fingers. The repeated ten-word frame does not follow.

### What the manuscripts actually settle

Four separate Opus 5.6 readings per image, no suggested word count. Each row below is **one source**, irrespective of the number of readings. The four sources may themselves be related. The texts have the same sequence of five terms, the two changed echoes and the closing clause. The [saved readings](copy-readings.csv) distinguish the treatment of the universal expression in that clause. Compare the hands and the words for yourself.

| Image | How the four readers wrote the end | Final statement, including the extra clause |
|---|---|---:|
| [Bayanic p. 153](https://bayanic.com/lib/scan/sacred/Point/Jaza/jaza153.jpg) | 4 separate | 20 |
| [MKI 4500, file p. 66](http://bluefin.live/wp-content/uploads/2024/08/MKI-34-Ae-Arabi-4500.pdf#page=66) | 4 separate | 20 |
| [Princeton 9, opening 81 right](https://iiif-cloud.princeton.edu/iiif/2/64%2F1a%2F9b%2F641a9bffb1b743b79285720541e40c0a%2Fintermediate_file/full/3420,/0/default.jpg) | 4 separate | 20 |
| [Princeton 40, opening 163 right](https://iiif-cloud.princeton.edu/iiif/2/80%2F98%2F54%2F8098543670594a2d8bf164801e9baf7b%2Fintermediate_file/full/3420,/0/default.jpg) | 4 joined | 19 |

The [two Princeton catalogue records](princeton-plan.md) attribute both copies to **Mīrzā Muṣṭafā** in 1916 and 1910 respectively. Even for the same named copyist the readers give different counts. In the unvocalized readings the clause is وكان الله علي كل شئ حفيظا or وكان الله علي كلشئ حفيظا, with some spelling variation. These are alternative divisions of the same expression. **The final nineteen is sensitive to spacing.**

* Bayanic pages [151](https://bayanic.com/lib/scan/sacred/Point/Jaza/jaza151.jpg), [152](https://bayanic.com/lib/scan/sacred/Point/Jaza/jaza152.jpg) and [153](https://bayanic.com/lib/scan/sacred/Point/Jaza/jaza153.jpg) have 1, 13 and 11 starts. The catchword at the foot of 151 must be counted only once. Princeton 9 has the same layout in [opening 80](https://iiif-cloud.princeton.edu/iiif/2/ca%2Ffd%2F36%2Fcafd36210d184325890d5f2122bd6550%2Fintermediate_file/full/3420,/0/default.jpg) and on 81. The first six words are visible at bottom right on 80, outside the readers’ left page. On the left compare the last word خبيرا with the end of Bayanic 152. In the Princeton copy it is raised. In Bayanic it sits on the line. The alignment of the text is close, but **do not identify these as a single photograph**. In [the image comparison](reproductions.csv), the expected page yields the highest median local correlation in all three cases, 0.499, 0.524 and 0.552. All other medians range from 0.391 to 0.437. This compares layout and local strokes. No probability of independence or of common ancestry follows from that contrast.
* Princeton 40 has [14 starts on the left of 162](https://iiif-cloud.princeton.edu/iiif/2/27%2F16%2Fab%2F2716ab17262d4dc18252bc64b681796b%2Fintermediate_file/full/3420,/0/default.jpg) and 11 on the right of 163. MKI 4500 has a **crossed-out repetition** from المشية on file p. 65. Its readers retained the canceled words for inspection. They also gave وله for the first opening and joined فيملكوت at another point. Counting raw instances of ولله on that page would hide the different readings. The order of subjects is the more robust comparison. No silent normalization of these exceptions.
* Use [the first](strokes-plan.md), [second](second-copy-plan.md) and [Princeton](princeton-plan.md) protocols to regenerate packets from the cited images. Run `python3 -B ink_results.py NEW.csv` to verify the first replies, assignments and checksums from this directory. It retains doubtful readings but marks doubts and scores the universal expression only when unbracketed. Across 56 control details the required phrase appears 56 times, 52 times clear of brackets. These are repeated uses of one model and three short controls. The machine transcriptions need human collation. The [pixel check](compare_pages.py) takes the source directory and a new CSV filename, with Pillow, NumPy and the indicated originals. It compares 32 disjoint patches per page at matched relative positions with the same local translation allowance for other pages.

## Other checks worth retaining

* [BB00184 ¶¶17–18](https://portlandiator.github.io/PI_browser/?id=BB00184&paragraph=18&lang=original) has nine statements. The first seven share a ten-word pattern. The last seven repeat their closing attribute. The middle five have both features. All [eight reading sessions](stanza-readers.json) agree on the divisions. The sequence also has an ordinary theological explanation. Compare the discussion of badá’ in relation to decree and permission in [Keven Brown’s translations, p. 2](https://bahai-library.com/pdf/b/brown_seven_stages_creation.pdf#page=2). The [strict search](stanza-plan.md) gave no second qualifying stanza for a useful test of generalization.
* The [five-number test](five-numbers-plan.md) distinguished number of repeated beginnings, distance, vocabulary size and letter count. [None of the forty comparisons](five-decisions.csv) passed the multiplicity rule. Some lacked opportunities. That constrains the tested rules only. The known 361-name sequence serves as a check on what the method can see. The correct number of BH inventory entries in this release is 11,661, correcting the figure in the [sufficiency plan](sufficiency-plan.md).
* On the [human figure](body-turns.md), just one of four provisional turns falls at a strong pause in the joined PI reading. Moving the disputed third turn by one word does not improve that count. All twenty readings of the five [separate narrow strips](strokes-plan.md) were low-confidence. There is no basis here for assigning a particular word count to a limb.

## Scope and remaining checks

This is a checkpoint on a research branch. It contains no newly recovered guidance. Evidence still needed includes a check of the Cambridge F.20 witness, independent human readings of the damaged lines, and an audit of the near misses in [the five-number follow-up](five-follow.md). Do not use these observations as an unseen replication sample. Complete the independent replay and the project register before proposing integration.
