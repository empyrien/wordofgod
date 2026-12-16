# Who or whose?

[Search](distance-read-plan.md) · [Comparison fixed after reading](world-plan.md) · [Eight and 22 words](world-ratings.json) · [All orders and spellings](world-test.json)

A place in the [Báb's response about return, BB00551 ¶53–54](https://portlandiator.github.io/PI_browser/?id=BB00551&paragraph=53&lang=original) illustrates why the reader is needed even when the order scores well. Two masked AI readers picked out overlapping parts of the same 45-word selection. The following is an **experimental extraction** in normalized Persian. It is not a continuous passage by the Báb.

> اينعالم تو است خود تو بوده است كه

Both saw a local connection. They read the first part differently. With a possessive relation one might hear “This is your world.” With تو taken as a predicate, one might hear “This world is you.” The later part suggests “it was you yourself who …” The grammatical role of خود, the verbal agreement and what the final که introduces all matter. None of the readers supplied a stable continuation. These are tentative glosses, with no attribution to the text.

### Where every word came from

Count from one in the [joined transcription](circle_text.py). The path started at word 3,359. The overlap is outputs 31 through 38. The comparison below gives the immediate neighbors in ordinary reading order, separate from the extraction.

| Source word | Paragraph and word | Preceding | Selected | Following |
|---:|---:|---:|---:|---:|
| 3,569 | 53.13 | در | اينعالم | نتواني |
| 3,576 | 53.20 | مدرك | تو | ميشود |
| 3,583 | 53.27 | اينعالم | است | تفويض |
| 3,590 | 53.34 | بخداوند | خود | كه |
| 3,597 | 53.41 | ومصير | تو | چنانچه |
| 3,604 | 53.48 | او | بوده | وهم |
| 3,611 | 53.55 | او | است | وميداني |
| 3,618 | 54.7 | وقتي | كه | من |

The underlying paragraph contrasts what can be apprehended in this world with what follows death, then speaks of entrusting one's affairs to God and of one's beginning and return. The next paragraph asks when that return occurs. In context the last که follows a word meaning “when”. Several words in the extraction have changed grammatical roles. Just before the eight selected words the **same** اينعالم is picked up seven positions earlier. The first two attempts at a continuous reading diverged on whether that repetition carried a thought across the break.

### What survives comparison?

* **Order.** This was an unusually good local match to the detector. It beat all six shifted paths and all 14 one-interval changes, at both lengths. Of 10,080 distinct orders of the eight words, 250 scored higher and two scored the same, including the observed one. Retaining both seven-word borders, 61 scored higher and two tied. These are descriptive ranks after selection from a much larger search. The borders themselves were fixed while the center was permuted.
* **What the detector heard.** On the scale of the [adjacent score](distance-score-plan.md), the first six words together score **−0.7792**. The last two joins add **+7.2827**, making **+6.5035**. The sequence بوده است كه supplies both. Across other families it occurs once in [BH01771 ¶5](https://portlandiator.github.io/PI_browser/?id=BH01771&paragraph=5&lang=original) and twice in AB. The pair است كه alone has 4,944 occurrences across all four comparison collections. No sequence of four of the eight words recurs there. Another three-word match, [خود تو بوده in BH00004 ¶575](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=575&lang=original), belongs to a longer expression about something referring back to oneself. A match can cross the boundary between two constituents.
* **Spacing.** Splitting اينعالم into two everywhere and keeping the physical starting point changes seven of eight output words. Leaving detached conjunctions separate changes four. Doing both changes seven. None improves the original into a continuous reading. These are sensitivity checks. They are not attested alternative versions of the passage.
* **New readers.** Two fresh AI sessions rated the isolated eight at 3 and 2 out of 3. One saw a potential issue with person agreement. With seven selected words on each side, two different sessions gave 2 and 1. The first located only the original eight as a readable span. Neither explained the whole. On the shorter sheet with the seven adjacent exchanges, two exchanges still received 2, none received 3. On the sheet with eight other permutations, six earned the same 2 as the candidate. The alternatives shared vocabulary and appeared on the same sheet. These are not independent opinions.
* **Can that rubric detect an error?** All 24 unchanged controls were rated 2 or higher at both lengths. A single exchange within them still received at least 2 in 15 of 24 short controls and **all 24** longer controls. A longer stretch of real prose can contain a local error and still support a connected reading. On the two longer sheets, one reader accepted a fragment in all seven single-exchange versions of our candidate, and the other found none in the eight more general permutations. Reader and manipulation differ together. Record the written explanation and exact span alongside the rating.

### Checking the source

The [catalogued scan](https://bayanic.com/lib/fwd/return/Return-FWD.html) places the passage near the foot of [page 13](https://bayanic.com/lib/scan/sacred/Point/Return/hay13.jpg) and the top of [page 14](https://bayanic.com/lib/scan/sacred/Point/Return/hay14.jpg). The repeated reference to this world is visible, with a continuation about return and the Bayán. Resolution and the running hand leave individual words and divisions uncertain. This copy cannot certify the exact segmentation used for the count. The other catalogue link, *Amr va Khalq* I [267](https://reference.bahai.org/fa/t/c/AK1/ak1-292.html)–[268](https://reference.bahai.org/fa/t/c/AK1/ak1-293.html), quotes the question about the death of a believer in paragraph 28. It cannot check these lines. [Image fingerprints and locations](world-sources.json).

**Assessment.** A locally readable and order-sensitive fragment with unresolved meaning. The evidence does not discriminate a new statement from a product of the local vocabulary and familiar Persian joins. No words have been inserted to settle the question. A useful next test would require a precise account of the role of each pronoun and what completes the relative construction, without selecting a new end or altering the spaces.

[Masked sheets generator](world_packet.py) · [Reader audit](world_rates.py) · [Order, spacing and textual parallels](world_test.py) · [Reproduction](distance-reproduce.md)
