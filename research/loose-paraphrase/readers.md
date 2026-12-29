# Answers of two model readers to five unlabelled word lists

`score.py` wrote the lists and their order (seed 4662) before either reader saw them ([`reader-lists.txt`](reader-lists.txt)). Each reader was a separate Claude Opus 5.5 subagent. It was told to use no tools, and it was not told about the study or given any labels. They are model readers, not people. The second reader was asked to read the lists in reverse order.

The key ([`reader-key.json`](reader-key.json)): list E is the primary sequence, the changed words in manuscript order. Lists A, B and C are shuffles of whole places. List D is the comparison sequence, the Qur’ánic words that were replaced, in the same order.

## Reader 1

Ratings: A 1, B 1, C 1, D 1, E 1. Most connected: none.

Its summary: lists A, B, C and E have the same words in different orders. In each, only short fixed phrases hold together, such as «شهيدا انه الحق», «قد انزل الله هذا باحرف» and «فاتوا بشهدايكم». None builds a sentence. List A has a few more runs that read together, but not enough to stand out. List D is a different set of words, scattered phrases that sound like the Qur’án with no connection between them.

On an action and its object: «فاتوا بشهدايكم» (“so bring your witnesses”) is a command with an object. It stands in A, B, C and E. D has «وادعوا شهداءكم» (“and call your witnesses”).

## Reader 2

Ratings: A 2, B 1, C 1, D 1, E 1. Most connected: A (a shuffle), “only by a small margin”.

Its summary: E has short connected phrases in an order that seems random, and they do not join across their boundaries. In A a few joins read naturally, such as «الم تعلموا بابا المومنين» and «اربابا لانفسهم فاتوا بشهدايكم», but “these are still only patches, not a passage.”

On an action and its object: the same «فاتوا بشهدايكم» in A, B, C and E, and «وادعوا شهداءكم» in D.

## Note

The one command that both readers found, «فأتوا بشهدآئكم», is a single place: the Báb’s rewording of Qur’án 2:23 in chapter 68. It is the same in every list because a place is never broken up. Its Qur’ánic source has the command too («وادعوا شهداءكم»). It is a paraphrase in plain sight, not words drawn from separate places.
