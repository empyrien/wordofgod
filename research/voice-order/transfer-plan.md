# Do the word endings work away from an explicit address?

The first and second sections of the Báb's Book of Names were distinguished
in 108/109 first pairs using **all** word endings in the Five Modes. The
last pair scored 56/56 plus 53/56 on two disjoint sets. Just the fraction
of words ending in ك scored 55/56 plus 54/56 on that last pair. The word
ذلك was a large single contributor. These checks have not been run.

## The Báb, diagnostics only

Explain the gain by removing ذلك alone and then words ending in ذلك,
and by comparing a score from the letter **before** the last in each word
of length two and up. Record the rates of ك by mode and count intact
classification errors for both. Show how often 1/2 word-boundary hits
have an opening of سبحانك or a preceding word ending in ن, and how
many one could get simply by choosing the first occurrence of سبحانك.
Apply the word-break rule to all the irregular groups with a missing
1/2 or 3/4 boundary. The target locations are known. Keep both the
typed readings and the splits with the confirmed rubrics removed. The
latter are descriptive, for understanding editorial dependence.

## Bahá’u’lláh, new comparison within a text

Use *only* original Arabic BH non-extracts. Use the existing transition
study's body, deduplication, prayer prefix list (without يا من),
exclusion of opening prayers, and first marked eligible paragraph.
Treat the first prayer marker as a proxy. There may be another prayer
earlier or an address to someone else. Exclude **all 81** Arabic works
that previously had adequate paragraph flanks, including the 58 in
the matched comparison. Change the context to *words*. Keep one
instance per work with 75 consecutive normalized words available on
each side of the first token of that cue. Omit the **nearest 15 on
each side**, including the cue itself on the right. The two test
windows are the remaining 60 before and 60 after. Include short
paragraphs in the windows, as in the Book of Names concatenation.
Eliminate duplicate window pairs, keeping the first PIN. Store locations
and classifications, not full source windows.

Train only on the Báb's first two modes, using the previously fixed
all-word counts. Primary score is the increase in the mean prayer
vs first-mode log odds in those two windows. Count a unique positive
orientation (1e-10 tolerance), with ties failures. Use **all** eligible
examples if at least 25. Report the one-sided binomial sign tail with
the ties counted as misses, assuming independent fair orientation per
work. As a stronger control use a matched, direction-preserving change.
Take all other eligible paragraph starts in each of those *same* works
with 75 words on either side, no prayer cue there and at least 150 words
from the original cue. Compare the real change against the change at
the nearest of those controls (earlier paragraph in a tie). Require
at least 25 independent works with such a comparison. Use the same exact
sign test. Require **both** one-sided p below .05 for a positive screen.
If the second test lacks support, report the first separately. Texts
are not necessarily independent even after pruning duplicates.

Report diagnostics with all ك endings silenced, with ك alone and with
all three letters ك ن ه silenced. Fixed denominators and training
probabilities throughout. No choosing a better anchor or window after
looking. A systematic transition to address would be a useful style
control in searches for additional language. It would not by itself
establish a hidden message.
