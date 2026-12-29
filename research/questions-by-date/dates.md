# Reading the catalogue's dates

**Not run yet.** `dates.py` turns each Date cell into an interval of days, or gives the reason it cannot. I wrote it from the five example dates and have not seen the catalogue. The expected answers in its checks were worked out by hand.

## Why the published test could not use the dates

`response.py` treats a cell as one Gregorian date. It drops the brackets, so `1307-04-05 [1889-Nov-29]` becomes a string it does not recognise. A plain `1307` falls outside its limits of 1840 to 1893. Such cells count as unread, and more than 20% unread gives `DATES_UNREAD`.

`response.py` stays as it is. `dates.py` writes a catalogue whose dates it can already read.

## Rules

| Stated | Interval used |
|---|---|
| AH only | Converted by the arithmetical calendar, plus 2 days at each end because local sighting of the moon can differ |
| Gregorian only | As stated |
| Both, and the bracket fits the AH date | The AH interval. `1307 [1889-1890]` means AH 1307, not two whole Gregorian years |
| Both, overlapping only in part | Everything either one allows. `1290 [1873]` runs from January 1873 to February 1874 |
| Both, not touching | Excluded as a conflict |
| `?`, `ca.`, "about", "early" and similar | A further 366 days at each end, marked `approximate` |
| "or earlier", "before", "until" | An end and no start. The named year is included |
| "or later", "after", "since" | A start and no end. The named year is included |

* **The year number decides the calendar:** 1230–1345 is AH and 1815–1930 is Gregorian.
* **Both calendars are kept.** `dates.csv` gives the AH and Gregorian intervals in separate columns, before any allowance is added.
* **`1307-08` is ambiguous.** It could be the eighth month or the years 1307–1308. The script uses both years, which include the month.
* **A bracket is not a second witness.** It may simply have been calculated from the AH date, so agreement does not confirm the date.

The one-year allowance matches the one in `response.py`. It is a convention, not a measured error.

## Reasons for exclusion

| Reason | Example |
|---|---|
| `conflict` | `1290 [1911]`, perhaps a solar year |
| `calendar repeated` | `1307 [1308]` |
| `calendars mixed` | `1307/1889` |
| `reversed` | `1890-1889` |
| `impossible` | `1889-02-30` |
| `year out of range` | `1790` |
| `outside life` | The whole interval falls before the author's birth or after their death |
| `pin repeated` | One catalogue number with two different dates |
| `unread` | Anything else, including any unexplained word, as in `1889 spring` |

A blank cell is `blank`, not an exclusion. No date is guessed or repaired.

## Separate or overlapping?

Compare the end of the earlier interval with the start of the later one.

| Gap | Say |
|---|---|
| None | **Cannot be ordered.** This does not mean "same date" |
| 1 to 365 days | Ordered as stated, but a one-year error could undo it |
| More than 365 days | **Well separated.** The order survives a one-year error in either date |
| Either date missing or excluded | Unknown. Do not count it as overlapping |

Consecutive AH years, such as 1307 and 1308, count as overlapping because of the 2-day allowance. AH days fewer than five days apart do too. This loses a little information in exchange for one rule across both calendars.

In another study, join `dates.csv` on `pin`. B is later than A if `B.start - A.end` exceeds the chosen gap. A blank start or end on a `before` or `after` row means unbounded. Choose the gap before looking at outcomes.

## Catalogue bias

| Risk | What to look at | What to do |
|---|---|---|
| Dated works are not a random sample | `coverage.csv`, by author, language and length | Compare within those groups. Limit the claim to dated works |
| An editor gave many works the same estimate | `heaps.csv` | Check whether one interval supplies the result |
| The date was inferred from the content being tested | Not visible in the catalogue | Repeat without approximate dates. Check the source of each decisive date |
| Copies of one work disagree | `families.csv`, within one author | Count the family once and settle its date by hand |
| Few pairs can be ordered at all | `share_of_pairs_ordered` in `result.json` | Treat a null result as weak |

An unmarked date is not necessarily documented. Dates given to the day are the best starting point for checking against manuscripts.

## What a date can show

| Question | Use of the dates | What they cannot show |
|---|---|---|
| Literary dependence | A well separated order can rule out one direction of borrowing | That borrowing occurred. Both may draw on an earlier source |
| Editorial convention | Repeated intervals or rounded years suggest a cataloguer's habit | When the works were written |
| Novelty | The earliest dated occurrence in this catalogue | First use. Undated and lost works remain possible |

## Using it with the published test

1. Run `python3 -B dates.py RAW OUT`, with OUT new or empty.
2. Read `shapes.csv`. It gives a count and one worked example for each form of date. Correct any misreading **now**, before seeing scores, and record the change.
3. Make a new folder holding `OUT/published/catalog.csv` and the original `records.csv` and `forms.tsv`.
4. Run the unchanged `response.py` on that folder. **This is the main result.**
5. Check that its `unread_date_share` equals `expected_unread_date_share_in_response_py.published` in `result.json`. If not, the two scripts disagree and the result should not be used.
6. Repeat with `OUT/published_firm/catalog.csv`, which leaves approximate dates blank. This is a sensitivity check. It cannot replace the main result, and its unread share does not count the dates left out.

Report the first `DATES_UNREAD` run as well as both new ones. If `DATES_UNREAD` appears again, that is the answer: do not relax the 20% limit.

**Holdouts:** `dates.py` never reads `split`, but its tables cover every record. `response.py` ignores `split` too, so running it on all the data opens every holdout. To keep families masked, first remove them from both `records.csv` and `forms.tsv` in the new folder.

## Checks

The script runs 60 checks first and writes nothing if any fails:

* **6 anchor dates** with commonly given equivalents, such as 5 Jumádá I 1260 and 23 May 1844. I supplied these from general knowledge, so check them against a reference. They test the conversion, not what was observed locally.
* **20 readable dates**, including your five examples.
* **24 adversarial or boundary cases**, such as a bracket two days off (kept) and three days off (conflict).
* **10 checks** of ordering and lifetimes.

## Output

| File | Contents |
|---|---|
| `dates.csv` | One row per catalogue number: stated date, status, reason, interval, both calendars |
| `shapes.csv` | Each form of date, how often it occurs and one worked example |
| `coverage.csv`, `heaps.csv`, `families.csv` | The bias tables above |
| `published/`, `published_firm/` | Catalogues for `response.py` |
| `result.json` | Counts, settings and a hash of the input |

The output contains no text or first lines from the works. The two catalogues do keep titles and recipients, because `response.py` needs them.

## Limits

* Forms I did not foresee will appear as `unread`. That is deliberate, but the number could be large.
* AH month names, labels such as "AH" and dates in the Bahá'í calendar are not read.
* The dates remain the catalogue's. The script makes them comparable, not more reliable.
