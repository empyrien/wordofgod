# Protocol: whose words does Bahá’u’lláh count by number?

Written on 15 December 2026, before any passage of the frame was drawn, printed or read.

## The question

The [study of letter objects](../letter-objects/README.md) read every passage of Bahá’u’lláh in which a letter is named, and asked whose words he takes apart. Of 86 agreed letter steps, 6 were on words of the Báb (share .07, upper bound .13), so the Báb’s words are not a usual object. Its frame caught named letters only. It left as its third open point “a frame for number values without named letters, such as «عدد» before a word”. This study is that frame. It asks the same question with the same decision rule: when Bahá’u’lláh works with the number of a word, are the Báb’s words a third or more of the words he works on?

The letter-objects README predicted what such a frame would find: “numbers he set himself”, that is, on the Báb’s side, numbers the Báb himself stated. That prediction is tested below as a secondary check.

## What was seen before this was written

- The size of the frame, counted by a script that printed counts only: 246 cue words in 137 of 11,661 texts of Bahá’u’lláh, 243 of them forms of «عدد» and 3 of «ابجد». No passage was printed.
- The letter-objects study in full, including its six steps on the Báb’s words: the inheritance shares of the Bayán, “the Kāf” as the twentieth year, and the nineteen temples of names ending in al-Mustaghíth. Some of these may be in this frame too.
- The project’s earlier findings on numbers: the [number riddles](../number-riddles/README.md), the [article rule](../article-rule/README.md), the [counted words](../counted-words/README.md) and the Báb’s number for Quddús in [hidden claims](../hidden-claims/README.md).

## Frame

Texts of Bahá’u’lláh (BH) in the pinned Partial Inventory collection, loaded as in the [letter-objects study](../letter-objects/extract.py). A **cue** is a word whose key, after one leading و or ف, one clitic ب, ل or ك and the article ال are removed, begins with «عدد» (عدد, بعدد, العدد, عدده, عددها …), or a word containing «ابجد», or «حساب» followed by «الجمل» or «جمل». Words such as اعداد, تعداد, معدود and عدّة are not cues.

Each cue gives a window of 12 words before and 25 after in its paragraph. Windows that overlap in the same paragraph are merged into one passage. A passage that overlaps a passage of Bahá’u’lláh in the [letter-meanings frame](../letter-meanings/passages.csv) is left out, since it was read in the letter-objects study; the number left out is reported.

All passages that remain are read. There is no sample.

## Test 1, by machine

As in the letter-objects study, with its matcher and chance model unchanged: a passage **touches the Báb** if a run of five or more words shared with a text of the Báb overlaps it. The expected count is the sum, over passages, of the share of other windows of the same length in the same text that touch a match. One-sided p for more than chance from 100,000 Bernoulli draws (seed 20261217).

## Test 2, by readers, on every passage

`extract.py` shuffles the passages (seed 20261217), numbers them N001 onward, and writes four reading sheets of nearly equal size, each passage with about 40 words of context on either side. Each sheet is read by two fresh model readers (Claude Opus 5.5), so every passage is read twice. They see only the sheet and the [instructions](reader-instructions.md). They are not told the author, the question or that the Báb is of interest.

For each passage they give:

- **step**: Y if the writer works with the number value (abjad) of a particular word, name or phrase, or says that a word or name equals a number or another word by its number. N if «عدد» is used in any other way: a count of things, “as many as”, a number of days or years, a number in general, the numbers of the Bayán’s chapters or of the Váḥid without a word whose value is taken.
- **object**: for Y, the word or words whose number is taken, copied from the passage.
- **number**: for Y, the number stated, if any.
- **source**: for Y, whose words the object is, with the categories of the letter-objects study: Q, T, S, A (the Báb under any title), W (the writer’s own words, or a name of God or a word he chooses), N (the name of a person or place), U.
- **note**: up to 25 words.

**Agreed step**: both readers say Y. **Agreed source**: both give the same source on an agreed step.

**Decision**, unchanged from the letter-objects study. Let k be the number of agreed steps with agreed source A, out of n agreed steps. If at least a third are A, the Báb’s words are a usual object of Bahá’u’lláh’s number steps. If the one-sided 95% Clopper–Pearson upper bound of k/n is below a third, they are not. Otherwise, or if n is below 10, the test cannot decide. The one-sided binomial p for k/n below a third is reported.

**Multiple tests.** Holm over the p of test 1 and the binomial p of test 2.

## Checks reported without a test

- **The prediction.** For each agreed step with source A, is its number one that the Báb himself stated, in the passage or in a text of his that I can cite? The prediction holds if all are. One that is not counts against it.
- **Steps already counted.** Agreed steps in passages that were also among the letter-objects steps cannot occur, since overlapping passages are left out; steps on the same objects as the six letter-object steps are listed.
- **The article.** For each agreed step with a stated number and an object that begins with «ال», whether the number fits the word with or without the article. This is reported as a count, after the [article rule](../article-rule/README.md); it is too small a sample for a test and is not one.
- Sources of the agreed steps, kappa between readers on step and source, and my own reading of every step with source A, every step either reader gives as A, and every agreed step that touches a match. A disagreement of mine is reported beside the readers’ count and does not change it.

## What would change the plan

If a reader’s file is incomplete, or ids are missing, that sheet is given to a new reader with the same instructions, and this is reported. No reader’s answers are edited.

## What this cannot show

A miss would mean that, where Bahá’u’lláh writes «عدد» near a word, he does not usually count the Báb’s words. It would not cover number values given with no cue word at all, such as “X, which is Y” where X and Y share a value, or texts outside the collection. A hit would show that he works on the Báb’s words by number, not that a hidden passage exists.
