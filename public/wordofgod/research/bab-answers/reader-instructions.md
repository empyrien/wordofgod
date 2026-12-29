# Instructions for the readers

You will read Arabic and Persian passages from nineteenth-century religious texts. In many of them the writer reports that somebody asked about certain words, and then gives the answer. Use only the passage itself. Do not use the web, other files or any script that searches texts. Read every passage yourself; do not classify by keyword.

The input has an `id`, the words `before` the word for asking, and the words `after` it (starting with that word). The spelling has been simplified and the punctuation removed.

For each passage write one JSON object on a line:

- `id`
- `case`: true only if (1) the passage reports a question about particular words (a sentence, phrase, word, letters or a title from a text or saying), (2) the words asked about are quoted in the passage, and (3) the passage itself says what they mean, who or what is meant, or how they are to be applied. Otherwise false.
- `why_not`: for false, one of `title-only` (the question is about a whole chapter, prayer, tradition or sermon that is named but none of its words are quoted as asked about), `no-words` (a question about a subject, not about words), `not-quoted`, `no-answer` (the words are quoted but the answer is withheld, refused, or not in the passage), `not-a-question`. For true, null. If `title-only` and the passage goes on to explain the words of that text, still fill in `how`, and give the first words explained as `sentence` and their meaning as `explanation` and `key`.
- `sentence`: the words asked about, copied exactly from the passage, without “to the end of the verse”. If several sentences are asked about, take the first that is answered.
- `puzzle`: the one word or short phrase of the sentence that the question is about, if the passage shows which. Otherwise null.
- `explanation`: the part of the answer that gives the meaning, copied exactly, at most 60 words.
- `key`: the shortest phrase of the explanation, one to four words copied exactly, that states what the words mean. It should not repeat the sentence’s own words if another phrase will do.
- `how`: how the answer works, one of `person` (names who is meant), `place`, `event` (a happening or a time), `teaching` (a spiritual or doctrinal meaning), `practice` (how a law or instruction is carried out), `wording` (grammar, a copying error, the correct text), `letters` (the meaning is got from letters, from numbers, or from the order of letters or words), `other`.
- `note`: at most 12 English words on what is said.

Write all passages, in order, one line each, as valid JSON in UTF-8.
