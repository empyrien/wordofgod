# Are the paragraphs doing the work?

This follow-up concerns **known** examples. The order audit found 106
unique correct first-pair decisions in 109 gates using only three
endings from each side. A +1 ن and −1 ك mnemonic got 101. This is
strong enough to merit simpler explanations. I know these figures,
the all-four result, and the diagnostic results in audit.json. I have
not fitted a model to the interior words or scored the controls below.

1. Concatenate the retained prose of each section, including short
   paragraphs but still excluding the submitted labels. Use all word
   endings, giving each section an equal vote. Train in the Five Modes,
   classify in the Book of Names. Also do this on the **first 60 words**
   on either side, excluding a pair if either is too short. This uses
   no paragraph positions. Report the first two, the last two and all
   four decisions separately. Compare within the same cohort. Report
   the trained full counts and the fixed +1/−1 rule for the first pair.
2. Ask how unusual the supplied paragraph edges are relative to other
   word positions in *the very same sections*. Rotate the marks of the
   eligible endings as a group by a uniform offset in the concatenated
   words of each section, preserving their successive gaps on a circle.
   Redraw independently per section, including the training book.
   Repeat 4,999 times using Python Random(173911), in book, gate and
   section order. Retrain on every draw. Compare the ≥3-sample perfect
   four-way and 3 vs 4 choices, and first-pair first-three choices on
   the 109 gates. Add one to upper tails, count ties as misses, adjust
   the three tails with Holm. This comparison measures information at
   editor-supplied positions. It is sensitive to syntactic pauses and
   cannot attribute those positions to the author. The manuscript has
   long continuous lines.
3. Linguistic controls. On the same evidence and **without altering
   letters**, group endings by the visible suffixes ون or ين, final
   ك, final ه and all others. These buckets have grammatical readings,
   with exceptions. Check how well that alone separates the known
   pairs. Silence words in the first three groups (zero contribution,
   fixed denominator) and report how many remain. Print the most
   frequent final words and break the difference of sections 3 and 4
   into contributions by letter for interpretation. Do not assign a
   grammatical person to any particular word automatically.

Keep the same score, smoothing and tie convention throughout. Document
the answers whether they favor an explanation by grammar, paragraph
edges, both, or neither. No downstream change to the 106, no claim of
new unseen passages, and no letter-to-number substitution.
