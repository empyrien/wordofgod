# Where does the thought resume?

Method for [seam.py](seam.py). Both files were written before any data file or result was available. The script has not been run or timed by its author. This page reports no findings.

## Question

A writer breaks off, says something else, then repeats the last few words and carries on. If that habit is present, the repeated words mark two places. What stood before the first copy should connect with what follows the second.

    A | phrase | D1 ... D2 | phrase | B

The proposed reading is **A, the phrase once, then B**. The interruption D is set aside for that reading and kept as a passage of its own. Nothing is reordered and no words are collected from scattered places.

**Invented example.** “The ferry was tied below the mill, *and the old rope held fast*. Taxes on bridges were high that year. Merchants complained of them in every town. *And the old rope held fast*, though the ferry pulled at it all night.” The ferry returns after the second copy. The taxes do not.

A join of this kind always sounds smooth. “A, phrase” and “phrase, B” are both the author’s own words, so grammar at the join is not evidence. The evidence has to come from words **outside** the repeated phrase.

## What was known beforehand

* READING.md, map.md, plan.md and twins.md in this folder, and the supplied description of the files. No text was seen.
* Biblical scholars use the term resumptive repetition for a similar pattern and sometimes treat it as a sign of insertion. That is an **analogy**, recalled without a source at hand. It says nothing about these writings.
* The nearest earlier series in the map are refrain returns (225), separated additions (282), alternate clauses (283) and words around quotations (263). Those joined repeated or separated units. This one removes a single continuous stretch, and only where wording recurs exactly twice.

## Rule

**Phrase.** A run of four words that occurs exactly twice in a record, extended as far as the two copies agree. Up to three changed words are tolerated between matching runs. The limit is 20 words. Matching uses the normalized identifiers.

**Interruption.** 40 to 600 words. Shorter asides exist but cannot be tested this way, because D1 and D2 would overlap.

**Kind of phrase.** This depends only on how many catalogue families contain its rarest four words.

| Kind | Families | Use |
|---|---:|---|
| Distinctive | 1 to 5 | The test |
| Middle | 6 to 49 | Described only |
| Stock | 50 or more | Negative control |

No list of words, subjects or resumption formulas is used. Seams that share the same seven words at an outer edge are treated as copies. Only the first in catalogue order is kept, with the Báb and Bahá’u’lláh ahead of ‘Abdu’l-Bahá.

**Measure.** Take 20 words for each of A, D1, D2 and B. Count the different content words that two pieces share. A content word has at least three letters after light removal of prefixes and endings, and occurs in no more than 10% of families. Words of the phrase never count.

> score = shared(A, B) − average of shared(A, D2) and shared(D1, B)

A and B are the farthest apart of these pairs. If nearby prose is simply more alike, the score should be zero or negative. If the repetition is parallel phrasing, D1 resembles B and A resembles D2, which also lowers it. Only a return raises it.

**Excess.** The score minus the average at four other places in the same record with the same distances and no repeated run. Each family counts once.

## Controls and checks

| Comparison | What it shows |
|---|---|
| **Stock phrases** (main negative control) | Whether any repeated phrase has the same effect. Everything else is identical. |
| Matched places | What distance and a shared subject produce without a repetition. |
| One matched place against the others | Should be near zero. If not, something is wrong with the comparison. |
| Planted interruptions | Continuous prose from the same record, split by another stretch of it. Shows whether the measure can see a real return. |

**Disjoint texts.** Families in splits 0–2 form part one and splits 3–4 form part two. Nothing is tuned on part one. Both must show the effect.

**Disjoint evidence.** The second check drops every word that A and B share. It asks whether their *different* words usually keep company in other families, learned only from other splits. Pairs where one word contains the other are dropped too.

**Shorter copies.** The third check searches all other records for the end of A, the phrase and the start of B with nothing between. The control joins the end of the interruption to its own beginning, with the same phrase and the same number of words. Another version of the same work and an unrelated work are counted separately. This check does not affect the decision.

## Decision, fixed in advance

Intervals are 95% and treat families as independent.

| Decision | Condition |
|---|---|
| Supported | Excess above zero in both parts, above stock phrases, and above zero in the check on different words |
| Shared words only | As above, but the check on different words fails |
| Repetition in general | Excess in both parts, but no clear advantage over stock phrases |
| Opposite | The upper limit for both parts together is below zero. Repeated wording marks parallels more often than returns |
| Not supported | Any average effect is under a quarter of the planted one |
| Inconclusive | Planted interruptions are not detected in both parts, or none of the above holds |
| Could not test | Fewer than 100 families in either part |

Nine combinations of length (12, 20, 30 words) and content limit (5, 10, 20% of families) appear in `grid.csv`. They show sensitivity and cannot rescue the primary result.

## Which passages to read

`returns.csv` lists every distinctive seam where A and B share at least two content words, and A–D2 and D1–B share none. The same rule applied to those other two pairs gives an estimate of how many listings are accidental. If that estimate is close to the number listed, the list has little value, whatever the average says.

A listing is a proposal to read two pieces together. It is not a reading.

### Reader test

`packet.csv` holds up to 20 matched triples from part two, in shuffled order. All meet the same listing rule and match in author and language:

* a return at a distinctive phrase
* a return at a stock phrase
* continuous prose

Someone who will not judge the items should extract the original written forms, first span then second, without coordinates. `packet-key.csv` stays closed. Two readers of Arabic and Persian work separately. For each item they give a literal reading and answer one question: **does the thought begun before the join continue after it?** Yes, no or unclear.

Count an item only when both say yes. The test is too weak if fewer than 14 of 20 continuous items pass. Otherwise compare distinctive and stock within triples by an exact sign test at 5%. With fewer than 15 triples, report the readings and draw no conclusion.

## What a result would mean

**Evidence:** shared words across the interruption, the company their other words keep, and copies that lack the interruption.

**Inference:** that the author or an editor returned to an earlier thought.

**Not shown:** a hidden text, a deliberate instruction to the reader, or which version came first.

A shorter copy deserves particular care. A copyist whose eye skips from the first occurrence of a phrase to the second produces exactly the same shorter text. So does an author who later inserts a passage. The match alone cannot tell them apart. Dates, manuscript corrections and the sense of the missing part might.

## Limits

* The structure is found in transcriptions, not on manuscript pages. A phrase copied twice by mistake would look the same. The number of catalogued manuscripts is given for each listing so that a page can be checked.
* A commentary may quote a verse, explain it and quote it again. That is a real return, but to a quotation. The script cannot separate the two.
* Returns in different words are missed, as are phrases used three times or more.
* Very short records often have no room for matched places. They can still be listed but do not enter the averages. `summary.json` gives the number.
* Planted interruptions come from elsewhere in the record. Real digressions may stay closer to the subject and be harder to see, so the comparison with planted cases is only a rough guide.
* Light removal of endings was designed for Arabic and is cruder for Persian. It joins some unrelated words and separates some related ones. The same treatment applies to every comparison.
* In the check on different words, copies of a passage in other families can inflate the planted result.

## Running and output

`python3 -B seam.py RAW OUT`

It reads `catalog.csv`, `records.csv`, `records.tsv`, `forms-index.tsv` and `forms.tsv`. OUT must lie outside RAW. Choices are seeded, so repeated runs should agree. It first checks itself on a small invented sequence, and it stops if token counts disagree or an identifier is missing.

| File | Contents |
|---|---|
| `summary.json` | Decision, estimates, controls, denominators and settings |
| `returns.csv` | Passages to read together, in catalogue order |
| `witnesses.csv` | Shorter copies and their loop controls |
| `grid.csv` | The nine settings |
| `packet.csv` | Shuffled items for the reader test |
| `packet-key.csv` | What each item is |

`p12w5` means paragraph 12, word 5, both counted from 1. Paragraph numbers follow `forms.tsv` where its paragraph lengths agree with `records.tsv`. Otherwise they are simple positions, marked “ordinal”. No source wording is written to OUT.

Results for ‘Abdu’l-Bahá, for each author and language separately, and for shorter and longer interruptions are in `summary.json` as description only.
