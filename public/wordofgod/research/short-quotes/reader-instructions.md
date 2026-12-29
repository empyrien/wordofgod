# Instructions given to the readers

Both readers were language-model agents (Claude Opus 5.5), started afresh. They saw only the reading sheet and the text below. They were not told the author, the question or what was being counted.

---

You will read 150 items in a file. Each item starts with an id such as P001, then a passage. The text is Arabic, Persian or both. A run of words is marked between ⟦ and ⟧, with text before and after it. ¶ marks a new paragraph, and […] a cut.

In each item a writer is at work, and the marked words may be something he quotes. Answer from the writer’s point of view in this place, and from what stands there. Do not use outside knowledge of who the writer is or how the words are usually explained. Do not open any other file.

For every item give:

- **quoted**: A = quoted from the Báb, under any title (the Point, the Primal Point, the Point of the Bayán, the Most Exalted, the Herald, “My Forerunner”, “the Bayán says”). Q = from the Qur’an or an earlier scripture. T = a tradition, or another named person. U = quoted, but it is not clear from whom. W = not presented as a quotation, the writer’s own flow.
- **explains**: Y if the writer says what the marked words mean or whom or what they concern, beyond only quoting them or adding them to his own sentence. N otherwise.
- **means**: how he gets to that. P = he simply applies the words as they stand. M = he says that a word in them means something other than its ordinary sense. L = he uses letters, a letter’s position, or the number (abjad value) of a word. 0 = he gives no application.
- **about**: whom or what the writer takes the marked words to be about. D = the Manifestation now present or promised, including the writer himself or the one he proclaims. E = people who reject or oppose him. V = believers or seekers. B = the author of the quoted words himself. G = God in Himself. K = scripture, verses, proofs, laws or religion. O = earlier prophets, persons or peoples. X = anything else. N = not shown, or too short to tell.
- **note**: for M and L only, up to 25 words on the step he takes.

Write one JSON object per line, in item order, with the keys id, quoted, explains, means, about, note.
