# Can two independent rules spell out a continuous thought?

16 December 2026 · Protocol before extraction · [Reading standard](../../READING.md)

The [five titles](four-ranks.md) suggest studying where repeated text changes. The [six-word clauses](tha.md) raise the possibility of a numerical cue. Neither specifies this algorithm. Here we make one testable choice. Take the places where a repeated opening branches into different words. Independently track a running abjad sum, with 19 as the cycle length (compare the [two 19-letter strings](circle_text.py)). Read a word only if both mark its exact position. This is a new extraction on heavily explored material. The text is shared by the rules. Statistical independence cannot be assumed.

## Freeze the two maps

Use [pinned PI transcriptions](intact-reproduce.md), every BH main representative in the existing family table, including singletons. Use stage.py words after circle_text.conjunctions joins a separate waw. Keep original order, reset on every numbered paragraph. Exclude an entire paragraph if any token has no complete value under the [existing alphabet](../equal-names/partners.py). Never bridge missing numbers.

* Structure sees word identities only. Mark each word whose immediately previous word occurs in this paragraph with at least two distinct successors. Include every such successor, even the first and any repeats. Do not mark a word just for being the last in a paragraph. Count the stricter two-word predecessor as a descriptive check only.
* Arithmetic sees values only. Mark every word at whose **end** the sum from word one, including the word itself, is divisible by 19. No offset, wrap, start search or carry.
* Toy tokens A B A C with values 7, 12, 7, 4 mark positions 2 and 4 by structure, only 2 by arithmetic. Read B. Do not resolve a miss by choosing another occurrence.

Primary comparison across all eligible BH paragraphs, including those without a continuation, is the sum of observed overlaps minus the paragraph-specific expectation (number marked by each rule multiplied together and divided by paragraph length). Compare the same statistic with 999 random permutations of the 28 base letter values using NumPy default_rng(3611907), retaining equivalence classes, all words and repeated formulas. Use the upper tail including ties, with the observed trial included, at 0.05. Report all 18 other remainders as a further specificity check. This test only compares keys. It cannot establish a cipher. Before freezing, paragraph sizes, branching counts and approximate capacity under independent 1/19 sampling were inspected without extracting words.

## Reserve the next paragraph

Require four or more joint marks on **both** sides of a numbered paragraph boundary in the same work. Use the last four before and the first four after, with no intervening marked word skipped. Retain all marks in the ledger. For reading, both source paragraphs must receive the same ar or fa tag from the existing fragments/sample.py screen. This tag and capacity are the only information permitted from the continuation before selection. Mixed or unclassified pairs remain in the ledger. No requirement for any particular sentence, vocabulary or theme.

For each remainder separately order openings by sum of three adjacent Pairs.weight values from fragments/learn.py on the four words. Train on distinct, joined BB and AB paragraphs of at least 12 tokens tagged in the corresponding language. Break ties by PIN then paragraph ascending. Freeze the top four Arabic and three Persian openings, one per family per remainder, Arabic first. Take all if fewer. Only then read the next four. As a secondary diagnostic, compare mean score over the four new joins, including the boundary, for the 19 sets. Remainder 1 is the fixed full-search alternative for masked readers. A lower-scoring remainder can never substitute for zero.

## Read without the key

Mix each selected eight-word string for 0 and 1 with a permutation of its own words (positions 3 1 4 2 7 5 8 6), and for each zero case also include the first eight consecutive words of the opening paragraph as a sensitivity check. Show at most one order of the same case to a given reader. Split orders across two packets by hash and shuffle the rows. Use two fresh AI readings per packet. Record an inclusive uninterrupted connected span and literal meaning, with lists, formulae and broken joins kept distinct. Count a possible continuation only if both independently support a common span of at least six words including at least three on each side, agree on the grammatical connection across 4–5 and on the thought, without supplying missing content. Report short recoveries separately. Check any near hit against the source, parallels and available variants. A meaningful list or a familiar phrase alone does not pass.

Review the protocol if fewer than half the genuine controls pass. Require at least two distinct zero-key families with a continued thought and a higher pass fraction than both the shuffled zero and remainder-1 readings before calling the method promising. Check for ordinary contiguous or borrowed text before any claim of novelty. No inference about intent or religious authority.
