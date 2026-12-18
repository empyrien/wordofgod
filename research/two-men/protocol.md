# Protocol: the parable of the two men and the letter Wáw

Written on 14 December 2026, before the sample was read, before the parable was searched by script, and before ‘Abdu’l-Bahá’s explanation (AB00017) was opened.

## The question

In chapter 4 of his commentary on the sura of Joseph the Báb tells a parable of two men. A believer asked Bahá’u’lláh what it means, and BH00135 is his answer. The parable names no letter. The answer does: it speaks of a Há’ between two letters, of a Bá’, and of “the end of the Six that appears in the Wáw, through the rising of the Alif between the two Wáws” (¶7).

An [earlier study](../asked-sentences/README.md) found that his answers work by letters only where the passage asked about names a letter or number. BH00135 was not in its sample. Is it an exception? And is the reading of the Wáw a key that both authors use?

The reading comes from a riddle by Shaykh Aḥmad-i-Aḥsá’í: “The Wáw is three letters, six and alif and six.” Spelled out, the letter’s name is و ا و, and Wáw is 6. Bahá’u’lláh explains it in BH00415 ¶19: the first six is the creation made in six days, the alif is the rising of the Qá’im, the second six is the new creation.

## What was seen before this was written

- All of BH00135, and the parable in the typed commentary.
- A search for “alif between two Wáws”, “the Reversal” and “six … Wáw” with about 30 words on each side. It shows Bahá’u’lláh using the riddle or its words in BH00001, BH00135, BH00151, BH00415, BH01252, BH01412, BH08161 and BH09241. It shows one place of the Báb’s with six and Wáw, BB00008 ¶354, where Adam’s six hours in Paradise are the Wáw of هو.
- From the [study of letter meanings](../letter-meanings/README.md): the Báb gives the Wáw the meaning guardianship in four texts.

So test 1 is not blind for Bahá’u’lláh. What is not known is how many other meanings he gives the letter, and what the Báb’s other places say.

## Test 1. Is the Wáw of the six a key of both authors?

**Sample.** `extract.py` takes every place in the pinned collection where a word for the letter Wáw stands (واو, with the article, the dual, and prefixes), with 45 words on each side. Places less than 45 words apart are joined. Repeats of the same words are dropped. The places of both authors are mixed and divided into two sheets.

**Reading.** Two model readers for each sheet, started afresh, with the [instructions](reader-instructions.md). They are not told the authors, the question or the riddle.

**Counting.** The unit is a text. A text counts as giving a meaning if both readers give any meaning at one of its places. It counts for the **six** if both readers code S at the same place.

- **Prediction A.** In more than half of Bahá’u’lláh’s texts that give the Wáw a meaning, it is the six.
- **Prediction B.** The key is shared: the Báb uses the six in at least three texts.
- **Comparison.** Fisher’s exact test, one-sided, on whether the share is higher in Bahá’u’lláh’s texts than in the Báb’s.

If A holds and B fails, the key is Bahá’u’lláh’s and is not shown to come through the Báb.

## Test 2. Could a letter rule have drawn the answer out of the parable?

The terms are fixed here: بهاء, واو, ستة and الف. بهاء stands for the letters of ¶6, where I take “the Há’ standing between the two letters” to be that of بهاء. `parable.py` asks of each term whether it stands in the first letters or the last letters of the words of the parable, forwards or backwards, or equals the number value of one of its words. The score is the number of terms that fit in any way.

**Control.** All other stretches of the commentary with the same number of words, side by side. p is the share of stretches, the parable included, that score at least as high.

Holm’s correction over the comparison in test 1 and this test, at .05.

## Test 3. Is the answer the same without the letters?

‘Abdu’l-Bahá explained the same parable in AB00017. Two fresh readers get the parable with Bahá’u’lláh’s ¶¶6–8 and 10, and two others get it with ‘Abdu’l-Bahá’s text. All answer the same [questions](answer-instructions.md), and none is told who wrote what.

The points compared are: the two companions called “the first two”, the man with two rivers, the two gardens, the water and fire, and the two Hours. A point **agrees** if all four readers, or three of four, name the same person or thing. My own expectations, which may be wrong:

- Bahá’u’lláh’s “first two” are Shaykh Aḥmad and Siyyid Káẓim, whom he does not name there.
- ‘Abdu’l-Bahá names them.
- ‘Abdu’l-Bahá does not use the Wáw.

If the first holds, the riddle enters the answer because it is the saying of one of the two men, and not because a letter was drawn out of the Báb’s words. There is no p-value.

## Outcome

| Outcome | Conclusion |
| --- | --- |
| B holds | A key of both authors, worth trying on other passages |
| B fails, test 2 passes | A letter rule worth trying on the 65 sentences with known answers |
| Both fail | The letters were brought to the passage from outside. No rule for reading other passages |
