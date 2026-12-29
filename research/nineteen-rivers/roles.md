# Who sings and who calls?

In a passage quoted by Bahá’u’lláh, the rooster sings and the birds call. In two manuscripts of the Báb’s commentary, the rooster calls and the birds sing. **A third manuscript of the commentary gives the same distribution as the quotation.** This matters because the two electronic texts alone could suggest that the change occurred in the act of quoting.

## Four readings

[BH01771, printed p. 210](https://bahai-library.com/bahailib/326.pdf#page=218) names the Primal Point and introduces words from “one of his books”. [Zaynu’l-Muqarrabín, quoted by Mázandarání](https://tabarestan.info/pdf/ketabxane/gmgik/zohurolhaq-j6sh.pdf#page=124), identifies the opening sermon of the commentary on the Súrih of the Cow. Compare [BB00240 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00240&paragraph=8&lang=original). The [forecast](voices-change-plan.md) was made after seeing the contrast in the inventory. Both checks succeeded, first in print and then in a copy of the commentary.

| Witness | Before الديك | Before الطيور | After نقر | After بالخيط | After استقام | يا أهل البيان |
| --- | --- | --- | --- | --- | --- | --- |
| [INBA 86, p. 68](https://www.datocms-assets.com/74307/1659041206-inba_v086.pdf#page=71) | صاح | غنّت | في الناقور | البديعة البيضاء | نور كلمة الحمراء | yes |
| [INBA 98, p. 26](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=28) | صاح | غنّت | في الناقور | البديعة البيضاء | على العرش نور كلمة الحمراء | yes |
| [Princeton 40, image 6](https://catalog.princeton.edu/catalog/99131595485706421) | غنى | صاح | الناقور | البيضاء | على العرش نور الحمراء | yes |
| [Printed quotation](https://bahai-library.com/bahailib/326.pdf#page=218) | غنّ | صاح | الناقور | الدرّيّ البيضاء | على العرش نور الحمراء | no |

The table regularizes spelling but preserves Princeton’s apparent **غنى** beside printed **غنّ**. A separate reader (Claude Code) given four unidentified images grouped the voices the same way and was less sure of the word before البيضاء. The two INBA copies appear to read البديعة. Princeton agrees with the quotation in several places but retains the address to the people of the Bayán. No line of descent follows from this grouping.

The verbs precede their subjects. With the broken plural **الطيور**, the feminine singular **غنّت** and masculine singular **صاح** are both possible. The change involves agreement as well as vocabulary. Each version then gives the [peacock’s cry](wings.md) at the rising of Cancer and **غنّت الورقاء**, the dove sang. These fixed neighbours make the change of singer easy to locate. See [the rising and setting passages](horizon.md) for the earlier failed prediction, the other copies and the limits of dating the preface. Finding another reading leaves the earlier score unchanged.

## Which assignment would ordinary usage suggest?

The [adjacent words](list/horizon-actions.csv) in other families give a preference. The counts below use [the search rules](voices-change-plan.md) on either side of each noun. They include action nouns such as صياح as well as verbs.

| Other families | Rooster with call | Rooster with song | Birds with call | Birds with song |
| --- | ---: | ---: | ---: | ---: |
| The Báb | 3 | 0 | 0 | 6 |
| Bahá’u’lláh | 3 | 7 | 0 | 11 |
| ‘Abdu’l-Bahá | 4 | 0 | 0 | 4 |

The other Báb examples favour the INBA assignment. Yet the unusual **صاح الطيور** is legible in Princeton. Choosing the common reading would erase evidence of variation.

## Can indirect associations choose between two assignments?

The broader [test](roles-plan.md) used a program proposed and written by Claude Code. The input contained 11,658 BH works with 4,516,307 words, 651 BB with 1,639,670 and 10,902 AB with 2,104,133. [The program](roles.py) excluded nine familiar works and their families and blanked shared runs of eight words. It inferred possible verbs from related inflections and possible nouns from forms with and without the article.

Within a paragraph it sought two verb and definite noun pairs up to eight positions apart. In the difficult test the agreement classes had to match. None of the four possible verb and noun combinations could occur within six positions in another BH or BB training family. To connect a verb to a noun indirectly, the program looked for another noun used with that verb, then another verb used with both nouns. Each of the three links required a different outside family. It compared the two assignments, giving more weight to rare intermediaries and abstaining on ties.

| Test inventory | Eligible cases | Decisions | Families with decisions | Grammar control families | Control families with direct evidence hidden |
| --- | ---: | ---: | ---: | ---: | ---: |
| BH | 9 | 7 | 7 | 12 | 11 |
| AB | 45 | 19 | 17 | 1 | 3 |

**Neither reached the required 110 families.** The [counts](list/roles-counts.csv) support no claim about prediction accuracy. The two controls also had very little material. Even a much larger test would need to distinguish subjects from objects and check where inflections or conjunctions obscure a match.

Seven [cases marked mismatch](list/roles-cases.csv) gave only the exchanged pairing in the transcribed volumes. They represent five distinct comparisons. Three involve **ظهرت الأثمار … برزت الأسرار** in BH00128 ¶23, BH00910 ¶6 and BH08592 ¶2. The program orders the pairs for comparison, so the output need not preserve reading order. An opposite pairing somewhere in a volume is insufficient to identify a variant of the same sentence. That requires [a separate comparison of the surrounding words](role-versions-plan.md).

Run `python3 -B roles.py` for the artificial checks and [`python3 -B test_roles.py RAW PREPARED OUT`](test_roles.py) for the inventory comparison. The bird counts come from [horizon.py](horizon.py), with [instructions here](horizon.md#replay).
