# Do undotted words hold together across the gaps?

This is the replacement design in `review.md`, and `study.py` carries it out. Nothing has been run yet.

**Question.** Read only the words of a paragraph that are written without dots, in order. Do they hold together better than words taken from the same paragraph without regard to dots?

A *run* is a stretch of chosen words that are neighbours in the source. The gaps lie between runs.

## Letters

| Class | Letters |
|---|---|
| Undotted | ء آ أ ؤ إ ئ ا ٱ ح د ر س ص ط ع ك ک گ ل م ه ۀ و ى |
| Dotted | ب پ ت ة ث ج چ خ ذ ز ژ ش ض ظ غ ف ق ن |
| ي and ی | Undotted as the last letter, or directly before ZWNJ or ء. Dotted elsewhere. |

The steps are, in order: NFKC; read ya with U+0654 as ئ; drop marks and tatweel; decide final ya; drop ZWNJ. A word is undotted only if all its letters are.

A token with no letters, or with any character outside the table, is never chosen. It keeps its place in the paragraph. This includes a word with punctuation attached.

**Stop rule.** Before extracting anything, the program tests the twelve words in `checks.txt`, the variant spellings that file also settles, and words 5–324 of BB00432. If any fails, the report names the word and the characters responsible, and the run ends. The rules do not adapt.

## Passages

1. Leave out the families of BB00432, BB00266, BH00234, BH00002, BH00012 and BH00031, every family in `RAW/reserved.txt`, and every family found in more than one panel.
2. A paragraph is eligible if it has 8–16 undotted words, they are at most half of it, and they fall in at least four runs.
3. In each panel, rank the families that have an eligible paragraph by SHA-256 of `1357556:family`. Take the first 10 from each of BB, BH and AB, 30 in all. In each family, use the paragraph with the lowest SHA-256 of `1357556:pin:paragraph`.
4. The next 10 families, with the panels in turn, each lend a paragraph's word count and run lengths to a planted passage.
5. The families after those are held back for the repeat.

## Cards

Each of the 70 cards shows the same words in two orders, the original and an altered one.

- **Undotted (30).** All the undotted words of the paragraph.
- **Comparison (30).** The same run lengths, in the same order, placed at random in the same paragraph with at least one word between runs. All placements are equally likely, except that the undotted one is not allowed.
- **Planted (10).** New connected passages in undotted words, by a writer who will not be a reader.

In the altered order, the words of a run stay together and the first run stays first. The other runs are rearranged so that no two runs that followed each other still do, judged by wording. All allowed orders are equally likely. If there is none, the comparison is redrawn, up to 1,000 times, or the family's next paragraph is used.

Every random step is seeded with a string that begins `1357556:`.

**Checks on each planted passage.** It must:

- answer a request and have exactly the requested number of words;
- use only undotted words that occur in the corpus;
- come back unchanged when placed in its spare paragraph and extracted by the same code;
- allow an altered order;
- not already stand whole in the corpus.

If one passage fails, no packet is made. The report names the passage and the problem.

## Reading

Three readers of Arabic and Persian, who have not seen this plan or the review, work alone. They are told only that each card has the same words in two orders. They must choose the order that reads better, then write what it says, or "nothing". Only the choice is scored. The two cards from one paragraph are in different halves of the packet.

## Decision

A family's score is the number of readers who chose the original order on its undotted card, minus the number who did so on its comparison card.

- **Void:** fewer than 24 of the 30 planted judgments are right.
- **Pass:** the mean score of the 20 BB and BH families is above zero and above AB's mean, with one-sided p ≤ .05 from 10,000 random sign flips.
- **Not supported:** anything else.

After a pass, repeat once without changes on the families held back, with ten new planted passages. Claim support only if the repeat also passes. Publish every pair and answer whatever the outcome.

## What a result can say

- **The p-value rests on an assumption.** It treats each family's score as equally likely to be positive or negative when there is no effect. Nothing here randomizes which words have dots. The p-value describes the scores and does not prove intention.
- **A preferred order need not mean anything.** What readers write is published but not scored.
- **Undotted words may be easier to put in order in any author.** AB is a rough check on this, with 10 families.
- **An ending may give the answer away.** Only the first run is fixed, so a closing formula or signature can mark the original. The summary counts how many streams of each kind reach the end of their paragraph.
- **Final ya is a convention.** The summary says how many of the 30 undotted streams would change if it counted as dotted.
- **Only a large effect is detectable** with this many families and readers.

## Running it

`python3 -B study.py RAW OUT`, with a new OUT each time.

| In RAW | Written to OUT |
|---|---|
| no `plants.tsv` | `preparation/`: `requests.tsv`, `vocabulary.tsv`, `README.txt` with the format of `plants.tsv`, and `census.json` |
| `plants.tsv` | `packet/` (cards and three answer sheets), `private-key.tsv`, `coordinates.tsv` (no text), `withheld/` |
| also `answers.tsv` (the three completed sheets joined) | the score in `summary.json`, and `results.tsv` with every pair and answer |
| also `plants-repeat.tsv`, after a pass | the repeat's files, in `repeat/` |
| also `answers-repeat.tsv` | the repeat's score |

`summary.json` is always written. If the run stopped, it says why.

Readers get `packet/` and nothing else. `withheld/` holds the repeat: its pairs, its coordinates and the requests for its planted passages. Leave it closed unless the first round passes.

## Choices the review left open

- The earlier plan is not in this folder. I rebuilt the letter table from `review.md`, `checks.txt` and `dotless.md`, and added آ and ٱ as forms of alef. The six named exclusions are the ones I was given.
- The comparison stream also avoids tokens that have no letters or a character outside the table.
- Wording is compared without marks, hamza or ZWNJ, and without the differences between forms of ya, between forms of kaf, and between ة and ه.
- In each panel, five undotted cards fall in each half, and the original is A on five of the ten cards of each kind. A reader who always answers A therefore gets a mean score of zero.
- If a panel has too few families, the run continues with those it has and reports the shortfall. If there are fewer than ten planted passages, the void rule becomes "fewer than 80% right".
