# Protocol: sentences that were asked about

Written on 13 December 2026, after the places were found and counted and about fifty short extracts had been seen in the search for a wording, and before any sentence was compared with its answer.

## Question

Believers wrote to Bahá’u’lláh about sentences they could not understand, and he answered. Such a place gives an obscure sentence together with the author’s own meaning. If a hidden reading by letters or numbers were his usual way of carrying a meaning, the meaning should be found in the letters or numbers of the sentence. Is it?

## Sample

`extract.py` takes every place in Bahá’u’lláh’s texts of the Partial Inventory collection where a word for asking stands within ten words of a word for a text or its meaning. Repeated passages count once. This gives 229 places in 134 texts. The formula is the limit: a question reported in other words is missed.

## Splitting

Two readers split every place, without knowing the tests. For each they say whether a question about particular words is reported and answered there. If so they copy out the sentence, the puzzling word if one is named, the explanation, and the key term, which is the shortest phrase of the explanation that says what the words mean. They also code how the answer works. A place is a case when both readers call it one. The readers and the investigator are the same language model.

## Count

How many answers read the words by letters, numbers or the order of words, when both readers code it so? The count is given with an exact 95% upper bound. Answers that explain letters because the question was about letters are counted apart.

## Tests

Spelling is normalized as in `blind/predict.py`, and the hamza is dropped. Reader 1’s split is the main one. Reader 2’s is a check, and a hit must have p < .05 in both.

1. **Letters.** The first letters of the sentence’s words, and the last letters, each read forwards and backwards. The same is done for the paragraph the sentence comes from, where it can be found. A case fits when one of these strings contains the key term or one of its words of at least three letters. The article is dropped.
2. **Numbers.** A case fits when the abjad value of the key term, with or without the article, equals that of the puzzling word or of any run of whole words in the sentence.
3. **Surroundings.** Do words of the explanation stand in the text the sentence comes from? The source is the other text by either author that shares the longest run of words with the sentence, at least four. Of the explanation’s words, those are used that are in fewer than a tenth of all texts and not in the sentence. The score is the share of them found in the source, ranked against the fifty texts by the same author nearest to it in length.

For 1 and 2 the key terms are dealt out again at random among the sentences 9,999 times. For 3 the rank is drawn at random 9,999 times. All tests are one-sided, with Holm’s correction over the three.

Tests 1 and 2 look for a hidden reading. Test 3 looks for an open one, and a hit there would only say that the surrounding text helps.

## What would count against a hidden reading

No excess in tests 1 and 2 where planted readings are found. `score.py --power` plants the key term in the letters or numbers of a tenth and a twentieth of the sentences and counts how often the test finds them. With fewer than 20 cases nothing is tested.

Any single fit is listed and read, whatever the p-value.

## Addendum 1, before scoring

The splits were seen before this was written, but nothing had been scored. The extracts overlap, and one question can be asked in two texts. Two cases are one when, in either reader’s split, the sentences share a run of five words or are equal, or the explanations share a run of six words. The first place is kept. `score.py` was changed only to do this.

## Addendum 2, after scoring

`after.py` was written after the results were seen. It deals the explanations among the sources, which controls for the length and language of each source, and repeats this without sources that contain part of the explanation and with the Aqdas apart. It also lists the fits. The remark that every answer by letters concerns a sentence that names letters or numbers was noticed afterwards.

`longer.py` was added last. It looks for words about letters and numbers in the 1,500 words after each extract, up to the next question.
