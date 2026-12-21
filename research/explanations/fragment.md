# Why the eight words looked better than ordinary prose

[Main comparison](README.md) · [Original plan](plan.md) · [Spelling follow-up](display-plan.md) · [New independent test of the hamza](../word-endings/README.md)

Of 137 works with at least one disjoint interval, a single Tablet, **BH00286**, reached the four needed for an eight-word opening. None reached the eight needed for a continuation. The 147 selected intervals include 109 occurrences of the same pair, Ḥusayn and the Wronged One. This pair supplies all four intervals in the Tablet. Its frequent occurrence alone would not establish that the titles refer to the same person.

## Exact selection

Read the two tokens immediately before each second endpoint, in text order. The paired words below are normalized labels. The selected text is shown with the inventory's spelling.

| Paragraph | Endpoints and positions | Selected positions | Two words |
|---|---|---|---|
| [¶2](https://portlandiator.github.io/PI_browser/?id=BH00286&paragraph=2&lang=original) | Wronged One 10 → Ḥusayn 17 | 15–16 | من سمّی |
| [¶3](https://portlandiator.github.io/PI_browser/?id=BH00286&paragraph=3&lang=original) | Ḥusayn 2 → Wronged One 7 | 5–6 | من شطر |
| [¶25](https://portlandiator.github.io/PI_browser/?id=BH00286&paragraph=25&lang=original) | Ḥusayn 51 → Wronged One 69 | 67–68 | اذ کان |
| [¶36](https://portlandiator.github.io/PI_browser/?id=BH00286&paragraph=36&lang=original) | Ḥusayn 2 → Wronged One 18 | 16–17 | اسمائهم لدی |

Assembled experimental fragment, with the joins marked. It is not a continuous quotation.

> من سمّی | من شطر | اذ کان | اسمائهم لدی

### Replay the selection

From this directory, run [the display tool](render.py) on the [pinned inventory](../when-four-hundred/reproduction.md#replay-from-original-sources). Use the same command with any row of [the comparison key](stream-key.csv). Each range is one-based and includes both ends. The order on the command line is the order the reader sees.

~~~sh
python3 -B render.py "$COLLECTION" BH00286 2.15-16 3.5-6 25.67-68 36.16-17
~~~

Only the words are printed by default. After judgment, add `--reveal` to see the normalized line and up to three neighboring words on each side of every range. These are word forms from the inventory after Unicode compatibility normalization. Consult the source page for punctuation, line breaks and manuscript spelling.

### What the readers saw

The first two readers allowed pieces such as “who was named” and “from a direction”. Both objected to اسمائهم as a possible grammatical subject of کان. The continuous comparison also fared poorly. Both missed the verb قرأنا at its right edge. We kept these judgments, checked the particular words and set a [second reading rule](display-plan.md) before repeating all four arms with fresh readers.

## What the sources resolve

* [Phelps, vol. 103, printed p. 58](https://www.bahai-library.com/pdf/p/phelps_inventory_vol_103_Writings-of-Bahaullah-in-Akka-%281868-1892-year-unknown%29-part-I.pdf#page=71) prints قد حضرت اسمائهم لدی المظلوم. “Their names” is the subject in this paragraph. The reference at the end of the Tablet points to British Library Or 15718.296. We checked the provisional printed text and its transcription. The British Library manuscript page remains unchecked.
* The [official prayer for the friends of Shahrud](https://www.bahai.org/r/583257934) has حضرت اسمائهم. Compare [a second occurrence](https://www.bahai.org/r/757545811) and [تبقی به اسمائهم](https://www.bahai.org/r/626414884). There is also the passive in the [Kitáb-i-Aqdas, ¶40](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6), with the [authorized English](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/5) “that their names may be mentioned before His throne”. A rejection based solely on the carrier of the hamza would reject these genuine usages. No alteration of the source is needed.
* In [volume 103, printed p. 50](https://www.bahai-library.com/pdf/p/phelps_inventory_vol_103_Writings-of-Bahaullah-in-Akka-%281868-1892-year-unknown%29-part-I.pdf#page=63) the continuous control ends with **قرأنا**, “We read”. The next word is کتابه, “his letter”. The normalized form قرانا had lost that hamza. Seeing the source form let both later readers identify the verb. Its connection to the preceding words was still difficult because it begins a new sentence. The second test also supplied a general instruction to consider historical spelling. Differences cannot be attributed to rendering alone.

## What the sources leave unresolved

Two readers saw each version at each stage, independently of the other versions. A 1 means local phrases, a 2 a connected fragment. No reader rated any of these a complete coherent passage.

| Version | First, normalized | Second, source spelling | What the second readers allowed |
|---|---|---|---|
| Fixed last two | 1, 1 | 2, 2 | A person named from a part or direction, followed by a clause about their names being with someone. The last complement remains uncertain. |
| One word earlier | 1, 1 | 2, 2 | A call from the command when their names came before someone. |
| Pairs in order 3, 1, 4, 2 | 1, 2 | 2, 2 | The one who named their names in the presence of one who divided. This requires reading شطر as a verb. |
| Contiguous source | 1, 1 | 1, 1 | A divine title, drinking from a cup and the beginning of the next sentence, “We read …”. |

A historical spelling objection really did obscure one possible reading. The same openness also let both other arrangements take on a meaning. The prescribed line has no advantage, no follow-on block, no independent replication and no claim to religious authority. Choosing the most arresting of the three English readings would overstate the evidence.

**Practical lesson.** Save two representations of the same positions. Use consistent forms to find candidates. Give readers the written forms with their hamzas and other marks. After the first judgments, inspect the original sentence boundaries when calibrating an intact comparison. A fragment can fall across a boundary in genuine prose. [Follow-up on 30 other contexts](../word-endings/README.md)

[All interval coordinates](intervals.csv) · [First prompt](stream.md) · [First assignments](stream-key.csv) · [First readings](stream-readings.csv) · [Display code](display.py) · [Spelling alignment](original.py) · [Repeated materials](display-key.csv) · [Repeated readings](display-readings.csv)

The SHA-256 digest of the volume 103 PDF checked was `cfb38b6af1ed7f82019b4a259452170943deb3479cff250c97501db69a7b3615`.
