# Two dated closings in the correspondence to Amín

**A note for the inventory editor.** [BH00109](https://bahai-library.com/inventory/BH00109/) is catalogued for Abu’l-Ḥasan-i-Ardikání, Ḥájí Amín, with a date of 1 Rabí‘ II 1303 AH. On the evidence below that date applies to its last part. It would be useful to flag an earlier closing between [¶24 and ¶25](https://portlandiator.github.io/PI_browser/?id=BH00109&paragraph=24&lang=original) and a possible postscript at ¶39. There may be good reasons to retain one record.

## Read the two openings together

In the electronic version an end marker, *intahá*, is immediately followed by a new invocation. In each handwritten collection there is further text before that invocation. A writer calling himself a servant greets the friends and asks that they be made as steadfast as a mountain. He mentions the service of ‘Alí-Akbar Big (the name follows the volume 26 transcription), offers a benediction, signs as Khādim and dates the letter. Collation marks follow. Then the new invocation opens a letter that mentions Qum.

| Where to look | Volume 15 | Volume 26 |
|---|---|---|
| ¶¶1–24 | [p. 33](https://afnanlibrary.org/d/inba_v015/?page=18) to p. 42 | p. 33 in the companion file. The scan passes from [pp. 28–29](https://afnanlibrary.org/d/inba_v026/?page=16) to [pp. 34–35](https://afnanlibrary.org/d/inba_v026/?page=17). |
| First closing and new opening | [pp. 42–43](https://afnanlibrary.org/d/inba_v015/?page=23) | [pp. 42–43](https://afnanlibrary.org/d/inba_v026/?page=21) |
| ¶¶25–38 and the break at ¶39 | [p. 48](https://afnanlibrary.org/d/inba_v015/?page=26) | [p. 48](https://afnanlibrary.org/d/inba_v026/?page=24) |
| Final date | [p. 50](https://afnanlibrary.org/d/inba_v015/?page=27) | [p. 49](https://afnanlibrary.org/d/inba_v026/?page=24) |
| Index, under Amín | [index leaf](https://afnanlibrary.org/d/inba_v015/?page=221) | [index leaf](https://afnanlibrary.org/d/inba_v026/?page=221) |

## What could be predicted?

The first date reads **6 Rabí‘ I 1303**. Two AI readers were shown the respective openings and endings in the images without the electronic text. They recognized a closing, signature and new invocation. They did not agree perfectly on the name, day and year. The transcription of 15 carries the day. The transcription of 26 lacks the digit, although the image reader found it there. This is a reading to check, particularly before using these dates for a chronology.

After seeing that first closing and the last date of the electronic record, we [set out what to expect](amin-plan.md) on the later leaves and in the indexes. This was a test of the location of a **known date** in the manuscripts.

* The last close does read **1 Rabí‘ II 1303** where predicted, at or just before the start of the following item on p. 50. Both collections have a division on p. 48. The text says that two further letters arrived before the present letter was sent. A postscript would explain this. The break does not establish a third independent Tablet.
* The stronger prediction of separate, clearly headed index entries got only partial support. There are smaller references to 43 and 48 in the grouping for Amín, including the earlier starts at 28 and 33. They are not clear independent headwords.
* The [library describes the connection between these collections](https://afnanlibrary.org/inba-volume-26/). Agreement between them does not supply two independent lines of transmission.

## Why the counts differ

The exact screen in 26 gives 161 complete tokens. This counts a split signature, date words and two tokens marking collation. Numerals disappear under letter normalization. The approximate screen in 15 yields 170 tokens with an edge fragment and two words of difference in the electronic record. It catches the earlier end marker as well. The two intervals agree over 565 of the 591 normalized letters in the shorter interval by ordered exact runs. These are measurements of related spans with different edges.

The first and second parts align separately with gaps of 596 and 610 letters in 26 and 15. These are boundaries from full-section edit alignments. The exact local detector finds 591 letters in 26 because it can share identical edge letters. The second and third parts abut. A first attempt at locating pages missed a marker of the form `*** ص *** 33` in a companion file and incorrectly started the comparison on p. 36. The [revised program](focus.py) recovers the page tags and verifies that the letter stream is unchanged. The typed division in 15 still lands on p. 49, where the physical page gives p. 48.

No complete matching closing turned up in another prepared record. Longest common whole-word runs were 11 and 15, both in BH00122. The opening samples for the second and final parts gave maxima of six and nine words. The [alignment results](focus/amin.csv) and [checks](focus/checks.json) give all intervals. The [public browser update](current/delta.json) did not change the record.

The writer of a covering letter, the speaker inside a quotation, the person addressed and the person who copied the whole sequence can be different. These extra words should not be assigned to Bahá’u’lláh on the inventory prefix alone. The next useful comparison is with British Library Or 15731 at .233x, .250 and .266. Those are catalogue leads only. No pages from that volume were examined here.
