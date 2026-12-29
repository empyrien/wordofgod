# Instructions for the readers

You will read numbered Arabic and Persian passages. Each has a little text BEFORE and AFTER it for context. The typed texts contain spelling errors.

Find every place where one of the four elements, **fire** (نار, آتش), **air** (هواء), **water** (ماء, آب) or **earth** (تراب, خاک, ارض when it stands for the element), is tied by the text itself to

- a **letter** (for example “the letter X is the element Y”, or letters of a word distributed among elements),
- a **word or name** or a part of a phrase (for example “the word X is the element Y”),
- or an **amount** (for example “of Y take so many parts”).

Report only what the text says. Do not fill in an element or a letter that is not stated, and do not use any outside system of letters and elements. Ordinary mentions of fire, water and so on without such a tie are left out. Most passages have nothing. If the text ties several sets, give one entry for each set.

Write a JSON list. One entry for each set:

{"id": "one-12",
 "whole": "the word, name or phrase whose letters or parts are distributed, in Arabic script as written, or null",
 "whole_is_explicit": true or false,
 "ties": [{"element": "fire|air|water|earth", "kind": "letter|word|amount", "item": "the letter as a single character, or the word, as written", "amount": number or null}],
 "quote": "the Arabic or Persian words that say it",
 "note": "one short sentence in English, with any doubt"}

Give the ties in the order of the text. Read every passage yourself from beginning to end. Do not search with a script, do not open any other file, and do not look for the source of the passages.
