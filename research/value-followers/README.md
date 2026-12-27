# Is the next word part of a sentence?

**No new continuous reading passed.** At one point in the *Mathnaví*, five selected Persian words allowed two different readings. The next three words broke both. A manuscript changed the first word but left the obstruction in place. [Read the words, and compare the pages](long.md).

There is a useful limit to this result. We can now detect one particular kind of **widespread** order. We missed most examples confined to **a minority of works** even when we ourselves supplied the prose.

## Read one word past the number

Take each word with a given abjad value, in order, and read the word immediately after it. In the example, **ملیک** and **صبح** both add to 100. Their followers need have nothing in common. A succession of markers could supply a sentence that no one knew in advance. Claude Code proposed checking whether pairs of followers prefer their actual order to the reverse, and rerunning the entire search with other assignments of values to letters. Codex implemented the search. Each wrote a different model of word order.

We tested this two ways.

* **Read the longest runs blind.** There were 23 eligible runs in Bahá’u’lláh’s writings reaching eight positions under [these restrictions](long-plan.md). Each was tested alongside a shuffle of the very same words, followers of the same markers from other works and a genuine passage. New anonymous packets hid how the initial five words had been judged. Both readers accepted one proposed opening and one opening after the matching markers. Neither reader accepted **any** proposed eight-word reading. Both accepted 22 of 23 genuine passages at eight words. [Individual decisions and sense changes](long.md)
* **Test a rule across works.** Choose one value in the Báb’s Arabic and ask if that value works in Bahá’u’lláh’s Arabic. For Persian there was less material by the Báb, so we used separate groups of Bahá’u’lláh’s works. We never joined the last word of a work to the first word of another. A series of two-word preferences could detect a widespread tendency, even without long runs. It could not certify a sentence.

## Which number traveled?

| Selection side → test side | Model | First choice | Initial score | Test score | Tail among 1,000 | Common letters fixed |
|---|---|---:|---:|---:|---:|---:|
| 554 → 6,166 Arabic records | Primary | 119 | 1.126 | −0.049 | 576 | 562 |
| 808 → 870 Persian records | Primary | 150 | 0.925 | −0.904 | 988 | 984 |
| Same Arabic split | Claude Code | 141 | 1.366 | −0.682 | 907 | 893 |
| Same Persian split | Claude Code | 14 | 1.785 | 0.013 | 532 | 482 |

A positive score favors reading forward after correcting for how words ordinarily follow the same markers. **Five or fewer** assignments could tie or beat the test score, counting the historical one. The score also had to stay positive if any one marker spelling and all its links were removed. Every row failed both tests. This remained true of the removal check when [each model scored the other’s choice](data/cross.csv).

[Primary results](data/transfer.csv) · [Claude Code results](data/replica/transfer.csv) · [All 4,000 choices per model](data/nominated.csv) · [Second set](data/replica/nominated.csv)

**Earlier suggestions.** Of 5, 9, 19, 95 and 361, **19 and 95** had enough distinct pairings on both Arabic sides and **95** on both Persian sides. In a separate check, shuffle followers only among eligible occurrences of each **identical marker** in the same third of works on that side. The closest result was Persian 95 with the second model. On the first side 39 of 5,000 orders equalled or exceeded the observed score. On the other it was 4,496. The limit was 16 on each side after allowing for three tests. None passed. The other values were [insufficiently represented](data/coverage.csv). [First conditional check](data/specific.csv) · [Second conditional check](data/replica/specific.csv)

## How much genuine language would this have found?

We repeated the contest 100 times per condition. For one randomly chosen eligible value we supplied words from real held-out passages of ‘Abdu’l-Bahá, in order, one per appearance. We kept all competing values. A success required selecting that value and passing the test on the other side. The controls keep the sites, masks and comparison followers unchanged. They measure recovery from an existing set of positions, without the additional complication that changing the words of a text might itself change the positions.

| Language and model | All contributing works | About one work in four | Words scrambled within each work |
|---|---:|---:|---:|
| Arabic, primary | 98 / 94 | 7 / 5 | 0 / 1 |
| Persian, primary | 100 / 100 | 9 / 13 | 0 / 1 |
| Arabic, Claude Code | 98 / 97 | 8 / 6 | 0 / 0 |
| Persian, Claude Code | 99 / 100 | 5 / 7 | 0 / 1 |

Numbers before and after the slash are successes out of 100 under two different reference sets. The same control material is reused by the two models. These are separate sensitivity estimates. The table does not measure joint power under the two references. Two Arabic trials in the first set and one in the second would have required a longer passage than any single available source work. We [kept those trials as missed](plant-length.md). Even if every unavailable scrambled case passed there would be at most two successes in any row and reference. [Primary trials](data/sensitivity.csv) · [Claude Code trials](data/replica/sensitivity.csv)

**What remains open.** A minority of Tablets, a different selection rule, a local instruction in a specific work or a reading that does not favor ordinary forward word pairs could be missed. Claude Code pointed out a further weakness. Words taken in their original order at a distance can still have a preferred direction. We would have to show that making them neighbors helps more than merely keeping their order. A future local test should include such discontinuous controls.

## What was held fixed?

* [Coverage](coverage-plan.md) came first. Use the longest original-language representative of each family, dropping families shared across attributions. BB, BH and AB mean the Báb, Bahá’u’lláh and ‘Abdu’l-Bahá. Arabic and Persian are catalogue labels. [Work and word counts](data/sides.csv)
* Each link connects consecutive occurrences of a value from 1 through 361 in one work, at least ten places apart, with different spellings. Exclude anagrams and markers sharing three or more letters counted with multiplicity. Both the marker and follower must fall outside repeated four-word passages. An ineligible occurrence breaks a run. Group links by the two marker spellings, giving each ordered pair one vote. Require twenty such pairs in five works per side and no spelling involved in over half the pairs.
* [Direction test](direction-plan.md), [primary model](score-lock.md) and [second model](replicate-plan.md) were fixed before inspecting the corresponding test rankings. For each observed pair subtract the average of four comparisons, drawing followers from occurrences of the very same markers in other works on the same side. Sum the mean differences by spelling pair and divide by the square root of the number of pairs. This is a ranking statistic. The values in the table are not standard deviations.
* Both models learned from the same AB training families. Against reversed adjacent words in separate AB works, the primary model preferred the actual order 79.9% of the time in Arabic and 82.1% in Persian. The [second model](direction_claude.py) achieved 81.8% and 83.9%. Paragraph shuffles gave 49.7–50.2% after excluding ties. [Calibration and ties](data/calibration.csv) · [Second model](data/replica/calibration.csv)
* **Selection matters.** Each of 999 alternative letter assignments had to find its own eligible numbers, choose a winner and test it elsewhere. In the first set, permutations preserve broad [groups of similar letter frequencies and positions](data/assignment-groups.csv). The historical assignment provided 130 Arabic and 52 Persian candidates against medians of 78 and 24. After [holding the eight most common letters and values above 361 fixed](coverage-sensitivity.md), the medians became 115 and 50. The counts at least as large as the historical ones rose from 11 and 5 to 97 and 396 per thousand. This sensitivity matters. The comparisons do not establish exchangeability of historical letter weights.
* This project has used many of these works in other studies. The split protects a particular nomination against testing on the same examples that selected it. It cannot make the whole catalogue untouched.

## Reproduce

Check all reported transfer ranks, controls and cross-scores from the published numeric tables with just the Python standard library. From this folder run `python3 -B check.py`.

For a full replay, build the [local original-language cache](../numbered-copies/README.md#reproduce-the-tables) from the [pinned inventory](../partial-inventory/snapshot.json) with [prepare.py](../number-readings/prepare.py). Use Python 3.12, NumPy 2.3.5 and a C++17 compiler on a little-endian machine. Set `RAW` to the prepared folder and `NEW` to a path that does not yet exist. Allow several GB for temporary data. No network or model calls are made. The [blind reading replay](long.md#replay) uses the archived votes. The manuscript comparison is separate.

```sh
python3 -B replay.py "$RAW" "$NEW"
```

[replay.py](replay.py) regenerates the sites, all letter assignments, links, calibration, choices and controls. The [separate audit](audit.py) rebuilds every eligible link in the historical graph and in assignments 137 and 999 of both sets directly from the words. It recalculates the scores with rational arithmetic before the square root, omitting the C++ lookup tables. It also checks all comparison sites. In a clean replay, 22 output tables matched the archived data (numeric tolerance 10⁻¹⁰). Keep the original texts and complete reading packets local.
