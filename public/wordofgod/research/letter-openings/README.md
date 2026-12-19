# Do three chapter openings add up to a multiple of 171 by design?

Most chapters of the Báb’s commentary on the Sura of Joseph open with a group of detached letters. An [earlier count](../headers-review.md) in the manuscript INBA 3 found three different groups that add up to a multiple of 171: المق, الميص and المعرا. They are 3 of 25 groups that begin with *alif–lām–mīm* and go on, p = .052. The number 171 was chosen after looking at them, so they could not confirm it. The lead has stood open since.

**Result.** The lead gets weaker, for two reasons.

- The three groups do not stand together in either manuscript. INBA 3 has «الميس» (141) where the typed texts have «الميص» (171). Princeton 41 has «المعر» (341) where INBA 3 has «المعرا» (342). Each manuscript has two of the three, and not the same two. **Only المق is in both.**
- The Báb’s other works cannot supply the fresh test. They hold 19 different groups, and only one of them is new, begins with *alif–lām–mīm* and goes on. The test needed ten.

Nothing here shows that 171 was intended. The study also does not prove that it was not. The [protocol](protocol.md) and its two addenda were written before each step.

## The openings in two manuscripts

| Chapter | Typed INBA 3 | Second typed text | INBA 3, photographs | Princeton 41, photographs |
| --- | --- | --- | --- | --- |
| 16, 27, 65 | المق 171 | المق 171 | المق 171 | المق 171 |
| 21 | الميص 171 | الميص 171 | **الميس 141** | الميص 171 |
| 17 | المعرا 342 | المعر 341 | المعرا 342 | **المعر 341** |
| 105 | المعرا 342 | المعرا 342 | المعرا 342 | **المعر 341** |

Two language-model readers read each manuscript. They were shown no reading, except for chapter 17 in INBA 3, which the [earlier study](../changed-word-reading/README.md) had read with both typed readings offered. The readers of INBA 3 agree with each other at all these places, and so do the readers of Princeton 41. I checked chapter 21 in both manuscripts and chapter 17 in Princeton 41 myself. All six openings and six others are in [`princeton.csv`](princeton.csv).

- **Chapter 21.** In INBA 3 the last letter has the flat stroke and wide bowl that the scribe writes for *sīn* in chapter 97. It has no loop, and the scribe’s *ṣād* in chapter 50 has one. A single dot above the group is unexplained. In Princeton 41 the letter is a clear *ṣād*. INBA 3 may simply have a slip here, so الميص can still be the older wording.
- **Chapters 17 and 105.** The sum depends on one *alif* at the end. INBA 3 writes out *rā’* with an *alif* after it. In nine other chapters (19, 26, 34, 47, 75, 76, 84, 86 and 99) the second typed text lacks such an *alif* where the typed INBA 3 has it. Whether the sum is 342 or 341 therefore follows a copyist’s spelling habit.

With the photographs’ letters, the old count for INBA 3 falls from three to two.

| Openings of INBA 3 | Multiples of 171 | Expected | p |
| --- | --- | --- | --- |
| *Alif–lām–mīm* with more letters, as typed | 3 of 25 | 0.85 | .052 |
| The same, both readers agreeing | 2 of 25 | 0.79 | .19 |
| The same, with doubtful places looked at again | 2 of 25 | 0.75 | .17 |
| All groups, as typed | 3 of 52 | 0.47 | .012 |
| All groups, both readers agreeing | 2 of 54 | 0.48 | .083 |
| All groups, with doubtful places looked at again | 2 of 53 | 0.48 | .084 |

These are corrections of an old count and not new tests. Under the same model, at least one multiple among 25 such groups, as in the one string both manuscripts share, has a chance of about one half.

## The Báb’s other works

[`extract.py`](extract.py) took the first word after every full invocation «بسم الله الرحمن الرحيم» in 650 other texts of the Báb. There are 612 invocations and 81 different words. Two readers who were not told the purpose sorted them, and agreed on all 81. Nineteen are detached letters, nearly all in the *Kitāb al-Rūḥ* (BB00009).

| Groups of detached letters | Number |
| --- | --- |
| Different groups | 19 |
| Also at the head of a chapter of the commentary, so not new | 9 |
| New | 10 |
| New, beginning with *alif–lām–mīm* and going on | 1 |

The main test needed ten of the last kind. A [wider search](wider.py) of the first word of every paragraph by both authors, about 104,000 paragraphs, found five such groups, all of them already in this list. **The main test is closed as not testable on this collection.** This includes the 40 places in the *Kitāb al-Rūḥ* that an [earlier page](../partial-inventory/comparisons.md) set aside: they come down to a handful of groups, and most of those are also in the commentary.

The second test used all ten new groups. None is a multiple of 171, and chance would give 0.05. A sample this small could hardly have shown anything, so the miss carries no weight. [`openings.csv`](openings.csv) has every group with its sum.

Noticed afterwards: none of the 19 groups, new or not, is a multiple of 171. The three groups in question do not occur at these places in the Báb’s other works.

## Reading the rest of INBA 3

An [earlier study](../changed-word-reading/README.md) had read 24 openings in the photographs, those where the two typed texts differ. The other 87 were read here, two readers each ([instructions](reader-instructions.md), [results](photographs.csv)).

| Two readers against the typed text | Chapters |
| --- | --- |
| Both have the typed letters, or both find none | 77 |
| Both have the same other letters | 7 |
| The readers differ | 3 |

I had predicted at least 80 in the first row. **The prediction fails** as counted. I then compared the letter shapes, knowing the typed text:

- **Four of the seven are not errors of the typed text.** In chapters 73, 89, 94 and 111 both readers saw «المر». The scribe ends «بسم», in the heading of chapter 2, with the same loop and sloping tail. The shape is a *mīm*, and the typed «الم» stands.
- **Two are accepted.** They are «الميس» in chapter 21 and «طبع» for «طيع» in chapter 95, where there is one round dot and not the scribe’s two-dot bar.
- **One is open.** In chapter 28 there is a two-dot bar above the last letters of what is typed as «الم».
- Of the three places where the readers differ, two keep the typed letters (6 and 35), and in chapter 81 I read «المبع» for «الميع».

After this, 83 of the 87 typed openings stand, three are corrected and one is open. Two typed texts can share a slip, so their agreement is not proof of what the manuscript has.

## Limits

- All readers were the same language model, Claude Opus 5.5. At four places both made the same mistake about *mīm*. Someone who reads Arabic manuscripts should confirm chapters 21, 28, 81 and 95.
- The readers of Princeton 41 were told how a final *ṣād*, *sīn* and *mīm* can look. They were not told which places mattered.
- Only twelve openings were read in Princeton 41.
- The second look was mine and was not blind. The strict count is given beside it.

## What would settle it

The only independent material left is in manuscripts. An early dated copy of the commentary would show whether chapter 21 ends in *ṣād* and whether chapters 17 and 105 end in *alif*. A new work with many new groups would be needed for a fresh test of the number. Until then, 171 should not be used to build a reading rule.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md), and `inba3.txt` is the [typed transcription](../headers-review.md). Princeton 41 is [online](https://catalog.princeton.edu/catalog/99131595485606421). It was viewed there and is not copied here.

```sh
LETTERS=../changed-word-reading/second-text-letters.csv
CHECK=../changed-word-reading/manuscript-check/results.csv
python3 extract.py COLLECTION candidates.json judge-list.md
python3 score.py candidates.json judge-1.json judge-2.json $LETTERS $CHECK openings.csv result.json
python3 wider.py COLLECTION wider.json wider-judge-list.md
python3 kit.py inba3.txt $CHECK ../text-families/folios.csv .
python3 compare.py readings.json $LETTERS $CHECK settled.json photographs.csv photographs.json
python3 princeton.py princeton-readings.json photographs.csv princeton.csv princeton.json
```
