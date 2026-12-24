# Does “Know, then” tell us where to stop?

The [seventeen-word Arabic selection](land-reading.md) begins and ends with **فاعلم**. The last occurrence begins a new paragraph 410 words after the first. We noticed this after reading the selection, so we looked for an independent example. [Fixed plan](return-plan.md)

**No complete reading passed in the supplied order.** The most persuasive comparison illustrates how leaving out a verb can change the sense of the text.

## Start with the same seventeen numbers

We found 74 paragraph openings at that exact normalized word in the main BH records. Of the 69 outside *Gems of Divine Mysteries*, the identical sequence used in path 433 repeated a selected word position in 31, ran out of text in 30 and completed all seventeen selections in eight. None of the eight reached the first return of **فاعلم** at that step. Two passages inside the original book met the distance criterion, including the original case. The other one also missed.

## Allow new numbers, fix the ending

Nine paragraphs outside the original work had the next occurrence at least 20 words later and within 3,000 counted letters. We gave three separate Claude sessions only the first twelve words of each, six opening proposals per paragraph. All 54 satisfied the mechanical requirements. The openings were [saved before lookup](return-sample/frozen.csv). A new scan then allowed every consecutive letter stream from any other BB or BH family.

* 38 of 54 openings had a match. There were 38,451 combinations of proposed opening and supplying location. Of these, 31,586 stopped on a repeated word, 5,720 passed the marker, 581 ran out of destination, 26 ran out of source, 130 reached it early and 238 remained short after step 23.
* **Eight** hits landed in the next **فاعلم** at selection 17 with strictly increasing word positions. All eight came from BH records. One hit was in BH00031 at ¶53, a book used heavily in earlier trials. Three were in BH00271 ¶14 and four in BH03940 ¶2. The eight hits gave six different position lists.
* **162** reached it at another permitted length between 11 and 23. Without requiring any proposed opening, there were **4,260 additional hits** at selection 17. This last test allowed the numbers to choose everything between the two markers. The independent program reproduced all 4,430 retained locations directly from the archives.

[All 74 starts](return-sample/starts.csv) · [Proposals and failures](return-lookup/proposals.csv) · [Counts by passage](return-lookup/counts.csv) · [Independent check](return-crosscheck.csv)

## Can readers follow the words?

| Constraint | Different position lists | Read | Both clear, supplied | Both clear, reordered | Both clear, mixed |
|---|---:|---:|---:|---:|---:|
| Proposed opening, 17 | 6 | 6 | 0 | 0 | 0 |
| Proposed opening, 11–23 except 17 | 120 | 38 | 0 | 0 | 0 |
| No proposed opening, 17 | 3,722 | 82 | 0 | 1 | 0 |

The two comparison samples were selected by a fixed digest within each paragraph. The six readers made 936 masked decisions in pairs. They were told to allow a terminal **فاعلم** as an open edge while requiring all preceding words to connect. They accepted 37/45 ordinary samples and 0/45 scrambled samples. At length 17 all six primary cases received two negative votes. Claude separately found four broken and two uncertain. It passed all three ordinary excerpts and no shuffles in its smaller check.

We followed the one positive comparison and all three supplied readings with even one clear vote. None could select six more **different** words. The sample leaves most unrestricted cases unjudged. Neither the nine paragraphs nor their many source locations are independent replications of a single positive effect.

[Review](return-review/summary.csv) · [Pairs](land-return-review/paired.csv) · [All flagged continuations](return-review/follow.csv) · [Claude's assessments and key](return-opus/)

## A comparison that reverses the sense

Path 3521 begins in [BB00005 ¶534](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=534&lang=original), word 1, letter 2. The destination is [BH03348 ¶3](https://portlandiator.github.io/PI_browser/?id=BH03348&paragraph=3&lang=original). The full Tablet discusses the letter zāʾ in a divine name and at the head of the addressee's name. The supplied numbers gave no accepted reading. The experimentally reordered numbers produced this apparent instruction.

**ینبغی بأن تکون منزّهاً عن العظیم فاعلم**

A reader might understand “It is fitting that you be purified from the great [one or thing]. Know, then …” In the [published Arabic, PDF page 343](https://bahai-library.com/bahailib/567.pdf#page=343), the phrase corresponding to “that you be pure” continues **لتحکی عن هذا الاسم العظیم**. The preposition belongs with the verb for telling of or reflecting this great Name. The next clause explains purification in terms of the soul and God's enemies. Dropping the verb and two other words leaves “from” attached to “purified.” The word “great” loses the noun it described. The shortened wording can sound grammatical and point in a very different direction. [Claude's focused review](return-opus/meaning.md)

[INBA 34, p. 224](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=115) has the opening at the bottom of the left-hand page. The relevant wording appears near the top of [p. 225](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=116). The handwriting is hard to distinguish at the verb. The published Arabic supports **لتحکی**. [Ocean of Lights, Tablet 85](https://oceanoflights.org/bahaullah-pub05-085-ar/) instead reads **لتجلی** and joins the conjunction to **کن**. We retain both transcriptions. The two occurrences of the opening word still end at letters 5 and 135. Exactly 16/17 selected words agree in each order. [Two-edition comparison](return-variants.csv)

Both orders reached word 34, ending at letter 135. The six original values that followed were **6 3 5 5 1 2**. They point to words **36, 37, 38, 40, 40, 40**. The fifth new step stops the reading. Of the 360 different orders of those six advances, eleven avoid a repeat. **All eleven simply read the six consecutive words 35 through 40.** With six increasing positions between 34 and 40 there is no other possible result. This small example explains why a successful reading can sometimes be mathematically forced to reproduce ordinary prose.

[All subsequent orders](return-review/reorders.csv) · [Reproduce this check](first-reproduce.md). The manuscript file has SHA-256 `e5dbda84811906ba1e6f18301f158f2dbae7ef646748c193da4daba174d6183a`.
