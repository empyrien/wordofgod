# Task: detached letters or an ordinary word?

Some suras of the Qur'an open with a group of detached letters, such as «الم», «كهيعص» or «طس», that is recited letter by letter and is not a word. Some later Arabic and Persian works open sections the same way, also with groups that the Qur'an does not have.

The list gives every distinct word that stands directly after the invocation «بسم الله الرحمن الرحيم» in a collection of typed texts. Each row has the word as typed, the words that follow it in one or two places (separated by //) and the number of places. Some words may be typed without vowels, and some may be misspelled.

For each row decide from the form of the word and from what follows:

- `letters`: a group of detached letters
- `word`: an ordinary word, name, particle or verb form, including a misspelled one
- `unsure`: you cannot tell

Judge every row. Do not look at any other file and do not use the web. Write one JSON file to the path you were given: `{"reader": "label", "answers": {"w001": "word", ...}}`, with every id once. You may add `"notes": {"w001": "..."}` for difficult rows. Reply with one line when done.
