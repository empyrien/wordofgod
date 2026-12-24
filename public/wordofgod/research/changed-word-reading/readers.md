# Answers of three model readers to five unlabelled word lists

The lists and their order were written by `score.py` (seed 4662) before any reader saw them. Each reader was a separate
language-model session with no tools, no knowledge of the study and no labels. They are model readers, not people.
List B was the primary sequence (the replacement words in manuscript order), lists A, C and D were shuffles of it, and
list E was the comparison sequence (the Qur'anic words that were replaced, in the same order).

## Reader 1 (Claude Opus)

Ratings (0 = unconnected words, 3 = a connected sentence): A 1, B 1, C 1, D 1, E 1. Most connected: none.

> Lists A–D use the same words in different orders, and E uses a similar religious vocabulary. Each list gives only a
> few short verb-object pairings that happen to sit next to each other, and none forms a sentence or instruction.

Its translation of list B, word by word: your vision / from you / the heavens / so follow him / the mover / by God / one /
they worship / what / by God / the messengers / that / the creation / the beloved / the Criterion / you seek / his
remembrance / the path / the book / originator / forgiveness / with the truth / the remembrance / God / already / is
indeed / he relied / that. Action and object in B: "yes, but only from chance pairings" («فاتبعوه», «يعبدون ما»,
«تبغي ذكره»).

## Reader 2 (Claude Sonnet)

Ratings: A 1, B 1, C 0, D 1, E 1. Most connected: none.

> In every list the words are the same kind of Qur'anic vocabulary, but they are not in grammatical order. I found only
> isolated verb-and-object pairs (A «يعبدون الله», D «اتكل بالله», E «فاتبعوني») that look accidental. No list has a
> connected clause or instruction.

Action and object in B: "no. «فاتبعوه» (so follow him) is a lone imperative followed by «المحرك», and the two don't make
a statement."

## Reader 3 (Claude Fable)

Ratings: A 1, B 1, C 1, D 2, E 2. Most connected: E (the comparison list), narrowly ahead of D (a shuffle).

> E is the only list with a stretch that parses as a complete sentence — its first four words, «رءياك من السماء
> فاتبعوني» ("your vision from the heaven, so follow me") — but the other 24 words fall apart like the rest, so its lead
> over D («الذكر بالحق فاتبعوه») is narrow. A–D are the same 28 words in four orders, and the "follow him" found in each
> comes from the single word «فاتبعوه», not from the ordering.

Action and object in B: "yes — weakly: «فاتبعوه المحرك», 'so follow him, the mover' … and «تبغي ذكره», 'you seek his
remembrance'."

## Outcome

No reader chose the primary sequence. The condition fixed in the protocol (at least two readers choosing it and naming
the same action and object) was not met.
