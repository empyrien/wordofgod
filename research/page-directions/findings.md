# Directions to position writing or handle a written object

One masked context met the requirement that both readers identify the **same writings at the same positions**. In the Báb's commentary BB00047 ¶37, four dots are to be placed above and four apparent alifs below a point in the figure. This came from the comparison group designated as reported placement. Both machine-selected placement sites, from another already studied diagram, produced reader disagreement. Two other cards agreed on wrapping or folding an object carrying writing. The results concern instructions for specific objects.

## Census and comparisons

[Fixed protocol](material.md) · [Automatic census](results.json) · [Reader scores](reader-scores.json)

Claude Code ran the screen on the [pinned inventory](../partial-inventory/snapshot.json), 23,211 records with text, 8,260,110 words. The records by ‘Abdu’l-Bahá contribute to the automatic counts, while the comparison and masked packet concern the Báb and Bahá’u’lláh. All 15 invented checks passed. The agate engraving calibration was found and neither ring comparison was machine-labelled as placement.

There were no automatic occurrences of paired places in either author. Five Báb occurrences of `two_places` belong to one family and collapse to two sites. Bahá’u’lláh had none. The two sites were both presented to readers. The remainder of the 23 cards came from other candidate labels and known comparisons, under the planned caps.

The two separate masked AI sessions started in fresh contexts using gpt-6.2-sol and gpt-6.1-sol low and received all cards in generated order. The custodian saw the first few words of a sample during setup and checked the key before session assignment. Readers received neither the key nor catalogue identities. This involved limited custodian exposure; the ratings are AI judgments.

| Cards | Both levels 3–4, same pairs | Other cards |
| --- | ---: | ---: |
| Main placement labels, 2 | 0 | 2 |
| Other labels and known passages, 21 | 1 | 20 |
| Total, 23 | 1 | 22 |

The displaced-window comparison covers 636 families of the two authors. One family has two places only near the writing direction, one only at the displaced position, and 634 in neither; there are zero in both. Two unequal families fall below the preregistered minimum of six, so there is no p-value.

## Whole-paragraph readings

After scoring, the full paragraph of the pinned original-language text was read.

- C04, 3/3, [BB00047 ¶37](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=37&lang=original). Recite names and a prayer transmitted from ‘Alí over nineteen days. Fill the middle of the circles with what is described as square or rectangular forms having five corners, a geometrically ambiguous expression, and write four dots above and apparently four alifs below the point in all of them. The form translated as alifs also admits a reading concerning thousands. The passage presents the practice as accessible to whoever desires divine bounty. Both readers agreed on the dots, alifs and their positions, without a prescribed writing sequence between the two. The full wording thus supports literal placement even though the automated label was reported placement. The custodian separately confirmed the wording in [the Cambridge-based published transcription](https://oceanoflights.org/bab-camb-21-044-060-ar/). The catalogue lists CMB F21, pp. 44.16–60.17, no. 06 for this commentary. This is a new explicit paragraph-level lead in the prose studies checked, though other paragraphs were studied, including the [earlier circles investigation](../order-clues/rings-plan.md). Check the source leaf, drawing and independently attested witness if available.
- C05, P/P, [BH00831 ¶15](https://portlandiator.github.io/PI_browser/?id=BH00831&paragraph=15&lang=original). Bahá’u’lláh directs ablution, facing the Qiblih, recitation of the verse of power in the first line and then the divine names in the second. Wrap the object in devotion, keep it closed and carry it. If opened, repeat the procedure. Placement is described as existing. The catalogue lists BLIB Or15732.309 and published KHSH11.046, AYI2.267x.
- C11, P/P, [BH11677 ¶6](https://portlandiator.github.io/PI_browser/?id=BH11677&paragraph=6&lang=original). Whoever wishes to carry the object should privately recite the verse of power in the first circle, in the position formerly occupied by the Throne Verse, then names in the second circle and the prayer in the central form. Then wrap it while reciting a specified formula nineteen times, keep it shut and carry it. The catalogue gives OSAI I.MMS. The circle arrangement was already part of the motivation.

Both readers agreed D/D on BH00132 ¶26 and BB00483 ¶1. The first explains the eleven-line figure retrospectively; the second describes a figure-shaped epistle with writing in its corners. They did not require a reader to create the arrangement.

## Disagreements

C07 and C09 in [BB00005 ¶¶1417–1419](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1417&lang=original), the known eleven-line figure, received 3/0 and 4/0. The first reader distinguished lines for letter forms and dots, and numbered placements for geometric forms. The second treated the divine legislative voice as excluded. The whole paragraphs specify actual placement: letters and their points are to be put on separate lines, geometric forms distributed across nine further lines, and the first five and following six lines associated with the exterior and interior of the figure respectively. This is the already documented arrangement in [the source study](../forty-and-eight/sources.md). The disagreement remains in the scores. It may involve divergent readings of the distinction between mere theological prescription and making instructions, so a negative claim on these sites would be misleading.

## Reproduction and scope

From the repository root:

```sh
python3 -B research/page-directions/arrangement.py .work/raw /tmp/page-directions
python3 -B research/page-directions/score.py
```

The first command rebuilds the coordinates, comparisons and private original-script packet. The second validates IDs and order in [labels](labels.csv), [first](first.psv) and [second](second.psv), applies the frozen level threshold and the manual agreement on pair identity at C04, and reproduces the retained score JSON. Limited place vocabulary, spelling and close textual windows may omit real directions, including ones conveyed by figures alone. The known diagram and other anchor paragraphs are exposed material. The Cambridge transcription is a second presentation, whose independence has not been demonstrated. Catalogue records do not themselves establish corroboration. No connected newly extracted text or general rule for combining Tablets has emerged.
