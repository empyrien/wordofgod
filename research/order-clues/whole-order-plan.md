# How much of the result is still scrambled?

[First decision rule](leave-alone-plan.md) · [Scores already seen](leave-alone.json) · [The interrupted expression search](intrusion.md)

The gain score often picked an edit on fully scrambled material (127/400 Arabic single-word strings, 146/400 Persian ones, with 219 and 161 edits for triplets). A good repair of one pair of links can leave the others in disorder. We have seen the gain and centered decision counts, the previous seven selected cases and the leave-alone sample sizes. We have not yet scored the following joint rule, or the new passages and the new order comparisons with it.

## A second question before accepting a repair

Keep the same adjacent-word model. Compare every single omission with the complete seven. Use the same raw gain thresholds from 200 clean calibration passages per language and length. Require a **unique** best deletion above the threshold as before.

On each **scrambled calibration** passage add the largest gain to the full seven-piece score. This is the highest sum of five joins after any one legal deletion, including tied cases. Set the second threshold at the 191st smallest such sum of 200. Now also require that the five-join score after repair is **strictly greater** than that threshold. This comparison gives a scrambled passage just as much freedom to improve as a candidate. No additional thresholds based on the results. Compare the rate of wrong or unnecessary deletions and the recovery cost on the old 400 per language, then apply both rules without change to the new samples. Show how often a high score on the remaining text alone accepts the entire six and compare the seven earlier search leads with both piece-length cutoffs. These are diagnostics for variable lengths and selected cases. No search of arbitrary rearrangements.

## Transfer to other original passages

* Reserve 300 Arabic records of the Báb and 300 Persian records of Bahá’u’lláh if available, taking the entire qualifying pool if smaller. No Báb family that also occurs in Bahá’u’lláh, and no family already used for leave-alone or the earlier stride and distance controls. Exclude the seven leads by family. These are unused as controls for this question. They have been in earlier corpus searches.
* Use the first record in the stream per family with matching record language and at least one matching paragraph of at least 60 words. Rank by the hash under whole-order with family and pin. Apply the earlier construction to one paragraph chosen by hash per record, changing only the hash labels for paragraph and start. Verify exact six-piece overlap in the study groups and training material. The samples differ by language and author together. Differences between samples cannot be attributed to either factor separately.
* Apply the five earlier conditions, with donor choices made exactly as before. Also try a new **neighbor exchange** where the seven original pieces remain and two adjacent interior pieces trade places, cycling through the four possible pairs. This is much closer to authentic order than a full scramble. There is no extra piece to remove. Keep cases where an exchange of repeated pieces has no effect. Count the repairs that preserve the correct donor in the older exchange condition separately from true restoration.
* Compare the three controls without intruders (unaltered, scrambled, neighbor exchange) with both types of added piece. Record decline, mistaken and correct choices and paired changes by case. A positive call on the matched donor means a positional recovery only. Retain the artificial scores, including failures, as a reference for future methods.

If this joint check still accepts a meaningful fraction of exchanges, examine a small masked packet. A genuinely useful detector of ongoing language will eventually have to tell apart a locally smooth but incompatible exchange and a real continuation.
