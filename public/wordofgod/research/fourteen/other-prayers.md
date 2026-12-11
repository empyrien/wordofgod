# Predict a missing invocation outside the Long Healing Prayer

This follow-up was specified after the Long Healing Prayer benchmark. The Báb’s seven values plus the common ending picked out ديموم correctly in one line and wrongly in the next. We also saw the two words ديموم قيوم in three BB paragraphs, the reverse of the prayer’s first two names. Test both ideas on a separate sample of the BH collection. Prior projects have searched this collection. No new targets have been inspected for this rule.

Within original paragraphs outside BH00870 take every consecutive **يا X يا Y يا Z** or **بك يا X بك يا Y بك يا Z** with single normalized words in the slots, including overlapping triples. Skip slots equal to يا or بك. Exclude triples seen in the Long Healing Prayer benchmark. Count each distinct ordered triple once, retaining all locations. These patterns can also match non-invocations. Do not remove such hits after reading them. Use the same BB vocabulary and the same common suffix of zero to two letters as in the [rhyme benchmark](rhyme-plan.md).

Using only X and Z as inputs, record all four candidate sets below. Count a prediction only if the set has size one. Compare to the withheld Y even if Y is absent from the BB vocabulary. Give wrong unique answers and abstentions. Supply no missing abjad values.

1. Shared ending alone.
2. Shared ending and the seven values 10, 11, 100, 101, 110, 111, 1000.
3. Shared ending and a direct BB precedent for Y X or Z Y (a reversed adjacent pair).
4. Shared ending and a direct BB precedent for X Y or Y Z (a forward adjacent pair).

For 3 and 4 require literal adjacency in at least one normalized BB paragraph without any invocation formula between the words. Report overlap between rules 2 and 3 as a diagnostic only. Do not select a rule from its best individual example. These are exact spelling benchmarks, with no assertion of independent observations or encryption.
