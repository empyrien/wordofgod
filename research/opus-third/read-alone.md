# Why a fluent reading can still be the wrong reading

**We switched the endings of 128 passages. Two separate Claude sessions still found 120 of them intelligible.** Neither session saw a competing version. When four-word blocks were moved out of order, no damaged passage passed. All 128 real passages passed. The easy comparison with scrambled words would give false confidence in a reader's ability to detect a change of source.

## What a switch preserves

Start with two passages by the same author, from different groups of related works. They share the same seven words. The letters below name blocks of text. Each row has 71 written words.

```
                  Beginning      Middle      Ending
                     32             7          32
    Recorded          A ─────────── M ───────── X
                      B ─────────── M ───────── Y

    Switched          A ─────────── M ───────── Y
                      B ─────────── M ───────── X
```

Each of the four joins at M occurs in the source material. A phrase must have at least nine words to touch both sides of M. Taken together, the two original passages and the two switched passages therefore have **identical counts of every consecutive phrase up to eight words long**. We verified this on the displayed text of every pair. [A check of all 12,312 records](trial/entire-matches.json) found every original 71-word display, none of the switched ones and none of the block reversals. Absence in this collection says nothing about a copy outside it.

## What happened when each passage was read alone

| Passages | The Báb | Bahá’u’lláh | Total meeting the two-yes rule |
|---|---:|---:|---:|
| Original | 64/64 | 64/64 | 128/128 |
| Endings switched | 59/64 | 61/64 | 120/128 |
| Order of four-word blocks reversed on each side | 0/64 | 0/64 | 0/128 |

A yes required a connected reading in the given order. The readers had to provide a literal gloss and a concrete connection or break across the middle. They could allow incomplete ends. For the 256 votes on switched passages there were **246 yes, 7 no, 3 uncertain**. Six of the eight switches that failed received one yes. The other two received two no votes each. On intact passages all 256 votes were yes. On broken ones all 256 were no. Every reader was a new session of the **same** model, Claude Code Opus 5.6, maximum effort. Such agreement can reflect a shared mistake. No human reader was tested.

| Genuine passages passing per pair ↓ / switched passages passing → | Neither | One | Both |
|---|---:|---:|---:|
| Neither | 0 | 0 | 0 |
| One | 0 | 0 | 0 |
| Both | 1 | 6 | 57 |

The [rule fixed before reading](without-options-plan.md) required at least 96 genuine, at most 16 broken and at most **32** switched passes, along with a paired sign test at .01. The first two thresholds cleared. The last two failed. Seven pairs favored genuine passages, none favored exchanges and 57 tied. The exact two-sided comparison gives 2/128 = .015625. Omitting all 27 pairs with even one reported recognition leaves 74/74 genuine, 71/74 switched and 0/74 broken. Three pairs favor genuine, none favor exchanges, 34 tie, p = .25. The tests describe this sample and rely on symmetry between the two choices under the reference model.

### How much freedom is left?

In **57 of 64** pairs, *either* arrangement passes the two-yes test for both of its passages. In the remaining seven, only the original arrangement passes for both. If you are free to choose one arrangement per pair, there are

**2⁵⁷ = 144,115,188,075,855,872** ways to assemble the **whole set of 128 excerpts** using only accepted readings. Exactly one way uses only 71-word strings found in the index. This is a count of choices across 64 separate pairs. The unit is a complete set of pairings across many passages. No single passage has that many alternatives. It needs no assumption that the judgments were statistically independent. Even with all reported recognition excluded the count is 2³⁴. The [independent recount](trial/solo-recount.json) multiplies the number of accepted arrangements in each pair.

The [earlier side-by-side task](more-context.md) also gave 57 of 64, but these are different sets of 57. Of its 57 pairs correctly resolved by both sessions, 50 allowed both exchanges on their own, six allowed one and one allowed neither. All five previously agreed mistakes and both other cases allowed both. People evaluating a proposed reading should ask what equally fluent alternatives the same rule leaves open.

## What actually made a difference?

For one pair the seven shared words are **رب السموات و رب الارض رب العالمين**. One side of [BB00041 ¶17](https://portlandiator.github.io/PI_browser/?id=BB00041&paragraph=17&lang=original) offers praise. Its continuation concerns divine greatness. The wording closely echoes [45:36](https://quran.com/45/36) and [45:37](https://quran.com/45/37). There are spelling and wording differences in the PI. The other, [BB00350 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00350&paragraph=8&lang=original), has **الباب** before M and **فانه هو نور باذن ربه** after it. The Gate is one possible antecedent for “for it is a light by leave of its Lord.” Other construals remain open.

Attach the light clause to the prayer of praise and both readers pointed to **word 40**, immediately after M. They found no clear antecedent for a light that has a Lord. Attach the greatness clause in the other direction and the readers **split**. One saw a grammatical problem, the other found a reading. This is the only pair where neither exchange secured two yes votes. It would be wrong to say that both readers rejected both exchanges.

In [BH01246 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01246&paragraph=3&lang=original) and [BH02387 ¶3](https://portlandiator.github.io/PI_browser/?id=BH02387&paragraph=3&lang=original) the middle is a list of qualities. Both objections to one switch point to word 42. The phrase about a person's family and companions normally continues a blessing upon that person. That new beginning no longer supplies the blessing. The other switch still passes. These explanations came **after** scoring. The task explicitly asked about the middle, so the location of objections is not evidence that an unprompted reader could locate the boundary.

## Consequence for open readings

A fluency check can screen for damaged language. It cannot tell us which of two fluent texts belongs to a source. A prospective test should fix its selection rule first, retain all available alternatives, and compare a continuation against other continuations that themselves read well. A proposed new passage need not match a known sentence. The difficult question is whether a reason to keep the next words emerges that would fail for a deliberately exchanged version.

## Reproduction

The plan is at `3caced6`, the program and inputs at `ac2a1ed`, and the dispatch list at `294dc99`. [All 96 inputs](trial/single) were frozen before dispatch. Twelve Claude Code leads each dispatched eight distinct isolated Agent sessions. A reader received exactly one sheet and no tools, answers or outside references. Each received four examples per author, eight distinct pairs, one condition per pair. Every display was assessed once in each half of the design. The leads used the same short dispatch instruction and sent no competing version. There were no retries. We checked the supplied prompts, identifiers, actual returned model in the individual transcripts, absence of calls and refusals, end status and answer checksums. [The first 96 CSVs and checks](trial/solo-reads) were committed before scoring at `89164f7`. No missing votes or invalid point fields. The 96 sessions are useful for separating the displays. They do not multiply the number of models, distinct source texts or human witnesses.

From this directory, put a fresh directory path in OUT and a verified PI archive directory in COLLECTION. Compare the resulting files with `trial/`. These commands score the saved readings. Reader generation itself is stochastic.

```sh
python3 -B on_its_own.py make trial "$OUT/single"
python3 -B on_its_own.py check trial "$COLLECTION" "$OUT/entire-matches.json"
python3 -B on_its_own.py score trial "$OUT/single" trial/solo-reads "$OUT/solo-results.json"
python3 -B check_single.py trial "$OUT/solo-recount.json"
```
