# Where the two Bayāns get back into step

**Three subjects run one place apart. At VIII.11 the numbers agree again.** [Nicolas noted an offset in 1914](https://bahai-library.com/pdf/b/bab_nicolas_beyan_persan_4.pdf#page=101). Two readers got the same result without seeing the numbers. They both rejected a rule that we thought would work eleven times. Here is where it broke.

| Persian Bayān, unit VIII | Arabic Bayān, unit VIII | What matches |
|---|---|---|
| 7 | — | Persian heading on printing |
| 8 | 7 | Prayer in a cloak, dress and hair |
| 9 | 8 | Keeping a record of good and other deeds |
| 10 | 9 | Growing up in a community, looking and speaking |
| — | 10 | Personal care, ablutions and prayers under special circumstances |
| 11–12 | 11–12 | Burial, then the place of the beating |
| 13–14 | 13–14 | Ninety-five, then seven hundred |
| 15–18 | 15–18 | Marriage, two financial rules, the fast |
| 19 | 19 | The response on hearing a name |

This table shows topics. The laws are not word-for-word equivalents. For instance the directions for washing the dead differ on three versus five, and a direction about reading 700 verses is distinct from one about repeating a remembrance 700 times. Compare the [Arabic Bayān VIII](https://oceanoflights.org/bab-bayan-arabic-008-fa/) with the Persian [gate 7](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1448&lang=original), [gate 8](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1456&lang=original), [gate 9](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1460&lang=original) and [gate 10](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1470&lang=original).

### What the readers knew

The [first pair](gate-words.md) prompted the prediction. It was not tested. We gave one fresh Claude Code session and one fresh Codex session the remaining Arabic VIII.8–18 out of order, and nineteen Arabic headings from the Persian work in a different order. They were free to decline a match. The readers did not know the proposed displacement. We fixed the [plan](gate-shift-plan.md) before comparing the following gates. These are two model judgments on the same public books. There is no assurance against pretraining exposure.

Both paired 8 with 9 and 9 with 10. Both left **10** unassigned. Both paired 11 through 18 with their own numbers. Thus each made **2 of 11** predicted choices against the specified minimum of eight. They agreed even about where the proposed connection failed. [Responses](data/gate-readers.csv) · [Keys and input hashes](data/gate-cards.csv)

The clearest transition is from [Arabic VIII.9](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=156&lang=original), **من ربى في طايفة**, to [Persian VIII.10](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1470&lang=original), **الّذى ربّى فى الطائفة**. Both introduce a person brought up in the group. [Arabic VIII.10](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=157&lang=original) then opens with care of the mouth after eating. No one-to-one connection with the nineteen headings was apparent to either reader.

### An independent way of comparing the words

Over Arabic rows 8–18 the sum of weighted word similarities was largest at **zero offset**, followed by **+1**, on both comparisons. Against the rubrics, the sums were .724 and .459. Against the Persian explanations they were .234 and .183. The proposed shift beat the same number on only 3/11 individual rubrics and 6/11 bodies. Exact wording misses links that a reader can see. [All offsets](data/gate-offsets.csv) · [All pairs](data/gate-similarities.csv)

### A third ordering

Neither of the two complete maps predicted a third text. In [*Haykal al-Dīn* VIII.7](https://portlandiator.github.io/PI_browser/?id=BB00035&paragraph=149&lang=original) the cloak and hair match the Arabic address. At 8 the direction concerns the *qibla*. At 9 the person brought up in a group returns. At 10 the rules include eating and ablution. At 11 and 12 the burial and beating subjects agree. At **13 and 14**, however, the two counted practices change places relative to **both** Bayāns. [The two counts and their occasions](gate-13.md) qualify this comparison. See [the Báb’s two sections in the image, p. 35](https://bayanic.com/lib/scan/sacred/Point/Din/Haykal/HKL35.jpg). The prepared copy ends with VIII.15. It cannot test IX.10.

For the two tenths in [Arabic IX](gates-map.md), [several manuscripts](printing.md) differ over the repetition of the ordinal. A reference to possessing the Point’s writings even in print does not necessarily repeat an instruction to print them. The correction of an offset by VIII.11 already rules out a simple uninterrupted displacement all the way to IX.10. No missing guidance is recovered by applying a uniform shift.

### Replay

[Reader deck and word comparison](gate_shift.py). Use the [same prepared inputs](README.md#replay), an existing output directory and a private working folder for the primary texts. The eleven X cards and nineteen Y cards share no ordinal labels. The source prose retains its own ordinary counting terms. The analysis stores a few overlapping forms and the scores.

```sh
python3 -B gate_shift.py RAW OUT PRIVATE deck
python3 -B gate_shift.py RAW OUT PRIVATE score
```
