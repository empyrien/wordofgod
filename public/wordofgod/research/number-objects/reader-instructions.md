# Instructions given to the readers

The readers were language-model agents (Claude Opus 5.5), started afresh. They saw only their reading sheet and the text below. They were not told the author, the question or what was being counted.

---

You will read the items in one file. Each item starts with an id such as N001, then a passage. The text is Arabic, Persian or both. A run of words is marked between ⟦ and ⟧, with text before and after it. ¶ marks a new paragraph.

The marked words contain a word for “number” (عدد and its forms) or for the abjad reckoning. Answer from what stands in the passage. Do not open any other file and do not search the web.

For every item give:

- **step**: Y if, in or around the marked words, the writer works with the number value (abjad) of a particular word, name or phrase, or says that a word or name equals a number, or equals another word by its number. N if the word for number is used in any other way: a count of things or people, “as many as”, a number of days, years or chapters, a number in general, or a number that is not the value of a particular word.
- **object**: for Y, the word or words whose number value is taken, copied from the passage. Empty for N.
- **number**: for Y, the number the passage states or implies for the object, in digits, if any. Empty otherwise.
- **source**: for Y, whose words the object is, as the passage presents it or as you recognise it. Q = the Qur’an. T = a tradition of the Prophet or the Imams, or a saying of an earlier saint, poet or scholar. S = Shaykh Aḥmad al-Aḥsá’í or Siyyid Káẓim Rashtí. A = the Báb under any title (the Point, the Primal Point, the Point of the Bayán, the Bayán, the Most Exalted, the Herald, “My Forerunner”). W = the writer’s own words, or a name of God or a word he chooses himself. N = the name of a person or place. U = cannot tell. Empty for N.
- **note**: up to 25 words on what the writer does with the number.

Write one JSON object per line, in item order, with the keys id, step, object, number, source, note.
