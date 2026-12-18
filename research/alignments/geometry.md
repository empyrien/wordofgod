# If two texts are a grid read in different directions

A page can have more than one natural reading order. The [Tablet of the Bell](../bell/README.md) gives a concrete starting example. Starting in the upper right, reading the two rows or the two columns exchanges the middle subjects. For six positions, a change of direction would have to get several relationships right at once.

```text
  Physical page        Row order          Column order
       2   1             1 2 3 4             1 3 2 4
       4   3

     3  2  1             1 2 3 4 5 6         1 4 2 5 3 6
     6  5  4
```

**We recovered the small exchange. No larger arrangement survived the compactness or paragraph checks.** The [nineteen-sector comparison](circles.md) gave much stronger evidence for order because the visual marks themselves identify positions.

## Across books

The points of departure were the **5,129** equality in [two neighboring works](sentences.md) and the two middle clauses of the Bell. The [plan](neighbors-plan.md) separated two questions.

- **Do sums join neighbors?** Withhold the families associated with the earlier volumes. Among 110 series, 10,359 distinct adjacent pairs of text families supplied 369,606 paragraph comparisons. Sixteen sums agree against a mean of 8.69 across 9,999 alternative alphabets. The raw p of .0248 becomes .0992 for four tests. Nearby differences suggest **12.94** equalities. Pairs two to five places apart gave 33 matches across 833,939 comparisons. Adjusted p for a difference of exact rates and for the same difference after local correction was .6366 each. No adjacent equality continued. [Results](results/neighbors.json) · [All locations](results/neighbor-locations.json.gz)
- **Can we reconstruct the order of the texts?** Of 5,995 possible pairs of series, 436 had eligible unbroken comparisons. We looked for the same units in the two reading directions of every complete rectangle of area 6–36, allowing reversals of each axis. **0 of 17,458** unbroken windows fit, including 333 whose orders differed by more than simple reversal. Restricting two lists to shared works, permitting intervening material to disappear, gave **0 of 37,876**, including 1,532 nonlinear cases. Four-place fits are easier, 4 of 1,805 unbroken and 13 of 2,314 restricted. These windows can overlap. [Every shape and match](results/rectangles.json)

One example is checkable in the scans. **The same four works occur, with a single exchange.**

| Copies | First | Second | Third | Fourth |
|---|---|---|---|---|
| [INBA 15, written pp. 352–355](https://www.datocms-assets.com/74307/1659043742-inba_v015.pdf#page=178) | BH06101 | BH03851 | BH10227 | BH10073 |
| [INBA 26, written pp. 356–359](https://www.datocms-assets.com/74307/1659038242-inba_v026.pdf#page=179) | BH06101 | BH10227 | BH03851 | BH10073 |

These are related volumes according to the [Afnan catalogue](https://afnanlibrary.org/inba-volume-15/). There is no grid visible in this sequence of copied works. The immediately following Tablet, **BH01447**, offered a more stringent test of order [inside a single text](refrains.md).

## Inside the texts

Use every run of five joined words in the same inventory paragraph, present in 2–10 records, and occurring exactly once in each of the two records being compared. A matched phrase may claim a word only once. Test the order of these pieces. [Plan](pieces-plan.md) · [Independent treatment of shared endpoints](piece-ends-plan.md) · [All measurements](results/pieces.json) · [Positions](results/pieces-positions.json.gz)

**Positive control.** In the opening of the Bell, three clauses begin وفيها. Keeping the longest possible disjoint matches recovers only the two ends. The alternative fixed before computing the counts removes ambiguous words shared by candidate pieces. That recovers **four** blocks of **9, 12, 10 and 15** words, in order **1, 3, 2, 4** between editions. The test would otherwise miss its own motivating example.

| Scale | Longest disjoint phrases | Uncontested parts only |
|---|---:|---:|
| Windows of 6–36 pieces | 31,051 | 31,116 |
| Six-piece orders other than forward or reverse | 1,047 | 1,023 |
| Exact rectangular fits | 10 | 9 |
| Fits expected at the same number of pairwise inversions | 10.93 | 11.01 |
| Windows of 6–36 fitting within 361 words on both sides | 16,582 | 16,684 |
| Rectangular fits in this compact subset | **0** | **0** |

There are 5,621,104 joined words across 12,309 records. Of 395,308 candidate pairs, 5,368 retain at least four pieces under one or both methods. All ten apparent larger fits have exactly six pieces, eight within BH and two within BB. No fit spans the two labels in the 396 primary windows outside shared families. Among the 718 six-item permutations other than the monotone two, eight satisfy the routes. The comparison above preserves the number of inverted pairs because a nearly intact copy is a poor analogue of a completely shuffled one. Windows overlap. These expectations are checks of scale.

None of the ten has the paragraphs naturally partitioned into rows on one side and columns on the other. [All ten including their six locations](results/citations.json) under maximal → grids. No rearrangement of words, assignment of new row breaks or semantic matching was allowed.

### What about reading the names backwards?

Two prayers sharing six phrase blocks in reverse reside in the same Cambridge manuscript F.20, [Browne’s catalogue, p. 61](https://bahai-library.com/pdf/b/browne_catalogue_oriental_manuscripts.pdf#page=81). The four names first noticed in both are bold. Compare [BB00184 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00184&paragraph=10&lang=original) with [BB00408 ¶¶18–26](https://portlandiator.github.io/PI_browser/?id=BB00408&paragraph=18&lang=original).

1. **السلطنة** · الغرة · **القوة** · القدرة · **الرحمة** · **العظمة** · العزة
2. **العظمة** · **الرحمة** · **القوة** · **السلطنة**

The reversal is real among those four. It gave **neither of the two additional entries** predicted between them. Specifically, the second prayer lacked القدرة and الغرة in the expected places. No remaining name could test the weaker order-only claim inside that interval. Across 14 other strict and 35 shorter-marker comparisons there was no further six-name uninterrupted reversal. These are observations about the ordering of names, without a proposed reading of new prose. [Forecast](reverse-plan.md) · [Actual sequences](results/reverse.json)

The most informative cross-author result was a set of [long quotations and unexpectedly shared paragraphs](passages.md). The evidence suggests checking an actual page, paragraph or marker before choosing a shape.
