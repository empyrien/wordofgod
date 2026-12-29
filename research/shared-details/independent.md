# Written to complete each other, or written separately?

**The passages already seen cannot tell us.** They show that BH00085 and BH00018 agree, and one author treating the same subject twice would also agree with himself. This note proposes a test that looks for something else: whether the two Tablets *divide* an earlier passage between them, in wording the Báb fixed before either was written.

Nothing has been run. The folder has no RAW and no `format.csv`, so `control.py` follows the written description of the files. I have read only the four notes here, not either Tablet.

## Why agreement is weak evidence

| Already seen ([inspection.md](../one-volume/inspection.md)) | If written as a pair | If written separately |
|---|---|---|
| Both discuss the Book of the Temple | Expected | Expected: same author, same subject |
| One points to its purpose, the other explains it | Expected | Any explanation of that purpose would seem to answer |
| Nearly the same short quotation | Possible | Possible: a favourite quotation |
| The same heading in one copy | Possible | Possible: the note calls it a scribal feature |

More agreement of this kind would not help. A second shared doctrine, or a shared source, follows from either account. To separate them we need a detail that

1. was fixed by someone else, so that neither the author's habits nor our reading supplies it;
2. is incomplete in each Tablet and complete in the two together;
3. is not completed by any other Tablet;
4. was not among the passages that raised the question.

## The proposed detail: the missing part of a quotation

Here is an invented example. Suppose an earlier book says:

> When the lamp is lit at evening let the doors stand open until the last guest departs

| | Words of the earlier book |
|---|---|
| First Tablet | When the lamp is lit at evening let the doors |
| Second Tablet | let the doors stand open until the last guest departs |

From the first alone we cannot tell what the doors should do. From the second alone we cannot tell when. The book shows that the parts join with nothing missing. If no other Tablet has either part, only this pair restores the sentence.

The two accounts now predict different things. An author returning to a favourite passage tends to quote **the same part again**, or a longer stretch containing it. An author writing with the other Tablet in view can **leave out what it already has**. Repetition counts against a division here, although it would look like support in a search for shared wording.

### The rule

A **place** is where both Tablets quote overlapping or touching parts of one passage of the Báb, and the parts are not identical. A place **fits** when all of these hold:

- each part goes at least five words beyond the other;
- together they leave no word out;
- the five words just beyond each edge occur in no other catalogue family of Bahá'u'lláh's works in the files;
- the Tablet that seems to lack those words does not have a slightly different version of them alongside its own part.

The last condition matters because one changed spelling can make a complete quotation look like half of one. Several copies of the same source passage count once.

### What is set aside

The script hides BH00085 ¶¶25–26 and BH00018 ¶¶65 and 86–88, one paragraph on each side of them, the first and last two paragraphs of both Tablets, and every paragraph with هيكل or مستغاث. It first checks that ¶26 and ¶65 share a run of at least four words and that the book is named where the notes say. If not, the numbering may differ and it stops.

The direct addresses were also inspected, but the notes do not give their paragraphs. Colleagues should add those to `SEEN` before running.

## Two comparisons

**Other pairs of Tablets.** Each comparison pair must meet at least as many times in the Báb's wording as ours does. This is the nearest available stand-in for "separate treatments of the same material". Each Tablet is used once. If at least two of our places fit, how many of these pairs do as well?

**Halves of one work.** We have no pair known to have been written to complete each other. As an *analogy*, the script cuts long works near the middle and asks whether two halves of one work divide passages more often than halves of different works. Quotations running across the cut are left out. If the halves show no difference, the measure does not detect coordinated writing and its result here should be ignored.

| Fixed in advance | Value |
|---|---|
| Fitting places needed | 2 |
| Comparison pairs needed | 50 |
| Pairs doing as well, counting ours | At most 2%. With 50 pairs, none |
| Works whose halves meet | At least 30, of which 5 have a fit |
| Share of places that fit, same work against different works | At least 3 to 1 |

These are judgements. I have no data to tune them with.

| `answer` | Meaning |
|---|---|
| `NOT_READY` | A file, numbering or invented case failed. Use nothing else |
| `TOO_LITTLE_SHARED` | Fewer than two places outside the hidden paragraphs. The evidence is inadequate |
| `MEASURE_TOO_WEAK` | Too few comparisons, or the halves test failed |
| `NO_DIVISION` | They meet but never complete each other. This prediction failed |
| `NOT_UNUSUAL` | One fit only, or other pairs do as well |
| `UNUSUAL_DIVISION` | Go on to the reading test |

## The reading test

An unusual division could still come from quoting whole sentences. Two people quoting neighbouring sentences leave no gap either. So the last question is **where the parts end**.

1. Two readers of Arabic and Persian work separately with `passages.tsv` only. It mixes our passages with up to twenty from other pairs and names no Tablet. They mark every point where a quotation could naturally start or stop.
2. Someone else opens `key.tsv`. An edge is **unforced** if neither reader marked it. A passage passes if both edges are unforced.
3. The readers then see both full Tablets. Strike out any passage where either Tablet gives the "missing" part in other words, or says openly that it is shortening a quotation.

**Complementary writing is supported** if at least two of our passages pass, there are at least ten comparison passages, and no more than one in ten of those pass the same steps. Otherwise the division is reported as a description only.

A second copy of each Tablet must also show the edges. A copyist or editor can shorten a quotation.

## What each outcome would mean

- **If it passes:** one Tablet was probably written with the other, or its wording, in view. That does not show who arranged it, which came first, that readers were meant to combine them, or that a further text results.
- **If it fails:** this form of coordination is not supported. Two letters can share out ideas without sharing out a quotation, so the wider possibility remains open. `weight_of_a_miss` in `result.json` gives a rough idea of how much a miss counts. Near 1 means very little.
- **If too little is shared:** we should say so and stop. Loosening the rule to include paraphrase, or bringing back the hidden passages, would make it a different test designed after the result.

Avoiding repetition is itself a modest kind of coordination. This test cannot separate "I have already written that part" from a plan for two Tablets.

## Limits

- **The pair was not drawn at random.** It was noticed for its place, heading and shared words. Requiring comparison pairs to meet as often helps, but does not remove this.
- **Exact words only.** Paraphrase is invisible until the readers' step. [Series 109](../landscape/map.md) found that it explains many apparent gaps in the Báb's words. [Series 263](../landscape/map.md) found extra overlap beside quotations in seven of ten panels, so an echo at an edge is not remarkable in itself.
- **The Báb may be quoting too.** Then the passage comes from an older source he also used. Its word order is still fixed independently of the two Tablets.
- **Catalogue families can be related.** An extract of either Tablet under another number would remove a true fit. Near copies may also make some comparison pairs less useful.
- **One record per family** is compared, the longest. All records count when asking whether another Tablet has the words.
- **Halves of a work are a generous stand-in.** They may be more tightly linked than two paired letters.
- **The comparison pairs differ** in length, language and date. The files give no dates.

## Running it

`python3 -B control.py RAW OUT`

It needs `records.csv`, `records.tsv`, `forms.tsv` and `forms-index.tsv`, and will not overwrite its own output. Time and memory have not been measured.

| File | Contents |
|---|---|
| `result.json` | Answer, checks, hidden paragraphs, both comparisons, settings and file hashes |
| `places.tsv` | Every place where the two Tablets meet, fitting or not, with written words and positions |
| `passages.tsv` | For the readers. Written only after `UNUSUAL_DIVISION` |
| `key.tsv` | Tablets and edges for those passages. Keep it from the readers |

Look at `usable` and `problems` first. Then read `places.tsv` even if the answer is negative: a place that does not fit shows how the two Tablets repeat each other.

**Next step:** add the paragraphs with direct addresses to `SEEN`, then run the script.
