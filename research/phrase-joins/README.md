# How convincing can an accidental passage be?

**Two independent prompts produced much the same reading of a sentence assembled without regard to meaning. Both fresh readers lost the thread at the very next word.** The experiment shows why we need to ask what happens after a promising opening.

## An example to keep as a control

The following is an **artificial assembly from four different works**, never a quotation from the Writings. There is no known instruction to put these phrases together. The computer fixed the order by a digest of record identifiers before any reading.

| Place | Four successive words | Catalogue location, first word |
|---|---|---|
| 1–4 | البديع كذلك غرد لك | [BH08663 ¶7](https://portlandiator.github.io/PI_browser/?id=BH08663&paragraph=7&lang=original), 29 |
| 5–8 | و تجلّی لاهوت اللّه | [AB06491 ¶1](https://portlandiator.github.io/PI_browser/?id=AB06491&paragraph=1&lang=original), 54 |
| 9–12 | یغشی مقامک المکفهرّ ایّها | [AB11900 ¶1](https://portlandiator.github.io/PI_browser/?id=AB11900&paragraph=1&lang=original), 20 |
| 13–16 | الکتاب لتشکر ربّک بخضوع | [BH08572 ¶2](https://portlandiator.github.io/PI_browser/?id=BH08572&paragraph=2&lang=original), 40 |

One possible reading of the assembly is “The Wondrous One thus sang for you, and God’s divinity shone forth, covering your darkened station, O Book, so that you might thank your Lord in humility.” Two of the excerpts are from the comparison collection of works by ‘Abdu’l-Bahá.

[Reader A](answers/ar05a.psv) and [reader B](answers/ar05b.psv), item 0084, agree that the conjunction adds a clause and that the vocative calls out to the Book. They disagree on whether تجلّی is a noun or a verb and hence on the role of یغشی. That is enough shared meaning to investigate, with a real ambiguity at the middle join.

### The next eight words were already fixed

| Place | New piece of the artificial assembly | Source |
|---|---|---|
| 17–20 | الأرض و کذلک قضی | [BH02088 ¶5](https://portlandiator.github.io/PI_browser/?id=BH02088&paragraph=5&lang=original), 56 |
| 21–24 | انّه ممّن خسر و | [BH05169 ¶3](https://portlandiator.github.io/PI_browser/?id=BH05169&paragraph=3&lang=original), 33 |

Both [fresh readings](extension/d1.psv) of [item 11](extension/d2.psv) broke at **الأرض**, “the earth.” The genitive “humility of the earth” is possible in isolation but strains the preceding expression of gratitude. The new “he” who suffers loss also lacks a clear referent. A trailing “and” was allowed. Both readers accepted all eight intact controls and neither gave a clear pass to any of the eight crossed endings. This is a test of a selected example, with intentionally different numbers of joins across those controls.

The [expanded search](extension/coverage.json) of 8,260,110 indexed tokens found neither the whole sixteen-word opening nor any of its five adjacent eight-word combinations including the continuation. At the five new boundaries, the corresponding **two-word** counts were 1,163, 0, 3, 0 and 2. A sentence can be unprecedented in a large collection and still arise without an intended message.

## Complete denominator

[Opening plan](protocol.md) · [Passages and locations](coordinates.tsv) · [Initial votes](answers/) · [Continuation rule](extension-plan.md) · [All scores](score.json)

| Opening | Two clear marks | Total |
|---|---:|---:|
| Four pieces in arbitrary fixed order | 1 | 32 |
| Same pieces in reverse order | 0 | 32 |
| Same individual words mixed | 0 | 32 |
| Intact prose | 15 | 16 |
| One artificial join | 3 | 16 |

The sole double pass was Arabic. There were 16 candidate sets in each language. The comparison with each rival has one win and 31 ties, or 51.6% counting ties as half. A single discordance cannot distinguish two orders. Three false positives among the easier one-join controls warrant caution. These outcomes measure a screen. Only the promising reading received a detailed comparison of its two interpretations. Reader sessions share training and are not independent human experts. Claude Code supplied the judgments except for two Sol readings of the eighth Arabic deck after a session supplied no marks.

The generation check for unfamiliar eight-word spans used **split 2**, in the selected language. Only the follow-up on card 84 used the whole word collection. A consecutive four-word excerpt can itself be incomplete. No assumption of correct grammar or unique theological meaning follows from selection.


## What if readers see the entire sequence?

We subsequently tested [five consecutive joins](five-plan.md) under better conditions. Twenty-four real passages were each paired with a control in which pieces had been exchanged. The check asked whether readers could follow what was being said through the opening, a further stretch and across each internal boundary. The final check required agreement on the meaning too.

| Requirement | Intact | Exchanged |
|---|---:|---:|
| Opening | 20/24 | 0/24 |
| Full passage on its own | 22/24 | 0/24 |
| Both | 20/24 | 0/24 |
| Both plus meaning check | 15/24 | 0/24 |

The [independent recount](five/analysis/check/audit.json) matches [the primary score](five/analysis/result.json). Among the separate rearrangements a few locally defensible links can be deceptive. Agreement about all the small pieces does not guarantee agreement on a complete thought.

If each pair could vary independently, the conditional two-sided sign test on the 15 differing pairs gives 0.000061. If the decisions instead move together by source, there are only four favorable groups and the corresponding value is 0.125. The AI sessions and materials overlap. **This is a calibration of a reading procedure.** It supplies no evidence for a newly recovered text. Keep the continuation concealed, let the readers disagree and count all failures. A coherent-looking first stretch by itself is too weak.
