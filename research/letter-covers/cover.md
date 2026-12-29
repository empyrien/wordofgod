# Does a covering letter predict the next text?

**Not yet run. There are no results here.** `cover.py` was written without access to the data tables and has not been executed. This page fixes the rules before the first run.

The test finds letters that report sending a text, works out which text they cite from the words alone, and only then looks at where that text stands in the manuscripts. The next text is never assumed to be the enclosure.

```sh
python3 -B cover.py RAW OUT        # splits 0-2, then the known case
python3 -B cover.py RAW OUT open   # also splits 3-4, only if the first stage advances
```

`OUT` must be new or empty. Run the first command alone. The second is for when the supervisor decides to unmask the reserved splits.

## The rule

1. **Find the report.** A first-person or passive verb of sending (such as ارسال شد or ارسلنا) must stand within 8 words of a noun for a text (such as لوح, کتاب, صحیفه, جلد). Second-person forms and "We sent the Messengers" are excluded. "This Tablet was sent" and "sent previously" form a separate group.
2. **Find what it cites.** Take 20 words before the verb and 40 after, within the paragraph. A distinct reference is one of these:
   - four consecutive words found in at most two other text families, called an *opening* in the first 60 words of the target and a *quote* elsewhere
   - a named work, where the noun and title match a catalogue title held by at most two other families

   The sending formula is removed first. A run needs at least one uncommon word that is not a name, and may contain no more than one name. Dates and recipients never create a link.
3. **Look at the order.** Use only letters with a usable text on both sides. Shared starting places, excerpts and known gaps are not treated as neighbours. Manuscript and printed order are never pooled.
4. **Count families.** Several copies of a letter count once.

A weaker content measure asks for three scarce words together in one paragraph of the target. It is reported separately and cannot change the verdict.

## Comparisons

| Comparison | What it rules out |
|---|---|
| Previous text | Neighbours resembling each other in general |
| Positions −5 to +5 | Similarity across a whole volume |
| Five equal stretches of the same letter | The letter's general subject or style |
| Letters with no report of sending | An ordinary tendency to cite the next text |
| "This Tablet" and "sent previously" | The vocabulary of sending without an enclosure |
| The same neighbour in other volumes | One compiler's arrangement |

## Positive controls

- **Invented volumes.** Half the covers quote the next work, which must advance. In a second set they quote a random work in the volume, which must stop.
- **Real words planted.** The catalogue's opening words for the next work are inserted into letters that report no sending. At least 70% must be traced to the right work, and no more than 5% to the previous one.
- **Order.** Adjacent pairs must recur in other volumes more often than pairs five places apart become adjacent elsewhere.
- **Rated paragraphs.** The output shows whether the detector fires on seven paragraphs in [prior.md](../transmission/findings.md) that report the speaker's own sending, and on three that report someone else's. This is descriptive.

## When to stop

| Verdict | Condition | What to do |
|---|---|---|
| `INSTRUMENT_FAILED` | A control fails | Draw no conclusion about covers |
| `TOO_FEW_REFERENCES` | Fewer than 40 cover families, 5 one-sided links or 20 families with a same-letter control | Stop. The question stays open, and covers cannot be used as predictors by this method |
| `NO_SPECIFICITY` | Enough material, but any condition below fails | Stop. Do not build on the next text being the enclosure |
| `ADVANCE` | Every condition below holds | Unmask splits 3–4 once, with the same thresholds |

To advance, all six must hold:

- The next text beats the previous one in a one-sided sign test at 0.05. That means at least 5 to 0, 7 to 1 or 9 to 2.
- The next position has a higher link rate than every other position from −5 to +5.
- Its rate is more than twice that of the same-letter stretches.
- Its rate is more than twice that of letters with no report of sending.
- The links come from at least two splits.
- No volume supplies more than half of them.

**After a stop, do not widen the verb list, window, rarity limit or spelling rules and rerun on this material.** A changed rule is a new experiment and needs unused cases. A pass on splits 0–2 that fails on 3–4 is a failure.

## Reading the output

| File | Contents |
|---|---|
| `checks.json` | Self-checks and both invented sets |
| `result.json` | Verdict, every condition, controls, attrition, input hashes |
| `offsets.csv` | Links at every position, by group, measure and source |
| `units.csv` | Every scored cover family, including all failures |
| `resolved.csv` | Every cited work with word positions and a phrase of at most four words |
| `known.csv` | The known case, written last |

Start with `resolved.csv`. Read each cited passage in the source before calling it an enclosure, since a letter can name a work it is not sending. `same_recipient` marks links that a shared addressee might explain. `reference_next_expected_if_placed_at_random` in `result.json` is a rough guide to how many cited works would stand next by chance.

Keep three explanations apart:

- **Literary dependence.** Shared words show a relation between two texts. They do not show which came first, or that both draw on each other rather than a third source.
- **Editorial convention.** A stable neighbour may come from a compiler or from one volume copied from another. `neighbour_kept` compares covers with other letters, but does not establish that volumes are independent.
- **Novelty.** This test cannot show it. A pass would support a way of reading manuscript order, with no bearing on meaning or authority.

## The known case

The families of BH00383, BH01084, BH00085 and BH00018 are excluded as covers and as targets. They are scored after every other file is written, with no p-value and no effect on the verdict.

BH00383 gives a direction to gather two epistles, so a detector for reports of sending may miss it. Its paragraph 6 is therefore also shown, labelled `chosen_by_hand`. The study files say nothing about BH01084. I treated it as a second known cover because it was on the exclusion list.

## Limits

- I had read [volume.md](../one-volume/README.md) and [prior.md](../transmission/findings.md) before writing the rules. The word lists come from general knowledge of the idiom. `units.csv` flags works whose paragraphs were already rated.
- Passive verbs do not say who sent the text. Some detected letters will concern someone else's sending.
- Paraphrased descriptions of an enclosure are missed by the main measure. The planted control tests quoted openings, so it does not measure that loss.
- Where the catalogue gives only starting pages, uncatalogued material may lie between two neighbours.
- Only one catalogue is available. Manuscripts and Publications are two columns of it, not independent witnesses.
- Reserved covers are counted but not scored. Their texts still contribute to word frequencies and can be targets.
- `forms-index.tsv` is not used. `records.tsv` is used only to compare token totals.
