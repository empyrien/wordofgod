# When does wisdom end in elucidation?

[Overview](README.md) · [How the test arose](stars.md) · [The numerical reading](sun.md) · [All observations](wisdom.csv)

Take a line from a manuscript, stop after “and” and ask for **one exact Arabic word**. For example, in [INBA 23, p. 142](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=80), right leaf, penultimate line, the beginning reads

> كذلك انزلنا من سماء البيان ماء الحكمة و …

A working gloss is “Thus We sent down from the heaven of utterance the water of wisdom and …” The ordinary ending after wisdom and the conjunction in this sample is **البيان** (*al-bayān*, utterance). But the word has just appeared. The manuscript says **التبيان** (*al-tibyān*, elucidation).

## What we knew before looking

Two successful continuations and several misses in the [star test](stars.md) suggested a rule. Look exactly two tokens before الحكمة, with one intervening word. If it is البيان, forecast **التبيان** after الحكمة و. Otherwise forecast **البيان**. Score all other answers as errors. The rule uses the earlier wording. It never calculates a value, chooses an image or asks whether the result sounds plausible.

We recorded the [plan at e609491](https://github.com/empyrien/wordofgod/blob/e609491ddffb4108089159820a21b6ec5668c7d6/research/sea-and-pearls/wisdom-plan.md) locally before scoring the remaining works. It was pushed later. The catalog had already been used for other studies. This is a holdout within this experiment, with no independent preregistration or claim that these texts were previously unread.

We removed every BH record in the sea, sky and stars comparison tables, **352 works** in all. Of 11,309 remaining records, **538** contained a usable occurrence in one paragraph. Keep the first per record even if a later one would have helped. Require a separate و. The table gives every place where this rule and always answering البيان disagree.

| PI work and paragraph | Between البيان and الحكمة | Actual ending | Witness or inventory locator |
|---|---|---|---|
| [BH08713 ¶4](https://portlandiator.github.io/PI_browser/?id=BH08713&paragraph=4&lang=original) | ماء · water | التبيان | [INBA 23, p. 142](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=80) |
| [BH05521 ¶2](https://portlandiator.github.io/PI_browser/?id=BH05521&paragraph=2&lang=original) | بشمس · with a sun | التبيان | BL Or 15715, 124a |
| [BH00830 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00830&paragraph=2&lang=original) | و · and | التبيان | [INBA 28, p. 491](https://www.datocms-assets.com/74307/1659043758-inba_v028.pdf#page=257) |
| [BH01700 ¶7](https://portlandiator.github.io/PI_browser/?id=BH01700&paragraph=7&lang=original) | مائدة · table | التبيان | [INBA 34, p. 148](https://www.datocms-assets.com/74307/1659036841-inba_v034.pdf#page=77), left, lines 12–13 |
| [BH02338 ¶2](https://portlandiator.github.io/PI_browser/?id=BH02338&paragraph=2&lang=original) | بشموس · with suns | التبيان | BL Or 15725, 141 |
| [BH09507 ¶2](https://portlandiator.github.io/PI_browser/?id=BH09507&paragraph=2&lang=original) | شمس · sun | التبيان | [INBA 23, p. 57](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=47), left, line 3 |
| [BH00585 ¶5](https://portlandiator.github.io/PI_browser/?id=BH00585&paragraph=5&lang=original) | امطار · rains | **العرفان** | BL Or 15730, 108x and 121x |
| [BH09005 ¶1](https://portlandiator.github.io/PI_browser/?id=BH09005&paragraph=1&lang=original) | بشمس · with a sun | التبيان | [INBA 23, p. 45](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=41), left, middle |
| [BH03864 ¶5](https://portlandiator.github.io/PI_browser/?id=BH03864&paragraph=5&lang=original) | امطار · rains | التبيان | [INBA 51, p. 591](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=594), lines 3–4 |
| [BH00884 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00884&paragraph=10&lang=original) | شمس · sun | التبيان | BL Or 15719, 135c |

The six linked INBA readings were checked in page images. The four BL locators are inventory references only. The exception **العرفان** (*al-‘irfān*, recognition) remains in the score. Both endings occur after the very same four words **البيان امطار الحكمة و**. The reading in BH00830 is in salutatory material. Attribution of that part deserves a separate check. Excluding it would leave eight successes among nine. Manuscript page numbers refer to the visible text, which can fall after a catalog entry’s start page.

## Size of the result

| First usable place per work | التبيان | البيان | Any other word | Works |
|---|---:|---:|---:|---:|
| Earlier البيان at the chosen distance | 9 | 0 | 1 | 10 |
| All others | 21 | 387 | 120 | 528 |

The forecast gets **396/538** right, versus **387/538** for always using the common word, a gain of 1.67 percentage points. At the ten changed predictions it wins nine and loses none. Both choices miss once. If the nine non-ties are independent fair decisions the one-sided sign tail is **1/512 = 0.00195**. That is a comparison of two completion rules on this sample. Shared formulas, catalog clustering and exploratory selection make it unsafe to turn this into a probability of intentional numerical design.

A simple alternative is “avoid repeating the last noun.” Among the 528 other cases, if one forbids البيان the most common remaining word is **العرفان** with 26 uses, ahead of **التبيان** with 21. That alternative gets one of the ten right. Holding the intervening word to the seven seen forms gives 52 controls, of which just one ends in التبيان. There are no comparable water controls. The cases remain unusually specific to this construction. [Detailed scores](wisdom.json) · [Controls](transfer.json)

### How sensitive is the result?

* **Repetition.** Ten different twelve-word contexts include the answer, so that count alone cannot establish independence. The four words available before the answer reduce to seven forms. Taking the first example of each in file order gives six wins, no losses and one tie, nominal one-sided 1/64. Order matters for the two rains cases. Counting all 616 separate-conjunction positions preserves the ten rare instances.
* **Spacing.** Allowing the conjunction to attach produces 9/11. The additional miss is BH11283 ¶2, again rains and recognition. No change is made to the primary score.
* **Distance.** At offsets 1 through 6, the counts of changed forecasts are 0, 10, 8, 5, 3 and 2. The wins are 0, 9, 6, 1, 1 and 1 with zero losses. Letting the cue occur anywhere in the prior forty words gives 53 changed forecasts, 22 wins and 13 losses. These are overlapping diagnostics.
* **Dates and images.** Five works have a solar form and five have a date label beginning 1290. Three share 1290-05, including two on adjacent BL folios. Removing either set of five gives 4/5. Removing both leaves 2/3. A common date label need not identify the same day or independent occasions of composition.
* **Other corpora.** The corresponding 13 BB, 21 AB and nine Reference Library first occurrences give no instance of the cue. They cannot confirm or refute its effect.

## Could any noun take the place of wisdom?

The [follow-up](transfer-plan.md) excluded all eleven cue-bearing works under either spacing along with the original 352. It considered the first **البيان M X و Y** per work per X, excluding wisdom and bayān as X. In 11,298 remaining works, 159 places across 156 works yielded 45 different X forms. None ends in البيان. Six end in التبيان, one in العرفان. Choosing the most common alternative to البيان separately for each X gets 46 right.

Only **المعاني** (meanings) meets the prior condition that at least ten control works exist and their unique usual completion is البيان. Of three marked uses, BH03354 ¶6 and BH00160 ¶5 give التبيان, both after بزينة. BH00115 ¶141 gives ما. The ordinary alternative also gets two right. The stipulated ten works and three distinct nouns are missing. [All 159 sites](transfer.csv)

The separate question about the reverse order has one answer, **BH00948 ¶17**. That led to the [sun comparison](sun.md). It was the first time this study put those two particular passages together. The larger goal of finding an independent, intelligible continuation remains open.
