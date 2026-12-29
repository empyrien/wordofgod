# Were these prayers already written?

**The program can show that a prayer's words also stand somewhere else. It cannot show which copy came first.** Its boundary test would accept an older prayer placed in a Tablet and a later extract taken from that Tablet equally well. Order has to come from dates and manuscripts.

This is the study guide that `insert.py` calls `insert.md`. It was written before any output was seen. The audit is a reading of the code. Neither program has been run by its author.

## The question

A Tablet mentions a prayer and then a prayer appears. Did the prayer exist before the Tablet? `insert.py` receives three places by hand:

| Name | Place | Labelled as |
|---|---|---|
| D1 | BH00085 ¶38 | notice |
| D2 | BH00085 ¶¶42–58 | prayer |
| D3 | BH00018 ¶¶73–76 | instruction |

**Only D2 is supplied as a prayer.** A match for D1 or D3 says that the notice or the instruction is repeated elsewhere. If the second prayer follows D3, `insert.py` will not report it as a target. `verify.py` therefore also checks the next five paragraphs, BH00018 ¶¶77–81, as `D3_next`. Five is the distance `insert.py` itself allows between an announcement and a prayer.

Four explanations compete for any match:

1. **Earlier prayer.** It existed separately and was placed in the Tablet.
2. **Later extract.** Someone copied it out of the Tablet.
3. **Shared context.** Both records carry the same longer passage, or both draw on a third text or on common formulas.
4. **Editorial join.** The electronic record combines units that a manuscript keeps apart.

## Do the boundaries test this?

Mostly no. They describe the shape of a match.

- **Both directions look alike.** A separate copy that begins with the prayer has nothing before it. That is true of an original and of an extract. `context` and `boundary` can be met by either.
- **The end is not judged.** `insert.py:929-934` tests starts only. The end is printed, but no grade uses it.
- **D2 ends where the record ends.** [two.md](../one-volume/README.md) counts 58 paragraphs in BH00085, so D2 has no following text to compare.
- **The record may join two units.** The same file reports a new red invocation at the foot of manuscript p. 84, and a contents list that separates pp. 59–84 from 84–90. If ¶42 is that invocation, D2 is a separate unit in the manuscript and "embedded" describes the electronic record. Check this on the page before discussing insertion.
- **Paragraphs depend on the edition.** Of the interior breaks in BH00085, 10 are shared by the inventory and the Library. The start of ¶41, next to D2, already differs by one word.
- **An edge may be easy to hit.** A start counts if it is within two words of any paragraph break. `verify.py` measures the share of all word positions that qualify. Above 0.20, treat `boundary` as uninformative.

What would test the order is a copy of the prayer dated before the Tablet, or a statement in a source that identifies the prayer by its opening words.

## What the audit found

The method stays as it is. These points limit what its results mean.

| Finding | Where | Consequence |
|---|---|---|
| Every record in the host's own family is skipped | 751, 788 | If families were formed from shared text, a separate copy of D2 could be the very record removed |
| A match in the family of the other Tablet gets a grade outside the four reported answers | 910, 915, 1169 | A copy there can appear as `no_copy_under_these_rules` |
| Wording in more than four families is dropped from the wider census | 702 | A much-copied prayer can disappear. D1–D3 are less exposed, since a run of 30 words can still qualify |
| A missed copy can stay among the "unrelated" prayers | 811–813 | It raises the bar and can turn a true match into `not_distinct` |
| Comparison prayers share the host record's language label | 813 | For an Arabic prayer in a Tablet labelled Persian, the comparison may be too easy |
| One ordered alignment is kept, with gaps up to 60 words | 313–358 | Rearranged or widely spaced copies can be missed |
| The `announcement` condition is granted to supplied targets | 935 | It is an assumption for D1–D3, not a finding |
| A page range left open, such as `171-`, is read as one page | 422 | `separate_copy` can be wrongly met. Check shelfmarks by eye |
| Missing coordinates fall back to a family member | 668 | Confirm that the reported pins are BH00085 and BH00018 |
| Prayers sharing a passage are used once, announced prayers first | 979–1003 | Only prayers with a match can be dropped this way, which can lower the rate for unannounced prayers. Treat that p-value as descriptive |
| Hidden test prayers check alignment only | 843–883 | `adequate` says nothing about finding prayers, family exclusions or grading |
| The final `outcome` pools D1, D3 and the whole census | 1328–1335 | Read each target's own `answer` and `grades` |
| Splits are ignored | 525–561 | The output exposes holdouts. See below |
| An existing output folder is reused | 1223 | Supply an empty one |

The inventory check expects 11,907 BH rows, while two.md speaks of 11,838 numbered entries. The filters may differ. A failed count is a question about the snapshot and does not decide the study.

## How to read `insert.py`

First require: `self_check` all true, no targets missing, no malformed records, and word counts that agree for both Tablets.

| Grade for D2 | What may be said |
|---|---|
| `recovery` | A separate copy with an earlier catalogue date is worth reading. Many such dates are estimates |
| `text_elsewhere` | The words recur. `missing` lists what is unsupported |
| `linked_copy` | The catalogue already connects the records. This is not a discovery |
| `same_passage` | The surrounding text recurs too, so the prayer is not shown to be separate |
| `not_distinct` | Other prayers share comparable wording, or one of them is an unrecognized copy |
| `inside_the_two_works` | The match is with the other Tablet's family. Read it by hand |
| `partial` | Some wording is shared, below the fixed limits |
| No match | Nothing passed in the families searched. See the next section before calling it absent |

A `recovery` elsewhere in the census is a lead chosen from thousands of comparisons. It needs its own test. The `isfahan` column reflects an expected destination and is not evidence.

## The independent check

`verify.py` runs on the same published words but shares no code, vocabulary table or matching method with `insert.py`. Both take families and paragraph positions from `records.tsv`, so an error there would affect both.

- It reads the written forms and compares **letters without spaces**, so different word division does not matter.
- It looks for shared sequences of 20 letters and pairs them longest first, each letter once. Rearranged copies remain visible.
- It searches **every family**, then says which exclusion would have hidden each copy.

A **copy** shares at least 160 letters, including an unbroken run of 48, and covers half of the passage or 80% of the other record. A **part** meets the first two limits only. At about four letters per word these resemble the limits in `insert.py`. That average is an assumption.

**Controls on real text**

1. The 20-word overlap reported in two.md, BH00085 ¶26 word 20 with BH00018 ¶65 word 61, must be found at those exact places. Otherwise the run is marked `known_overlap_not_found` and nothing in it is interpreted.
2. Each passage with about 10% of its words removed must still be recognized in its own record. Otherwise a null is `not_tested`.
3. The same words shuffled must match no record.
4. Up to 40 real prayers from families with several records and 40 from families with one are searched in the same way. They show how often a real copy is `visible`, `own_family_only` or lost to `too_many_families`.

If at least 10 prayers from the larger families have a copy, and half or more of those are `own_family_only`, then `insert.py`'s rate of prayers found elsewhere measures the family definition. Do not report it as a rate of reuse.

### Decision table, fixed now

| `insert.py` on D2 | `verify.py` on D2 | Conclusion |
|---|---|---|
| Match with record X | Copy in X | Shared text confirmed. Order still open |
| Match with record X | No copy in X | Disagreement. Read both passages before any claim |
| No match | `copy_in_another_family` | `insert.py` missed it. Report the miss and leave its rules alone |
| No match | `copy_in_own_family` or `copy_in_other_work` | The null came from an exclusion. The question is open again |
| No match | `copy_in_masked_split` | Say only that a copy exists in a masked split |
| No match | `parts_only` | Check whether D2 contains several shorter prayers |
| No match | `none_found` | No copy in these records under either rule. Lost, unpublished and handwritten copies remain possible |
| Anything | `not_tested…`, `too_short_to_test`, or a failed run | No conclusion |

`paragraphs.tsv` shows sharing with open records across both whole Tablets, including outside the supplied places. If a match continues before ¶42, the supplied boundary is not the boundary of the shared text.

## Reading after the count

This step tests the boundary without relying on electronic paragraphs. Prepare BH00085 ¶¶37–58 as running text, without paragraph breaks or numbers. Mix it with six passages of similar length from open splits, three with a prayer found by the census and three without. Three readers of Arabic and Persian work separately and mark where address to God begins and ends.

The D2 start is supported if at least two of the three place it within 12 words of ¶42. Report every placement. Then compare manuscript p. 84. For each copy found, record separately the date of composition, the date of the manuscript and who supplied each date.

## Holdouts

No split has been named as a holdout in the files supplied, so this plan does not guess. By default, `verify.py` opens only the splits containing BH00085 and BH00018, which were already read. Copies elsewhere are counted without their location.

`insert.py` has no such protection. **Before passing on its output, the supervisor should keep back every row of all four `.tsv` files whose host or other record is outside the open splits.** The totals in `results.json` include masked records, so its census section should wait too. Once a holdout is named, run `verify.py` again with `--open` and unchanged rules. Any new idea suggested by the open splits is tested there once.

## What each result would mean

| Claim | Needed |
|---|---|
| Literary dependence | Long shared wording beyond formulas. This allows either direction or a common source |
| Direction | Independent dating or an explicit statement identifying the prayer |
| Editorial convention | A boundary that changes between manuscript, print and electronic edition |
| Novelty | More than absence here. These records are not everything that was written |

None of these results bears on religious authority.

## Running it

```sh
python3 -B insert.py RAW OUT_INSERT
python3 -B verify.py RAW OUT_VERIFY
python3 -B verify.py RAW OUT_HELD --open 0,1,2,3,4   # only after release
```

Use a new folder each time and do not use `insert.py --show` in the runner, because it prints source text. Two runs of `verify.py` with the same input and options should give identical files under `diff -r`. For the next study, please supply `results.json`, `witnesses.tsv` and `prayers.tsv` filtered as above, everything from `verify.py`, and any error messages.
