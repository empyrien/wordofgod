# Two words worth 90, one word from each Tablet

**This rule did not produce a sustained reading.** In 1,276 links between Arabic Tablets the actual order scored slightly *below* a shuffled order. When the score increased relative to selecting another location from each Tablet, we could reproduce the advantage without keeping the Tablet sequence.

[Plan](plan.md) · [Main results](data/first.json) · [Reversed copy priority](data/last.json) · [All gaps enforced](data/strict.json) · [Shorter test](local-plan.md)

[Does a word survive a change of copy?](copies.md) · [Nine photographic checks](branches.md) · [A forecast for a fourth witness](outside.md) · [Can the form of a word choose the next number?](call.md)

## A concrete choice at each step

**من** has mīm (40) and nūn (50). **في** has fāʾ (80) and yāʾ (10). Both can introduce a prepositional phrase, roughly “from” and “in.” Take the next word after the first eligible occurrence of either one. Repeat that rule in the next Tablet. Keep the selected words in order, even when the result reads poorly. Can equal numbers plus a shared grammatical setting tell us which words to read across different texts?

The filter requires the chosen word to have been seen after a preposition in training. This helps with grammatical compatibility and also narrows the available words. Just under 49% of pairs in the Arabic calibration texts have **both** words in this vocabulary. This is an upper bound before applying any positional rule. The comparison with إلى and عن probes whether *other* prepositions have much the same effect.

Claude Code proposed the experiment and wrote [the reader](thread.py). Codex checked the synthetic inserts and supplied the [corpus interface and controls](audit.py). The [catalogue sequence](../tablet-order/sequence.md) orders the openings in each volume, including gaps. We use the [Partial Inventory](../partial-inventory/README.md) texts of Bahá’u’lláh. The position comes from a manuscript reference. A word's spelling and the division between words can come from a different source. We kept these two claims separate in the [check of a shared paragraph](../numbered-copies/third-context.md).

## What made the apparent advantage disappear?

For 39 INBA volumes, 2,117 Arabic and 97 Persian texts remained after the main exclusions. In 2,075 Arabic texts we could choose a word, 1,037 times after من and 1,038 after في. A break, change of language or short distance can prevent a link. At least one usable link remained in 28 volumes.

| Rule in each Arabic Tablet | Usable links | Shuffled order p | Other occurrences p | Adjusted p |
|---|---:|---:|---:|---:|
| First eligible من or في | 1,276 | .6842 | .0208 | 1 |
| Fifth | 815 | .2722 | .2860 | 1 |
| Ninth | 403 | .1182 | .1296 | .5184 |
| First marker worth 95 | 470 | .9144 | .8442 | 1 |
| First eligible إلى or عن | 1,074 | .0632 | .4624 | 1 |
| Fifth | 315 | .0016 | .0292 | .1168 |

Both comparisons must pass. We correct the worse result for four eligible noncontrol rules. There are 4,999 draws plus the observation. The two comparison rows are controls. No Persian rule had even seven links. For the first marker worth 5, 9, 19 or 361 there were only 33, 4, 53 or 16 Arabic links, respectively. The minimum was 100. Those smaller tests remain open.

For the first row a higher score means more familiar word pairs. Mean scores per link were −1.072 in manuscript order, −1.059 when we shuffled the chosen words within volumes and −1.133 when we sampled alternative positions in the same Tablets. Held-out continuous prose scored +1.213. First occurrences can have distinctive vocabulary. That does not make their ordering meaningful. The same conclusion holds if higher shelf numbers get priority for shared Tablets (1,319 links, order p = .7104) or if we stop even at an otherwise eligible Tablet without a marker (1,259, p = .6548). The table measures strength relative to *other* arrangements. No words were opened on the basis of a high score.

## A short passage could be missed

First, a check on a widespread signal. In 50 copies we replaced approximately 80% of the chosen slots with words from a stream of held-out Arabic prose. The assigned positions and the filter stayed fixed. The detector passed **47 of 50** times, and **zero of 50** when those replacements were randomly permuted within each volume. This tests the score after selection. It overstates the ability to find a sequence that also has to meet every vocabulary and position constraint. The `pass80` field in each pilot row refers to just five trials. Use the 50 paired records in `controls` for the first row.

We then asked the [localized question](local-plan.md). The 2,075 positions separate into **799 runs**, 383 of them isolated words. Two runs reach 25 words. Both are in INBA 34. We reserved the last eight words of each, then tested 17-word openings. For the 30-word run the best of six starts had p = .8021 against the same search on shuffled versions. For the 25-word run its only start had p = .90046. No continuation was eligible. This separation is local to this analysis. The previous aggregate already includes every word.

In 100 paired trials we inserted 25 consecutive words from a single paragraph at the end of a run. Ninety-four openings and **82** continuations passed, counting both requirements. In the same-word shuffles four openings and **no** continuations passed. These are 100 trials on **two host sequences**, with 3,771 donor paragraphs available. A shorter stretch, another manuscript, a mixed-language passage, infrequent markers or a different choice of word could all go undetected. [Openings and all run lengths](data/local-open.json) · [Controls](data/local-check.json)

## Replay

Use Python 3.12 with NumPy. From the project root, supply the [pinned collection](../partial-inventory/snapshot.json) and an unused folder for the prepared records. `OUT` is a separate output folder. The index of positions ships with the repository.

```sh
python3 -B research/number-readings/prepare.py "$COLLECTION" "$RAW"
tar -xOf "$COLLECTION/metadata.tar" "metadata - copy/Partial Inventory v6.01.csv" > "$RAW/catalog.csv"
D=research/ordered-followers
python3 -B "$D/thread.py"
for order in first last strict
do
    python3 -B "$D/audit.py" "$RAW" "$OUT" "$order"
done
python3 -B "$D/local.py" "$RAW" "$OUT" opening
python3 -B "$D/local.py" "$RAW" "$OUT" check
```

The order score is a capped log lift for successive words using smoothing based on the number of distinct successors. The method sets certain pairs involving conjunctions, identical spellings, or unknown words to zero. The occurrence control samples up to eight choices in a Tablet, including the original one. The order comparison preserves the set of chosen words in each volume. It can move words that were isolated into linked positions. The local test instead compares the very same words inside their run, preserving the preposition at every slot. A null `share` means there is no positive total excess to apportion.
