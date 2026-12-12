# Can a divine name select a fragment?

The Báb supplies an example in which a name equals the value of a distinct set of letters and a traditional mnemonic uses each letter in the set once. Knowing the exact set already determines its sum. We test whether other names help find word groups when the inventory is initially unknown or only partly given. The procedure below is ours. No instruction has been identified to apply these rules to another work.

## Source before target

From the Báb’s Book of Names in [the pinned collection](../partial-inventory/snapshot.json), take the single token immediately after each normalized معرفة اسم. Keep all 73 spellings as printed, including articles, even when two have the same value. Do not add the known calibration name المتكبر. The list is an automatic sample of name labels. It is not a list of all divine names or a judgment about every transcription.

The [frozen source file](source.json) uses only BB records. Within a paragraph, look for four consecutive words containing fourteen distinct normalized letters in all. A second, looser model takes three consecutive words containing eight through twelve distinct letters with no repeats. Retain fragments totaling any of the 69 different name values. Save each sorted inventory with every distinct normalized reading and its first observed coordinates in archive order. Exact sets from the Báb’s text are candidate clues, without any presumption the author intended a pairing. The four-word rule gave a single such inventory and the shorter rule gave 1,257. This informed the follow-up design.

## Before scoring Bahá’u’lláh’s texts

1. Count the same contiguous filters on BH paragraphs. Distinguish the same reading, the same words reordered, and new words or word divisions that use an inventory found in BB. Also check for whole-word windows in either corpus that contain exactly the nineteen letters, with multiplicities, of فرد حي قيوم حكم عدل قدوس, from BB00032 ¶71. Check whether the nineteen initial letters obtained from the explicitly named letters in the subsequent prayer give that string. These are descriptive checks.
2. In nontraining BH records (hash split 1 or 2), for each of the 73 names take its first occurrence per record with at least 19 more words in the same paragraph classified as Arabic or Persian. Drop duplicate combinations of name and exact 19-word continuation across records in identifier order. Only exact written forms qualify. A token may have an ordinary function besides the sense of a divine name.
3. Consider every possible selection of three or four words from those 19. Keep the source order and leave at least one unselected word between each pair. No additions or rearrangements. Count an opportunity only once per screen even when several solutions exist.
4. Four comparisons test (a) the four-word rule with no repeated letter and the displayed name’s total, (b) the three-word rule with no repeated letter and its total, (c) the three-word rule also matching an exact BB inventory, and (d) the preceding rule with a new group of words and both transitions above zero on the [existing trained pair model](../fragments/learn.py). A new group cannot be a rearrangement of a source reading of that inventory. Pair familiarity is a proxy for local linguistic fit, not a grammatical verdict.
5. For each screen average the success rates of names with opportunities, giving each active name equal weight. Sort active name labels by value then spelling. Permute assignments of values within successive bands of eight labels, merging a last band of fewer than four into its neighbor. Carry the permitted BB inventories with their values. Hold the text, candidate searches and costs fixed. Use 9,999 draws from Python Random(745109), ties included, plus one correction. Require p below .0125 for any of the four. The comparison asks whether the specific mapping matters more than comparable alternatives, with no claim that words in natural texts are exchangeable. Report raw opportunities, counts, and distinct readings separately.
6. Earlier studies have used these texts. This plan is prospective for these comparisons, without a claim of untouched documents. All fits and misses stay in the record.

## Independent calibration with unknown answers

A separate agent produced passages with three-word fragments deliberately concealed within 19 words, using distinct donor and carrier record pools outside pair training. The inputs include a name giving the sum, plus separately supplied letters. Predict one three-word path in each of four conditions. Always require 8 to 12 total letters, increasing positions and no adjacent picks.

- Total alone.
- Total with no repeated letters.
- As above with three specified letters present, in no prescribed order.
- Complete inventory, including the no-repeat restriction.

Take the largest sum of the two ordered pair scores, choosing the lexicographically earliest positions on ties. Record counts, score ties, exact words, first word and positions. The expected length range, the nonadjacency rule and the absence of repeats are provided design clues. The final two conditions deliberately supply information from the target and measure its usefulness only. They do not demonstrate that a historical key is available. Save predictions before opening the answer file.

- challenge.json SHA-256 `b166c8ef278da7c5dcc012698c926ef2ab05695b55de347d4be8a50a6f3728ec`
- key.json SHA-256 `fed3c19fec9dec641ed536ef752c9ba1a514cedcf882ee0330e1df7d0f4cf07a`
