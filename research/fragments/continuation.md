# Can the same reading continue within one work?

The first experiment found no advantage for a single rule shared across a language. This follow-up lets each work have a different rule. Its opening has been used in the first experiment. Positions 571 to 1,140 are reserved for this follow-up within the present study. The trials share texts, so this is a second question, with no claim of an independent replication.

## Before reading the continuation

Keep records from validation in the [first experiment](protocol.md) with at least 1,140 normalized words and the same language classification on words 571 to 1,140 as on the opening 570. Use the same training split, score, search space and tie-break. Infer the best tuple from words 1 to 475 separately for every record. Skip one 95-word cycle, keeping all previously scored positions out of the continuation. Write the predictions before scoring the continuations or looking at the second key.

A separate agent generated another artificial control. This time it drew a separate tuple for each record and inserted a **single run of 60 consecutive words** from inside a paragraph in a different source record, using the same five offsets twelve times. The training program gets only the first five cycles for fitting each tuple. Count exactly recovered keys, exactly recovered five-word fragments, 25-word continuations, and individual words in the continuation. Count all predictions, including ties resolved by the fixed rule.

- challenge.json `03db8e06024c4f2deb744e21f7219083e71480f3a286e247c08ed6392842b6cd`
- key.json `5e2cfd4a2fdf9511efd4f4d9c8d3d5d9f97d368958629b9f6f2f4df1a3e6f777`

## Scoring

Start at word 571. Read five more cycles (25 words) without modifying the tuple. Score **all 24 joins**, including the four that connect fragments. Compare the mean per join to 9,999 random shifts, uniform from 0 through 94, one per record per draw in inventory order. Reset the random generator to seed 79043 per language and condition. Use (1 + count at least observed) / 10,000. Test the unaltered Arabic and Persian samples with a one-sided threshold of .025 per language. Also report whether a result passes .0125 across the four unaltered-text comparisons in both studies.

Report the four between-fragment joins descriptively. As a separate diagnostic, report how often each word position within the five-word pattern is recovered on planted records. This test assumes uninterrupted repetition and stable word boundaries. A change of key, a rare passage or a different unit of counting would require its own test.
