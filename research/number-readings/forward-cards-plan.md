# Who reads the 24 words?

[Original plan](opening-plan.md) · [Frozen selections](opening/choices.csv) · [Question](forward-cards/prompt.txt) · [Assignment digests](forward-cards/assignment.csv)

The numbers and the unrestricted exact, sum and sum19 outputs are known to the project lead. The leading exact opening copies 11 of 12 instruction words after spelling normalization. This was not used to choose a reading. None of the new reader instances will see that observation, any scores or the source identifiers. The first comparison search has a name-stream reading for exact but the actual search did not. Keep that slot absent from the comparison.

Each of the other 31 chosen openings gets its full 24 words and all three planned comparisons. Two fresh reader instances per string, assigned in packets of three or four unrelated strings with each destination used once at most per packet. Words separated by a blank count as one each. The [rehearsal](rehearsal.md) used the same standard for short invented sentences. The final question in this study also asks about recognizable quotations. Only the responses to each item contribute to its reading. No requests to redo missed items. Code a pair as complete only if both give a full span and their translations identify the same specific relationship. Record spans and gaps for all partial readings. A common topic does not establish agreement.

Run `python3 -B forward_cards.py "$D/raw" NEW_OUTPUT NEW_PRIVATE_PACKET_DIR`. The word forms stay in the local packet. Preserve the membership, order, question and digests publicly. No model is needed for a replay of the word positions.
