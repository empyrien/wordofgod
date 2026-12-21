# Firstness and lastness in two prayers

The Báb’s [*Book of Five Modes*, ¶628](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=628&lang=original) places holiness with lastness and self-subsistence with firstness. In [the sermon catalogued under Bahá’u’lláh, ¶6](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=6&lang=original), the inventory pairs beginnings with self-subsistence and ends with holiness. The **two associations survive a change of order and grammar** if one allows the difference between firstness and beginnings, lastness and ends. The passages do not give a universal assignment. Another prayer puts self-subsistence with **ends**.

| Passage | First phrase | Second phrase |
|---|---|---|
| Báb, *Panj Sha’n* | مطلع قدوسیتک فی اخریتک | ومشرق قیومیتک فی اولیتک |
| Working gloss | The dawning place of Thy holiness in Thy lastness | The rising place of Thy self-subsistence in Thy firstness |
| Bahá’u’lláh, *Khuṭbiy-i-Ṣalavát* in the inventory | ببدایات قیّومیّتک | و نهایات قدّوسیّتک |
| Working gloss | By the beginnings of Thy self-subsistence | And the ends of Thy holiness |

Both مطلع and مشرق in the Báb’s line evoke **rising**. Calling the first of them “setting” to fit the [other two prayers](../petition-words/two-names.md) would alter the evidence. In this passage He has just asked for a mirror. It continues with two more pairings, beginninglessness in outwardness, then endlessness in inwardness. The sermon does not supply these two further clauses in the proposed form.

## The check on actual pages

* In [the reproduction, p. 184](https://bayanic.com/lib/scan/sacred/Point/PanjModes/panj187.jpg), read lines 11–14. An AI reader given the page without the expected words read all four pairings. The [typeset text on image 148](https://oceanoflights.org/file/Bab-BKW-12.pdf#page=148) agrees about the two under comparison. Independence of these editions is unknown.
* In [Princeton 3, folio 121v](https://iiif-cloud.princeton.edu/iiif/2/98%2Fdc%2Fc3%2F98dcc3fd5373421981fa5a3a8e10b6a1%2Fintermediate_file/full/full/0/default.jpg) look at the **right page, third line**. I favor قدوسيتك by comparison with the printed text. A reader working from the detail alone read فردوسيتك, suggesting paradise, and also read “lastness” and “firstness” in that order. A second, given very small details first, read سبك in both, yielding a different word division. The two details do not give us an independent confirmation of the entire line. None of these differences establishes a variant by itself.
* For the [sermon, Princeton 22, 60r](https://iiif-cloud.princeton.edu/iiif/2/39%2F1b%2F5f%2F391b5f248e064ca8a0304477948e856a%2Fintermediate_file/full/full/0/default.jpg), the word at the left edge is difficult. [The collation](../petition-words/witnesses.md) explains why we provisionally read “ends”. The claim above concerns documented readings, with uncertain manuscript details. A Friday prayer in another volume would appear to simplify matters, but it falls in a range [excluded from the Báb’s authorship](https://afnanlibrary.org/inba-volume-58/).
* In [BB00485 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00485&paragraph=3&lang=original) the explicit wording **وبدايات احديتك ونهايات قيوميتك** pairs beginnings with oneness and ends with self-subsistence. In [BB00038 ¶35](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=35&lang=original), even the phrase “the ends of the beginning of Thy self-subsistence” shows why a neighboring word can be misleading.

## What happened elsewhere

We set aside the nine works that supplied the examples. The [declared comparison](plan.md) kept 612 other main representatives by the Báb and 11,410 by Bahá’u’lláh. These are works already used in other searches. The test compares short forms in Arabic script, not all possible ways of expressing these ideas.

| Test in those other 12,022 works | Result |
|---|---|
| Exact possessed words such as “Thy firstness” | No match to any of the four attributes |
| Also admit the specified nouns such as “beginnings” and “ends” | Nine positions, **zero** pairings as assigned |
| Use “His” in place of “Thy” | Seven positions in the broader comparison, no assigned pairing |
| All 24 assignments given the same words | Two tie at one work with two links. The other 22, including the proposed one, score zero. |

Only **one other passage** scored two links for any arrangement. In the Báb’s [*Ṣaḥīfiy-i-Há’íyyih*, ¶31](https://portlandiator.github.io/PI_browser/?id=BB00055&paragraph=31&lang=original) the text uses “manifestations of Thy self-subsistence” and “inward realities of Thy holiness.” These same four words occur in the *Book of Five Modes* in [¶282](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=282&lang=original), a different passage of the source book. The two winning assignments rely on exactly this one pair. Their unused assignments can change freely. Of the nine outside occurrences, eight pair manifestations or manifestation with self-subsistence and one gives inward realities with holiness. This is a description of formulaic language. It does not establish dependence between the prayers.

**Did that parallel tell us what to read next?** [We set down four content words](continuation-plan.md) before comparing the following phrases directly. [None was in its expected position](continuation.md). The same attribute appears one phrase later. The reproduced page preserves the displacement.

## How to check

[Links](links.csv) · [Pairs and quartet](together.csv) · [Controls](all-complements.csv) · [All assignments](assignments.csv) · [Totals](summary.json)

In the files, attributes 1–4 respectively denote self-subsistence, holiness, beginninglessness and endlessness. Endpoints 1–4 are firstness, lastness, outwardness and inwardness, including the explicitly admitted related nouns in the broader run. Thus 13 and 24 are the two actual links in the outside pair. Each position is one-based. The slot named attribute in the control file is zero when the word merely has the matching suffix. The wider run includes the narrow run. Additional heads are counted separately. Three spellings of a head in context each admit two parses after normalization, counted once per occurrence. Mechanical matches can cross a phrase boundary. At ¶282 the word **وبطونات** belongs with the following attribute even though a proximity check also links it to the preceding one.

From this folder use Python 3.12 and the [pinned PI collection](../partial-inventory/snapshot.json).

```sh
python3 -B verify.py /path/to/PI_browser/data/collection
```

The verifier recreates seven data files in a temporary folder, checks independent counts and exercises all eight conjunction-spacing variants. The assignments and their ties are descriptive. There is no significance test for the observed similarity.
