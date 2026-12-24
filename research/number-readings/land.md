# Count letters, read the words they touch

A space can change the number of every word after it. Could a running total point to a **letter**, with the whole word around that letter as the reading?

**Two of 158 different continuations were judged readable by both initial readers. One of 158 reordered comparisons was too. None sustained the next six words.** The stronger Arabic example is worth inspecting in detail. [Step through the actual words](land-reading.md)

## The proposed rule

1. Pick a passage in Arabic or Persian. Give an editor its first fifty numbered words, with no access to the supplying numbers. Choose a coherent beginning of five or six words by omission alone. Record all choices before searching.
2. In another work start at any letter. Give each consecutive letter its abjad value. Never shift to a different source after finding the opening.
3. Starting at zero, add those values. Count letters in the destination, ignoring spaces and vowel marks. Read the word containing each addressed letter. Stop on a second landing in the same word, an unknown letter, or the end of either text. Never skip a step to make the sentence work.
4. Keep every match for the editor's positions. Test the next six and twelve words without an editor. As a comparison, use exactly the same source values to advance by whole words instead of letters.

For four words of lengths 3, 4, 2 and 5, the first ends at letter 3, the second at 7, the third at 9 and the fourth at 14. Steps **2, 5, 3** land at **2, 7, 10** and read words **1, 2, 4**. A further 1 stays inside word 4 and ends this trial. There can be many different numerical ways to reach the same opening.

This is our testable reading convention. We have no evidence that either author instructs readers to use it. [Plan](land-plan.md) · [Code](land_scan.py) · [Checks on small examples](test_land.py)

## What was independent?

Four fresh Claude sessions chose 48 openings, 24 in each language. We used two passages from *Gems of Divine Mysteries* and two from the *Kitáb-i-Íqán*. We chose their locations by a fixed ordering among eligible passages with 3,000 matching unspaced letters in the inventory and Reference Library versions. Within the chosen stretches the normalized word divisions also agreed. This cannot show that the method works across a disputed word boundary.

Two masked readers accepted 42/48 openings, 6/8 contiguous comparisons and no scrambles. Nine proposals could be reached by letter addresses, eight by word addresses. Two could be reached both ways. There were **15 distinct matched proposals**, 13 with two clear judgments. An independent program worked directly from the archived works and reproduced all 98 sets of starting locations, including the old [Moses example](after.md) under each rule. That example gave 3,571 matches by word position and none by letter position. It stays outside the new results.

[Target locations](land-sample/targets.csv) · [All proposals](land-sample/frozen.csv) · [Opening judgments](land-review/openings.csv) · [Coverage by proposal](land-lookup/counts.csv) · [Independent counts](land-crosscheck.csv)

## How far did they reach?

| Counted unit in destination | Starting sites | Six further steps | Different readings at +6 | Twelve further steps | Different readings at +12 |
|---|---:|---:|---:|---:|---:|
| Letters | 1,966 | 586 | 448 | 176 | 158 |
| Words | 435 | 350 | 268 | 216 | 193 |

The letter rule stops frequently. By the twelfth additional step, 1,789 starts had touched the same word twice and one had run out of source. The word rule overran the destination in 219 cases. Counts of different readings collapse duplicate positions within an opening. They are not counts of independent events. [Each supplying site](land-lookup/sites.csv.gz) · [All extensions](land-reading/paths.csv.gz)

## Compare the language

Before reading, we paired each continuation with the most different eligible reordering of each six-step block. The comparison kept the opening, the step sizes, each final address and the number of adjacent pairs within each block including its first transition. A third version shuffled the selected continuation words. Each pair needed two clear judgments of the whole string, with the change of thought at the join explained.

| Unit and stage | Distinct cases read | Supplied | Reordered steps | Mixed words |
|---|---:|---:|---:|---:|
| Letters, +6 sample | 123 | 2 | 6 | 1 |
| Words, +6 sample | 66 | 2 | 1 | 1 |
| Letters, +12 first sample | 68 | 2 | 0 | 0 |
| Letters, +12 remaining | 90 | 0 | 1 | 0 |
| Words, +12 first sample | 57 | 0 | 0 | 0 |
| Words, +12 remaining | 136 | 0 | 0 | 0 |

The two twelve-step stages cover every distinct eligible extension of the 48 proposals. At that length the same readers accepted 29/34 contiguous samples and 0/34 scrambles. The six-step comparison is a sample. We have not tested all six-step cases for language.

Proposal 19 supplied 1,378 of 1,966 letter matches and 111 of 158 comparisons. It gave one readable continuation in each order. All of the one-case advantage rests on the disputed Persian reading from proposal 34, which had four comparisons. The word and letter methods match different sets of openings. Shared openings, text, readers and nonrandom choices of competitors rule out a simple independent-trials significance test. **No reliable advantage has been established.**

[Initial counts](land-review/summary.csv) · [Plan for the rest](land-check-plan.md) · [Remaining comparisons](land-left-review/summary.csv) · [Claude's statistical review](first-consult/paired.md)

## If two steps point to the same word

We also tried marking every letter reached, then reading each marked word only once. This separate convention kept the 1,966 original openings. It allowed 1,951 starts to supply twelve more distinct words, giving 1,809 different paths. Of the 1,651 new paths we drew 96, 24 per destination paragraph. None passed two readers in any order. Neither did the seven additional lengths from earlier positive readings. The readers agreed on 17/18 intact excerpts and no scrambles. The remaining 1,555 new paths are unjudged.

[Alternative rule](land-mark-plan.md) · [Counts](land-mark/counts.csv) · [Reading results](land-mark-review/summary.csv) · [Follow the Arabic and Persian leads](land-reading.md) · [Test the repeated imperative](return.md) · [Reproduce](first-reproduce.md)
