# A letter with eight replies in one reading

A single correspondence in the name of Ḥaydar-‘Alí survives here in two very different presentations. At the beginning, the copy in volume 42 contains [more of a prayer](../long-additions/README.md). Further on it gives short notices of Tablets where [the electronic record BH00027](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=28&lang=original) often gives whole addresses. From the opening through the last common words there are 20,512 normalized letters in the transcription of 42 and 28,331 in the electronic record.

The difference makes two tests possible. Can a request in the short version identify a reply that also stands alone? Can a small grammatical detail tell us when the arrangement of several replies has changed?

[Plan before examining the later leaves](plan.md) · [Five-request test](request-plan.md) · [Interactive comparison](../epistle-context/map.html#requests)

**Follow-up.** A different [test of grouped recipients](../notice-replies/README.md) found a short notice corresponding to an ordered set of three addresses. It uses a list of people. The search for another five-petition example remains unresolved. The [vocabulary test on forty other cases](../notice-replies/readings.md) did not uniquely identify any reply.

## Five requests, one identifiable answer

[Volume 42, p. 179](https://afnanlibrary.org/d/inba_v042/?page=181) records a request on behalf of a Ḥájí called the namesake of the Beloved. There are five things sought. After a notice of a Tablet, the correspondence continues. In [BH00027 ¶55](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=55&lang=original) the request introduces a Persian reply and an Arabic prayer. **The same reply is independently filed as [BH03388](https://portlandiator.github.io/PI_browser/?id=BH03388&paragraph=1&lang=original).** Its catalogue family already identifies this relationship. Separate filing need not mean independent transmission.

| Requested in Persian | Sense | Where to look in the reply |
|---|---|---|
| 1 · عفو | pardon | Persian ¶57 and Arabic ¶59 |
| 2 · غفران | forgiveness | Persian ¶57, then a verb in Arabic ¶58 |
| 3 · تأیید | assistance | verb near the end of Arabic ¶59 |
| 4 · برکت | blessing | Arabic ¶59 |
| 5 · استقامت | steadfastness | Arabic ¶59 |

The reply first says the call was heard. It speaks of pardon and forgiveness. The recipient is then given a prayer to say. Its speaker asks forgiveness, then asks for pardon, blessing and steadfastness, and later for help doing what God loves. In the inventory the sequence of recognized forms is **1, 2, 2, 1, 4, 5, 3**. The first appearances follow **1, 2, 4, 5, 3**. The list identifies concerns better than it predicts their order.

**Can those five terms alone pick out the separately filed text?** Excluding the long letter leaves 11,658 other BH records in the prepared file, including any with an empty letter stream. We gave the search no names, headings, dates or opening words. With only the original Persian forms there were **zero** hits. Allowing a specified set of Arabic and Persian forms and particles, only BH03388 had all five in a window of 256 tokens or fewer. The shortest qualifying stretch is 88 tokens. The 256-token limit came from this known answer. The result measures the ambiguity of a description chosen with the answer in view. It cannot establish a discovery rate.

* Remove the requirement for blessing and four records satisfy the rest. Remove forgiveness and two qualify. Removing any other one leaves a single candidate. [Every candidate](requests/candidates.csv)
* Three presentations occur in INBA 84, [pp. 35–37](https://afnanlibrary.org/d/inba_v084/?page=38), [95–97](https://afnanlibrary.org/d/inba_v084/?page=98) and [166–167](https://afnanlibrary.org/d/inba_v084/?page=169). In each the heading is followed by the reply, and a different item follows the prayer. Compare [the clear closing on p. 167](https://afnanlibrary.org/d/inba_v084/?page=170) and [new address on p. 168](https://afnanlibrary.org/d/inba_v084/?page=171). Similar neighbours make these three copies poor independent votes. The [catalogue](https://bahai-library.com/inventory/BH03388/) lists all three.
* The vocabulary recovered all five in two of those three transcriptions. In the third, at p. 36, the final letter of the word for steadfastness is typed with ه. The fixed rule missed it. We retained the miss. The matching-block comparison still finds the whole item. [Positions and counts](requests/cases.csv)
* **New test.** We excluded the whole family and required another list beginning with a standalone طلب and three different petition classes joined by *and*. None qualified with the fixed vocabulary. No second answer could be tested. There is no p-value. [Full result](requests/summary.json)

## Two people in a passage with three addresses

At the foot of [p. 193](https://afnanlibrary.org/d/inba_v042/?page=195), the correspondent refers to **نفسین**, two people, and uses **علیهما**, a pronoun for two. Follow the catchword to [p. 194](https://afnanlibrary.org/d/inba_v042/?page=196). The text describes their receiving words and urges them to read what was revealed concerning them. Then comes a notice about Ḥájí Mullá Ḥusayn, including a statement that a Tablet was sent.

Compare [¶¶95–108 in the inventory](https://portlandiator.github.io/PI_browser/?id=BH00027&paragraph=95&lang=original). The full text addressed to Ḥusayn is introduced much earlier, **between** the first notice and Aḥmad's. At the return to the shared clause in ¶107 the expression for two people is absent. The separate notice concerning Ḥusayn still follows at ¶108.

| Relative position | Volume 42, pp. 193–194 | Electronic record |
|---|---|---|
| First | Abbreviated name and notice | Hádí Khán and an address, ¶¶95–98 |
| Between | No corresponding notice | Ḥájí Mullá Ḥusayn and an address, ¶¶99–102 |
| Next | Mírzá Aḥmad and notice | Mírzá Aḥmad and an address, ¶¶103–106 |
| Return | Explicit dual, then the shared clause | Shared clause at ¶107 |
| Afterward | Ḥusayn, Tablet sent | Ḥusayn, Tablet sent, ¶108 |

The dual is good evidence for a pair in the short reading. Identifying its antecedents with the previous two notices is an inference. The abbreviated first name is expanded from the comparison. The later reference to two people at ¶115 has its own immediate antecedents at ¶114 and remains in both.

This rules out a particularly simple explanation. Just pasting each address into the notice for its recipient, while leaving everything else untouched, would put Ḥusayn after Aḥmad and retain the dual. A compiler could still have rearranged the addresses. A shorter recension could also have revised the connecting language. We do not have an independent early handwritten copy with the complete longer arrangement. The order in which the replies were composed, delivered or meant to be read remains unknown. [Check directly against the raw record](order/order.csv)

## All eight comparisons

The physical pages in 42 preserve continuous correspondence in these places. There is no room on the inspected pages for the thousands of intervening letters, and no corresponding substantial marginal supplements. The long passages below total 2,213 prepared words. Their letters need not sum to the net difference because the surrounding prose also changes.

| Long form, inclusive | Address inferred from the introduction | Words | Shorter setting | Additional full presentation located |
|---|---|---:|---|---|
| ¶¶29–33 | Muḥammad Khán | 395 | [176](https://afnanlibrary.org/d/inba_v042/?page=178) | — |
| ¶¶35–41 | Mírzá ‘Abdu’l-Karím, also a female addressee | 361 | [176](https://afnanlibrary.org/d/inba_v042/?page=178) | — |
| ¶43 final word to ¶47 | Mírzá ‘Alí-Riḍá and his mother | 272 | [176–177](https://afnanlibrary.org/d/inba_v042/?page=179) | [51, pp. 544–546](https://afnanlibrary.org/d/inba_v051/?page=547), already known |
| ¶¶50–53 | Muḥammad Qásim Khán | 380 | [178](https://afnanlibrary.org/d/inba_v042/?page=180) | — |
| ¶¶56–59 | The Ḥájí, namesake of the Beloved | 256 | [179](https://afnanlibrary.org/d/inba_v042/?page=181) | 84 and BH03388 |
| ¶¶96–98 | Hádí Khán | 190 | [193](https://afnanlibrary.org/d/inba_v042/?page=195) | — |
| ¶¶100–102 | Ḥájí Mullá Ḥusayn | 189 | [194](https://afnanlibrary.org/d/inba_v042/?page=196), after the pair | — |
| ¶¶104–106 | Mírzá Aḥmad | 170 | [193](https://afnanlibrary.org/d/inba_v042/?page=195) | — |

The first mark of closure at the beginning of ¶54 is followed by commentary preserved in the shorter version and another closing. The display takes ¶53 as the end of the proposed unit. The [typed locator](matches/locations.csv) reads 5444 for the first page of the passage in 51. The physical page is 544 and the text continues a little beyond our endpoint. The [printed control at ¶¶67–72](../long-additions/README.md) had no full match in the comparison files. This shows why a negative search cannot establish absence.

### A correction to the sheet hypothesis

The [plan](plan.md) read a typed expression at 176 as a separate sheet. A Claude reader given only short source notices challenged that reading. The sentence describes the presentation of a name. Even a sheet would not have to be the one sent out. The hand is consistent with **وقتی مخصوص**, “at a particular time”, where the transcription has ورقتی مخصوص. Two further blind AI readings disagreed on the letter forms. The first reading has parallels in [BH00188 ¶49](https://portlandiator.github.io/PI_browser/?id=BH00188&paragraph=49&lang=original) and [BH00041 ¶25](https://portlandiator.github.io/PI_browser/?id=BH00041&paragraph=25&lang=original). We withdraw the inference about a separate physical sheet. The notice of sending and the separate copies are stronger evidence.

### Scope of the tests

[packet.py](packet.py) compares the nine specified passages with the other 48 volumes and 23,211 records. We require the global edit distance of the whole passage to a substring to be at most 12% of its length. A filter counts seven-letter matches. Each edit can destroy at most seven, so every admissible match fits a tested window with at least the required number of surviving runs. The program checks a best local alignment in each qualifying window and combines overlaps. It tests for presence, without enumerating every alignment. [Controls](matches/checks.json) · [Extents](matches/units.csv) · [Partial echoes](matches/partial.csv)

One additional unit out of seven was located after excluding the known volume 51 case. No other volume had two distinct units. The order prediction therefore has no eligible pair. A separate Claude review proposed testing adjacency across collections with similar recipient groups and headings removed. This sample also cannot run that stronger test. A useful new source would show the passage from Hádí to Ḥusayn to Aḥmad **in one hand** and continue into the disputed dual. Ask for that junction specifically. [Reproduction](../reading-followup/README.md#replay)
