# A second round with the grammatical form supplied

The first blind test included a nineteen-word miss. The forecast incorrectly gave every word in that passage a second-person ending. Before opening these additional answers we gave both forecasters more specific grammatical information on fresh targets. The two selector agents saw the answers. The forecasters did not receive them. As in the first round, prior training on related material cannot be ruled out.

The [three new prompts](retry-cues.json) give the evidence for the theme and the grammar. The [thematic predictions](retry-theme.txt) and [control predictions](retry-letters.txt) use the same three ranked guesses and [scoring rule](protocol.md) as before. The control gets the same letters or expressions and grammar but no subject summary. The thematic forecaster made each forecast before receiving the corresponding control.

- R1 is a six-letter passage from a prayer by the Báb. Use the supplied alif, given letter and noun form. The input contains a repeated rāʾ. Score all six first choices, then check whether both occurrences were correctly distinguished, and count top-three matches separately.
- R2 is the Báb’s interpretation of three letters. The reader supplies the definite article and syntax. No initial-letter rule is assumed.
- R3, a separate exploratory example from the Bahá’u’lláh inventory, uses four phrases and their glosses. Paragraph 13 appeared in earlier work on the Hidden Treasure. We have not examined the answer paragraphs. A reported speaker introduces a complication for attribution. Keep this outside the letter comparison.

For R1 only, [a reproducible comparison](usage.py) ranks word forms by the number of paragraphs in other BB records containing them, then in the subset with any one of seven prayer and name markers. Both require the same written prefix and suffix and allow one to three intervening letters. This is a spelling filter, not a full morphological analysis. Exclude any paragraph containing three successive target initials in the filtered series. Order ties by Unicode. Missing predictions count as misses. [Frozen frequency forecasts](usage.json)

The second keys are sealed with SHA-256 `9e2ae5f20cc7bea478a4d0fded82405f2355da0417b0a16aecda9b64972b8ce8` for R1–R2 and `fdea343b83db29d95ac670daf146fe6d51d313b56de6653b73d130e376b6c279` for R3. This is a follow-up motivated by seeing the first results. Keep the two rounds separate.
