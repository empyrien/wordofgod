# Do two later recitations tell us how to read an earlier text?

**No answer yet.** This is the rule and its script, [three.py](three.py). Nothing has been run. RAW and `format.csv` were not in this folder, so the input layout follows the written description. There are no corpus findings here.

## Question

Two later texts each recite parts of one earlier text and leave out different parts. Taken together, do they point to a place in it and to an order for reading it?

**What is known.** The Tablet of Wisdom (BH00223) is recited in BH00653 ¶¶11–14 and in BH00475 from ¶11. This was reported to me and not checked. It suggested the question, so it cannot help answer it. The script describes this triple separately. It leaves these three catalogue numbers, and any passage that shares the Tablet’s wording, out of both tests.

I had also read the one-line summaries in [map.md](../landscape/map.md). One says that 74 of 79 repeated lists in Bahá’u’lláh keep the same order (series 143). No setting was based on it.

**What is only analogy.** Relay runners hand over a baton, and torn pages fit along the tear. These explain why someone might ask. They are not evidence about the Writings.

## What the answer could contain

This follows from the logic, before any data:

* If one recitation stops where the other starts, joining them returns the **source’s own words in the source’s own order**. That could mark a place to read. It cannot supply a new order.
* A different order needs a recitation that goes **backwards** in the source. That order is already written out in the later text.

So place and order are tested separately, and the full claim needs both. Neither test produces unknown wording.

## The idea: which side of the cut?

A *cut* is a point in the source where a recitation starts or stops. Two people may cut at the same point simply because a sentence ends there. Counting shared points would therefore prove little. The useful question is which side each one is on.

An invented source has six sentences. The first recitation has 1–3.

| Second recitation | At the common point | Name |
|---|---|---|
| 4–5 | One stops, the other starts | **Hand-off** |
| 1–2 | Both start | **Shared cut** |

Sentence breaks make both kinds more likely. If they do so equally, they drop out of the comparison. What remains is whether the second recitation takes over from the first more often than its position would give by chance.

**Matched lengths.** That chance comes from moving the same piece, at exactly the same length, through the same part of the source (about 600 words). Its two ends must fall at the same kinds of place: a paragraph break, a likely break, or neither. “Likely” is learned from words that open and close paragraphs across the collection. Among the positions that meet the first recitation, the script counts how many are hand-offs. I also took “matched” to mean that the two recitations quote similar amounts, within a factor of two.

## Rules fixed in advance

These are judgements. None was fitted to data.

| Rule | Value |
|---|---|
| Works | Báb (BB) and Bahá’u’lláh (BH). ‘Abdu’l-Bahá’s texts count only towards how common a phrase is |
| Locating | Six consecutive equal words, found in 2 to 12 families and once in the source |
| Piece | At least 15 matched words. Up to five words at a time may differ inside it |
| Later text | A different family, with no more than about half its length shared with the source |
| Source | It shares more wording with each later text than they share with each other |
| Same point | Within one word. Zero and two are reported but decide nothing |
| Choice of triple | One per source family, by amount of shared wording. Cuts and order are not consulted |
| Independence | A passage already used, in any copy, is not used again |

The recitation with more matched words stays in place. The other is moved.

## Two deciding tests

Each uses a threshold of .05/2 = .025. Each triple counts once at most, however many pieces it has.

1. **Which side?** Take the first cut in source order that meets the other recitation and could have met either side. Is it a hand-off? The number of hand-offs is compared with its exact distribution, given each triple’s own chance.
2. **Which order?** Take the first step in the source where *both* recitations begin a new piece. Did each go forwards or backwards? Fisher’s exact test asks whether going backwards in one goes with going backwards in the other.

Both need at least 8 triples. The first also reports `NO_DATA` if even a perfect score could not reach the threshold. The second also needs at least three reversals on each side, and otherwise reports `TOO_FEW_REVERSALS`. Nothing is fitted to the outcomes, so no split is held back. `triples.csv` gives the split for anyone who wants to check stability.

## Reading the result

In `third.json`, check first that `usable` is true, which means both known recitations were located. Then look at `share_in_reported_paragraphs`. If it is low, the paragraph numbers or the matching need attention before anything else is read.

| Answer | What may be said |
|---|---|
| `COULD_NOT_TEST` | The known recitations were not found. Read nothing else |
| `NO_DATA` | Too few independent triples for the first test. Nothing about the idea |
| `NOT_SHOWN` | No reliable sign that the pair marks a place or an order |
| `PLACE_ONLY` | Later recitations tend to take over from each other. The order is still the source’s own |
| `ORDER_ONLY` | They tend to share departures from the source’s order. Consider another version of the text first |
| `PLACE_AND_ORDER` | Both hold across the collection. A reading rule would still need its own test |

The separate results matter too:

* `SHARED_CUT` in the first test means that they cut the same way more often than expected. One may follow the other, or both may favour the same passage.
* `SOURCE_ORDER` in the second means that neither went backwards at any tested step. The recitations then add nothing about order.
* `chance_of_passing_if` shows how often the first test would pass if the odds of a hand-off were 2, 4 or 8 times higher. If these are low, a null result says little.

A pass describes a tendency in the collection. It would not show that the Tablet of Wisdom is a case of it, or that anyone intended it.

## Other explanations

* **The “source” may be the later text.** The files have no dates. A compiler who joined two existing passages would create hand-offs. Check dates and manuscripts for every hand-off before speaking of recitation.
* **Another version.** Two later texts that agree on a different order may both follow a copy we do not have.
* **One recitation used the other.** This mostly produces shared cuts, but someone could also continue where an earlier letter stopped.
* **A third source.** All three may quote scripture or a known prayer that is not in the collection.
* **Uneven sentence breaks.** The comparison assumes that a place where one recitation stops is as natural a starting point as a place where one starts. If recitations often stop mid-sentence, the test leans against hand-offs. If they often start mid-sentence, it leans towards them.

## Limits

* Paraphrase, short quotations, very popular passages and wording that the source itself repeats are missed.
* A rewording of more than five words splits a piece and creates two cuts that are not omissions.
* A piece running from one paragraph break to another can rarely be moved at the same length. Such pieces seldom give a trial.
* Popular passages favour shared cuts, so a null result does not exclude a few real hand-offs.
* The same later letter may appear in several triples with different passages. They are treated as independent, which is only approximately true.
* Using the first meeting point in each triple is simple and reproducible, but it ignores later ones. Their numbers are in `triples.csv`.
* A rule revised after seeing these results would need new material.

## Running it

`python3 -B three.py RAW OUT`

The script starts with a small invented case worked out by hand and stops if any answer differs. It also stops if its output files already exist, if `records.tsv` does not follow the described layout, or if an identifier is missing. It uses no random numbers. Word positions are held in compact arrays and shared wording is sorted in sixteen parts to limit memory. Time and memory have not been measured.

| File | Contents |
|---|---|
| `third.json` | Answer, both tests, the known triple, counts, input checks and settings |
| `triples.csv` | Every triple kept, including those that gave no trial |
| `pieces.csv` | Each piece in the order it is recited, with places in both texts. The known triple is number 0. A negative `source_gap_before` of more than a few words is a step backwards |
| `known.tsv` | Every word of BH00223 in its written form, beside its place and written form in each recitation. Blanks are words not matched |

Places are written paragraph:word and start at 1. `known.tsv` is the full text in order, with nothing selected. It lets a reader see what each recitation leaves out and check the cuts by eye. Only that file contains source wording.
