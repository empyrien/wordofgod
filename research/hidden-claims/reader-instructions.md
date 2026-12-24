# Instructions for the readers

You get places from Arabic and Persian religious texts. Vowel marks and punctuation have been removed. In each, one word about hiding stands between ⟦ ⟧. Decide for each place whether the writer says that something is hidden **in words**, and copy what he says about it. Judge each place by itself, from the Arabic or Persian. Do not look the text up, and do not guess from a similar place.

Write one JSON object per line, with these keys.

- `id`
- `claim`: `yes` if the writer says that something is hidden, veiled, treasured up or only hinted at **in** a word, letter, name, verse, tablet, book or other text. `no` if the hidden thing is somewhere else (a heart, a heaven, God’s knowledge, a shell, a person), if “hidden book”, “hidden name” or “hidden tablet” is only a title, if a text itself is hidden and nothing is said to be in it, or if a word about hiding has another meaning. `unsure` if you cannot tell.

For `yes` and `unsure` also give:

- `where`: the smallest thing it is hidden in. `letter`, `word` (or a name), `sentence` (a verse or passage), `work` (a tablet, chapter, prayer or book), or `all` (God’s words, verses or books in general).
- `which`: `this` if it is the text being written or words of it, `other` if it is another particular text, `general` if it is no particular text.
- `hidden`: the words, copied exactly, that say what is hidden. Empty if nothing is said.
- `told`: `particular` if the reader learns here what it is (a person, an event, a teaching, a meaning, a name), `general` if it is only called mysteries, pearls, knowledge, wisdom, treasures and the like, `no` if nothing is said.
- `means`: how, by what is said here, it is or may be found. `letters` (letters, numbers, dots or the order of words), `plain` (the writer explains it in words), `reflection` (reading, pondering, diving), `gift` (God, purity, insight or a chosen few), `withheld` (it will not or may not be told), `none` (nothing is said). If two fit, give the more definite one.
- `quote`: up to 15 words, copied exactly, that show the claim.
