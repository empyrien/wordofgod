# Does the order of the long jumps matter once neighboring words stay together?

## What was known before fixing these comparisons

The [Library screen](library-review/summary.csv) gave 13 clear twelve-word fragments among 616 original selections and one among 616 shuffles. We saw the counts, eight of the first rows in [the revisit list](library-review/revisit.csv) including the first clear gloss, the Moses judgments, the original paragraph and some other cases from earlier work. We know that five of the thirteen and 23 of the 71 uncertain outputs can continue to eighteen words. We have not inspected the remaining openings or the five continuations in this check. This is an exploratory follow-up with fresh readers on familiar texts. It cannot make this a first encounter with the material.

The original order keeps four intact pairs and follows the author’s forward sequence. Unrestricted word shuffles usually lose those advantages. Test both with **the same four adjacent pairs of positions in the output** and every selection moving forward. Keep the same number and sizes of jumps. All competing selections begin at word 30, end at 293, and can take exactly the same six further words if there is enough room. This makes the next step especially revealing.

| Order | Advances | First twelve positions |
|---|---|---|
| Inscription | 30 30 5 1 30 1 100 4 60 1 30 1 | 30 60 65 66 96 97 197 201 261 262 292 293 |
| Same halves | 30 30 30 1 5 1 100 30 4 1 60 1 | 30 60 90 91 96 97 197 227 231 232 292 293 |
| Different halves | 30 4 30 1 30 1 60 100 30 1 5 1 | 30 34 64 65 95 96 156 256 286 287 292 293 |

The first comparison keeps the first, last and both edges of the jump from 97 to 197. Move the small 5 to the final free position in the first half. Rotate 4, 60, 30 to 30, 4, 60 in the other half. The second comparison changes every landing that can change. Among the 162 distinct lists that agree only at slots 1, 11 and 12, take the minimum SHA-256 of UTF-8 `preserve-v1/` plus the positions joined by one space. These are two particular competing orders. We do not estimate the probability across arbitrary procedures.

## Masked assessment

1. Give all 616 original and both matched selections to **three new reader sessions** in different mixtures, only one version per paragraph per reader. Use the previous [instructions](library-instructions.txt) with the item count changed. A fresh assessment of the original limits reader drift relative to the comparisons. One system provides all three sessions. Do not reuse its earlier judgments for the main comparisons.
2. Check **all 246** eligible paragraphs with eighteen words, even if their first twelve were marked broken. Add positions 363, 393, 403, 409, 410 and 418 without changing any choice, skipping the second rendering of the inscription. Read the entire result and the internal join after word twelve using three further masked sessions. Require all eighteen words to work, with a literal account of how the two parts connect. Keep uncertain results separate. Recheck every potential full reading, the five prior clear openings and any strong near miss against the words themselves. Inspect the context and the next steps. No restarts.
3. Both sets also include forty genuine excerpts and forty word shuffles per session as checks. Use separate paragraphs 97–292 words long outside the four exposed sections. Within each study never give two items from the same paragraph to a reader. Record generator, reader instructions and digests before sending. Freeze judgments before revealing assignments. Keep missing responses explicit.
4. Compare the number judged clear across twelve words to **each** alternate at the same anchors, and do the same for eighteen words. Show paired counts, broken and uncertain as well as clear, and reader-specific results. Also compare the first six as a descriptive check. Report how many original items are marked clear twice and whether any shared interpretation extends. A small excess over a word shuffle by itself does not separate an order effect from preserving neighbors. The shorter result cannot substitute for a coherent continuation. A marked case is a prompt for literal review, never a conclusion about the text's origin.
