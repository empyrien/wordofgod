# Instructions for the readers

You get places from Arabic and Persian religious texts. Vowel marks and punctuation have been removed. In each, one word stands between ⟦ ⟧. Decide for each place whether the writer tells or invites somebody to do something with **letters or numbers**, and copy what he says about it. Judge each place by itself, from the Arabic or Persian. Do not look the text up. Use no other file. Do not judge by a script: read each place.

Write one JSON object per line, with these keys.

- `id`
- `instruction`: `yes` if the reader or somebody else is told, invited or shown by a conditional (“if you take … you get”) to carry out a step with the letters, dots or number values of a word, name or text: to take, count, add, drop, multiply, change, reorder or join them. `writer` if the writer only says that he himself or God has done such a step. `no` otherwise: for example “look at the point of the Bayán” as praise, “first” in “the first letter” as a title of a person, writing a copy or a talisman without any step on letters, or an ordinary count of people, days or prayers. `unsure` if you cannot tell.

For `yes`, `writer` and `unsure` also give:

- `source`: what the letters or numbers are taken from. `word` (one name, word or short phrase that he names), `passage` (a verse, chapter, prayer or text, or every word or line of one), `alphabet` (the letters or numbers as such), `person` (the name of the user or of someone not named), or `none`.
- `source_words`: the words, copied exactly, that name it. Empty if none.
- `steps`: the steps in order, in short English.
- `result`: `stated` if the outcome is given here, `hinted`, or `open` if it is left to the reader.
- `result_words`: the words, copied exactly, that give it. Empty if none.
- `reach`: `general` if he says or clearly implies that the step works on other words or texts too, `single` if it is only for this one.
- `purpose`: `meaning` (to show what a word or text means), `name` (to find or prove a name or person), `date`, `talisman` (for protection, healing or a wish), `law` (shares, sums of money, times), or `other`.
- `quote`: up to 15 words, copied exactly, that show the instruction.
