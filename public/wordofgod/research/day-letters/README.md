# Who is “that Letter” on days 11, 12 and 14 of the Book of Five Modes?

The [day-register study](../day-register/README.md) found that the Báb’s Book of Five Modes (BB00005) calls the figure of each day «ذلك الحرف», “that Letter”, and that his register names this figure for days 3 to 9: Muḥammad, ‘Alí, Fáṭimah, Ḥasan, Ḥusayn and Muḥammad al-Báqir. For days 11, 12 and 14 the register says only “as before”. Counting the Imáms’ names had found no support for the order going on. This study asked readers who knew neither the day nor the register to name the figure from the passages themselves, with the six known days as controls.

**Result: the passages do not tell who the Letter is, so the question stays open.** Only 1 of 12 readings of the control days named the register’s figure, far below the nine that the protocol required. So no test day can be called resolved. The readers counted the ordinal of the Letter (“the fourth Letter”, “the fifth Letter”) as a place among the Fourteen, and they followed images of Karbalá wherever they appeared. Both readers of day 11 named Ḥusayn, but the same pair named Ḥusayn for day 9 as well, where the register has al-Báqir. Day 12 has one paragraph with «حرف», and it holds only the rule of mention. Day 14 has no clue that both readers saw. The order through the Imáms (Músá, al-Riḍá, al-Hádí) is neither confirmed nor contradicted. The register remains the only key.

## What was fixed in advance

The [protocol](protocol.md) was written before any paragraph of the test days was opened in this session. It names what was known beforehand, including the day-11 passage that points to Ḥusayn, and fixes two predictions: **O**, the order through the Imáms, and **H**, Ḥusayn for day 11 only. It also fixes the passages, the readers, a reliability rule on the controls (at least 9 of 12 readings right) and what counts as resolved (both readers name the same figure).

The fixed phrase «ذلك الحرف» turned out to stand in one paragraph on days 3, 11 and 14 and in none on day 12. Before any packet was read, addendum 1 of the [protocol](protocol.md) widened the unit to every paragraph with a word containing «حرف», plus the paragraph after it, up to 16 per day. [`frozen.sha256`](frozen.sha256) and [`frozen-addendum1.sha256`](frozen-addendum1.sha256) hold the protocol before and after.

## Reading

[`kit.py`](kit.py) built nine packets from the pinned Partial Inventory text, one per day, under random two-letter codes ([`packets.json`](packets.json), [`key.json`](key.json)). The packets held 2 to 22 paragraphs. Four Claude Opus 5.5 subagents read them: readers 1 and 2 had days 3, 5, 7, 11 and 14, and readers 3 and 4 had days 4, 6, 9 and 12, in opposite orders. They were given the [instructions](reader-instructions.md) and nothing else. [`score.py`](score.py) mapped each answer to a figure and checked that the quoted evidence stands in the packet. All 51 quotations did.

| Day | Role | Register | Reader A | Reader B | Agreed |
| --- | --- | --- | --- | --- | --- |
| 3 | control | Muḥammad | Fáṭimah | ‘Alí | no |
| 4 | control | ‘Alí | Ḥasan | Ḥasan | Ḥasan, wrong |
| 5 | control | Fáṭimah | Ḥusayn | **Fáṭimah** | no |
| 6 | control | Ḥasan | Ḥusayn | Ḥusayn | Ḥusayn, wrong |
| 7 | control | Ḥusayn | ‘Alí | cannot tell | no |
| 9 | control | Muḥammad al-Báqir | Ḥusayn | Ḥusayn | Ḥusayn, wrong |
| 11 | test | (O: Músá) | Ḥusayn | Ḥusayn | Ḥusayn, not resolved |
| 12 | test | (O: ‘Alí al-Riḍá) | cannot tell | cannot tell | no |
| 14 | test | (O: ‘Alí al-Hádí) | cannot tell | ‘Alí | no |

Control readings naming the register’s figure: 1 of 12. Reliability rule: not met. Prediction O: not supported on any day (unresolved, not contradicted). Prediction H: not supported (the reading of day 11 agrees with it, but the rule on the controls fails). [`results.csv`](results.csv) has every answer with its notes, and [`result.json`](result.json) the totals.

## Why the readers failed

The wrong answers came about in two ways, and both are seen in the readers’ own notes.

- **Ordinals.** The book numbers the Letters by the day and not by the Fourteen. Day 3 has «یا حرف الثالث» (¶337), day 4 «حرف الرابع» (¶426, ¶463) and also «حرف الثالث» (¶383), day 5 «حرف الخامس» (¶494), and day 6 «حرف الخامس» (¶684) and «حرف الهاء» (¶637). In six of the eight readings of days 3 to 6 the reader counted that number along the list of the Fourteen and came out one or two places late. The day-register study had already noted that the numbering is not consistent. It cannot be read as a place in the list.
- **Images of Ḥusayn.** Day 9 (al-Báqir in the register) has, in ¶934, the saying that none was born after six months but John the Baptist and Ḥusayn son of ‘Alí, and that his counterpart is to be sought among the people of the Bayán. Day 11 has, in ¶¶980–981, “what was decreed for the word Ḥá’”, a House of Light that a million souls enter each year, and people from the villages who covered “the eye of the light” on the first day. Both readers took each passage to name the Letter. In day 9 the register shows that it does not. So the same images in day 11 cannot settle that day either.

## Read afterwards

As the protocol planned, I read the three test packets myself. This is description, and no test belongs to it.

- **Day 11.** ¶980 addresses the namesake of that Letter “in the Furqán” and says that the name of Light (النور) was the name of the one he is named after. ¶¶980–981 then speak of Ḥusayn’s martyrdom, shrine and burial, without his name. ¶1086, the Persian close of the day, says only that the Letter is to be mentioned “after the mention of the two Words”, within the limits set for the Letters before it. Read with the register’s recipient, Ḥusayn-i Vahhábí, the address fits a man named after the Imám Ḥusayn. That makes it a statement about the recipient’s name, as the day-register study suggested, and does not show that the Letter of the day is Ḥusayn. It does not support the order through the Imáms either.
- **Day 12.** ¶¶1191–1192 give the rule of mention: five times by night and day, “the number of Há’”, with a fine of red ruby, as on days 7 and 9. No figure is named.
- **Day 14.** ¶1304 has the same rule. ¶1367 speaks of “the station of nearness of the ‘Alid reality in the Furqán and the Sín-letter in the Bayán”. That would fit an ‘Alí, and the order through the Imáms gives ‘Alí al-Hádí. But the ‘Alid reality is the Imáms’ station in general, and one of two readers read it so. This was seen after the readings and is a lead, not a result.

## Limits

- The readers were language models of one family, as in the earlier studies. On the controls they did worse than a reader who simply knew the order would. Readers who know the Báb’s terms, or who are people, might do better. But the failure came from what the passages say, and not only from how they were read.
- The unit was every paragraph with «حرف» and the one after it. Clues further away were not given. Days 12 and 14 had only 2 and 6 paragraphs.
- The text is the typed text of the printed edition, which is itself a modern copy. No manuscript was read.

## What this changes

The text of the day does not name its Letter, and a reader cannot recover it from the passages that mention the Letter. Its ordinals follow the day and not a list of persons. For days 3 to 9 the figure is known only from the register. For days 11, 12 and 14 it is not known at all. The guess that the order goes on through the Imáms is still a guess. It could be settled by a manuscript of the register with fuller entries for these days, or by the Báb’s letter BB00334 if a fuller copy carries on past day 9. The [frontier](../frontiers.md) is updated.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md). `kit.py` writes the four reader files beside `key.json` and `packets.json`; the reader files are not kept here, as they are the packets in the four orders of `key.json`.

```sh
python3 kit.py COLLECTION .
python3 score.py key.json packets.json readings.json results.csv result.json
```

[`readings.json`](readings.json) has the four readers’ answers as returned.
