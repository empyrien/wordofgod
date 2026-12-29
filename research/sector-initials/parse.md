# Parse notes for initial.tsv

Source: `line.tsv`, pin BB00381, paragraph 5. Tokens are the TAB-separated fields after the pin and paragraph, numbered from 1. There are 91. Tokens are cited here by index only, so the source is not repeated.

## Conventions

- **conjunction**: `waw` or `fa` in Latin letters. All the conjunctions here are detached, so printing the Arabic letter would have repeated the token itself.
- **article**: 1 if the token begins with the definite article once any attached conjunction is set aside, otherwise 0. A detached conjunction is its own token and gets 0; the article is marked on the word that carries it.
- Prepositions are not stripped. The two tokens in which a preposition is fused with the divine name (1, 89) get 0, as instructed.

### The other reading of "article"

The instruction could also mean: mark the article only where it directly follows a conjunction. I took the broader sense because the instruction says "after such a conjunction or not". The narrower result can be recovered without reparsing:

| Conjunction token | Article-bearing token after it |
|---|---|
| 5 | 6 |
| 9 | 10 |
| 11 | 12 |
| 13 | 14 |
| 20 | 21 |
| 28 | 29 |
| 64 | 65 |
| 69 | 70 |

The other six conjunctions (22, 34, 47, 55, 59, 66) are followed by a word without the article. If the article had to be in the same token as the conjunction, every value would be 0.

## Totals

- waw: 14 (5, 9, 11, 13, 20, 22, 28, 34, 47, 55, 59, 64, 66, 69)
- fa: 0
- article: 26 (4, 6, 8, 10, 12, 14, 19, 21, 27, 29, 43, 54, 58, 63, 65, 68, 70, 75, 76, 77, 80, 83, 85, 88, 90, 91)

## Ambiguous or easily misread cases

**Function of waw (47, 55, 59).** None of these changes the coding, since each is a separate particle and not part of a word.

- 47 opens a clause with an imperfect verb after a clause with a perfect verb. It may coordinate the two or begin a new statement.
- 55 comes before an independent pronoun and an imperfect verb. It may coordinate with the preceding negated clause or introduce a circumstantial clause ("while he ..."). If only strict coordination counts as a true conjunction, this is the row most open to challenge.
- 59 opens a clause with a fronted prepositional predicate. It may coordinate or begin a new statement.

**Other waws.** 5, 9, 11, 13, 20, 28, 64 and 69 join nouns. 22 joins two verbal clauses, 34 joins two negated clauses, and 66 most naturally joins the noun phrase beginning at 67 to the one beginning at 62.

**Initial fa (41, 60, 81, 86).** In each case the letter belongs to a preposition that governs the following word. Removing it would leave no word that fits the syntax.

**Initial alif-lam that is not the article (72, 73).** In 72 the lam is a root consonant of an indefinite noun after the negative at 71. 73 is the exceptive particle. Both are written with a hamza below the alif, but so are several article-bearing words after their article, so the decision rests on grammar and not on that mark.

**Fused prepositions (18, 26, 31, 36, 44, 50, 84).** None contains an article. 31, 36 and 44 are made definite by a pronoun suffix, 18 and 26 by a following genitive. 50 is indefinite, and 84 is a preposition with a clause-introducing particle.

**Unresolved points that do not affect either column.**

- 46 is spelled without a long vowel that the expected perfect verb would have. It is left as it stands, with no emendation.
- 85 is unvocalised and could be read as an abstract noun or as a title. It carries the article either way.

## Evidence and analogy

The coding rests only on the written forms and syntax of this one line. As an analogy, tokens 52-58 resemble Qur'an 6:103. I note that from memory, have not checked it against a text, and did not use it to decide any value.

## Checks

Pattern searches on `line.tsv` found one record with exactly 91 non-empty tokens, 14 detached waws, no token with a waw attached at its start, four tokens beginning with fa, and 28 beginning with alif-lam (the 26 marked plus 72 and 73). No zero-width characters, direction marks, elongation strokes or non-breaking spaces were found. No code was run. This is a single reading with no second parser.
