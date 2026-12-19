# Could a reader restore all four sections from their endings alone?

Follow-up to [PR 9](https://github.com/empyrien/wordofgod/pull/9).
I know the published summaries including the dominant letters, 106/168,
56/56 for nūn in the first position, and shared hāʾ in positions 3 and 4
in the training work. I have inspected the segmentation code and rerun
the submitted measurements. No model has been fitted or tried here yet.
This is a new comparison on known material, not a blind discovery sample.

**Prediction.** Train only on the first four sections of each of the
twelve complete days of the Báb's Book of Five Modes, BB00005. Use the
submitted section and paragraph definitions for both works. Without
headings, openings, word identities or paragraph numbers, restore the
order in the Book of Names, BB00003. Primary set is all 56 gates with
four numbered sections and ≥3 usable endings per section. Also report
the disjoint set with ≥1 per section that misses the ≥3 threshold.
No tuning, exclusions for bad guesses or changing the spelling.

For each position pool one final letter per eligible paragraph in the
training book. Use add-one smoothing over the union of observed training
letters plus one unknown category. Score a section for each position
by **mean** log probability and sum across the four sections. Test
all 24 assignments. A hit requires a unique best assignment that gets
all four sections right. Count ties within 1e-10 as misses. Also force
the harder choice between sections 3 and 4 in isolation with the same
score. This removes any help from easily distinguished verses or prayers.

Use an exact one-sided randomization test for each outcome, adjusting for
two with Holm. Relabel the four positions as a block for each numbered
váḥid, keeping its gates together, by all 24 permutations (two for the
last pair), with independent draws across váḥids. Count ties as misses
under every labeling. Also give the per-gate chance expectations.
Report results by group. Signals in these texts do not warrant generalizing
to independent authors or editions.

Diagnostics only, on the same gates and with the same estimator retrained
for each feature. Use the final two letters, the last letter of the
penultimate word, and only the first three usable paragraphs of each
of the four sections in both books (the latter on the 56 only). Compare
the previously reported single-letter rule ن ك ه ه with full assignment
and show what information is lost if positions 3 and 4 share a target.
Save source coordinates, scores and competing orders. This study recovers
literary structure, not an additional sentence.
