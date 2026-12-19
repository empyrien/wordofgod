# Does the last pair separate without the supplied break?

The all-word final-letter comparison got 56 of 56 third vs fourth
choices on the longer gates, versus 42 with the paragraph ends. The
first sixty words got 52. In the training text ه is more common in block
three and ن and ك more common in block four. Both paragraph-ending modes
favored ه. The following have not been scored. All material has been
used before, including the shorter set with other features.

## Shorter set and explanation

* Apply the all-word model unchanged on the other 56 gates, those
  with at least one usable paragraph per section and fewer than three
  in at least one. One primary outcome, strict 3 vs 4. Use the same
  exact relabeling grouped by váḥid, .05. Include the full assignment
  and 1 vs 2 descriptively.
* Report the same last pair in the two disjoint samples after omitting
  the first and last 30 words of each section in **both** books, dropping
  empty pairs. Separately exclude all ending evidence except ه ن ك,
  then remove those three. Use the unaltered training frequencies and
  zero contribution for silenced letters. Compare simple proportion
  of ه (more in 3), ن (more in 4), ك (more in 4) and the joint score
  ه minus ن and ك (higher in 3). Report the strongest aggregate
  letter and word contributions. Look for recurring formulae. As
  an additional check remove the *100 most frequent exact normalized
  words in the training four sections pooled* from both works, breaking
  frequency ties by Unicode order. Refit. Do not choose which words.
* Report common ordered strings at starts and ends. To protect against a
  formula repeated across the two books, delete all tokens inside a
  shared contiguous five-word expression (contained in one section of
  each book), refit and compare again. Any shared word sequence is
  determined without the section labels. No finding of authorial design
  from a successful classifier alone.

## No heading or paragraph information

Using the original all-word log probabilities and **all** 112 gates
pool each adjacent pair of sections (1/2, 2/3 and 3/4) in its real
order. No rubrics, no restart, no length input. Choose the maximum
sum of the two log likelihoods over *every word break*, requiring at
least one word on each side. Ties within 1e−10 are misses. Report
exact, within 10 and 30 words, and median absolute error. Compare a cut
at half the length and a cut at the median training share of the first
of the two sections (floor to words in both). Count how often a tie
occurred. Do not optimize a tolerance. Report distances to the supplied
word break, even for an obvious formula in another position.

This procedure can measure an existing switch. It makes no attempt to
select extra text or alter a manuscript.
