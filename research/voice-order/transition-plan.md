# Can paragraph endings locate the onset of an address to God inside one Tablet?

The four-section study on the Báb and the whole-text comparisons in PR 9
are known. I have seen the PR's prayer cues and the catalogue sizes.
This test uses their lists to label *where* a change happens within a
work. It has not been run. A prayer opening is a proxy for voice. It can
also occur inside an existing prayer or a quotation.

Keep the frozen BB00005 final-letter model and score each paragraph by
log P(ending | section 2) minus log P(ending | section 1). Do not fit
anything to the target. Use original BH, non-extract, first PIN per
opening of ten words within each catalogue language. Use the same
header removal as the PR's Arabic study, then its regular paragraph
filter (two words, fifteen letters). Exclude opening prayers. Count
separately Arabic and mixed works. The latter were outside the earlier
two whole-text analyses and can change language too.

* Mark a paragraph if its normalized first words match a PR 9 PRAYER
  prefix, excluding the ambiguous يا من. No inline cues. Keep the first
  marked retained paragraph per text. Require three eligible paragraphs
  before it and three after it. Compare changes at **every** such possible
  center. Do not use the center paragraph's ending in its score.
* The change score is the mean of the three following scores minus that
  of the three preceding scores. No smoothing over other centers. A top
  prediction must be unique to 1e-10. Keep failures, ties and all locations.
* A high score near the end of a Tablet may simply reflect a common
  closing. For the primary test use all exact-length groups with at least
  two Tablets and two distinct cue positions. Shuffle the observed cue
  positions among Tablets of the same language and retained paragraph
  count. This keeps the exact distribution of cue positions, including
  the preference for endings. Statistic is the sum over works of the
  within-work midrank of the observed change score scaled from zero to
  one (higher is better). Report the mean, its shuffled mean, one-sided
  p with add-one correction over 49,999 permutations using seed 20261219
  separately per language and Holm across the two tests. Fewer than
  20 eligible texts in a language stops that inferential comparison.
* Diagnostics only. Compare the fraction in which the cue is the unique
  top-scoring paragraph and the sign of the change. Replace the last
  word with the penultimate, using the corresponding model. Remove
  evidence from ك and then from both ك and ن by giving those letters
  zero contribution. Record the full eligible cohort and the matched subset.
  Compare a change in ending to a change in language cautiously.

The test concerns the locations of ordinary grammatical and literary
changes, with no presumption of an additional text.
