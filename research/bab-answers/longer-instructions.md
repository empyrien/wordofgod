# Instructions for the second reading

You will read extracts from Arabic and Persian religious texts of the nineteenth century, by more than one writer. In each, somebody asked about a sentence and the writer answers. Use only the extract. Do not use the web or other files. Read every extract yourself; do not classify by keyword.

Each item has an `id`, the `sentence` asked about and the `text`. The text is cut: `[…]` marks words left out. Spelling has been simplified and punctuation removed.

Question: does the writer read the **letters** of the words asked about, to get a meaning from them? The words asked about are the sentence, or the verse, chapter or saying that it belongs to. Reading the letters means that he uses their names, their number value, their shape, their order, or how many there are.

It is **not** such a reading if he only

- uses “letter” or “point” for a person or a rank,
- reads the letters of some other word that he brings in himself,
- gives an ordinary number, date or sum, or discusses grammar or vowels.

For each item write one JSON object on a line:

- `id`
- `reads`: true or false
- `word`: the word whose letters he reads, copied from the text, or null
- `rule`: at most 15 English words on what he does with the letters, or null
- `quote`: the words that show it, copied exactly, at most 30 words, or null
- `sure`: true or false

Write all items, in order, as valid JSON in UTF-8.
