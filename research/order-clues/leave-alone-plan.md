# When should the method leave the words alone?

[Known insertions](intrusion.md) · [One attractive reading](after-if.md)

A reader who is told that one of five pieces is wrong can often find it. In a search for unknown language we have no such assurance. An ordinary sentence of seven pieces and six with an intrusion can look very similar. A third possibility is that neither is connected prose. This is a test of the detector, with no implication that a text needs emendation.

## Reserve whole families

Use the pinned Bahá’u’lláh records with joined conjunctions. These works have been involved in other surveys. We know the previous control results and have checked that at least 600 distinct families per language appear to meet the size rule. No scores for the new controls have been seen. The adjacent-word model is already trained on a different group of writings (AB). Do not retrain or adjust the model.

* Exclude every family used for the 48-host stride and 48-host distance controls including their historical source texts. Exclude BH00004, BH00007 and BH00690 and their families. Take the first inventory record per remaining family in which both record and at least one paragraph of 80 or more words pass the same existing Arabic or Persian classification. Sort by the SHA-256 ordering under leave-alone, family and pin, within language. Retain 600 per language. Use the first 200 in each to set cutoffs and the next 400 for reporting results. No inference of independence between repetitions or translations. Check for exact passage overlap within or across samples, including the AB model material.
* Choose a qualifying paragraph by hash of the pin. Choose an interior 21-word interval by a different hash, leaving at least one word on both sides. Partition the interval into seven triplets or take its central seven single words. Retain the unaltered seven as the **leave alone** control in each case.
* Take the first six pieces. Copy an extra piece of the same length from the same paragraph, leaving at least five words between the donor and the 21. Do not choose by language score. Choose uniformly by hash from eligible starts. Make a second version by choosing a donor closest in form to piece 7 using, in order, the number of differences in the two edge words’ (initial waw, definite article, function-word indicator) flags, absolute difference of total letters and hashed tie break. Use the same insertion position, balancing 2–6 cyclically in the designated sample. Count donor collisions and cases in which the only way to tell repeated words apart is by position. Keep those in the denominator.
* Make two further comparisons. Exchange pieces 2 and 5 of the six **before** inserting the random donor. Separately scramble all seven original pieces by a hash. The latter control may occasionally remain meaningful by chance. Apply the same deletion test without labels to every string, and report how often it chooses to edit these as well.

## Two fixed scores and a decision

Use only the scores for last word of one piece to first word of the next. No inherited-link discount is available on isolated strings. For an interior piece x between l and r calculate the raw gain

~~~text
gain(x) = score(l,r) − score(l,x) − score(x,r)
~~~

The other four joins are unchanged. Verify the gain by rebuilding the resulting sequence. The primary decision is the **unique maximum** strictly above the 191st smallest maximum of the 200 intact calibration passages in the same language and piece length. A tied maximum means abstain. This sets a conservative working threshold using intact examples. Its actual rate on the later 400 matters. Show forced top choices and zeros as well. For a diagnostic comparison use the same threshold procedure on the highest centered six-piece score of the five possible omissions, averaging over the original 24 end-preserving orders for each. Store all five scores from both methods. Report **correct deletion, wrong deletion, and no decision** separately. On an exchange the right donor can be located while the other six remain out of order. On scramble and ordinary intact seven, any deletion counts as interference. Report rates per passage, paired within each diagnostic. Do not pool correlated controls for significance.

Finally apply the raw calculation to all seven previously selected cases and their recorded best omissions. Show individual results and all controls even in disagreement. The pieces here vary in length and were already selected with the centered score. Compare with **both** length calibrations, using the book language where identified. These out-of-domain checks can explain a choice. They cannot supply a probability of intended text. Do not edit any actual record.
