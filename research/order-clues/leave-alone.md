# What if every word belongs?

[Decision fixed in advance](leave-alone-plan.md) · [Code](leave_alone.py) · [Results](leave-alone.json) · [All decisions](leave-details.json.gz) · [Next check](whole-order.md) · [Reproduce](decisions-reproduce.md)

It is possible to pick the right word to remove surprisingly often **if someone guarantees that there is an extra word**. Without that guarantee, a reliable decision is much harder. In 400 Persian single-word trials, the unique best guess removed the inserted word 246 times. Asking the program to leave most intact passages alone reduced that to 90 correct deletions, with 19 wrong and 291 abstentions. And it still proposed 146 deletions from 400 complete scrambles.

## Which decision did we test?

We took one original paragraph per family from Bahá’u’lláh, in the pinned inventory. We excluded the earlier test families and three discussed examples. The eligible pools contained 2,011 Arabic and 656 Persian families by a fixed function-word classifier. These language labels are approximate. Of the 600 chosen per language by hash, 200 set the threshold and the other 400 tested it. This use of the texts is new. The collection itself has already been searched.

Each passage supplies a 21-word string of seven three-word pieces and a shorter string of the central seven single words. Keep the original seven for the clean test. To test insertion, use its first six pieces and add one elsewhere from the **same paragraph** at one of the five internal positions. Compare a donor chosen by hash, a second chosen to resemble piece seven in form, the first donor with two of the six original pieces exchanged, and a scramble of all seven original pieces without insertion. Preserve repeated or identical outcomes. The machine sees the words without the answer.

If A, X and B are consecutive pieces, removing X eliminates two links and creates one. Define the gain as the score of A to B minus those of A to X and X to B. The [earlier model](distance_model.py) scores only the adjacent words across boundaries. Each of the five interior pieces gets a turn as X. Verify the calculation by rebuilding each six. Choose an edit only when there is one clear winner and its gain exceeds the 191st smallest of the 200 maximum gains on clean calibration passages of this language and length. Ties mean abstention. This cutoff is a working convention. Transfer to different material requires an actual check.

### Out of 400 in each row

The lengths and language of each case are given at left. The wording of the passage is never predicted.

| Language and piece | Unnecessary edits to clean text | Correct if forced, unique | Correct with cutoff | Wrong with cutoff | No decision | Edits to scrambles |
|---|---:|---:|---:|---:|---:|---:|
| Arabic, one word | 22 | 257 | 91 | 24 | 285 | 127 |
| Persian, one word | 15 | 246 | 90 | 19 | 291 | 146 |
| Arabic, three words | 22 | 274 | 141 | 25 | 234 | 219 |
| Persian, three words | 21 | 275 | 103 | 24 | 273 | 161 |

The middle four columns use the hash-selected donor. Each of the other two columns is a separate comparison on the same passages.

| Language and piece | Form-matched donor, right / wrong | Exchanged 2 and 5, donor found / mistaken | Centered method, right / wrong on first donor |
|---|---:|---:|---:|
| Arabic, one word | 94 / 18 | 38 / 68 | 6 / 1 |
| Persian, one word | 98 / 17 | 32 / 92 | 9 / 2 |
| Arabic, three words | 133 / 20 | 61 / 124 | 17 / 1 |
| Persian, three words | 84 / 27 | 50 / 89 | 11 / 3 |

The [centered score](intact_middle.py) measures each six against its 24 interior orders. Even a clean seven can produce a six that excels on this measure. Calibrating it to make few edits on clean examples leaves it very little ability to detect an insertion. In the exchanged cases, locating the donor leaves the other six out of order.

There are 1,200 distinct target strings at each of six, seven, eighteen and twenty-one words. Two of the 800 test families repeated the six-word passage in the material used to fit the AB scorer. Excluding those two leaves 90/399 correct for each language. No 18- or 21-word passage was found there. In seven of the Arabic matched single-word tests and two of the Persian, more than one deletion gave the identical target words. In one Arabic triplet trial scrambling returned the exact input. The [tables](leave-alone.json) include those cases and all ties. No trials are pooled as independent.

Of seven previous leads, BH00004, BB00003, BB00002 and BB00007 had the same proposed deletion under both the relevant single-word and triplet cutoffs. BH00006 selected a different deletion. BH00009 and BB00005 abstained. The simple classifier left four book languages unresolved, so we report both languages for those. These leads have unequal piece lengths, inherited source links and prior selection. A high gain is a rationale for a closer look, with no claim of a correct deletion. The [second check](whole-order.md) asks whether the rest of each string can survive on its own.
