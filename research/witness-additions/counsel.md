# A page of counsels can have more than one order

A comparison at [BH00788 ¶5](https://portlandiator.github.io/PI_browser/?id=BH00788&paragraph=5&lang=original) seemed to uncover 233 extra words about how to live. **Almost the entire interval was already there, in pieces scattered across the surrounding paragraphs.** On the pages of INBA 36, the pieces cohere differently. Even if the text of every individual counsel were perfect, counting words from the start of the Tablet would give quite different results.

Consider a passage about a person who speaks ill of someone and fails to repent within three days. The electronic version continues with the person who goes to bed with hatred in their heart. In the manuscript that second thought comes **on the next page**. Here the next thought after the three days is about entering the abode of peace. Compare [p. 302, lines 8–11](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=303) with [p. 303, lines 7–9](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=304). These are descriptions of the topics, not translations.

## How to read it

Numbers below are labels for consecutive portions of the inventory text. They are ours. Unit 31 includes the words closing this series of counsels. Read the manuscript rows from left to right. Bold pairs remain immediate neighbors in the same order.

| Text | Contents |
|---|---|
| Inventory ¶¶3–5 | 1–5 · 6–11 · 12–18 |
| Inventory ¶¶6–9 | 19–22 · 23–25 · 26–29 · 30–31 |
| [36 p. 302, from line 5](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=303) | **1 2** · 5 · 17 · 23 · **27 28** · 3 · 11 · 19 · 6a · 24 |
| [36 p. 303](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=304) | **29 30** · 8 · 6b · **12 13** · 18 · 25 · 7 · 14 · **20 21** · 4 · **15 16** · 26 · 22 |
| [36 p. 304](https://www.datocms-assets.com/74307/1670590472-inba_v036.pdf#page=305) | continuation of 22 · 31 |

[Key to the 31 labels and word positions](counsel-cuts.csv) · [Where each begins in the hand](counsel-hand.csv) · [Closest two transcription matches per body](counsel/matches.csv)

* **Two missing clauses** concern the city and conveying something without authorization (9 and 10). The related clause on distributing words (11) is present. The counsel on breath and speech (6) occurs in shorter and longer forms. Compare the lines just after the travelers and poor, then the lines just before the holy land. Neither count assumes this is an authorial repetition.
* We find horizontal strokes above some initial words. Look, for example, at **ولا تسد** near the end of p. 302. Several strokes line up with new clauses. We could not read these as a series of numbers or as directions connecting two particular passages. The line labels are approximate where writing slopes or crosses between lines. A specialist should check the marks.
* Even **within p. 302**, 20 of 66 pairs of units have the opposite relative order in the inventory. Within p. 303 it is 60 of 136. Moving whole leaves alone cannot account for this. Among the 28 units occurring once in each copy, 143 of 378 pairs disagree. Only six of 27 directed joins remain. Taking the first or second occurrence of 6 instead gives six of 28 either way. [Counts](counsel/orders.csv).

## A printed comparison

The note in [*Payk-i-Rástán*, p. 494, middle of page](https://bahai-library.com/bahailib/1484.pdf#page=511) identifies the opening, marks an omission, and quotes units **7, 8, 9, 10, 11, 12, 13, 14** in this order. It includes both absent units. The [passage discussed, p. 403](https://bahai-library.com/bahailib/1484.pdf#page=420) gives just the shorter citation. The note also directs the reader to another Tablet. Compare [BH00980 ¶4](https://portlandiator.github.io/PI_browser/?id=BH00980&paragraph=4&lang=original) and [p. 15](https://bahai-library.com/bahailib/1484.pdf#page=32). The detachment teaching recurs in a shorter form. It does not reproduce the whole run.

The printed quotation supports one local order. We do not know what source underlies the edition or the inventory, so cannot count them as two independent witnesses. The [catalogue](https://bahai-library.com/inventory/BH00788/) lists 36 and the printed excerpt. A second full manuscript is especially desirable. File 1484.pdf, SHA-256 `22a8d8bc0134a83fd46219af033b236890414322498a429ae05563f6a7ec5000`.

## Can we tell which pieces travel together?

Two striking verbal links do survive. In **15–16**, the second takes up the words about exceeding the bounds from the first. In **20–21**, leaving the fortress leads immediately into a statement about whoever leaves the fortress. Yet **2–3** also share a phrase and are separated in the manuscript.

* Comparing the two **whole arrangements** of the same 28 units gave a lexical similarity of .03754 in inventory order and .04483 in manuscript order. For different words of equal length and abjad, the values were .01118 and .01664. Neither difference was exceptional in 99,999 paired relabelings. The raw two-sided tail areas were .420 and .446. [All 12 comparisons](counsel/scores.csv) · [Individual joins](counsel/links.csv).
* Comparing **retained joins** with broken ones, two of the six shared pairs have a qualifying phrase against one of 21 broken pairs. The exact descriptive tail is .115. Neither this feature nor the other four transferred across the other three comparisons. [Results](counsel/enrichment.csv) · [Each decision](counsel/retention.csv). Here only previously adjacent pairs count. Removing a missing body cannot create a success. This explains some differences from the counts on reduced sequences in other studies.
* The [long phrase screen](counsel/echoes.csv) found no qualifying third record or companion. It found only 17 qualifying units in typed 36 against 29 in the inventory itself. Two target units have fewer than the minimum 36 letters. This search misses short or damaged wording and fails to recognize the shorter statement of the same idea in the other Tablet. No inference of uniqueness follows.

**Order can vary below the level of a whole passage.** We have evidence for the transmission of pre-existing Arabic in more than one order, with some recognizable local links intact. These links do not give a general word-selection rule or a previously unknown sentence.

### Reproduction and limits

[Initial questions](counsel-plan.md) · [Whole-order comparison](counsel-score-plan.md) · [Follow-up on retained joins](counsel-pairs-plan.md) · [Clause locations and scores](counsel.py) · [Transfer](retained.py)

The original interval and two pages were already visible when boundaries were chosen. The [31 cuts](https://github.com/empyrien/wordofgod/commit/9183e9d8bb17356ca7b454216bf8f5391fc3496b) were fixed before mapping the rest of the copy. The locator gives a free start and end to the target and charges all edits to the query. A 30% descriptive threshold, chosen after reading the results, reproduces the identities in the hand. The shorter 6 is just inside it. The 20% threshold with two disjoint seeds is a separate test. The common threshold for features is four letters, so **من** already drops out of the lexical and numerical scores. For clipped scores choose eight raw tokens at each end before filtering. Phrase matching tests entire bodies. No p-value here is a probability of either transmitted order being the original. The comparisons depend on our segmentation and must be read as exploratory.
