# Can the numbers put the points back on a word?

On the [table of nineteen figures](../fourteen/table.md), the number by a name often selects a single spelling if the only freedom is how to point the letters. The method has a sharp limitation. **Neither of the two single corrections it proposed survived a comparison with the other transcription.** The [Princeton grid](witnesses.md) also shows that in at least one case the difference reaches beyond the dots.

## What was tested

The [plan](plan.md) preceded the complete run. The anomalous سنفر had already failed a preliminary calculation. We used the same 19 rows of [Ocean of Lights](https://oceanoflights.org/bab-japa-11-16-fa/) as the earlier [name study](../abjad-weights/name-protocol.md). At each position we kept the basic shape under fixed rules for allowable letter substitutions and tried every combination of points. We allowed neither dictionary lookups nor changes of word boundary. These idealized classes do not represent every hand.

[The 209 positions](pointings.json) admitted 6,022 strings counting each cell separately, with at most 300 per cell. A single solution could be the published word or a different word. Here “same” and “other” refer to the starting transcription. They say nothing about the author’s spelling.

| Test | Same, unique | Other, unique | Tie | No solution | Ineligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Number already agrees with the word | 135 | 0 | 30 | 0 | 0 |
| Of those, at least two possible pointings | 132 | 0 | 30 | 0 | 0 |
| Number disagrees with the word | 0 | 2 | 2 | 37 | 3 |
| All cells, original number | 135 | 2 | 32 | 37 | 3 |
| All cells, reconstructed base times row | 99 | 2 | 21 | 84 | 3 |

For **132 of 162** genuinely ambiguous but arithmetically consistent cells, the number alone picked the published spelling. In that sample a correct solution is guaranteed by selection. Uniqueness is the measurable result. In the 44 problem cells even the existence of a solution is in doubt.

Moving the numbers around each row by one through ten positions gave **4, 4, 0, 3, 3, 2, 2, 2, 1, 9** unique alternatives and zero exact recoveries at every offset. On just the 44 problem cells the counts were **0, 1, 0, 0, 1, 0, 0, 1, 0, 2**. A couple of possible repairs in this group is entirely compatible with a misplaced number. The rotations share the same data. No significance estimate.

## Comparison with the inventory

The [comparison](inventory.json) uses [BB00005 ¶¶1509–1527](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1509&lang=original) after saving the proposals. Six missing positions at ¶1518 leave 203 aligned. Of these 202 have identical normalized names. At 16.11 the inventory adds a tāʾ to مغفر. The two proposed replacements **عقد** for عفد and **فرثش** for فرنس agree with neither inventory spelling. Four other proposed strings in two ties are recorded in the [witness plan](witness-plan.md). Shared sources can explain such close agreement.

The more informative check is [the handwritten grid](witnesses.md). It confirms a predicted **920** where the printed table reads 930 and lets us test the long series with an offset. It does not establish a way to read a previously unknown sentence.

## Reproduce

Save the linked Ocean of Lights page as japa.html. Use the [pinned inventory](../partial-inventory/README.md) and Python 3.9 or later with NumPy. The [enumerator](pointing.py) reuses the earlier page checks, normalization and number assignment. The [alignment](inventory_check.py) compares stored proposals to the second transcription. Both check the saved results by default.

```sh
python3 research/letter-points/pointing.py japa.html
python3 research/letter-points/inventory_check.py japa.html ../PI_browser/data/collection
```
