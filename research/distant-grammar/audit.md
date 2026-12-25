# Independent review of study.py

## Conclusion

I found no error in the arithmetic of the association statistic, the score or the maximum rank. The expected counts follow [scope.md](scope.md). I did find departures from the plan, checks that are missing, and several statements that claim more than the code supports.

**Place little confidence in a large score as evidence of language.** The score alone can justify choosing what to read first. A pass in all three control families would show that this arrangement did unusually well under this measure. It would not show that the words form a sentence.

This review comes from reading the files. I could not run any code, including [tests_extra.py](tests_extra.py), and I saw no corpus data or results. Statements about real data below are marked as open questions.

## What holds up

| Part | Finding |
|---|---|
| Expected counts (`study.py:214-227`) | Every ordered pair of different positions is counted within its own block, then multiplied by 11, 19 or 36 over 132. This is exact for a random order of the block. Repeated words are separate positions. |
| Keys and direction | Training and scoring use the same order, views and distance bands. |
| Score (`study.py:276-328`) | `reference` agrees by inspection, including negative halves and the two end positions. |
| Permutations (`study.py:475-502`) | All are valid orders. Both step controls keep the total distance, so no selected position passes the path's original twelfth position. |
| Ranks (`study.py:603-622`) | Ties count against the leader. One permutation is shared by all sites in a trial. The worst of three ranks is used. |
| Maximizers (`study.py:583-598`) | Each trial's maximum is rebuilt and rescored, as the scope requires. |
| Training filter (`study.py:708-709`) | Records marked split 0 in `records.tsv` are excluded, and so are records without the AB prefix. |

`reference` shares the association table and word codes with the main scorer. It can catch an error in combining values, but not an error in training or coding.

## Findings to resolve before the run

1. **Destination families are not enforced.** The plan allows no source or destination family to be reused. `freeze_shortlist` uses the destination record's pin instead (`study.py:635-636`). The family table is loaded and passed to `load_sites`, which never uses it. Two related Tablets could both enter the shortlist. Also confirm that the `family` column in the sites file describes the source.

2. **The longer cards expose the continuation.** `withheld.json` stores only offsets, but `long_panel_cards.json` contains the printed words, site and arm (`study.py:841-845`). If a shortlisted path has at least 14 words in its first paragraph, words 13 onward appear there. An intact card can also overlap the continuation. Write the long panel elsewhere, or keep it from everyone involved in the first reading.

3. **Separation of training and test is only partly checked.** The code does not compare the split in `records.csv` with the one in `records.tsv`. It does not check whether one family falls on both sides, or whether any prefix longer than `AB` should be excluded. I cannot tell whether any of these occurs. Report the counts before calling the split-0 prose unfamiliar.

4. **Unknown words may act as one word.** Any id outside the index is scored as code 0. If `records.tsv` also uses 0 for unknown words, training can learn that unknown words attract each other. If the forms index assigns id 0 to a real word, training and scoring code it differently. Check both files. If unknown words occur, give them no association.

5. **Printed words are not checked against positions.** Nothing confirms that a paragraph in `forms.tsv` has as many words as `size`. A mismatch could put the wrong words on a card without an error. Two site checks are also missing: that the twelfth word lies inside the paragraph, and that the paragraph exists.

## Limits on interpretation

**The association table is one-sided.** Pairs seen fewer than three times are dropped (`study.py:235`). With 50 expected, a pair seen three times is penalized, but a pair seen twice scores zero. Rare pairs enter only when seen often enough, which favors positive values. The threshold counts pairs, not contexts, so one repetitive block can create an entry. Controls use the same table, so this does not by itself invalidate the ranks. It does mean the score is not a calibrated measure of evidence.

**The three views overlap.** A word's form determines its first and last letters. In a two-letter word all three views see the same letters, so one relationship can be counted up to three times.

**The score does not test whether a sentence connects.** Each word takes its best partners independently. Nothing requires the partners to form one structure, and repetition is not penalized. An artificial table lets one word repeated twelve times reach the maximum score.

**One loose word does not cap the score.** The plan and the code comments say it does. In an artificial example, a sequence with one unconnected word outscores a fully connected sequence with weaker links. Remove that claim.

**The controls preserve different things:**

* `steps` does not preserve the number of adjacent word pairs. A step of one in the first slot selects the paragraph's first word and joins nothing. Moving it changes the exposure to intact phrases.
* `fixed` preserves the gaps between selected words and the slots of all adjacent pairs. It is the most relevant control for borrowed phrases. Its permutations do not form a group across sites with different fixed slots, so call the result a comparison rank, not an exact p-value.
* `words` keeps the vocabulary but breaks up intact phrases. Beating it may show only that the path contains ordinary adjacent text.

**A failure can also be uninformative.** If a leader has few movable steps, or many equal ones, a step control often reproduces the original path. With one movable step, the `fixed` rank is always 1. Report the number of distinct arrangements available to the leader.

**The bootstrap interval is not uncertainty in the rank.** It depends on the field size and the number of tied leaders, not on the size of the lead. Describe it as the stability of the tie count, or omit it.

**The prose comparisons answer a narrower question.** They use uninterrupted AB prose, while the target is words selected at intervals from Bahá'u'lláh's writings. Splices are not matched by language, so an Arabic and Persian mixture could be easy to detect. Windows can cross paragraph boundaries, and windows from one work are related. Use the name "paired win fractions" and report results by language and record.

**This is not a fresh test.** The paths had been assessed before, and the permutation labels come from the earlier plan. If that study used the same labels, its trials and these are not independent. The two noticed starts were chosen after being seen, so their separate ranks are descriptive. If split 0 helped validate the older combiner, it is not wholly untouched here either.

## Smaller points

* The model fingerprint covers only the version, counts and weights (`study.py:713-715`). Different tables can share it. Hash the sorted table and all settings.
* All 14,723 sites are scored, although the scope limits scoring to 9,257. The extra scores do not enter the ranks or the shortlist. They affect only the order of the long panel.
* The comparison with the fixed first marks is not in this program and must be done separately.
* Three of the four cards for a site share words, and a `fixed` card can equal its candidate. Readers may link them, so do not count them as independent judgments.
* The existing tests check the expectation for one key in one block. They do not cover control maxima, site loading, the shortlist or the training filter.

## How to treat a large score

| Outcome | What it supports |
|---|---|
| High score, any control rank above 0.01 | No numerical lead. Keep the result and its rank. |
| All three ranks at or below 0.01 | A numerical lead worth reading. No claim about meaning. |
| That lead, plus a defensible blind reading | Provisional evidence of a connected fragment. Compare it with the other cards and existing marks. |
| The same sense also continues into the unopened words | Stronger evidence of intelligibility. Origin, intention and novelty remain separate questions. |

Before interpreting any lead, record its adjacent pairs, longest intact run, repeated words, unknown words and number of distinct arrangements. Check whether its intact phrases occur in AB training text, since a quotation or formula could raise the score.

A complete failure would mean that this measure found no numerical lead. It would not show that no readable path exists.

Suggested wording for a pass: "Under this measure, the highest-scoring path ranked at or below 0.01 against the largest scores from 999 rearrangements in each of three families. The rank does not estimate the probability that the path contains a sentence."

## Additional tests

Run in this folder:

`python3 -B -m unittest tests_extra`

`Confirmations` has seven tests. They cover the exact expectation, block separation, a third scorer, all 999 permutations in each family, control maxima and ranks, held-out selection and the shortlist. A failure there should stop the report.

`KnownLimits` has twelve tests. **A pass there means the limitation is present.** When the code is corrected, replace the matching test. The tests use artificial inputs and say nothing about how often a problem occurs in the real files.
