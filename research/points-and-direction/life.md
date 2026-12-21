# When “your life” doubles the count

Two very different passages preserve the same sequence of **five selected words**. They have the same numerical order. The nearby language of ascent and descent changes places. Read in context the verbs describe different things, which makes this a poor guide to the order of the words.

| Reading order | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Normalized spelling | الاعلي | ربك | حيوتك | ربك | الاعلي |
| With initial article | 142 | 222 | 444 | 222 | 142 |
| After removing it | 111 | 222 | 444 | 222 | 111 |
| [BH04647](https://portlandiator.github.io/PI_browser/?id=BH04647&paragraph=4&lang=original) | 2.10 | 4.19 | 4.23 | 4.53 | 4.54 |
| [BH00595](https://portlandiator.github.io/PI_browser/?id=BH00595&paragraph=13&lang=original) | 12.43 | 13.12 | 13.92 | 13.110 | 14.44 |

These are PI paragraph and word coordinates. Neither row is a continuous quotation. The first passage spans 141 tokens. In the second, 249 tokens are covered here. It can also start 13 tokens later, or 65 later if we give up the two-direction match. See [all occurrences](return-words.csv). The five terms amount to “the Most High / thy Lord / thy life / thy Lord / the Most High.” The final two sometimes already belong together in ordinary prose.

## Reading before calculation

* **First passage.** In ¶3 a figure ascends beyond the Sadratu’l-Muntahá. In ¶4 verses are sent down. The center concerns remembrance in one's first life and at the later resurrection. The [forecast of a named death](double-111-plan.md) failed. Compare [INBA 36](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=74) and [INBA 71](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=238). Neither supplies an instruction to double or halve the values.
* **Visitation.** The second center is followed by في بيت, “in the house of…”. The [forecast that the next word would be الأولى](life-111-plan.md), “first,” failed. The passage addresses a woman, refers to her passing, and later uses a personal series of four names. The early part has upwards language as well as a downwards marker. The code labels a window by whether each required direction appears on the right side of the center, without demanding the absence of other verbs.
* **Check the spelling.** [BH02188](https://portlandiator.github.io/PI_browser/?id=BH02188&paragraph=6&lang=original) reproduces 370 of 373 aligned tokens from the visitation. One difference is حياتك (439). In the [printed source, p. 377](https://reference.bahai.org/fa/t/o/ATA1/ata1-377.html) and [continuation](https://reference.bahai.org/fa/t/o/ATA1/ata1-378.html) the relevant spelling is حيوتك (444). The discrepancy matters for the arithmetic. Count this passage once. We kept the raw PI data in every comparison. [Exact alignment](your-life.json).
* **Remaining two instances.** The broader [prediction of an addressee’s passing within 50 words](your-life-plan.md) held in [BH00411 ¶6](https://portlandiator.github.io/PI_browser/?id=BH00411&paragraph=6&lang=original) and [BH00483 ¶13](https://portlandiator.github.io/PI_browser/?id=BH00483&paragraph=13&lang=original). Both have بعد ارتقائك, “after thine ascent.” The second reappears in the typed volumes 7 and 18. The same expression also occurs near the **other** spelling twice within one passage at BH05288. Neither new case repeats the five terms in 250 tokens. [Every instance](your-sites.csv) · [after life](your-after.csv).

There are five bare حيوتك and nine حياتك tokens. Two of each spelling are inside bounded frames. In the two selected works, restricting possible positions to the same length and ending تك gives 1/1 and 3/5 inside. The impressive doubling depends on a normal spelling choice and on a reader choosing which words to bypass. [Available positions](your-slots.csv) · [all words worth 444](your-forms.csv).

## How often do such returns show up?

The [tens search](nine.md) also tried every integer multiplier from 2 to 19. We ran the [comparison](family_search.py) on **4,651,001** possible pairs of repeated opening words, fixing real prose order and relabeling the abjad alphabet within decimal bands 999 times. Each relabeling applies to all 11,661 BH records at once. A triple is the first three token spellings in an A B C B A pattern. “First” takes the next qualifying values then the earliest identical returns. “Wider” admits other intermediate words and tests the outermost possible return for the directions. A direction pair is exclusive if the same window does not also support both directions in the other order.

| Measure | Observed, first | Shuffles matching or beating it | Observed, wider | Shuffles matching or beating it |
|---|---:|---:|---:|---:|
| Distinct word triples | 118 | 440 | 127 | 444 |
| Triples in multiple records | 17 | 632 | 19 | 632 |
| Triples with two exclusively opposite windows in different records | 1 | 133 | 1 | 192 |
| Same triple, ascent then descent in two records | 0 | 999 | 0 | 999 |

[Full summary](return-summary.csv) · [Draws](return-draws.csv) · [Code](return_search.cpp). There were 175 matches using the first choices. The one with ascent before and descent after the center was the starting point of this follow-up. The controls already cover the opportunity to vary the base and multiplier. They do not cover all the different questions we have asked of these texts. There is no statistical case here for a common numerical signal to turn around.

[Checking the spelling against another copy](parallel-life-plan.md)
