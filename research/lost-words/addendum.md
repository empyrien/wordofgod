# Addendum: what kind of words are missing?

Written on 14 December 2026, after the planned tests had been run and after I had read the 94 stretches that were not found or unclear. Everything under this heading was planned with the result in view. It explains that result and cannot confirm it.

## What I saw

The planned test passed by a wide margin: 39% of the Báb’s quoted words were not found, and 3% of the Qur’an’s. Reading the stretches showed two reasons that have nothing to do with lost works.

1. Most of them are Persian sentences that return in many tablets in slightly different words. They look like the sense of a passage and not a copy of it. The Qur’an is quoted in Arabic, and its one stretch not found is a Persian translation. So the comparison was not fair.
2. In some, Bahá’u’lláh lets the Báb speak *now*, from the next world, to the people of the *Bayán*. Such words come from no earlier text.

I also found a fault. The word splitter cuts words at the Persian letters پ چ ژ گ, so that اگر becomes two pieces. Both sides are cut alike, so matches survive, but scores of Persian stretches are not exact.

## What is done now

1. **Repair.** `after.py` folds the four letters to ب ج ز ك, computes the chance scores and all verdicts again, and reports Arabic and Persian apart. A stretch is called Persian if it has one of the words از, است, را, كه, در, به, اگر, نيست, شود, بر, هر, آن, or the letters پ چ ژ گ.
2. **The places not drawn.** The 92 places of the Báb’s that the draw left out are read in the same way by two new readers, so that the list of missing words covers them all. They do not enter the planned test.
3. **Two new readers** see each stretch of the Báb’s that is still not found or unclear, in its surroundings, and say whether it is quoted from something the Báb said or wrote in his lifetime (E), or is a speech given to him now (S), or cannot be told (N).
4. **Sayings.** Stretches of kind E that say the same thing are grouped. For each saying I look for the passage in the Báb’s texts that it may go back to. Two other readers then see the saying with my candidate and with two decoys, which are the candidates of other sayings on a similar subject, and say for each whether it has the same thought and whether it has the same words. They do not know which is which.
5. What is left without a source is the list of words of the Báb that survive here only in Bahá’u’lláh’s quotation.
