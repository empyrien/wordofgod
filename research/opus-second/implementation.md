# Running the study

[Plan](plan.md) · [Review of the plan](review-plan.md)

The programs are written and tested on invented material only. No collection text has been read, and there is no result yet.

## Commands

Run from the repository root with Python 3.9 or later. No packages are needed.

```sh
python3 -B research/opus-second/check.py          # every check, about a minute and a half
python3 -B research/opus-second/study.py run --collection .work/collection --out .work/run --minutes 9
python3 -B research/opus-second/study.py status --out .work/run
```

`--collection` is the folder with `metadata.tar` and the `original-*.tar` archives of the pinned inventory. Each archive is checked against the manifest.

Repeat the second command until it prints `finished run`. A call stops in good time before the nine minutes are over and prints `PAUSED`. The next call goes on from there. Interrupted and uninterrupted runs give the same files, byte for byte. Add `--until threshold` to stop once T is fixed, or `--until calibrate` to stop just before the real shapes are scored.

| Stage | What it does | Main output below `--out` |
|---|---|---|
| `prepare` | Reads the searched part, checks the prayer’s old word numbers, counts neighbouring words | `prepared.json`, `text/`, `panels/` |
| `maps` | Chooses the 99 invented pairings from two figures | `maps/selected.json`, with every distance |
| `controls` | Scores each invented pairing | `controls/01` to `controls/99` |
| `threshold` | Sets T from the invented pairings, then lists their passages | `threshold.json` |
| `calibrate` | Genuine prose and planted passages at T | `calibration.json` |
| `real` | Scores the real shapes and the prayer | `real/` |
| `comparison` | Scores ‘Abdu’l-Bahá’s texts | `comparison/` |
| `tests` | The four tests with their conditions | `tests.json` |
| `packet` | The blind reading | `packet/`, with the closed `packet/key/` |

`frozen.json` holds the settings and the SHA-256 of every program and index file. A folder accepts only the version that made it. A changed program needs a new `--out`, so the first outcome stays. `log.txt` holds the times.

**Time and memory.** On 4.1 million invented words this Mac needed 20 seconds to prepare, 13 seconds for each pairing and 0.04 seconds for each of the 5,000 shuffles. That makes about 40 minutes for the whole plan on one core, in five or six calls. Real words may have more twins than invented ones, and then it takes longer. The most memory in use was 735 MB. Outputs take a few hundred megabytes and stay outside Git.

### After the packet

1. Give `packet/reader-1.tsv` to one reader and `packet/reader-2.tsv` to the other, each with `packet/instructions.md`. Keep `packet/key/` closed.
2. `python3 -B research/opus-second/packet.py judge --out .work/run --one SHEET --two SHEET` freezes both sheets and writes `packet/judged/third.tsv` and `next-best.tsv` for the third reader.
3. The same command with `--third SHEET --next-best SHEET` decides which texts read. Only then does it write the continuation sheets in `packet/next/`. Keep `key.json` there closed.
4. `python3 -B research/opus-second/packet.py verdict --out .work/run --one SHEET --two SHEET` decodes the continuations.

### The reserve

`run` never touches it. A record is recognized by its family label and skipped before its text is decoded. To score it once, after a reviewed candidate or a pass in test D:

```sh
python3 -B research/opus-second/study.py reserve --collection .work/collection --out .work/run \
    --open-reserve "I have a reviewed candidate" --tests BC --level 0.05
```

`--tests` takes B, C, BC or D. If only test A passed, use BC with `--level 0.025`. With D no word is saved. The first call fixes the tests and the level for good.

## Two questions about the rule

**The first word that reaches T, and the best text of a paragraph.** These are kept apart. A *passage* is the best eligible text ending at the first word where any eligible text reaches T. It is found by reading from the beginning in source order, so nothing after that word can change it. Test C, the reading sets and the continuation use passages. Test B uses the best text of the whole paragraph, which has no continuation to test. A paragraph has a passage exactly when its best text reaches T. The passage is often not a part of that best text. It can also begin a few ordinary words before a real second text.

**Four different lexical twins.** Step 5 makes them part of what a second text is. The last sentence of step 6 says something else: a paragraph whose best run has fewer than four scores nothing. Taken alone, that would let a refrain of three twins remove a good text elsewhere in the paragraph, even an earlier one. The program therefore looks for the best text among those that qualify. It keeps the sets of twins used so far, so the answer is exact. Beside every count it reports what the sentence taken alone would have left. That second count decides nothing.

## Choices fixed before any score

The programs mark these with FROZEN.

**Text and counts**
- A paragraph needs eight words after separate و are left out.
- For step 1, established words are counted before any و is detached. For step 4 they are counted afterwards.
- The family being read is left out of n(xy), n(x), p(y) and the count that makes a word established. V, the number of words in the add-½ share, is the number of different words in the other families.
- Letters outside the 32, such as ء ئ ؤ, keep their own shape.
- Scores are whole millionths, so ties are exact. Alphabetical order goes by code point, word by word.
- A second text must score above zero.

**Invented pairings**
- Two shuffles that join the same letters are one pairing. A shuffle is dropped if it joins letters that share a real shape in any position.
- For the two figures a word is established if six families have it, which holds whichever family is read. The share is of all words. The average is over words that have a twin.
- If the real shapes lie outside the 99 on either figure, 5,000 shuffles without bands join the first 5,000 and the choice is made again. If they still lie outside, B, C and D are inconclusive. Everything is saved either way.

**T, set phrases and copies**
- Levels fall by ½ from the top. T is the last level before the average first exceeds five, and never less than ½.
- The checks look at the passage alone in test C, and at the whole text in test B. The same checks apply to real and invented shapes. A paragraph that fails one is not given another chance.
- A set phrase is counted with its own place included. A copying variant is a second text whose words stand typed in a row anywhere.
- Passages with the same shapes throughout count once.
- Equal best scores go to more replacements, then to the earlier paragraph.

**The tests**
- **A.** Other stretches are complete blocks of 320 old words from the first word of a record, in SHA-256 order. If the prayer is not where it was counted before, A stays open.
- **C and D.** The three leading families under the real shapes are left out of every pairing.
- **D.** Distances count the words left after step 1. A pair can be near in one place and far in another, and then counts once in each. The three forks are left out by their stems.
- **‘Abdu’l-Bahá.** Each record is its own family, since the index does not cover them. For B, whole records in SHA-256 order are added until they hold as many words as the searched part. If they run out first, B stays inconclusive. The artificial positive-control test uses 500 comparison records to give this check enough text. See the [supervisory checks](verification-plan.md).

**Could it find a real one?**
- In genuine prose a third of the established longer words, to the nearest whole number, stays.
- A planted passage is the densest text the search can build, since someone writing on purpose would change most words. It counts as found if the first text to reach T has at least half of its words inside the planted stretch. One that cannot be built is not found.

**Reading**
- Every word is shown in its commonest typed form, with the conjunctions of its own place. A separate و before the first word lies outside the text and is noted in the key.
- The score of an order is the sum over all its joins. Orders that read the same are one.
- A set without two other orders cannot read. It is not replaced.
- The continuation is the best-scoring way through exactly the next eight words. If three longer words in a row have no twin, the text stops there. Nothing is skipped. A paragraph that ends sooner has no continuation.
- The two other continuations come from other texts made by the rule, or for genuine prose from other genuine prose.

## What can see later words

- The score of a passage cannot, because its own family is left out of all counts.
- T cannot see the real shapes. It comes from the invented pairings on the same texts.
- The checks for set phrases and copies look at the whole searched part. They can only remove a passage. They never move it.
- When one passage occurs twice, the first in catalogue order is kept.
- One small leak remains. Whether another family’s joined و is detached can depend on a word that the family being read helped to establish.

## Limits found while building

- **Short passages cannot read.** Two other orders of the inner two-word blocks need at least seven words. Four different twins fit into fewer, so some passages may be too short for the protocol. Two of 21 sets were in the large invented run.
- **Planted passages may be impossible.** Each join must occur in two families in both texts. In one invented collection the first version of the builder could not make a single one. If fewer than 18 of 20 are found on the real counts, A, B and C stay open by the plan’s rule.
- **The checks for set phrases and copies see whole texts only.** One extra word hides a set phrase from them. For every counted passage, real or invented, the longest set phrase and the longest typed stretch inside it are reported.
- **The affix list leaves some forms of one root as lexical twins**, for example رحمتي and رحمني. Such pairs need judging by hand.
- **If nearly every join is familiar, second texts run through whole paragraphs** and T rises. The check with genuine prose would show it.
- **The ranks are comparisons, not exact error rates.** The real shapes were not drawn from the invented pairings.

## What was checked

`check.py` runs 33 checks on invented words. No step uses collection text.

- **The solver.** It equals plain enumeration in 3,060 small puzzles, 381 of them with ties for the best text and 722 with a twin used twice. The fast upper limit was never too low in 978 paragraphs.
- **Later words.** Passages stay the same when everything after them is removed, reversed or replaced. Continuations equal enumeration, including the cases that stop.
- **The counts.** Scores were rebuilt from step 6 word by word. Reading a family gives the same result as a program that never counted it.
- **The whole run.** T, every count and every best text were worked out again from the exact solution of every paragraph. Test D, the prayer’s stretches and the choice of pairings were counted again by hand-written loops.
- **Known answers.** A hidden second text of 24 words came back whole. In a collection with twenty hidden texts and one more in the prayer, A, B and C pass. In a like collection without any, nothing passes.
- **The reserve.** Its invented records hold bytes that cannot be decoded, so reading one would stop the run. In a second collection a word found only in the reserve never reaches the vocabulary.
- **The reading.** Invented readers went through both packets. The sheets name no source, and no continuation exists before the ratings are in.
- **Repeatability.** A run cut into 97 calls, and a run in another process, gave the same files.

| File | Contents |
|---|---|
| [rule.py](rule.py) | Shapes, twins, scores, the solver and the continuation |
| [corpus.py](corpus.py) | Reading, splitting, old word numbers and counts |
| [study.py](study.py) | The stages and the four tests |
| [packet.py](packet.py) | The blind reading |
| [synthetic.py](synthetic.py) | The invented language and collections |
| [check.py](check.py) | The checks and the timing trial |
