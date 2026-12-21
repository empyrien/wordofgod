# Can the endings put four sections back in order?

**Yes, if someone gives us the pieces.** Learn the frequencies of final letters in one book of the Báb. Hand the program the four sections of a gate in a second book, with their labels removed. Using the last letter of every word, it places all four correctly in **96 of 112 gates**. Now take away the line separating the third and fourth sections. The same letter frequencies locate that line exactly **zero times in 112 attempts**.

This is evidence for a change of literary register, useful in checking transcriptions and in building fair comparisons for proposed messages. Nothing in the procedure spells an additional sentence. The underlying books and some of their regularities were known. The plans distinguish the primary tests, subsequent probes and the new set of Arabic locations in Bahá’u’lláh.

## A worked example

[The Báb, Book of Names, II.12, BB00003 ¶¶128–161](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=128&lang=original) is one unit devoted to the name al-Jawād. The four sections are marked by numbered headings. Reading the last letters of the retained paragraphs in their original order gives the following. These short strings are features, not words.

| Section | Prose paragraphs used | Last letters, in order |
|---|---|---|
| 1 | 132–138 | ن ب ا م ن ب م |
| 2 | 141–145 | ا ك ل ك ا |
| 3 | 150–153 | ه ا ه ن |
| 4 | 157–160 | د ه ا ا |

Which of the last two is fourth? For this question a useful rule is to count all the words ending in **ك** (kāf) and divide by the number of words. In the third section there are **2 of 410**. In the fourth there are **40 of 439**. The larger fraction points to the fourth. Both the paragraph model and the full-word model get this whole gate right. For [II.10, ¶2](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=2&lang=original) the paragraph model picks 1, 2, 4, 3 instead.

Across all 112 gates the two sections have 427 of 32,587 (1.31%) versus 1,809 of 35,630 (5.08%). Kāf is often part of a second-person form, but also occurs in words like ذلك, “that”. A letter count neither parses the grammar nor identifies the person addressed. The simple rule and the all-letter rule each get **109 of 112** last pairs right. The former misses gates beginning at ¶236, ¶2357 and ¶3653. The latter misses ¶1485, ¶3064 and ¶3653. The simpler rule is a diagnostic chosen after the initial result.

## What was fixed and what changed

[PR 9](https://github.com/empyrien/wordofgod/pull/9) found that the most frequent paragraph endings in the first four modes of the [Book of Five Modes](../five-modes-rhyme/README.md) were ن, ك, ه, ه. Its [test in the Book of Names](../names-modes-rhyme/README.md) found the expected letter among the most frequent in 106 of 168 first, second and third positions, allowing ties. With the same letter in slots three and four, that mnemonic alone always ties on those two. We tested the *whole distribution*.

**First experiment.** The [plan](plan.md) preceded fitting. Train on the first four sections in each of twelve complete days of [BB00005](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=2&lang=original). The four training counts are 489, 232, 249 and 279 paragraph endings. Use the submitted heading, language normalization and paragraph filters, including folding ة to ه. In the [second work](../names-modes-rhyme/units.csv) 112 of 176 gates have 1, 2, 3, 4 in order and at least one eligible paragraph per section. Keep the [64 exclusions](results.json). Longer means at least three in **each** section. Shorter means a gate missing that threshold in at least one section.

For each proposed position, add one to each training count, including one category for unseen letters. Score a section by the mean log probability of its observed endings. Sum the four means for each of 24 permutations. Only a unique best order within a tolerance of 10⁻¹⁰ counts. The last pair is a separate forced choice using only those two sections. [All scores and labels](orders.json) · [Training](training.json) · [Counts and exact tails](results.json)

| Paragraph endings | Four in order | Expected under relabeling | Last pair | Expected |
|---|---:|---:|---:|---:|
| Longer, primary | **36/56** | 2.33 | **42/56** | 28 |
| Shorter, secondary | 19/56 | 2.29 | 30/56 | 27.5 |

Under the null, relabel the four positions together for all gates in the same numbered **váḥid** (a group of gates), independently across ten groups in the primary sample. This keeps related gates together. The one-sided exact tails are 2,017 / 24¹⁰ and 6 / 2¹⁰. Holm correction for the two primary outcomes gives **6.36 × 10⁻¹¹** and **0.00586**. The shorter last pairs do poorly (unadjusted p = 0.339). A second implementation [using integer products](verify.py) reproduced all four decisions and tails from the submitted CSV data. These probabilities concern exchangeability of known sections under a specified shuffle. They cannot give a probability that another message exists.

**Controls on the longer set.** With duplicate final words removed within each section the full order scores 37/56. With all training-book final words excluded from the target, it scores 16/47. Dropping the first and last paragraph per section gives 23/56. Taking the penultimate word’s ending gives 8/56. Suppressing ن, ك and ه gives 6/56. Using the first three eligible paragraphs of each section gives 25/56. For the *first two* sections alone, with three available in each, those first three endings give 106/109, versus 101/109 for a simple ن minus ك count. [Audit plan](audit-plan.md) · [Results](audit.json)

**Do the supplied paragraph breaks matter?** Rotating all the end marks by a common random word offset within each section preserves the gaps between marks on a circle. Retrain each of 4,999 times, rotating both books. The mean scores for full order, last pair and first three endings of the first pair are 9.07, 33.34 and 81.52. With the original marks they are 36, 42 and 106 (Holm-adjusted p = 0.0006, 0.0272, 0.0006). This may measure syntax or editing. It cannot identify who put the breaks there. [Plan](paragraphs-plan.md) · [Results](paragraphs.json)

## Remove the paragraph breaks, keep the sections

Using all word endings in both books was a planned diagnostic. The 56/56 on the longer last pairs motivated a [separate test on the other 56 gates](unbroken-plan.md). Those gates were already known from the paragraph experiment. On this single new comparison, the shorter last pairs score **53/56**, one-sided grouped p = 1/1,024. Full orders get 48/56 in each set. The 96/112 total is descriptive.

| Evidence used for 3 versus 4 | Longer | Shorter |
|---|---:|---:|
| Every word’s last letter | 56/56 | 53/56 |
| First and last 30 words removed | 54/56 | 52/55 |
| All positions in shared five-word expressions removed | 53/56 | 52/56 |
| 100 most frequent training words removed | 53/56 | 53/56 |
| Give no weight to ن ك ه | 49/56 | 50/56 |
| Fraction ending in ك alone | 55/56 | 54/56 |

The two books share 841 distinct five-word sequences in the retained sections. The overlap control drops every covered token. The trimming control loses one pair. With all words ending in ذلك removed, the simple kāf rule still scores 103/112. With only the standalone word ذلك excluded it scores 106/112. The letter before each word’s final letter gives 100/112 for the trained comparison. Information is distributed through the prose. [Results](unbroken.json) · [Details](diagnose.json)

## Now take the sections away

Join adjacent sections, keeping their order known. Try every interior cut, adding the log probabilities to its left under the first mode and to its right under the second. A tie is a miss. This is a much stronger test than deciding which of two intact passages comes first.

| Boundary | Exact word cut | Median absolute error in words | Median error from cutting in half |
|---|---:|---:|---:|
| 1 → 2 | 72/112 | 0 | 245.5 |
| 2 → 3 | 9/112 | 4 | 96 |
| 3 → 4 | 0/112 | 99 | 37.5 |

Even for 1 → 2, picking the first سبحانك works **92/112** times. All 72 exact model hits have this opening. If limited to paragraph cuts, 1 → 2 scores 61/112 against a uniform expectation of 7.41. With a real choice of paragraph breaks, 3 → 4 scores 7/110 against 22.04, with 52/110 for a halfway cut. [Plan](gaps-plan.md) · [Breaks](gaps.json) · [The eight irregular headings, one by one](collation.md)

The implication for future reading is concrete. Learn where the ordinary voice of the text changes, then **match by voice** when testing any other pattern. A change in the way the author addresses the reader can otherwise look like a pattern in the letters.

## Does it travel to Bahá’u’lláh’s Arabic?

The submitted [whole-text study](../baha-modes-rhyme/README.md) already identified prayer and direct address as a strong source of ك. We asked a different question. **Inside the same work**, at the first eligible prayer opening, does the language on the far side sound more like the Báb’s second mode? We used the supplied Arabic prayer prefixes except يا من. These are imperfect proxies, including possible quotations. No labels from Bahá’u’lláh were used to train the letter frequencies.

**Paragraphs.** Give each possible center a score based on the three paragraphs before and the three after, leaving out the center. Rank the marked center within its own work. For works of equal retained paragraph count, permute the observed cue positions among the works, so that a tendency for prayers to come late is preserved. There were 49,999 draws per language with Holm adjustment across the two planned comparisons. [Plan](transition-plan.md) · [Locations](locations.json) · [Results](transitions.json)

| Matched group | Mean rank, 1 is best | Shuffled expectation | Adjusted p | Exactly first |
|---|---:|---:|---:|---:|
| Arabic, 58 works | 0.634 | 0.539 | 0.00088 | 11, expected 7.2 |
| Mixed, 166 works | 0.456 | 0.491 | 0.93424 | 14, expected 16.49 |

Omitting ك lowers the Arabic mean rank to 0.514. Mixed-language failure is relevant. It does not yield a conclusion about Persian alone.

**Words, separate works.** [Before running](transfer-plan.md), set aside all 81 Arabic works with adequate paragraph flanks, including the 58 above. Use the same catalogue filter, one opening per work, and exclude duplicate openings and paired windows. Count final letters in 60 consecutive words on each side, **skipping the nearest 15 on either side**. The cue itself starts the skipped right side. Measure the change in mean log odds of mode 2 against mode 1. For a second comparison require the change to exceed that at the nearest suitable non-prayer paragraph start in the same work, at least 150 words away. [200 pairs of letter sequences and 75 controls](transfer.json)

| Evidence | Change in expected direction | Exceeds nearby control |
|---|---:|---:|
| All endings, planned | **169/200** | **59/75** |
| Only ك | 172/200 | 59/75 |
| Silence ك | 144/200 | 43/75 |
| Silence ك, ن and ه | 118/200 | 38/75 |

Both primary comparisons had to pass. The one-sided sign tails are 1.71 × 10⁻²⁴ and 3.06 × 10⁻⁷ under independent fair orientation per work. Common formulae and shared material can create dependence. Neither tail is a project-wide correction for earlier exploration. The other rows explain how easily ordinary word endings can account for the increase. Only 75 works have space for a nonoverlapping control.

For example, around [BH00130 ¶40](https://portlandiator.github.io/PI_browser/?id=BH00130&paragraph=40&lang=original), ك rises from **1 to 13** words out of 60, against 2 to 4 near ¶38. At [BH00719 ¶12](https://portlandiator.github.io/PI_browser/?id=BH00719&paragraph=12&lang=original) it falls from **10 to 8**. The full model fails there too. A reader seeking unexpected language should compare like with like, including the shift from speaking *about* to speaking *to* someone.

## Reproduction

Use Python 3.12 and set COLLECTION to the [pinned PI Browser](../partial-inventory/README.md) data/collection directory. Run here, in order. The second command uses the two submitted CSV datasets and the first command’s outcome. The final two use the earlier boundary and location files. These checks do not modify any transcribed source.

```sh
python3 order.py "$COLLECTION"
python3 verify.py
python3 transition.py "$COLLECTION"
python3 gaps.py "$COLLECTION"
python3 audit.py "$COLLECTION"
python3 paragraphs.py "$COLLECTION"
python3 unbroken.py "$COLLECTION"
python3 diagnose.py "$COLLECTION"
python3 transfer.py "$COLLECTION"
```
