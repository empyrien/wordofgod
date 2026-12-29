# Instructions given to the readers

Readers were language model agents (Claude Opus 5.5), started afresh. Each saw a file of passages with a number and the text, in mixed order. They were not told the authors, the question or the ranks.

> The passages are in Arabic or Persian and name letters of the alphabet. Write one JSON object per line for each word, name or group of letters that a passage explains **letter by letter**, so that at least two of its letters are each said to stand for, signify, point to or belong to a person, an office, a group of people, a divine quality or anything else:
>
> `{"id": "...", "word": "...", "letters": [["ل", "ولاية"], ["م", "نبوة"]], "quote": "..."}`
>
> - **word**: the word or letter group being explained, as written in the passage. If the passage does not say which word the letters come from, put "?".
> - **letters**: the letters **in the order in which they stand in that word**. If the word is "?", use the order in which the passage names them. For each, one character and its first meaning: the noun or name that carries the sense, without article or pronoun. If the passage says that the letter stands for a person by way of a description, give the description in up to five words copied from the passage.
> - Leave out letters that the passage does not explain. Leave out meanings that are only number values, sounds, shapes or grammar.
> - **quote**: up to twelve words copied from the passage where the explanation begins.
>
> Separately, for each passage that itself **draws a meaning from the place or order of a letter in a word** (that it comes first, last, before or after another letter, was put forward or put back), write:
>
> `{"id": "...", "place": "what the passage says about the place, in English, at most 30 words", "quote": "up to twelve words copied"}`
>
> A passage that only says that a letter begins or ends somebody's name, or only lists letters in turn, does not draw a meaning from the place.
>
> Most passages have neither. Write nothing for those. Do not use outside knowledge: only what the passage says. Read every passage yourself and do not write a script to choose the answers.
