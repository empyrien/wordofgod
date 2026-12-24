# Protocol: does the order of letters follow the order of rank?

Written on 13 December 2026, after the screen had printed its counts and before any passage in it was read.

## The question

In his Commentary on the Disconnected Letters (BH00020 ¶¶40–41) Bahá’u’lláh reads ‘Alí before Muḥammad from the letters الم, because the letter of guardianship stands before the letter of prophethood. The argument needs a background: normally the order of letters agrees with rank, so that a reversal is a sign. Is that the authors’ practice when they explain the letters of other words? Do they ever comment on a letter’s place again?

The [study of letter meanings](../letter-meanings/README.md) asked what single letters mean. It left this question open. It did not look at order.

## What was seen before

The counts of the screen. From earlier studies: BH00020 ¶¶40–41, and that for the Báb الم is Muḥammad, ‘Alí and Fáṭimah in BB00008 ¶6. Both places are left out of the tests.

## Sample

`screen.py` takes places where two different letters are named within 45 words, together with terms for two different ranks (or one such term and علي or الله), or with a word for a letter’s place within six words. It gives 226 passages: 112 by the Báb and 114 by Bahá’u’lláh. They are shuffled together.

## Reading

Two model readers read every passage separately, without the authors, the question or the rank list. For each word or group whose letters the passage explains one by one, they give the letters in written order and the person, office or group that each stands for, and say whether the passage itself remarks on the place or order of a letter ([instructions](reader-instructions.md)).

A letter and its meaning are used when both readers give the same letter and the same rank.

## Ranks, fixed here

1 God, divinity, oneness of God (التوحيد, الأحدية, الألوهية, الربوبية) · 2 Muḥammad, prophethood, messengership · 3 ‘Alí, guardianship, trusteeship (وصاية) · 4 Fáṭimah · 5 Ḥasan · 6 Ḥusayn · 7 the other Imáms or the Imáms as a group · 8 gates, Shí‘a, believers. Any other meaning has no rank and is left out.

## Tests

A unit is one word explained in one text. It needs two letters or more with different ranks. If a letter has two ranked meanings in the same explanation, the first is used. A word explained twice in one text counts once, at its first place. Units of one author that quote the other are dropped.

Within a unit, each pair of letters with different ranks agrees (the earlier letter has the higher rank) or is reversed. Chance deals the unit’s ranks to its letters in every order with equal weight. Adding the units exactly gives a one-sided p.

1. **The Báb:** more pairs agree than chance gives.
2. **Bahá’u’lláh:** the same.

Holm correction over the two. A hit is an adjusted p of .05 or less. An author with fewer than five units, or whose best possible p is above .025, is not testable.

A hit would be no surprise and no code: a writer who goes through the letters and lists the holy persons in the usual order produces it. It would give the background that the argument from الم needs. A miss, with enough units, would mean that order is not a sign in general and that the argument stands alone.

## Reported without a test

- Every reversed pair, read in full by me, and whether the author remarks on it.
- Every place where both readers say that the passage remarks on the place of a letter, and what follows from it.
- The result without the pair Fáṭimah and ‘Alí, whose order varies in the tradition, and the result for what either reader gives.

## What this cannot show

It finds no hidden text. Two readers who are copies of one model can share a blind spot. Letters written as single characters, and meanings spread over several paragraphs, are missed by the screen.

## Addendum: what happened, and what was noticed afterwards

The scorer, with its hash, was written before either reader had finished. The ranks were filled in on an alphabetical list of the meanings, without letters or places. `score.py` was run once. Neither author reaches five units, so by the rule above neither test is made, and the p-values it prints are not results.

BH00020 ¶27 gives the same three letters as ¶40 and is the only unit of Bahá’u’lláh. It should have been left out with ¶¶40–41 and was overlooked. It makes no difference to the decision.

The passages on كن and on the two arcs were noticed while reading the units and places. They were not predicted. `arcs.py` then looked for every mention of the arcs, and `after.py` checked the sums. Two fresh readers were given three passages without being told why ([instructions](check-instructions.md)).
