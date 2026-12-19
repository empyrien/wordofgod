# Protocol: the changed-word reading at full scale (fixed before the held-out chapters were aligned)

Fixed on 12 December 2026 after tuning on the development chapters only (odd-numbered chapters and chapter 14 of the
Qayyum al-Asma; 57 chapters). The held-out chapters are the 54 even-numbered chapters other than 14. No alignment output
for a held-out chapter had been produced or read when this file was written.

## Texts

- Commentary: Afnan Library typed transcription of INBA 3, `textutil` export, SHA-256 `7d3ac420…7189`.
- Qur'an: quran-json 3.1.2, Uthmani spelling, SHA-256 `d8a8adff…efd4`.

## Spelling rule (text.py)

Vowel signs and Qur'anic recitation marks are removed; alif forms, alif maqsura, ta marbuta and Persian kaf/ya are folded;
the hamza sign and every alif after a word's first letter are dropped; doubled ya is written once. Qur'anic spellings with
waw for alif (salat, zakat, hayat and four others), single-lam layl and relative pronouns, vocative ya joined to its noun,
medial alif maqsura, and final waw-hamza-alif are converted to the ordinary spelling. A conjunction wa- or fa- at the start
of a word is ignored when two words are compared. In the commentary a detached wa or fa is joined to the next word.

## Alignment rule (align.py)

Seeds are three consecutive equal words, or four equal words around one free position. A seed is extended along its
diagonal with +1 for an equal word and -1 for a different word, stopping when the running score is more than 1.5 below its
best. A segment is retained with at least four equal words that hold at least thirteen letters. Segments are selected
best score first (then more letters, fewer differences, earlier Qur'an position); a commentary word belongs to at most one
selected segment.

## Qualifying span (extract.py)

A selected segment qualifies when it has exactly one different word and
1. no other segment with three or more equal words lies within eight words of it, in both texts, on the same side (so the
   alignment has no gap and no second difference nearby);
2. its commentary side lies inside one typed verse;
3. the changed five-word phrase (two words, the changed word, two words) does not stand anywhere in the Qur'an;
4. the two words do not differ only in spelling (dots, the letter ya, open or tied final ta, or one added final letter);
5. the changed five-word phrase occurs fewer than three times in the whole commentary (it is not one of its stock phrases).

## Readings to be scored

- Primary sequence: the commentary's replacement word from every qualifying span in the held-out chapters, once per span,
  in manuscript order.
- Secondary sequence: the replacement word from every one-difference segment in the held-out chapters, qualifying or not.
- Comparison sequence: the Qur'anic words that the primary sequence replaced, in the same order.

## Scores

1. Adjacency. T is the number of neighbouring pairs in a sequence that also stand side by side somewhere in the Qur'an or
   in the commentary. The sequence is shuffled 9,999 times with seed 4662; p = (1 + number of shuffles with T at least as
   large) / 10,000. A sequence counts as connected only at p < 0.01.
2. Readers. Three independent model readers of Arabic each receive five unlabelled word lists in a seeded random order:
   the primary sequence, three seeded shuffles of it, and the comparison sequence. Each translates every list, says
   whether it states an action and its object, and names the list that reads most like a connected statement. The proposal
   is supported only if at least two readers choose the primary sequence and name the same action and object.
   These are model readers, not people, and are reported as such.

## Transfer to Baha'u'llah

For every qualifying span in all 111 chapters, the changed five-word phrase and the Qur'an's own five-word phrase are
searched as five consecutive words (same spelling rule; a word containing a Persian-only letter breaks a window) in each
original-language text of the Partial Inventory collection (commit c6ce6b9) attributed to Baha'u'llah, and for comparison
in the texts attributed to 'Abdu'l-Baha and in the Bab's other works. Reported: how many changed phrases and how many
original phrases occur in each author's texts, and every match. If three or more changed phrases occur in Baha'u'llah's
texts, their replacement words in manuscript order form a further sequence scored like the primary one.
