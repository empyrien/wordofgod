# Lining up complete sentences by abjad value

**The line-up is available [here, in ascending order](results/units.tsv).** Each row has its number, source, word count, total, rank, and any reason a repeated set of letters was set aside. To open the text, append the BRL column to [www.bahai.org/r/](https://www.bahai.org/). There are occasional exact matches. Nothing yet tells a reader how to continue from one match to the next.

[Original plan](plan.md) · [Edition hashes](volumes.json) · [Structure results](results/structures.json) · [Reading scores](results/language.json) · [All masked judgments](results/judgments.json)

## A concrete example

Three sentences carry exactly **4,718** in the current edition of *Days of Remembrance*. No two are the same length.

| Text · paragraph · sentence | Words | Letters | Total |
|---|---:|---:|---:|
| [16 · 17 · 2](https://www.bahai.org/r/446778904) | 15 | 60 | 4,718 |
| [26 · 3 · 1](https://www.bahai.org/r/454676454) | 17 | 67 | 4,718 |
| [35 · 2 · 3](https://www.bahai.org/r/335069538) | 12 | 53 | 4,718 |

How many three-way matches would we see after considering **all** 221,805,980 possible triples from three works? The comparison alphabets averaged 1.21, and at least one was common (p = .6665). No second position continued the alignment. The wording of the middle example also varies across sources.

## The four structural tests

Use the original Arabic and Persian. An eligible unit ends at a full stop within numbered prose. Exclude numerals, ellipses, unnumbered verse and interrupted paragraphs. **A** is [Days of Remembrance](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/days-remembrance). **B** is [The Call of the Divine Beloved](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved) and [The Tabernacle of Unity](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/tabernacle-unity). These are editorial boundaries. The Báb’s *Selections* did not supply comparable sentence punctuation. Of 1,703 sentences from 55 works, 43 repeated a letter histogram. The first copy stays, with no artificial joins across the others. This leaves **1,140 + 520**.

For each comparison, the alternative alphabets use the same texts and the same opportunities. Reassign the values among letters in the same decimal place while fixing alif, lám and ghayn. Use 9,999 draws, including ties against the proposed order, with a plus-one adjustment. The two reading tests below join the four structural tests in a family of six per panel. The [predeclared rule](plan.md) requires the same result after Holm correction in both panels. It also requires agreement in direction on the less restricted shuffles. Nothing passed.

| Test | A observed / reference mean | A rank p | B observed / reference mean | B rank p |
|---|---:|---:|---:|---:|
| Equal sentence totals | 56 / 40.50 | .0453 | 2 / 3.93 | .8939 |
| Same totals at two consecutive positions, either direction | 0 / .005 | 1 | 0 / 0 | 1 |
| Same size of step between consecutive totals | 59 / 45.05 | .0733 | 10 / 5.43 | .0622 |
| Three works sharing one total | 1 / 1.21 | .6665 | 0 / .019 | 1 |

There were 627,094 and 103,144 distinct-work sentence pairs, and 532,910 and 85,330 opportunities for two adjacent units. **None of the 69 matching steps continued for a third sentence** at the same displacement. The best corrected p in A was .2718 and in B .3732. With printed shadda counted twice, the step ranks were .0052 and .0665. Treating hamza on a seat as separate hamza gave .2271 and .7586. None of those variants supplied an extended sequence. They are spelling checks, not alternative primary tests.

## Would the sentences or their words read as language?

Two questions deliberately leave the subject of a reading open.

1. **Keep every word of every sentence.** After sorting, do neighbors share uncommon vocabulary or a three-word phrase, or does one sentence lead plausibly into the next? Evaluate within works and across works. The smallest of 12 matched ranks was .2239. Shuffling within the same work and length group yielded one stronger vocabulary result that became .1008 after correction. As a check, actual neighbors in source order did share phrases more often than shuffled sentences (p = .0021 and .0344). The single-word transition score did poorly even on genuine neighbors. Its failure alone is uninformative. [Plan](coherence-plan.md) · [Every score](results/coherence.json)
2. **Take one fixed word from each sentence.** For each order take the first, earlier middle or last word, never changing the slot midstream. Try both directions within works and across at least three works. Score an uninterrupted six-word fragment and the next six, using the weaker half including the join. Compare winners to winners under matched alphabets. There were 3,662 + 6,772 eligible windows in A, 2,384 + 2,976 in B. The ranks were .2551 and .2727 in A, .3310 and .3236 in B. [A positions](results/A-routes.json) · [B positions](results/B-routes.json)

Two AI readers saw 72 randomized strings without the extraction labels. The table counts overlaps of the spans they both accepted. Agreement on the sense would be a further requirement. The readers were separate sessions of the same model family. An overlap is a screening result.

| Twelve examples per row | Both marked a common span of at least six | Both accepted all twelve |
|---|---:|---:|
| Ordered by abjad | 0 | 0 |
| Same words shuffled | 0 | 0 |
| Same words reversed | 0 | 0 |
| Ordered by letter count | 0 | 0 |
| Alternative alphabet | 1 | 0 |
| Intact prose | 12 | 9 |

There were 10 distinct intact controls because one appeared three times. The longest overlap in the proposed readings was **جان بسيار يافت**, three Persian words in item 772077. It does not continue. The alternative alphabet gave a longer nine-word overlap (8885AF). No rearrangement or preferred translation was allowed. The [implementation checks](checks.py) also recover an inserted twelve-word sequence from deliberately disordered records.

## What if the boundary is a paragraph?

The nine equalities in A appeared in a secondary check. They motivated a [separate transfer plan](paragraph-plan.md) on **C**, [Prayers and Meditations](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/prayers-meditations), and **D**, [Additional Tablets](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah). Require 12 words in these new samples. Remove recycled 12-word spans and repeated letter histograms. Count distinct item containers as works. Some contain several compositions.

| Panel | Eligible paragraphs | Pairs | Exact | Matched mean | Local estimate | Raw p | Local p |
|---|---:|---:|---:|---:|---:|---:|---:|
| A, exploratory | 514 | 127,214 | 9 | 2.84 | 3.10 | .0036 | .0034 |
| B, exploratory | 283 | 32,842 | 0 | .71 | .90 | 1 | .9487 |
| C, 177 works | 683 | 230,454 | 11 | 8.33 | 11.12 | .2316 | .4814 |
| D, 832 items | 5,905 | 17,352,626 | 270 | 175.00 | 243.88 | .0009 | .0490 |

Why two comparisons? A set of values may crowd similar sentences close together. If exact equality is specially selected, the zero difference should also stand out against the 50 neighboring differences from −25 to +25. For D these neighbors have 12,194 pairs in total, an average of 243.88. Compare the scaled excess over that average under each alphabet. The raw D excess is statistically significant within the four planned comparisons (adjusted p = .0036). The local excess is weaker (adjusted p = .147, or .1659 holding all hundreds fixed). C shows no local excess. Neither an exact equality nor a common change continues in any panel. The raw count is worth keeping on record. It **fails the replication requirement**. [Results and every sensitivity check](results/paragraphs.json)

## Check the witnesses before accusing a copyist

The [source test](witness-plan.md) located passages by their letters before comparing sums. PI means the pinned Partial Inventory. AT and AHM are the legacy editions of [Ayyám-i-Tis‘ih](https://reference.bahai.org/fa/t/c/AT/) and [Ad‘iyiy-i-Ḥaḍrat-i-Maḥbúb](https://reference.bahai.org/fa/t/b/AHM/), subject to their own punctuation, spacing and spelling. Locations, changed letters and uncertain edges are in the [complete comparison](results/witness.json.gz).

- Of the nine equal paragraph pairs, both sides were comparable in six in PI, four in AT and one in AHM. Only **one**, **two** and **zero**, respectively, stayed equal. The preserved sums are [6,494](https://www.bahai.org/r/170840094) paired with [6,494](https://www.bahai.org/r/658813213) in PI, 3,467 and 5,129 in AT. These electronic texts may share ancestors.
- Another 32 pairs differed by one to five. None became equal among the 24 checkable in PI and six in AT. AHM lacked comparable sides here. No mixing across editions.
- [42 · 3](https://www.bahai.org/r/638312484) and [27 · 28](https://www.bahai.org/r/663308207) each give 10,449. [BH01010 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01010&paragraph=3&lang=original) adds a single alif in الملائكة compared to الملئكة and gives 10,450. The [INBA 8 transcription](https://afnanlibrary.org/inba-volume-8/) includes an alif. In the [scan, top right](https://www.datocms-assets.com/74307/1659043788-inba_v008.pdf#page=160) two visual checks could not establish a distinct full vertical alif. AT gives 10,849 with a separate difference. We keep each score. No error is assigned.
- The automated boundary rule left the middle **4,718** sentence unresolved in PI. At the corresponding [BH00759 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00759&paragraph=3&lang=original) a direct reading has ان يا رهبان الاحدية فاضرب where the present library has يا راهب الاحدية اضرب. Stopping before the refrain gives **4,899**. AT p. 101 and AHM p. 142 support the library reading here. The other two 4,718s are preserved in PI.

**Scope.** A rule specific to a manuscript, another way of defining a sentence or an independently indicated starting point remains possible. These data argue against using this simple total as a general ordering instruction. See also [manuscript neighbors and two-dimensional readings](geometry.md).
