# When parallel wording predicts a missing phrase

Two predictions about the Báb’s *Kitáb al-Ḥujja II* had different outcomes. The fixed forecast in **paragraph 12** matches a passage printed by E. G. Browne in 1892. In **paragraph 9**, a longer reading exists in the expected place, but the words we proposed are wrong. Both examples concern variant readings of existing prose.

## The two words at the third step

[Forecast of 16 December](https://github.com/empyrien/wordofgod/blob/edc2974c0b7718961a04ac6ac3b92647801de428/research/order-clues/successors-variants-plan.md) · [Earlier unresolved check](../order-clues/successor-audit.md) · [Inventory, ¶12](https://portlandiator.github.io/PI_browser/?id=BB00063&paragraph=12&lang=original) · [Browne, printed p. 473](https://bahai-library.com/pdf/b/browne_catalogue_manuscripts_one.pdf#page=42)

The passage first pairs a day and a person, for instance “in the day of Noah, Noah.” A later series does the same with descriptions. Read **بعد** as “after.” One “after” occurs in each half of the first pair. Two occur in each half of the second. Then three, then four. The descriptions on either side of each pair let us ask whether the first half has lost anything.

| How many times “after” occurs | First half in the inventory, after وفي يوم من | Second half after من | Both halves in Browne |
|---:|---|---|---|
| 1 | يظهره من | يظهره من | يظهره من |
| 2 | يظهر من | يظهر من | يظهر من |
| 3 | **gap in the comparison** | يظهر من | **يظهر من** |
| 4 | يظهر من | يظهر من | يظهر من |

The inventory has **وفي يوم من بعد بعد بعد من يظهره الله**. The forecast was **وفي يوم من يظهر من بعد بعد بعد من يظهره الله**. That longer sequence appears in Browne’s printed Arabic, line eight of the extract. The difference is **يظهر من**. The sentence supplied a natural way to predict the missing words without assigning them numbers. We retain the object ending **ـه** in the pair with one “after.” Changing it to make all the verbs alike would conflict with both readings.

Browne identifies the quoted text as **BBF. 3, item 18, f. 84b**, following the opening printed on [p. 472](https://bahai-library.com/pdf/b/browne_catalogue_manuscripts_one.pdf#page=41). This is a printed transcription of a specified leaf. We have not checked the handwriting on that leaf. [The other reproduced page, lines 4–5](https://bayanic.com/lib/scan/sacred/Point/Hujjat/hujat06.jpg) did not establish the full reading in the earlier check. The new comparison meets the exact wording forecast in a published reading. The requested direct manuscript check remains open. It cannot tell us that the inventory dropped two words present in its own source, which version is earliest, or whether an editor regularized a repeated line. The discovery here is the match to an earlier forecast. The reading itself has been public since 1892.

## A different third passage where the words were wrong

[Forecast for ¶9](https://github.com/empyrien/wordofgod/blob/58bab43ec89b86fabf44d1d4d9489dca26969e5e/research/the-third-clause/plan.md) · [Inventory ¶9](https://portlandiator.github.io/PI_browser/?id=BB00063&paragraph=9&lang=original) · [Page 3, last lines](https://bayanic.com/lib/scan/sacred/Point/Hujjat/hujat04.jpg) · [Page 4, first two lines](https://bayanic.com/lib/scan/sacred/Point/Hujjat/hujat05.jpg)

The lengths of the seven clauses in the inventory are **16, 16, 13, 16, 16, 16, 16** written words. All except the third have **إلا ذات** followed by a form of the noun with an ending. The short clause has only **قَدَرة** in the corresponding slot. The prediction was **قدر إلا ذات قدره**. We also specified **قدرة إلا ذات قدرته** as a secondary possibility.

The other page gives a fuller clause. Two readers who were not told the expected words read the end of one line and start of the next approximately as **من قدرت إلا و ب / قدرة**. The first term appears to end in an open tāʾ. The second has a rounded ending with a short mark above. The exact ending and any possessive sense need editorial review. The decisive point is the same in the six surrounding clauses. This witness repeatedly uses **إلا و ب** where the inventory has **إلا ذات**. Joining wāw and bāʾ as one token or separating them also changes the length. Neither forecast matches. Browne’s extract above does not include this paragraph.

[Searching all 12,312 available BB and BH originals](counts.md) found all seven openings and seven refrains in this one paragraph. Other passages attest the order of the seven concepts without this frame. We have no reason to project the exact substitutions into another passage. These two studies measure what the parallelism can recover, without treating repeated words as independent successes or supplying a new theological interpretation.

## Check both accounts

The [corpus verifier](verify.py) regenerates all six outputs for ¶9. The [second check](paired_days.py) reads the eight sequences directly from the pinned inventory and compares the disputed parts with the manual readings of Browne. The page itself is the authority for the printed words. The script cannot check the original leaf.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection
python3 -B paired_days.py /path/to/PI_browser/data/collection
```
