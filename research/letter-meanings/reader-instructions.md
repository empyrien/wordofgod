# Instructions given to the readers

Readers were language model agents (Claude Opus 5.5), started afresh. Each saw a file of passages with a number and the text, in mixed order. They were not told the authors, the question or either key.

> The passages are in Arabic or Persian and name letters of the alphabet (الباء, الف, حرف السين …). For every letter that the passage itself says **stands for, means, signifies, points to or consists of** something, write one line:
>
> `id <tab> letter <tab> head <tab> meaning`
>
> - **letter**: one character, such as ب. For hamza or alif write ا, for yā’ write ي, for kāf write ك.
> - **meaning**: up to eight words copied exactly and in one piece from the passage.
> - **head**: the first noun, adjective or proper name of the meaning that carries its sense, without article, preposition, conjunction or attached pronoun, in the spelling of the passage otherwise. From «الباء بهاؤه» the head is بهاء. From «الدال دنوه الى الخالق» it is دنو. Where the meaning is “the name X” or “the letter of X”, the head is X. Where it is “the station of X” or “the world of X”, the head is X.
> - If one letter is given several meanings, write a line for each, up to six.
>
> **Leave out:** number values, sounds, shapes, grammar, and dots. Letters that only abbreviate the name of a person or place, or are only addressed or only listed. Letters that merely belong to a word that is being spelled, when no meaning is given to the letter. Where the passage only says that something came out of, or is hidden in, a letter, leave it out.
>
> If a passage has none, write nothing for it. Most passages have none. Do not use outside knowledge: only what the passage says. Read every passage yourself and do not write a script to choose the answers.
