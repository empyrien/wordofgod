# How many different instructions stand behind 9,257 paths?

**The 9,257 paths are not 9,257 instructions.** They use at most 208 starting places, 161 different twelve-step sequences and 47 supplying families. How many of those starting places are ordinary prose cannot be read from the files in this folder. [test.py](test.py) counts them.

This is a study of the design. It opens no reader judgment, drops no path and applies no language filter. It was written after seeing the published totals and before running the script or seeing any source run. The folder's existing [plan.md](../unbroken-steps/plan.md) belongs to the card study and is unchanged.

## What the existing counts already show

| Unit | Count | Largest single share of paths | If none works, 95% upper limit on the working share |
|---|---:|---:|---:|
| Path | 9,257 | 1 | 0.03% |
| Twelve-step sequence | 161 | 4,237 (46%) | 1.8% |
| Supplying family | 47 | 5,794 (63%) | 6.2% |

The first three columns come from [groups.json](../unbroken-steps/groups/groups.json). The last is 1 − 0.05^(1/n). It treats units as a random sample, which these are not, so it only shows how much the choice of unit matters.

* **Two families dominate.** BH01964 supplies 5,794 paths and BB00005 supplies 2,470, together 89%. By inverse Simpson index the 47 families are worth about 2.1 equally used ones. The card plan calls these figures "starts", but they add up as paths.
* **One sequence may supply all the paragraph coverage.** The most used sequence has 4,237 paths, and there are 4,237 receiving paragraphs. Equal totals do not prove that it reaches each one once. The script checks.
* **Small values are favored.** Twelve steps must fit in one paragraph. The first twelve letters in abjad order total 105. The twelve common whole-word values in [the word study](../number-readings/whole-words.md) total 724 if each is used once. This arithmetic shows why letters have an advantage. It does not show which runs in the table are letters.
* **Repetition of a start adds places, not instructions.** Under the stated rule, the number of paths from a start depends only on its twelve-step total, its eighteen-step total, its own family and the paragraph sizes.

[Earlier work](../number-readings/twelve.md) reports an alphabet start in BB00005 and an inscription given first as separate letters and then as words. That is evidence that both kinds occur in the inventory. It does not say how many of the present starts they supply.

## Address diagnostic

1. Check the frozen table's sha256 and replay every address from the cached values. Any mismatch stops the run.
2. Count paths by start, step sequence, region, source record, source family, destination and paragraph. A **region** joins starts in one record whose eighteen-word runs overlap. For each level give the largest share, inverse Simpson index, exponential entropy and the upper limit above.
3. Predict each start's path count from the two totals and the paragraph sizes. Report every disagreement.
4. Add starts from most to least used. Record the new paragraphs and new destination words each contributes.
5. Leave out each family, then the largest one and two. Report how the share of prose changes.
6. Cap the paths per start at 1, 2, 5, 10, 25, 50 and 100 to show what a more even deck would retain.
7. Search every start in the BH and BB panels for runs that would fit the same destinations. List how many are absent from the table and how many are short enough but contain a word of value zero.

## Classification

The unit is one start. The main window is its first twelve words. Eighteen words, the length each path had to supply, is a check. Spellings are folded only for comparison. Cached values are never recalculated. Rules apply in this order.

| Kind | Rule for twelve words |
|---|---|
| symbol | Any token without an Arabic-script letter |
| alphabet | At least 6 words in letter runs, with 4 or more in alphabetical order |
| spelled | At least 6 words in letter runs, and at least 6 letters of the window lie in eight-letter strings found in joined writing |
| letters_other | At least 6 words in letter runs, neither of the above |
| mixed | Any other letter run, or two or more lone letters besides wāw |
| stock | At least 8 words inside five-word strings found in 10 or more paragraphs |
| particles | Fewer than 4 different content words, or fewer than 8 different words |
| lexical | Everything else |

* **Letters.** A letter run is three or more one-letter tokens with at least two different letters besides wāw. Names of letters count only in an alphabetical stretch of four. Both abjad and hijāʾī orders are tried, forward and backward. A lone wāw is a conjunction.
* **Spelled formulas.** "Joined writing" means that the eight letters occupy at most four words somewhere in the inventory. No expected formula is supplied. The output also says whether the joined form is in the same record.
* **Stock wording.** Familiar formulas written as whole words are separate from both spelled letters and other prose. Copies of a work can also produce repeats.
* **Particles.** One list covers Arabic and Persian and is applied to every record. A second definition uses only frequency: words of two or three letters among the 150 found in the most records. Neither settles ambiguous spellings such as علی.
* **Symbols.** The path rule stops at a value of zero. If the inventory gives bare symbols that value, they cannot occur in a usable run. The script checks this and separately marks punctuation or digits attached to a word.

The cutoffs are choices, not estimates. `lexical-curve.csv` therefore gives the number of starts for every minimum number of content words, under both lists and both lengths. The same classifier is run on every 997th position in the BH and BB panels. If it calls few ordinary windows lexical, the rule is too strict and the main count should not be used alone.

"Lexical" describes the kinds of words present. It does not mean that a run is a sentence, that its author intended a count, or that it is a better instruction.

## Answer to report

Give the number of lexical **starts** first, then their step sequences, regions, families and paths. Give the number that remain lexical under both lists and at both lengths. Keep stock wording on its own line. State the reference result beside them. If most lexical starts fall in one region or family, say so before giving a path count.

A small number would mean that the card study tested ordinary prose as a source of instructions only weakly. It would not make any failed reading more plausible. A large number spread over many families would remove this particular objection.

## Files

Run `python3 -B test.py RAW OUT` with a new OUT. Existing result files are never overwritten.

| File | Contents |
|---|---|
| results.json | Checks, main answer, concentration, omissions, coverage and search counts |
| classes.csv | Starts, sequences, regions, families, paths and coverage by kind |
| starts.csv | One text-free row per start, with every feature and reason for doubt |
| lexical-curve.csv, reference.csv, caps.csv | Threshold, ordinary windows and capped decks |
| private/review.tsv | **Contains source text.** Up to 32 doubtful and 8 clear runs |

A start is doubtful if its letters are unexplained or mixed, the two lengths or lists disagree, it lies next to a cutoff, its alphabetical stretch is short, or symbols are present. Review cases are chosen by digest, one per step sequence and spread over regions. The table omits the assigned kind and does not mark which cases are doubtful. Reviewers should fill in their columns before opening starts.csv. Their decisions should be reported beside the automatic classes, without replacing them.

## Limits

* Paragraphs, word divisions and separate letters are editorial features of the inventory. Another edition could change a class or an address.
* The search for absent starts uses only the 4,237 destinations in the table. It can miss starts that would reach only other paragraphs, and it does not know the original study's exclusions.
* Eight letters can match joined writing by chance or by quotation. A match shows an attested spelling, not the purpose of the run.
* Starts in one work, copied works and overlapping regions remain dependent. Counts by family are the most cautious.
