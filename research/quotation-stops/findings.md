# What follows the last quoted word?

In the [known case](../epistle-context/README.md), BH00018 ¶¶56–57 quotes 189 prepared words also in BH01109 ¶¶2–5. Would the next words **in the source** answer the host's concern especially well? The [procedure](junction.md) found that stopping point. It missed the announcing phrase in ¶55, which uses چندی قبل. The results retain that miss.

**The calibration failed.** Even with relevance planted in 875 examples, the mean relative rank was only 0.556, below 0.65. On the development data the 31 usable announced quotation units gave 0.4965, compared with 0.5541 at ordinary divergences. The one-sided comparison gives 0.92995. Three of 31 ranked first. Removing the largest contributing family left 29 and a mean of 0.5156.

A separate question concerns an explicit direction to continue. Three of 39 qualifying cases marked a close. No instruction pointed to particular words beyond the stop. There was one later return to the source, without a direction and with intervening words. The script's `SOMETIMES_STATED` includes closes.

The unused portion stayed closed. A weak ranker cannot establish what a human reader could understand. [Development summary](evidence/summary.json) · [Positions, alternatives and scores](evidence/junctions.csv). Run `python3 -B junction.py RAW OUT` with the prepared directory and a fresh destination. Local word packets and their key are excluded.
