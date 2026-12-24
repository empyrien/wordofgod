# Protocol: are the Báb’s letter meanings the key to Bahá’u’lláh’s?

Written on 13 December 2026, before any passage by Bahá’u’lláh in the sample was read.

## The question

The Báb often says what a letter of the alphabet stands for, as in “the Dál is His nearness”. Taken together these sayings are the closest thing in his writings to a printed key. Bahá’u’lláh also explains letters. Does the Báb’s key give the words that Bahá’u’lláh gives, more often than any key would in which a letter stands for a word that begins with it, and more often than the older Shí‘í key that both had read?

An earlier study of [masked letter meanings](../semantics/README.md) asked model forecasters to guess the words in five chosen readings, one of them new from Bahá’u’lláh. This one differs. It takes every passage that a fixed search finds, and the prediction comes from a table made from the Báb’s texts and not from a reader.

## What was seen before this was written

- Counts for both authors: 643 passages by the Báb in 126 texts, 546 by Bahá’u’lláh in 389 texts.
- About 60 of the Báb’s passages, to learn what they look like.
- From this project’s register: the four letters of the Temple in the Súriy-i-Haykal, and that his commentary on the disconnected letters explains الم. None of those words was looked up again. I expect بهاء for ب, since that is the word of the tradition.
- The traditional key below.

## Sample

`extract.py` finds names of letters (الباء and so on) that stand within eight words of another letter’s name, of a word for “letter”, or of a word for “meaning” or “sign”. It gives 12 words before and 25 after, joins neighbouring places, drops repeats, and shuffles both authors together.

## Reading

Two model readers read each passage separately. They are not told the authors, the question or the key. For each letter that the passage says stands for something they give the letter, the words of the meaning, and its head word without article, preposition or pronoun ([instructions](reader-instructions.md)). Numbers, sounds, shapes, and letters that only abbreviate the name of a person or place are left out.

A meaning is used when both readers give the same letter and head. Anything given by one reader only goes into a second, looser count. A unit is one letter and head in one text. Units of Bahá’u’lláh are dropped if six words in a row around them also occur in a text by the Báb, since they may be a quotation.

## The two keys

**The Báb’s key** is every letter and head in his units. Within a letter, words are ranked by the number of his texts that have them, then by the number of passages, then by the alphabet.

**The traditional key** is fixed here. It has the first noun or name that each tradition gives for the letter: the two traditions of the alphabet in [Ma‘ání al-Akhbár, ch. 24](https://thaqalayn.com/chapter/28/1/24), the tradition of the Basmala in al-Káfí (بهاء, سناء, مجد, with the variant ملك), and the saying on ‘abd (علم, بون, دنو), which the Báb himself quotes as the Imam’s. It is in `score.py`.

## Tests

1. **Better than any word with the right initial?** The score is the number of Bahá’u’lláh’s units whose head is in the Báb’s key for that letter. Many meanings begin with their letter, so chance must do so too. If a head begins with its letter, chance draws a word beginning with that letter from Bahá’u’lláh’s own phrases “X of God”, weighted by how often he uses them. If it does not, chance draws the head of another of his units of that kind. The sum of these separate chances gives an exact one-sided p.
2. **Better than the traditional key?** For each letter both keys may give the same number of words: as many as the traditional key has, or the whole of the Báb’s key if that is shorter. Units where only one key is right are counted, with a one-sided sign test.

Holm correction over the two. **A hit** is an adjusted p of .05 or less in both. Test 1 alone would mean that the authors share a vocabulary of letters and would not show that the Báb’s key is needed. With fewer than 20 units of Bahá’u’lláh from 10 texts the study cannot decide.

## Reported without a test

- **How consistent the Báb is.** The same score for his own units, each against a key made from his other texts. If his key does not predict himself it can hardly predict anyone else.
- One unit per letter and head over all texts, one unit per text, and the looser count.
- A looser match by the consonants of the head without ا, و, ي, ء and a final ت or ه, limited to the first three.
- Which letters each author explains by a word that begins with them, and which not.

## What this cannot show

A hit would show a shared key to single letters. It would not show hidden text, and a shared key may come from a common source not in the traditional table. A miss would mean that the Báb’s letter meanings should not be used to spell out letters that Bahá’u’lláh leaves unexplained.

## Addendum: results, and what was noticed afterwards

Both readers had finished before anything was scored. `score.py` was run once, as frozen, and its result stands: a miss.

`after.py` was written afterwards. It asks how consistent the Báb is compared with his own meanings dealt out again inside each text, how large an agreement could still be hidden, and what is left when one saying is removed that Bahá’u’lláh quotes from Shaykh Aḥmad.

Two things weaken the sample. Only 11 texts by Bahá’u’lláh have a meaning on which both readers agree, where 10 were required. Three of those texts have only Shaykh Aḥmad’s saying, so without it there are 8.

The passage in which he reads the Báb’s name from الم was noticed while checking the places of the test. It was not predicted, and no p-value belongs to it.
