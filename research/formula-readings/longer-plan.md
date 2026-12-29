# How sensitive is a test of every possible break?

The [three-run experiment](longrange-plan.md) passed none of 200 intact controls. Its score uses the **worst** of many comparisons. At every permitted cut one prefix has to fit its original continuation better than the alternatives. An entirely coherent passage can change subject or address a different person without warning.

Keep the training model and substitution bank of the original [program](longrange.py) and use only the Arabic comparison paragraphs. Fit once, requiring at least 96 words per comparison paragraph in the held-out pool. No word cap. With seed 98132 take 200 independent draws with replacement, each supplying a single continuous 96-word span and an unrelated donor span from a different paragraph. Compare prefixes of lengths 32, 64 and 96. For each prefix include the intact words, a uniform word shuffle, a mixed 2–4 word block shuffle, and the first half joined to the last half of the unrelated donor. Resample both banks of 199 alternatives for each trial. Record four ranks using the original threshold of .01 (in the top two of 200, including the original).

* Order at distances 5–12 against the shuffled blocks.
* Relatedness across the central cut against comparison paragraphs.
* The least favourable cut among all those leaving eight or more words each side.
* The original screen requiring both order and every cut to pass.

Check optimized cut scoring against the supplied program for the first case of every size and type, with the identical random stream. This is a sensitivity study. None of these alternatives authorizes scoring real runs or fitting a new threshold. Repeated draws from a common pool are not independent manuscripts.
