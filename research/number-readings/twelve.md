# Can a reading survive the next six words?

**One opening reads unusually well in isolation. No selection passed the continuation test.** The [six words about Moses](moses.md) emerged on reviewing a doubtful longer reading. This is how easily a short, interesting unit could have come to our attention.

## How much text could be read?

We applied consecutive full word values to each inventory paragraph in the other main Bahá’u’lláh records, leaving out the Aqdas family and each destination’s own family. We looked for a passage without choosing its subject. A count of 1 advances to the very next word. The first count is the position of the first word. At a paragraph break the main procedure consumes the jump that passed the end and starts the following paragraph at zero. [Plan](paragraphs-plan.md) · [Code](paragraphs.py) · [Procedure for a break](boundary-plan.md)

* There were 75,541 paragraphs in 11,414 of 11,416 records. BH03642 and BH04284 supplied no paragraphs. Inventory divisions are editorial.
* Of 464,116,764,649 combinations after exclusions, **14,723** could supply twelve words in the first paragraph. They draw on 208 instruction starts in 51 families and reach 6,780 paragraphs in 2,382 records. The count measures opportunities. Many share most of their words.
* The complete first-paragraph readings have lengths 12, 13, 14, 15 and 16 in respectively 11,974, 2,264, 311, 111 and 63 cases. No first paragraph gave seventeen. Only **twelve** routes supplied another six words under the paragraph rule.
* Counting straight through a break after the first twelve, without losing a jump, allows 9,257 six-word continuations. These are saved as an alternative. Most have not had a language review. This figure is about space alone.

[Counts](paragraphs/coverage.csv) · [All positions, including the continuous alternative](paragraphs/sites.csv.gz) · [Replay individual results](reproduce.md)

## Could the best-scoring passages be understood?

We scored word transitions using separate writing by ‘Abdu’l-Bahá. Each comparison repeated the competition across every eligible site. Lower ranks favor the instructions. The three columns give one plus the number of comparison winners tying or exceeding the observed winner out of 999 trials. Reordering the steps necessarily keeps the last position fixed.

| Which instructions | Sites | Reorder steps | Preserve first and unit steps | Reorder words |
|---|---:|---:|---:|---:|
| All | 14,723 | 838 | 812 | 751 |
| Alphabet starting at BB00005 word 88,814 | 16 | 34 | 39 | 29 |
| BH01964 word 123 | 1,899 | 808 | 791 | 768 |

The smaller rows revisit the starts behind the [two short Aqdas fragments](fragments.md). The planned cutoff was rank 10 or better throughout. A Python check recomputed 23,717 scores including comparison maxima. In 14 of 20 separate insertions a genuine twelve-word excerpt won outright. The method can miss real writing. [Ranks](paragraphs/ranks.csv) · [Insertions](paragraphs/insertions.csv)

Two masked Claude Code readers were assigned each of twelve top selections without repeated families, matched alternatives and intact excerpts. Of 96 assignments, 93 supplied judgments. The readers agreed on a span of at most seven words in the original selections. **One shuffled example reached eight**. All 23 returned judgments on intact prose covered the whole excerpt. [Packets](ranked-cards/arms.csv) · [Paired spans](ranked-review/spans.csv) · [Coverage](ranked-review/summary.csv)

## Reading every longer result

The ranking could miss an unfamiliar expression. A separate masked screen by the investigating model included **all 485 readings of 14–16 words**, 485 reorderings of their words and 126 intact passages. It found no clear eight-word thought in either extracted set and found one in 123 of the intact passages. A single reading can be wrong. [Judgments before the key](https://github.com/empyrien/wordofgod/blob/29948f30/research/number-readings/long-marks.csv) · [All 1,096 assignments](long-reads.csv)

One original was doubtful. Item 870, site 10393, gave this ending in *Shikkar-Shikan Shavand*.

> ماند و عزلت بسته‌ام که دل ملاقات یابد خصوص

A possible reading would require something like “I bound myself to seclusion”. In the [inventory paragraph](https://portlandiator.github.io/PI_browser/?id=BH00746&paragraph=13&lang=original), the author **seeks seclusion** and **closes a door**. The selection transfers the verb for closing to seclusion. The instruction passage is BB00005 ¶1426 starting at its fifth word. Simply restoring a printed dāl where the inventory has wāw changes the last twelve of fourteen addresses. The [published Persian](https://www.bahai.org/r/685567086) has only 234 words in that division. Position 257 is unavailable. [Alternate divisions and letters](nearby/sites.csv)

## The following paragraph

All twelve eligible cases received the same [masked comparison](adjacent-cards/arms.csv). Only 66 of 96 assessments returned. On the direct readings there were 17 partial assessments and just six complete pairs. The largest common span was six words. No pair shared a reading across the boundary. Five of seven paired intact passages cleared the specified length on both sides. There is substantial uncertainty from missing replies. [Coverage](adjacent-review/summary.csv) · [Spans](adjacent-review/spans.csv)

One close example shows why agreement on a few words matters less than the next selection. Starting at the beginning of the separated inscription, site 1855 in BH00031 reaches

> فلمّا طهّرناه بمآء فی الیمّ

[Both](adjacentcards-answers/myrtle-reader-field.txt) [readings](adjacentcards-answers/tea-reader-breeze.txt) give “so when We purified him with water in the sea”. They agree that the preceding اغرقناه بحر lacks a link and that the next word نفسنا leaves “when” unresolved. The five words start at the new paragraph. They do not bridge the break.

## Why did only two sources supply continuations?

Eight came from [BB00381](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=8&lang=original), two at 313 and six at 315. The other four came from [BH00132 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original), word 105, where Bahá’u’lláh discusses the Báb’s table. In this test the **written word** یک advances 30 places, regardless of the number it names. This is a way of reading the passage we proposed. The author does not prescribe those jumps there.

Short written values are at a large advantage. Allowing any two paragraph lengths up to the maximum of 436, only 43 starts from 16 records could do it. With actual nonfinal first paragraphs and a hypothetical 436-word successor, 31 starts in twelve records could supply 228 continuations. Shuffling the sizes of the following paragraphs within each work gave twelve or more successes in 313 of 999 trials, with an average of 9.99. Reversing the sizes gave eight. [Plan](space-plan.md) · [All 208 starts](space/space.csv) · [Comparisons](space/alternatives.csv)

## The inscription written twice

The inventory shows letters separately and then as joined words. Using only the joined form left zero eligible continuations here. Reading the three letter bands once each gave **89**. Dating and attribution of specific images require care. [Discussion and images](../alignments/circles.md) · [All starts](space/band-coverage.csv) · [Results](space/band-results.csv)

A further 244 masked items included these 89, their 89 word shuffles, eighteen intact excerpts and the alphabet’s sixteen starts in three versions. All 34 intact items gave a clear span. None of the selections or shuffles did. There were two doubtful selections and one doubtful shuffle. [Plan](more-words-plan.md) · [Marks before revealing identities](https://github.com/empyrien/wordofgod/blob/87b59309/research/number-readings/more-marks.csv) · [Key](more-reads.csv)

Both doubtful selections began at the first lām of Allāh, one of seventeen routes at that start. Their first twelve selections survive comparison with the Bahá’í Reference Library. Their later words depend on paragraph divisions.

* Item 142 is [the Moses case](moses.md). The two versions have 318 and 802 words in the respective paragraphs.
* Item 62, [BH00431](https://www.bahai.org/r/749828845), has 335 and 429. Its first six words العباد فیه یعرضون و انتم توقنون admit more than one vocalization, including a tentative “…the servants are presented therein, and you are certain…”. The next six قوم فیکم المحبوب و کلّ بأمره do not supply a clear relationship. Compare the [two editions](nearby/editions.csv).

These two cases led to a [fixed test in the published volume](library-plan.md). That test keeps the same start and requires the reader to account for word seven even if the first six work alone.
