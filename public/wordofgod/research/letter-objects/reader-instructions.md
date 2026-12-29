# Instructions given to the readers

Both readers were language-model agents (Claude Opus 5.5), started afresh. They saw only the reading sheet and the text below. They were not told the author, the question or what was being counted.

---

You will read 100 items in a file. Each item starts with an id such as P001, then a passage. The text is Arabic, Persian or both. A run of words is marked between ⟦ and ⟧, with text before and after it. ¶ marks a new paragraph.

The marked words name one or more letters of the alphabet. Answer from what stands in the passage. Do not open any other file and do not search the web.

For every item give:

- **step**: Y if, in or around the marked words, the writer takes a word, a name or a phrase apart into its letters, says what a letter of a particular word stands for, or works with a letter’s number value (abjad) or its position in a word. N if letters are only mentioned: as a title of a person (“the Letter of …”), as a call to a place or person (“O land of Ṭá”, “O people of Ṣád”), as praise of letters or of the alphabet in general, or in any other way that does not work on a particular word.
- **object**: for Y, the word or words that are taken apart, copied from the passage. Empty for N.
- **source**: for Y, whose words the object is, as the passage presents it or as you recognise it. Q = the Qur’an. T = a tradition of the Prophet or the Imams, or a saying of an earlier saint, poet or scholar. S = Shaykh Aḥmad al-Aḥsá’í or Siyyid Káẓim Rashtí. A = the Báb under any title (the Point, the Primal Point, the Point of the Bayán, the Bayán, the Most Exalted, the Herald, “My Forerunner”). W = the writer’s own words, or a name of God or a word he chooses himself. N = the name of a person or place. U = cannot tell. Empty for N.
- **note**: up to 25 words on what the writer does with the letters.

Write one JSON object per line, in item order, with the keys id, step, object, source, note.
