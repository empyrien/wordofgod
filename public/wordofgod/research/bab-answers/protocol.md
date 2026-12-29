# Protocol: the Báb’s answers about sentences

Written on 13 December 2026, after the places had been found and counted and before any of them was read for its answer.

## Question

The [study of Bahá’u’lláh’s answers](../asked-sentences/README.md) found that he seldom explains a sentence through its letters or numbers. Every answer of his that does so concerns a passage that names a letter or a number itself. That was noticed afterwards. Does it hold for the Báb as well? And is the meaning that he gives hidden in the letters or numbers of the sentence?

## What I knew before

I knew that the Báb explains some texts letter by letter, such as the Basmala and Súrah 108. So I expect the regularity to fail for him. While choosing the search words I saw about forty fragments of fifteen words around words for asking, and the passage on *jafr* in BB00506 ¶11, which an [earlier study](../order/anagram.md) covers. I had not read the answers in the sample.

## Sample

[`extract.py`](extract.py) takes every place in the Báb’s texts of the Partial Inventory collection where a word for asking stands within ten words of a word for a text or its meaning. The words are those of the earlier study, with «السؤال» and «سأل عن» added. A new place must be at least 40 words after the last. The extract runs for 260 words after the word for asking, against 170 before, because the earlier extracts were too short for long answers. This gives 134 places in 71 texts.

## Splitting

Two readers split every place by the [instructions](reader-instructions.md) of the earlier study. They are not told the tests. One thing is added: where only a title is given, such as a chapter of the Qur’an, they mark it `title-only` and still say how the answer works. A place is a case when both readers call it one. Repeats are merged as before. The readers and the investigator are the same language model.

## Does the sentence name a letter or a number?

[`names.py`](names.py) decides this from a fixed list of words: names of letters, words for letter, point and number, numbers from two upwards, single letters standing alone and the separate letters of the Qur’an. The list was adjusted on Bahá’u’lláh’s 39 sentences only. “One” is left out, since it is usually said of God.

## Tests

1. **The two authors.** Among cases whose sentence names no letter or number, how many answers do both readers code `letters`? The share is compared with that in Bahá’u’lláh’s 39 cases, by Fisher’s exact test, two-sided.
2. **Letters**, 3. **Numbers** and 4. **Surroundings** are the three tests of the earlier study, with its code unchanged, one-sided, 9,999 random deals.

Reader 1’s copies are the main ones and reader 2’s are a check. A hit needs p < .05 after Holm’s correction over the four and p < .05 with the second reader’s copies. With fewer than 20 cases tests 2 to 4 are not scored. The power of 2 and 3 is measured with planted readings as before.

## The regularity

It **fails** for the Báb if there is at least one case, read in full by me, where he draws letters or numbers out of a sentence that names none in its own words or in the clause after them. It **stands** if there is no such case among at least 20 sentences that name none. Otherwise it stays open. Places with only a title are counted apart.

## What would follow

If it fails, the rule by which he draws the letters is written down for each such case, and only then is it tried on Bahá’u’lláh’s 39 sentences with known answers. Such a trial is exploratory.

## Addendum, after scoring and before the second reading

**Result so far.** One answer of the Báb’s 24 works by letters where the sentence names none (B011), against one of Bahá’u’lláh’s 31. Test 1 finds no difference (p = 1).

**What I noticed.** I then looked through the rest of the answers for words about letters. In several the Báb first explains the sentence plainly and later turns to its letters, sometimes after the extract ends. I had found about five such answers (B011, B015, B030, B090, B134) and none of Bahá’u’lláh’s that the earlier study does not mention. The single code for an answer hides this. So the reading needs to be repeated by readers who do not know what I saw.

**Second reading.** [`longer.py`](longer.py) takes the 65 cases of both authors and follows each answer for up to 1,760 words after the word for asking, or to the next question. It keeps 45 words on each side of every word for a letter, a number or a point, from one list for both authors. The cases are shuffled and the author is not named. Two new readers say whether the writer reads the letters of the sentence asked about, or of the verse, chapter or saying it belongs to ([instructions](longer-instructions.md)).

**Count.** Cases that both readers mark, by author, among sentences that name no letter or number (`names.py`, with B090 put right, where «الها», “a god”, was taken for the letter Há’). Fisher’s exact test, two-sided. Because I had already seen most of the material, this p-value describes the difference and does not confirm a prediction. Cases without any such word count as “no”.
