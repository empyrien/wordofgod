# Finding fragments in reading order

This plan fixes the tests before inspecting the concealed key or computing validation scores. A separate agent has made a positive control. The two SHA-256 commitments are

- challenge.json `44da4665fc22b324477d659deaf65d4ddb7c6589262c026907f03df063324bf4`
- key.json `108bca2351a9d63346ca50e01e95491e8220153551c3291250788dcf2da409a7`

## Question

Can one short repeating sequence of positions in a text pick out locally plausible fragments of a longer utterance, even if no one knows the sentence? Scoring ignores both ends of each fragment. English, thematic interpretation, AI references and the desire to find any particular message play no role.

## Fixed search

Use the pinned Partial Inventory, the exclusions and language screens in sample.py. Separate inventory identifiers by deterministic hash into training (0), discovery (1) and validation (2). This is a new split for the present question. Previous studies may have used some of these sources. A different identifier need not mean an independent text.

- Estimate ordered word-pair frequencies on distinct normalized paragraphs of at least 12 tokens in training only. Fit separate Arabic and Persian models. No sentence lookup. For pair x,y use log base 2 of (cxy N + 20 cy) / ((cx + 20) cy) with left count cx, right count cy and total transitions N. Set the weight to zero if either marginal is below five. Clip to ±6 and round to millionths.
- Each 95-word window has five successive blocks of 19. Choose one position per block in the order printed. Consecutive selections must be at least ten positions apart, including across repetitions. No inserting, rearranging, stemming or completing words. Work on the inventory's normalized text.
- Fit one tuple per language by maximizing the sum of the four within-fragment weights over the first five windows of every discovery record. Resolve ties by the lexicographically smallest tuple. Freeze both original and planted predictions before unsealing the key. Offsets in forecast.json are zero-based within blocks.
- The block size, fragment length, separation and anchoring at the first word are experimental choices. This tests one family of possible rules. The selection task assumes the family in advance.

## Validation

For each language separately, compare the frozen rule on originals at the initial position to 9,999 draws using seed 49991 (fresh generator per language, in inventory order). Shift the start uniformly by 0 to 94 words independently for each whole record. Retain the exact same offsets, intervals and five windows. The statistic is the mean weight per transition, with 20 transitions per record. The upper-tail Monte Carlo p-value is (1 + count at least observed) / 10,000. Require p below 0.025 for either of the two primary tests. The comparison assumes exchangeable starting phases. Ordinary openings or other editorial regularities could break this assumption. A preference over shifted starts would need independent confirmation.

As a positive control, measure exact recovery of the other agent's two secret tuples and of its inserted five-word fragments on validation records. Report the same shift diagnostic on the altered copies. They contain real fragments from other records planted by design.

## How much does free choice buy?

For the first 95 words per validation record, also fit a separate best tuple per record. Compare with the same search after shuffling words independently within each of the five blocks (seed 995, fresh per language, inventory order). Report wins, ties and losses and the highest-scoring example in each language for the frozen rule, the flexible search and the shuffled flexible search on this first window. Break example ties by identifier. These are illustrations only. A score measures familiarity of adjacent pairs. It cannot establish grammaticality, meaning, authorship or intent.
