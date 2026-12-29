# Can one number pick out a continuous passage?

**We found no sustained passage in the five strongest candidates.** In two rounds, Claude Code and Codex each recognized all five intact comparison texts. Neither accepted a numerical reading at 16 words or after the next eight were revealed. What remains uncertain is whether a good reading could be buried farther down the list. Our own tests show that can happen.

[Follow-up with three-word sequences and 400 more trials per condition](sequence.md)

[The five choices](data/primary/selected.csv) · [First readings](data/votes-16.csv) · [Continuations](data/votes-24.csv) · [Sarráj in four sources](sarraj.md) · [Recheck](#reproducing-the-study)

## Try the rule

Choose a value in a single Tablet. Whenever a word adds up to that value, take the very next word. Keep going in written order. We used **every positive value** in the [project spelling](../number-readings/prepare.py), with a break whenever the next word would fall in a new paragraph. We looked for local stretches because a passage may begin well inside a work. A clipped first or last clause is allowed. No subject, translation or expected wording is prescribed.

In the *Tablet to Sarráj* the highest-ranked stretch uses 186. These are the first five sites. A number is a position in the original work, starting at 1.

| Position | Word worth 186 | Calculation | Read next |
|---:|---|---|---|
| 8,659 | مقامه | 40 + 100 + 1 + 40 + 5 | و |
| 9,365 | معلوم | 40 + 70 + 30 + 6 + 40 | بوده |
| 9,494 | فوق | 80 + 6 + 100 | ان |
| 10,137 | معلوم | 40 + 70 + 30 + 6 + 40 | شد |
| 10,282 | معلوم | 40 + 70 + 30 + 6 + 40 | شود |

Here is the resulting sequence, normalized. **This is a computer selection, not a quotation.** Read the two lines in order.

<div dir="rtl" lang="fa">

و بوده ان شد شود لدي راسم و لو شد ايديهم بوده شود شد نمايد احباء

شود مقامات رتبهٴ شمس شمس رب كل ان

</div>

Look at positions 4 and 5. In the source the two verbs belong to separate occurrences of معلوم. The rule drops that common word twice. It leaves “became, becomes” side by side. The same problem recurs at positions 13 and 14. Both sets of readers flagged the verbs. The extension adds two successive instances of “sun”, both taken after فوق. A [check of the manuscript pages](sarraj.md) found a real verb variant and a distinction that exists only in transcription. Neither supplies the missing syntax.

## Why the computer liked it

The score ignores any join where the same spelling triggered both selections, or where the markers were less than 30 positions apart. The aim was to prevent an ordinary repeated construction from earning points. This also kept the score from seeing some broken joins. The first sixteen positions here gave **12 scored joins out of 15**. Of the whole 24, ten were taken after معلوم and ten after فوق. A model trained on Arabic ranked this mixed Persian material highest, another reason to treat its score as a way to sort candidates. The Persian model gave this same stretch a negative score.

| Work | Value | Different marker spellings | Different words selected | Longest span also present as continuous words in a BB or BH paragraph |
|---|---:|---:|---:|---:|
| [BH00006](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=83&lang=original) | 186 | 6 | 16 | 2 |
| [BH00002](https://portlandiator.github.io/PI_browser/?id=BH00002&lang=original) | 117 | 11 | 22 | 2 |
| [BH00013](https://portlandiator.github.io/PI_browser/?id=BH00013&lang=original) | 88 | 8 | 19 | 3 |
| [BH00234](https://portlandiator.github.io/PI_browser/?id=BH00234&lang=original) | 76 | 10 | 18 | 3 |
| [BH00054](https://portlandiator.github.io/PI_browser/?id=BH00054&lang=original) | 63 | 5 | 21 | 2 |

Each row is the best from a different work. All received two negative decisions at each stage. [Coordinates and counted joins](data/positions.csv) · [Overlap counts](data/overlap.csv) · [Which cards the readers saw](data/cards.csv). The total span in the overlap file runs from the first marker through the last selected word.

## Could another assignment do just as well?

We used 11,414 representatives of Bahá’u’lláh’s writings in the inventory, including mixed-language material, comprising 4,273,084 token positions. Only 114 works furnished a qualifying run. There were **3,014** possible 24-word starts. At least 12 of the first 15 joins had to qualify. The final eight words earned no points in that window. Some overlapping windows use the same words, so the extension is not an independent test.

We repeated the entire competition with 1,999 other assignments in each of two families. One exchanges totals among similar groups of words, keeping anagrams together. The other reassigns some letter values, preserving addition and a set of common and high-value letters. Every assignment could choose its own work, value, start and better whole-window language score. Smaller ranks favor the original. Ties count against it. A rank of 20 or better among 2,000 was necessary for each comparison. [Exact rules](window-plan.md) · [Coverage](data/exposures.csv)

| Method | Exchanges among word groups | Reassigned letters |
|---|---:|---:|
| [Claude Code, primary](data/primary/test.csv) | 1,578 / 2,000 | 1,606 / 2,000 |
| [Codex, comparator](data/second/test.csv) | 1,091 / 2,000 | 1,214 / 2,000 |

Both models learned from other works attributed to ‘Abdu’l-Bahá (AB). [Claude Code’s program](claude_join.py) contrasts neighbors with nearby words separated by gaps and some reversed neighbors. [The other program](neighbors.py) estimates adjacency using triples. The models share material and do not constitute independent replications. Both use the maximum of two language scores, with a single choice for the whole opening.

### How often can we recover an actual sentence?

On a simple choice between intact prose and a passage read every second word, the primary model favored the intact order in 998 of 1,000 Arabic comparisons and 1,000 of 1,000 Persian ones when told the language. [Calibration](data/primary/calibration.csv) · [Comparator](data/second/calibration.csv). The harder question is whether **one** real passage will win among thousands. We put a held-out passage at a random eligible site in each of 100 alternative assignments, preserving the mask of joins. A success must beat even the original, unaltered competition for that assignment and rank in the top 1% against the others.

| Supplied prose | Claude · word groups | Claude · letters | Codex · word groups | Codex · letters |
|---|---:|---:|---:|---:|
| Arabic | 39 | 39 | 19 | 25 |
| Persian | 59 | 68 | 36 | 36 |

Each cell is out of 100. The same sites and controls were reused across the two models. No stride-two or shuffled control passed in any cell. Neither program reached the required 80 recoveries in any cell. [Recovery](data/primary/recovery.csv) · [Second method](data/second/recovery.csv) · [What counts as a win](model-plan.md). This measures the retrieval problem with this model and control material. It is not a probability that a message exists or that the search would recognize every language variety.

### Reading without the key

The [reading protocol](panels-plan.md) mixed the five leaders with five leaders from each family of alternatives, five intact passages, five ordered every-second-word samples and five reorderings of the selected words. Packet codes and placement changed between stages. Each stage used six fresh Claude Code sessions and six separate Codex readers, with five passages in each packet. Readers could decline to interpret a fragment. The [opening votes](data/votes-16.csv) were recorded before showing the eight further words. In both rounds both groups accepted only the five genuine texts. These are AI judgments, not two human authorities or 120 independent experiments.

## Reproducing the study

Use Python 3.12 with NumPy, C++17 and several GB of scratch space. From this directory run the following. Only the first line needs no external corpus, compiler or NumPy. Build `RAW` using the [same pinned inventory](../value-followers/README.md#reproduce). The outputs for the last two commands may share the directory created by the replay. For the optional four-source check see [Sarráj](sarraj.md#repeat).

```sh
python3 -B check.py
python3 -B replay.py "$RAW" "$NEW"
python3 -B marks.py "$RAW" "$NEW"
python3 -B passages.py "$RAW" "$NEW" --read
```

The replay compiles the two C++ programs, regenerates **22 tables** and compares every row with the saved results. A clean run matched all 22. Packet generation rechecks the source positions and text fingerprints. The actual reader votes are stored observations. The replay has no model-service dependency. Scores in the detailed tables before scaling are integers in millionths. Each window score is the greater of the two language totals divided by one million and the square root of the qualifying join count. Card indices are one-based in the concatenated private file. [positions.csv](data/positions.csv) is local to each work.

[First scope](scope.md) · [Models](model-plan.md) · [Competition](window-plan.md) · [Blinding](panels-plan.md) · [Spelling check](marks-plan.md) · [Related cross-work experiment](../value-followers/README.md)
