# Do the same two works stay together on different shelfmarks?

**Status: plan and program written, not yet run.** The catalogue was not in this folder. Nothing below is a finding about it.

If two works sit side by side in one codex, that may be accidental. If they sit side by side in several unrelated codices, with different works around them each time, something kept them together. This study counts how often that happens and lists the pairs. It uses addresses only and reads none of the texts.

## What was already known

[The map](../landscape/map.md) records that differently arranged books preserve groups of up to twelve works, and that shared transmission could explain it (series 52). It also records that neighboring works cluster by title spelling, perhaps through compilation or audience (series 51). A plain excess of repeated neighbors would therefore add little. The question here is whether an excess remains after related copies, shared surroundings and the general arrangement of each codex are taken into account.

I saw the column names, the BH totals and four address formats before writing the rules. I saw no manuscript lists and no pairs. No work is named in the program. BH00383 gets no special treatment, and nothing is assumed about it.

## Reading an address

| Form | Shelfmark | Place |
|---|---|---|
| `BLIB_Or11097#065` | BLIB_Or11097 | item 65 |
| `INBA98:174.06-176.13` | INBA98 | page 174 line 6 to page 176 line 13 |
| `Berlin3655.116r-117v` | Berlin3655 | folio 116 recto to 117 verso |
| `NLAI_BH1.171x` | NLAI_BH1 | page 171, treated as a fragment |

Three readings are my assumptions and should be checked against the inventory's own key: `x` marks an extract, `r` and `v` are sides of a leaf, and any other letter gives an order on the page. The columns Extract and Authorized are not used because their meaning is not stated in what I was given.

References that do not fit are counted by shape (`a9 a.9`), never repaired. All catalogue rows with an address take part, whatever the author, since a work by one author can separate two by another. Records in the same family count as one work.

**Unstated order stays unstated.** Two works given only as page 247 share one place, and neither is called a neighbor of anything. Sorting them by catalogue number would put them in the same order in every codex and create the pattern being tested. A work listed at two places on one shelfmark also keeps its places but is not scored.

## Who counts as a neighbor

| Class | Rule |
|---|---|
| True | Item numbers *n* and *n* + 1, or a stated ending followed by a start on the same page or side, or the next. If the start on the next page gives a line, it must be one of the first five. No warnings. |
| Index only | Next in the catalogue's order, but one or two numbers or pages are unaccounted for, the ending is not given, or a letter or shelfmark is ambiguous. |
| Warned | Either entry is marked as a fragment or carries a note such as *incomplete* or *?*. |
| Not scored | More than two numbers or pages unaccounted for, overlapping ranges, or beside an entry of unstated order. |

"True" means true according to the addresses. An uncatalogued piece could still lie between two entries on the same page.

## Copies and names

One book copied five times is one witness to its order. Shelfmarks are joined into a group, directly or through a chain, when any of these holds:

* their names differ only in case, punctuation or leading zeros;
* they give at least two works the same coordinates, as a facsimile or a second name for one codex would;
* they share at least four true or index-only neighboring pairs. Any one pair is then joined on the strength of at least three others.

This will sometimes join independent books. That costs evidence and does not create it. The results are also given with names and coordinates alone, and with two shared pairs instead of four.

A work is marked for uncertain identity if another family has the same full first line (twelve letters or more) or the same title. Such pairs stay in the list with a warning and are removed in a separate check.

## The test

For each pair of works, count the pairs of copying groups in which the two are neighbors. The **primary count** accepts true neighbors only, and only where the works just outside the pair have nothing in common between the two codices. A pair carried along inside a longer copied series fails that condition.

There are two comparisons, each with 499 shuffles from a fixed seed:

1. **Uniform.** Works are dealt at random to the places in their own codex. If two codices share *m* works, the expected number of repeated neighbors is *m*(*m* − 1)/2 × *q*₁ × *q*₂, where *q* is the number of neighboring places divided by the number of possible pairs of places. The sum of these values is printed beside the shuffled mean. The mean should not exceed it beyond sampling error, which gives a simple check on the program.
2. **Local, primary.** Works move only within blocks of eight. Each stays in its part of the codex, so broad arrangement by author, genre, length or recipient is largely kept. Only the immediate order is disturbed.

The result is called an excess if the local comparison gives *p* ≤ 0.01 and the excess stays above zero when any one copying group is removed. With fewer than 20 usable pairs of shelfmarks the answer is "could not test". The other 29 lines in the test table are for sensitivity. None may replace the primary line afterwards.

## Ranking

`pairs.csv` lists every pair with true or index-only succession on at least two shelfmarks, after joining those with matching names or coordinates. Weak cases are included.

| Tier | Meaning |
|---|---|
| A | Two or more copying groups with different surroundings, at least two showing true neighbors, no identity warning |
| B | Two or more groups with different surroundings, resting partly on index order or carrying an identity warning |
| C | Two or more groups, but the surrounding works overlap |
| D | Several shelfmarks, all in one copying group |

Within a tier, pairs are ordered by a chance index: the probability of at least this many adjoining groups if works were dealt uniformly. Groups where both works occur apart count against the pair. The index is useful for ordering. It ignores arrangement by subject, so it is **not** the probability that a pairing is accidental. A second column multiplies it by the number of opportunities. Only A and B receive ranks. The coordinates are given so that each case can be checked on the page.

A shared recipient or date is shown beside each pair. It may mean the two were sent together, or that a compiler sorted by recipient. The table cannot tell which.

## Baselines chosen without looking

* `baseline.csv` describes 200 pairs drawn at random from works that share two copying groups, using the same columns and tiers. The draw ignores adjacency.
* The distance table takes all works one to six places apart in one codex and asks how often they adjoin in another. If works two or three places apart adjoin elsewhere nearly as often as immediate neighbors do, the evidence is for a shared section, not a pair.

## What a result would mean

**Evidence:** the same two entries adjoin in codices that differ around them, more often than local shuffling allows.

**Inference:** they travelled together, perhaps because they were sent, copied or filed as a unit.

**Not shown:** that the author meant them to be read together, or that one explains the other. An early shared ancestor can leave the same trace after later copyists rearrange everything else. Grouping reduces this problem but cannot remove it.

**Analogy only:** [plan.md](../one-volume/plan.md) describes an instruction and two verses, separately catalogued as BB00674 and BB00675, on one page of INBA 6007C. It shows how catalogue division can turn parts of one page into neighbors. It is not used as support here.

Other limits: item numbers may follow a modern list instead of the binding, pages may have been rebound, and a reference without a warning is not proof of a complete copy. The best cases need the page images.

## Running it

```
python3 -B pair.py RAW OUT
```

The program reads `RAW/catalog.csv` and `RAW/records.csv`. It begins with checks on the four supplied formats and a few invented shelves, and stops if one fails. It compares the BH totals with v6.01 and reports any difference.

| File in OUT | Contents |
|---|---|
| `report.md` | Primary result, census, tests, distance table, first 25 pairs |
| `census.csv` | Every shelfmark, its classes, warnings and copying group |
| `tests.csv` | All 30 comparisons |
| `pairs.csv` | Every recurring pair with coordinates |
| `baseline.csv` | The unselected pairs |
| `summary.json` | Input hashes, settings, unread shapes, name variants, totals |

These files contain identifiers, shelfmarks, coordinates and counts. They contain no titles, names of recipients or source text.

Read the census first. If many references are unread, or if one copying group holds most shelfmarks, the primary answer says little, and that should be reported before the ranking.
