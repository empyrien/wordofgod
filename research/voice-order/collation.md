# Eight damaged or missed labels in the Book of Names

[Plan](gaps-plan.md) · [Predictions before examination](https://github.com/empyrien/wordofgod/blob/9a52c4753f75e0397b86eaa5abf51e358d2a690e/research/voice-order/gaps.json) · [Full results](gaps.json) · [Word-level sensitivity](diagnose.json)

A gate is one of the numbered units of the Báb’s Book of Names. The inherited parser had recognized three sections in some gates and 1, 2, 3, 3 in one. Could the distribution of paragraph endings tell us where to look? The numbers in the table are paragraphs in the pinned original Arabic text of BB00003. The target is the first retained prose after a heading. In some places the heading is joined to the **end of the previous** paragraph. That previous paragraph is not the first prose of the new section.

## Results in manuscript order

| Gate starts at | Expected first prose or order | What is there | Assessment |
|---|---|---|---|
| 575 | 607 | [¶604](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=604&lang=original) has الرّبع فی الرّابع. Prose starts at 606. | One retained paragraph late. |
| 2318 | 2344 | [¶2339](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=2339&lang=original) spans a physical gap. [Two successive openings](../last-gate/README.md#turn-the-page-at-the-middle-of-paragraph-2339) skip a leaf. | No intact target. |
| 3469 | **3484** | [¶3482](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3482&lang=original) reads الثاثى فى الثانى. See [INBA 29, p. 166, left](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=84). | Exact start of section 2. |
| 3709 | **3726** | The same spelling at [¶3724](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3724&lang=original). See [INBA 29, p. 227, right](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=115). | Exact start of section 2. |
| 3851 | 3880 | [¶3876](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3876&lang=original) ends with الرابع في ا لرابع. Prose starts at 3878. | Two paragraph numbers late. |
| 3945 | **3960** | The second rubric and the invocation are joined to the preceding prose in [¶3959](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3959&lang=original). See [INBA 29, p. 297, right](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=150). | Exact start of section 2. Restoring the last prose word حاسبين gives the same answer. |
| 3974 | **3 then 4** | [¶4001 and ¶4005](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4001&lang=original) both say الثالث فى الثالث. [INBA 29, pp. 307–308](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=155) has the third heading on the right and **الرابع في الرابع** on the left. | Both scores independently favor the expected order. Counting forward gives it too. |
| 4670 | 4693 | Section 3 prose ends at النجاء in [¶4693](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4693&lang=original). Section 4 heading follows there. Prose begins at 4695. See [INBA 29, p. 489](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=246). | Near the rubric, misses the required start. |

The three apparent gaps before prayers have another easy clue. All three target paragraphs start with سبحانك. Two of the strange headings are short enough to contribute no ending. At ¶3959 the joined heading contributed an ending until the explicit repair. The four-way comparison in [the study](README.md) excludes all eight irregular units. None was counted as an extra success in that sample.

The later experiment allowed a break after **any word**, using all word endings. Errors below are predicted minus observed words. It was run after collation. Cleaning removes only the visible attached or malformed rubrics as specified in [diagnose.py](diagnose.py), keeping the preceding prose. There is no change to source files.

| Gate | As transcribed | After removing the known rubric |
|---|---:|---:|
| 575 | +109 | +109 |
| 2318 | Unknown | — |
| 3469 | −3 | 0 |
| 3709 | −3 | 0 |
| 3851 | +13 | −42 |
| 3945 | 0 | −4 |
| 4670 | −134 | −131 |

The second and fourth boundary problems behave differently. Editorial choices affect the result by several words even in the promising cases. These data support flagging passages for a reader, with no authority to supply missing text.
