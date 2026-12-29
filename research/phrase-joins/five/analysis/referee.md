# Referee report: the five-join comparison

**The 15 against 0 is interpretable as a check that the readers can separate intact passages from mixed ones. Its p-value (0.00006) depends on treating the pairs as independent, which these files cannot establish.** Dependence cannot reverse the observed direction, but it can remove most of the statistical support for it. The result says nothing about a second message.

I counted everything below by hand from `table.csv`. `audit.py` recounts it but has not been run. The reader votes, deck lists, `sets.tsv` and `design.md` were not supplied.

## What the comparison can answer

Each pair sets 24 continuous words from one work beside six four-word pieces from six works. The two texts have the same phrase-strength scores at all five joins.

- **The selection does not create the direction.** Pairs were chosen by hash order from features fixed before reading, and no block is used twice (`five.py:25-49`).
- **"Intact" was not assigned at random.** It also means one source, one subject and one grammatical setting. The test cannot say which of these the readers used.
- **Matching left a local difference.** With each join judged on its own, readers approved 59 of 72 opening joins in intact texts and 25 of 72 in exchanged texts. Equal phrase strength is not equal readability.
- **Coverage is narrow.** All 15 successes are by Bahá'u'lláh: 12 of 14 Arabic pairs and 3 of 8 Persian. Neither of the two pairs from the Báb succeeded. In the seven pairs with no phrase support at any join, the result is 5 to 0 (p = 0.0625).

## Hidden dependencies

1. **The stages are nested.** Intact against exchanged is 20–0 for the opening, 22–0 for the full text, 20–0 for both and 15–0 after the meaning check. These are not four confirmations.
2. **The meaning check saw no exchanged text.** All 20 texts that reached it were intact. It could only lower the intact count, so its zero for exchanged texts is inherited.
3. **Each text is read 34 times:** 17 sequences, twice each. The 192 table rows describe 48 texts.
4. **Few reading sessions.** Each pass over the 48 texts uses four decks of 12. If each deck counted as one unit, the smallest possible two-sided p would be 0.125.
5. **Decks repeat across arrangements.** The sort key omits the arrangement (`five.py:78`). All four arrangements therefore share deck companions and card numbers, as do all twelve link sets. Only the second reading is reordered.
6. **The readers are machines** and may share errors, as the plan says.

## How much dependence would matter?

| Assumption | Point at which p exceeds 0.05 |
|---|---|
| Some pairs move together completely | The 15 successes amount to 5 or fewer independent units |
| All pairs share one random tilt toward either arm | Correlation between pair directions of about 0.22 |
| Only the average correlation is known | Already possible at zero correlation |

The last row is a strict bound. Give each pair a direction of +1 or −1, equally likely, with average correlation ρ and sum S. Then E(S²) = 15 + 210ρ. S is odd, so S² is at least 1, and it is 225 when all agree. The chance of unanimity is therefore at most **(1 + 15ρ)/16**, or 0.0625 at ρ = 0. Fifteen parities of four coin tosses reach that value. Showing that pairs are uncorrelated would not be enough; the small p-value needs full independence.

Grouping by source gives four groups, all favoring intact texts (p = 0.125). The correlation cannot be estimated from 15 identical outcomes. The shared tilt is a model, not something observed.

**Changed marks** are a separate question. The p-value passes 0.05 after 4 reversed pairs, 10 lost successes, or 6 new exchanged passes among the 9 ties. The majority itself changes only after 8 reversals.

I consider chance unanimity a smaller concern than attribution. Generally lenient or strict readers would mostly produce ties. A one-sided result needs something that differs between the arms, and several things do.

## False positives

- **Whole passages:** none of 24 exchanged texts passed. If the texts are independent, the 95% upper limit is 11.7%. A pass needs two clear votes, so single-reader errors may be hidden.
- **Separate links:** readers approved 124 of 288 links between different works (43%). Every exchanged text had at least two approved links.
- **Order:** 9 of 24 intact texts also passed as a whole in an order that was not the written one. Three passed in all four orders.

The third point matters most for later work. Pieces of one work can read as a whole in the wrong order, so mixed works alone are too easy a comparison. The other orders also use joins whose phrase strength was never matched.

## Do local links add up to a passage?

A text may meet a condition in several orders, so I count each text once. The low figure counts texts where the result holds in every qualifying order. The high figure counts texts where it holds in at least one. **Any weighting of the orders within a text falls between them.** This needs no independence assumption, and it describes only these texts.

| Question | Arm | Rows | Texts | Low to high |
|---|---|---:|---:|---:|
| All three links approved. Is the whole approved? | Intact | 22/30 | 17 | 9/17 to 13/17 (53–76%) |
| | Exchanged | 0/9 | 7 | 0/7 to 0/7 |
| Whole approved. Is a link missing? | Intact | 14/36 | 20 | 7/20 to 10/20 (35–50%) |

Three approved links are neither sufficient nor necessary for an approved passage. For the seven exchanged texts, the 95% upper limit is still 35%, assuming independence.

**How much of the 15–0 goes beyond local links?** In 12 of the 15 successes, the intact text also had more approved opening links. In 3 it had the same number. So between 3 and 15 successes may reflect something beyond the link count. For the opening alone the range is 5 to 20. I chose this split after seeing the results, and equal counts can hide different links.

## What this does not show

The intact passages were known to be continuous before anyone read them. Recognizing them tests the readers. It gives no evidence that any other arrangement was intended, and no estimate of how likely that is. A proposed reading would need its own fixed rule, reordered words **from the same work** as controls, and an unused continuation.

## Suggested wording

> Machine readers passed 15 of 24 intact texts and none of 24 exchanged texts matched on phrase strength. The direction is clear in this sample. The sign test assumes independent pairs, which shared sessions and readers may violate. The comparison does not separate word order from having a single source.

## Before relying on it further

- Publish single votes with session identifiers, and count sessions as well as pairs.
- Send some exchanged texts through the meaning check.
- Match on approved links, or compare each text with its own reordered pieces.
- Explain two file moves: `five.py:100` writes `pairs.csv` to the top folder, but `fivegrade.py:52` reads it from `s1234`. `ids.json` also changes folder between scripts.
- Update `sensitivity.md`, which says it has no results although `numbers.csv` has them. Those numbers concern phrase support, not readers, so they do not answer the dependence question.

## Running the check

`python3 -B audit.py RAW OUT`

Keep `audit.py` beside `table.csv` and `result.json`. **Do not copy it over the study's existing `audit.py`**, which `sensitivity.md` refers to. It never opens RAW. It writes `audit.json` and `texts.csv`, and prints any disagreement with `result.json` or with the counts above. It also rebuilds the decks from the sort rule in `five.py`, which should be compared with the saved `ids.csv` files.
