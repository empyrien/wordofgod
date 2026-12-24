# Protocol: whose words does Bahá’u’lláh take apart by letters?

Written on 15 December 2026, before any passage of the sample was read and before any count in this protocol was made.

## The question

The [study of marked quotations](../marked-quotes/README.md) found that Bahá’u’lláh applies the Báb’s words as they stand, even where they name a letter or a number. It proposed to start from the other end: take the places where Bahá’u’lláh himself works with letters, and ask whose words he is working on. If a reading rule of the Báb’s were at work in Bahá’u’lláh’s texts, the Báb’s words should be among the things he takes apart. So far the known cases are the Qur’an’s, a tradition’s or Shaykh Aḥmad’s.

## What was seen before this was written

- The frame below and its size, 546 passages of Bahá’u’lláh, from the [letter-meanings study](../letter-meanings/README.md). That study read them for what a letter stands for, not for whose words they are. Its readers and its findings are known to me: 26 letter meanings by Bahá’u’lláh, three of them Shaykh Aḥmad’s saying, and the الم passage on the Báb’s name.
- One passage of the frame, its first row (BH02788, “O people of Ṣád”), seen while checking the file’s columns.
- The project’s earlier findings: the Wáw riddle of Shaykh Aḥmad in six texts of Bahá’u’lláh, the number the Báb gives for Quddús that Bahá’u’lláh quotes ([hidden claims](../hidden-claims/README.md)), and the code names of persons ([name code](../name-code/README.md)).
- The quotation matcher of the [short-quotation study](../short-quotes/README.md) and its rules. No count of its matches against this frame has been made.

## Frame

All 546 passages of Bahá’u’lláh in [`../letter-meanings/passages.csv`](../letter-meanings/passages.csv): a letter is named (الباء and so on) within eight words of another letter’s name, a word for “letter” or a word for “meaning” or “sign”, with 12 words before and 25 after. The frame finds named letters only. A number value given without naming a letter, and separated letters written as single characters, are outside it.

## Test 1, by machine, on the whole frame

A **match** is a run of five or more words shared with a text of the Báb, found by the matcher of the [marked-quotation study](../marked-quotes/extract.py) with its rules unchanged: not in the Qur’an, not a formula found in more than 12 of Bahá’u’lláh’s texts or more than 4 of the Báb’s, and not in a text of Bahá’u’lláh more than half made of such runs.

A passage **touches the Báb** if any match overlaps its words. The score is the number of the 546 passages that touch the Báb.

**Chance.** For each passage, the share of all windows of the same length in the same text of Bahá’u’lláh that touch a match, leaving out windows that overlap any passage of the frame. The expected score is the sum of these shares. The p-value comes from 100,000 draws of independent Bernoulli trials with these shares. A one-sided p for more than chance, and a one-sided p for fewer, are both reported. The first is the test. Passages in texts where no window is left are dropped from the test and counted.

## Test 2, by readers, on a sample

`extract.py` draws 100 of the 546 at random (seed 20261215) and writes them as a reading sheet, each with about 40 words of further context on either side. Two model readers read every passage separately. They are not told the author, the question or that the Báb is of interest. Their categories put the Báb among other sources.

For each passage they give:

- **step**: Y if the writer takes a word, a name or a phrase apart into its letters, says what a letter of a particular word stands for, or works with a letter’s number value or position. N if letters are only mentioned, for example as a title of a person (“the Letter of …”), a call to a place (“O land of Ṭá”), a general praise of letters, or the alphabet in general.
- **object**: for Y, the word or words taken apart, copied from the passage.
- **source**: whose words the object is, as the passage presents it, or as the reader recognises it. Q = the Qur’an. T = a tradition of the Prophet or the Imams, or a saying of an earlier saint or scholar. S = Shaykh Aḥmad or Siyyid Káẓim. A = the Báb under any title (the Point, the Primal Point, the Bayán, the Most Exalted, the Herald). W = the writer’s own words, or a name of God or a word he chooses himself. N = the name of a person or place. U = cannot tell.
- **note**: up to 25 words.

**Agreed step**: both readers say Y. **Agreed source**: both readers give the same source on an agreed step.

**Decision.** Let k be the number of agreed steps whose agreed source is A, out of n agreed steps. If at least a third of them are A, the Báb’s words are a usual object of Bahá’u’lláh’s letter steps. If the one-sided 95% upper bound of k/n (Clopper–Pearson) is below a third, they are not. Otherwise the test cannot decide. If n is below 10 the test cannot decide. A one-sided binomial p for k/n below a third is reported.

**Multiple tests.** Holm over the p of test 1 (more than chance) and the binomial p of test 2.

## Checks reported without a test

- Each agreed step with a source other than A: is its object, with the five words around it, a match against the Báb? This finds a Báb source that the readers missed.
- Whose words the agreed steps take apart, by source.
- Kappa between readers on step and on source.
- I read every agreed step with source A or with a match, and say whether I agree.

## What this cannot show

A miss would mean that, among the letter passages this frame catches, Bahá’u’lláh does not take the Báb’s words apart. It would not cover number values without letter names, or texts outside the pinned collection. A hit would show that he works on the Báb’s words by letters. It would not by itself show a hidden passage. The readers are models and know the literature; their sources come in part from memory, and the machine check is there to correct the A they miss.
