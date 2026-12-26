# Can "forty years" date BH00383?

Written before any run of [`dates.py`](dates.py). Only the notes in this folder were available, not the catalogue or the texts, so **this file reports no findings from other letters**.

## Short answer

**At most it is a broad clue. Whether it is also a formula has to be tested.** The letter says both "nearly forty years" and "forty years". If both describe the same span, the plain "forty" is rounded, and subtracting exactly forty would be false precision.

If the count starts at one of the main events of 1844–1853, and forty means at least thirty-five, the letter falls between **May 1878 and May 1892**. That is a conditional bracket, not a date.

## What this rests on

| Statement | Standing |
|---|---|
| BH00383 has «قریب چهل سنه» and «چهل سنه», about preventing violence and protecting a king | **Supplied with the question.** I have not seen the paragraphs. |
| It is undated and addressed to Haidar before ‘Alí | **Supplied.** The script reports the catalogue's fields. |
| Both phrases describe the same span | **Inference.** Read them in context. |
| Bahá’u’lláh wrote nothing after 29 May 1892 | **General knowledge**, used as the latest limit |
| The dates of the possible starting events | **General knowledge.** Check them in a reference work. |
| Other letters count from the same event | **Analogy.** This is what the test examines. |

The candidate pairs in the other notes, and their dates, are not used.

## Possible starting points

Ranges run from 35 to 40 completed years. "Nearly forty" points to a date before the right-hand end.

| Count begins with | Lunar years | Solar years |
|---|---|---|
| The Báb's declaration, 23 May 1844 (5 Jumádá I 1260) | May 1878 – Mar 1883 | May 1879 – May 1884 |
| The Shah's accession, about Sept 1848 | Aug 1882 – Jun 1887 | Sept 1883 – Sept 1888 |
| Execution of the Báb, 9 July 1850 (28 Sha‘bán 1266) | Jun 1884 – Apr 1889 | Jul 1885 – Jul 1890 |
| Attempt on the Shah, 15 Aug 1852 (28 Shavvál 1268) | Jul 1886 – Jun 1891 | Aug 1887 – May 1892* |
| Arrival in Baghdad, 8 Apr 1853 (28 Jumádá II 1269) | Mar 1887 – Jan 1892 | Apr 1888 – May 1892* |
| Riḍván 1863, or arrival in ‘Akká 1868 | Not possible | Not possible |

\* Cut off at Bahá’u’lláh's death. Forty full solar years would end later.

The subject of the passages could suit several rows. Preventing violence might be counted from 1844, 1852 or 1853, and protecting a king from 1848 or 1852. Choosing the row that sounds right would be analogy.

## Date convention

- Catalogue dates become Gregorian intervals. A day, month or year covers its whole length, and the midpoint is used to measure error.
- Hijrí dates are converted with the tabular calendar, which can differ from observed months by a day or so.
- "N years" means N elapsed years ending when the letter was written. The main test uses **lunar** years of 354.367 days. Solar years are run separately. At forty the two differ by about 1.2 years.
- The main test accepts a day, month or single year without qualification. The strict test accepts only days and months, because a date inferred from the wording would rarely be that exact. The loose test adds "about" (two years either side) and ranges of up to five years.
- "Before", "after", decades, conflicting years and unrecognized formats are not used. The script counts them.

## The test

1. **Find the wording.** Any number from 10 to 60 written directly before a word for year, in Persian, Arabic or digits. Ages, the scriptural forty years of wandering and calendar dates are set aside.
2. **Keep the same subject.** Within 30 words there must be either a word for violence with one for preventing, or a word for a king with one for protecting. BH00383 must pass this rule itself.
3. **Join dependent letters.** Letters count once if they share eight words around the number, or have the same catalogue date and either a manuscript volume or a recipient in common. Any letter repeating the sentence in BH00383 is left out of the test and listed separately, since its date would be direct evidence.
4. **Predict each letter from the others.** Three methods compete:
   - **Clock:** the median starting point of the other letters, plus N.
   - **Constant date:** the median date of the other letters, ignoring N. This is what a formula predicts.
   - **Listed event:** the event above that best fits the other letters, plus N.

**Letters that say only "forty" cannot settle this.** With one number, the clock and the constant date make identical predictions. The evidence has to come from letters that say twenty, thirty, thirty-five and so on: does the number rise as the dates do?

## Leave-one-out error

There is no figure to give yet. The script reports the median, 80% and largest error in years for each method. It also reports letters saying forty alone, a second check that holds out each fifth of the corpus, and how often shuffled dates do as well.

## Reading the decision

The first line that applies is reported.

| `decision` | Meaning |
|---|---|
| `self_check_failed` | An invented example was misread. Fix the script first. |
| `target_wording_not_found` | The two phrases were not found as described |
| `target_context_not_recognised` | My word lists miss BH00383, so the comparison is not suitable |
| `forty_used_too_early` | Two or more independent letters say forty on this subject before May 1878. **Points to a formula**, or to wrong dates. |
| `same_sentence_at_different_dates` | Three or more letters share a forty-year sentence across at least five years. **Points to a formula.** |
| `too_few_dated_letters` | Fewer than 12 independent letters, 5 saying forty, 4 saying another number, or 3 different numbers |
| `number_does_not_track_date` | The clock's median error is not at least a quarter smaller than the constant date's, shuffles match it more than 1% of the time, or exact dates do not support it |
| `broad_clue` | The number carries some information about date |

Only `broad_clue` gives a range for BH00383. It is in whole years, at least three years either side, and wide enough to cover the lunar, solar and forty-only results. The thresholds are judgments made in advance.

## Limits

- Nothing has been executed. I checked the calendar examples and invented phrases by hand.
- Nearness is not grammar. A number near a word for violence may count something else, and a letter may quote an older one.
- The word lists are mine and will miss some passages. Numbers separated from the word for year are missed.
- A catalogue date can be wrong in a way no comparison of catalogue dates reveals. As a partial check, the script compares it with any four-digit Hijrí year in the text, which may refer to an earlier event.
- Events less than about three years apart, such as 1850, 1852 and 1853, probably cannot be told apart by rounded numbers.
- Even a good result dates the wording. A dated copy, a dated letter from the recipient or an event mentioned in the text would be stronger.

## Running and reading

`python3 -B dates.py RAW OUT`

1. `results.json`: start with `decision`, then `target`. A letter listed under `letters_repeating_its_sentence` is worth reading first. Entries under `comparisons` with scope `all` ignore the subject and are background only.
2. `anchors.tsv`: each event against the dated letters, and the ranges in the table above.
3. `loo.tsv`: every held-out letter and its errors. Look at the largest.
4. `statements.tsv`: coordinates of every number found, including those set aside. Check the main ones in the source.

The script reads `catalog.csv`, `records.csv` and `forms.tsv`. It writes no Tablet wording to `OUT`. Rule changes made after seeing results belong in a second version, reported separately.
