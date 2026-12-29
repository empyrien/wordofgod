# Can a rule of deletion recover a shorter text from a longer one?

Status: the rule and script are written, but nothing has been run or timed. The source files, `format.csv` and the earlier scripts were not in the folder. The input layout follows the written description. There are no corpus findings here.

## Short answer

**For letters and numbers, the notes report instructions of this kind. For whole words, I found none in this folder.** One general rule can still be tested without assuming anything about intention, wherever a shorter text survives under its own catalogue number.

| | What the folder supports |
|---|---|
| **Evidence, seen only as summary lines** | Steps for taking letters out of a text mostly work as stated ([series 104](map.md)). Some counts take each distinct or doubled letter once (series 45 and 125). |
| **Analogy only** | If a repeated letter can be counted once, perhaps a repeated phrase can be read once. This suggested the rule. It is not evidence for it. |
| **Reasons for caution** | Series 74 could not tell a deliberate omission from other differences between copies. In series 77, a rule for dropping titles made only two choices. In series 282, two of 21 originals and two reversals passed, so order made little difference. |

You report that the survey of widely spaced extracts found no example. That leaves close pairs, which are the subject here.

## The rule

> When five or more words return exactly as they stood earlier in the same text, leave them out. Keep their first appearance.

It reads the longer text alone. Five is one word more than the basmala. I chose it before seeing any data, and there is no second rule to fall back on.

An invented example:

| | Words |
|---|---|
| Longer text | افتح الباب للضيف **ثم قل له أهلا وسهلا بك** وقدّم الماء للمسافر **ثم قل له أهلا وسهلا بك** واترك المصباح قرب النافذة |
| After the rule | افتح الباب للضيف ثم قل له أهلا وسهلا بك وقدّم الماء للمسافر واترك المصباح قرب النافذة |
| New join | الماء للمسافر + واترك المصباح |

"Offer water to the traveller, *then tell him welcome*, and leave the lamp by the window" becomes "Offer water to the traveller and leave the lamp by the window." The first greeting stays, so even a perfect case leaves one addition behind.

## Pairs

| Condition | Value |
|---|---|
| Authors | Records of the Báb (BB) and Bahá'u'lláh (BH), in any combination |
| Shorter text | 60 to 5,000 words |
| Longer text | 1.1 to 3 times as long |
| Shared wording | At least 60% of the shorter text lies in four-word runs also found in the longer |
| Additions | At least three places where the shorter text closes up 3 to 100 words of the longer |

Pairs from different catalogue families decide the result. Pairs within one family may be copies or editions of one work, so they are reported separately. Linked families form one group with one vote. The voting pair is the one with the longest shorter text, whatever the rule does there.

These values are judgements. None was estimated from the texts.

## How the held-out words stay out of the fitting

There is no word-by-word alignment.

1. The rule marks its cuts in the longer text without seeing the shorter one.
2. Each cut creates a join: the two words before it and the two after.
3. The join is right if those four words stand together in the shorter text and nowhere in the longer.

Shared wording is measured by runs found in **both** texts. Joins are scored by runs **missing** from the longer one, so no run serves both purposes. A pair must also contain at least three additions. That confirms there is something to recover, not that the rule recovers it.

Groups in splits 2, 3 and 4 are held out and decide the result. Splits 0 and 1 are for reading.

## Test

**Comparison.** The same cuts, with the same lengths and spacing, are slid to 199 other positions in the same text (some positions recur in texts under 200 words). The measure is the share of additions correctly closed, averaged over groups. There is one test, at 5%.

**Artificial pairs.** Up to 40 real texts receive six extra words after every twenty. This checks the instrument and says nothing about the authors.

| Added words | Required |
|---|---|
| The same six each time | At least 70% of additions closed |
| A different six each time | At most 10% closed |

The second line also shows the rule's limit: it cannot see additions that do not repeat.

| `status` | What may be said |
|---|---|
| `INPUT_PROBLEM`, `CONTROL_FAILED` | Nothing about the texts |
| `TOO_FEW_GROUPS`, `TOO_FEW_CUTS` | Fewer than six usable groups. The question stays open, and the thresholds should not be loosened to reach six |
| `NOT_SUPPORTED` | Repetition did not place the cuts reliably better than the moved cuts did |
| `BETTER_THAN_MOVED_CUTS_BUT_OFTEN_WRONG` | Repetition is a clue, but following it would not give the shorter text |
| `RULE_HOLDS_ON_HELD_OUT_PAIRS` | In these pairs, most additions were closed and most cuts were right |

Even the last result would not show that anyone meant the longer text to be read this way. The shorter text could be an abridgement, an earlier version, a copyist's omission of a refrain, or a separate use of the same source. A catalogue number does not settle which.

## Reading the output

| File | Contents |
|---|---|
| `result.json` | Status, the deciding test, controls, counts, settings and input digests |
| `pairs.csv` | One row per eligible pair, with no source words |
| `open.tsv` | Splits 0 and 1: every cut and every missed addition, with the original words |
| `held.tsv` | The same for held-out groups, with coordinates only |

1. Check `status`, then `artificial_pairs`, then `largest_group_in_families`. One very large group suggests that formulas have linked unrelated works.
2. Read `open.tsv`. `RIGHT` joins stand in the shorter text. `WRONG` joins do not. `MISSED` marks an addition the rule left in place. `END` marks a cut too close to the start or end of the text to check.
3. For each `RIGHT` join, ask whether the sentence is grammatical in the original and whether the words left out are a refrain, a gloss or a quotation.
4. For `MISSED`, note what the additions have in common. That may suggest another rule. It would need its own plan and material not used here, because `held.tsv` will already have been scored.

A right join recovers wording that already survives. It is a check on the method, not a new reading. Only if the rule holds would it make sense to apply it unchanged to texts with no shorter parallel, with readers judging the result as [READING.md](READING.md) describes.

## Limits

- A pair whose shorter text keeps its refrains will count against the rule. That is intended.
- If the words beside two repeated phrases also happen to match, the cut runs too far and is scored wrong.
- Matching uses the supplied normalized words. A changed spelling or a detached و can hide a repetition or a join.
- Additions of one or two words are counted in `small_additions` but not tested, since many may be differences between editions.
- Longer texts over 15,000 words are not examined, nor are additions so frequent that few four-word runs survive.
- The first screening samples 32 runs per text and can miss a pair. Very formulaic texts may not be screened at all. The number is reported.
- The artificial pairs skip that screening, so they do not measure how many real pairs it misses.
- The Qur'an, traditions and poetry are not in the corpus as described, so a shared outside source must be checked by hand.

## Running

`python3 -B deletion.py RAW OUT`

OUT must be new or empty. The script first checks itself on a small case worked out by hand. It uses the Python 3.9 standard library only and prints its CPU time.
