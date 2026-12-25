# Is a question about a named work answered in a later Tablet?

**Not known yet.** This is a design and a script, `response.py`. It has not been run. RAW, `format.csv` and the two Tablets' texts were not in the folder.

## What the example shows

This uses only [inspection.md](../one-volume/inspection.md) and [resolve.md](../explicit-reference/resolve.md).

| Point | What is recorded | What follows |
|---|---|---|
| Subject | BH00085 ¶¶25–26 refers the reader to the purpose of the Book of the Temple. BH00018 ¶¶86–88 explains it | The two passages concern the same matter |
| Date | Both about 1889 | **The catalogue does not put the explanation after the question** |
| Order in copies | BH00085 comes first in INBA 39A and the Persian collection. BH00018 comes first in MKI4523 and *Ishráqát*, which should not be counted as two witnesses | Copying order does not settle it |
| Whose question? | "Refers the reader to" is the inspector's phrase | A question, a report of someone else's question and an invitation to reflect are different things. The passage has to be read for this |

One pair, noticed after reading, cannot show what the writer *often* does. It suggested this test and is left out of it.

## The difficulty with simply counting later answers

Suppose a question about the Aqdas and a passing mention of the Aqdas have the same date. Every later explanation of the Aqdas is later than both. Counting later explanations therefore cannot tell a question from a passing mention of the same date, and any count will look good for a book that was explained often.

So the script chooses first and looks at the date second:

1. Take a question about a named work that has no answer in its own text.
2. Collect every explanation of the same work by the same author in other Tablets, **earlier and later**.
3. Choose the one that shares the most uncommon words with the question. The title and the words used to find questions and explanations do not count.
4. Only then ask whether the choice is later (+1), earlier (−1) or of overlapping date (0).
5. Subtract the average for all the explanations on offer. A book explained mostly in later years then gets no credit for that.

The same is done for **passing mentions** of the same work by the same author, in the same language label, with both ends of the date range within two years. Each question gets one to five of these. Each work is used once.

If questions are specifically followed by answers, the questions should score above their own controls. If they are preceded by the explanations, they should score below.

## Titles

There are 27, chosen from general knowledge before any count. I have not checked that each occurs in the corpus.

* **By the Báb:** the Bayán (with "book", "Persian" or "Arabic"), Qayyúmu'l-Asmá', Book of Names, Seven Proofs, Ṣaḥífiy-i-'Adlíyyih, Ṣaḥífih Bayna'l-Ḥaramayn, Khaṣá'il-i-Sab'ih, Ṣaḥífiy-i-Makhzúnih, Five Modes, Commentary on Kawthar, Kitáb-i-Fihrist.
* **By Bahá'u'lláh:** Aqdas, Íqán, Hidden Words, Ishráqát, Tajallíyát, Ṭarázát, Bishárát, Kalimát-i-Firdawsíyyih, Lawḥ-i-Ḥikmat, Lawḥ-i-Burhán, Ra'ís, Súriy-i-Mulúk, Súriy-i-Ghuṣn, Lawḥ-i-Náqús, Seven Valleys, Four Valleys.

Left out:

* Anything named for the Temple, and any mention with a form of *haykal* within 25 words.
* The Tablets to individual kings that were joined to the Súriy-i-Haykal.
* Names that are also ordinary phrases, such as Kitáb-i-Badí' and Jawáhiru'l-Asrár.
* BH00085 and BH00018, and any work when it mentions itself, if its catalogue title identifies it.

## How passages are sorted

These are cues, not readings. Distances are in words from the title.

| Role | Rule |
|---|---|
| Own question | A word for purpose or meaning, plus an interrogative or a call to reflect, within 10 |
| Reported question | A verb or noun of asking within 10, as in "you asked about" |
| Explanation | A word for purpose or meaning within 10, with no question |
| Unclear | An interrogative without a word for purpose. Not used as a control |
| Passing mention | None of these |

"Desire of all who are in the heavens" uses the same word as "purpose" and is excluded. So are *chih kih* ("because") and *má … illá* ("nothing but"). A question followed within 60 words by another statement of purpose counts as answered in place. Explanations sharing eight words in a row with the question are treated as copies and set aside.

Time spans are flagged but do not affect the result, because the example suggested them.

## Decision rules

Labels are exchanged within each matched set, exactly when there are few arrangements and otherwise 20,000 times with a fixed seed.

| `question_then_answer` | Meaning |
|---|---|
| `FOLLOWED` | Questions score above controls, p ≤ .025, and still do when any one title is removed |
| `PRECEDED` | The contrary order, by the same standard |
| `NO_CLEAR_ORDER` | There was enough material and neither order passed |
| `TOO_FEW` | Fewer than 10 sets or 4 titles, or even all-later answers could not have passed |
| `DATES_UNREAD` | More than 20% of the stated dates could not be parsed |

**Does he often answer separately?** The script puts each work with a question of the writer's own into one place: answered later in the same text, explained earlier in it, explained in a later Tablet, in an earlier one, in both, in one that cannot be ordered by date, or not found. `MOST` means the 95% interval for a later separate explanation lies above one half. `MINORITY` means it lies below.

That share is about explanations that exist. It does not show that they answer the question. To say "he often answers his own question separately" needs `MOST`, `FOLLOWED` **and** the reading below.

## Reading the passages

`readers.csv` lists every own question and up to 40 each of the other main kinds, in mixed order without roles. Someone else should prepare the full paragraphs with identifiers and dates removed. Two readers of Arabic and Persian then record, separately:

1. Is this title the named work, or an ordinary phrase?
2. Who is asking: the author, a correspondent, a quoted text, or Mírzá Áqá Ján? His letters may be catalogued under Bahá'u'lláh.
3. Is it a real question, a rhetorical one, or a direction to reflect?
4. Is an answer given in the same text, perhaps without the cue words?

If they disagree with the script on more than one in five own questions, the sorting is not good enough and the result should not be used. For each question in `sets.csv`, they should also say whether the chosen explanation answers it, with the earlier and later candidates shown undated.

## Before using a result

* Check `usable` and `problems`. They cover invented sentences, dates and scores worked out by hand, and whether word counts agree with `records.csv`.
* Compare `inventory` with the stated totals, and look at `unread_date_shapes`. If the date parser needs changing, change it before looking at the scores.
* Look at `titles.csv`. One work may supply most of the mentions. A zero under `catalogue_titles_matched` means that work's own text was not removed.
* `example_BH00018_relative_to_BH00085` should say `overlap` if the catalogue dates are as reported.

## Limits

* `TOO_FEW` is a real possibility. The test needs questions with no answer in place, a dated text, and explanations on both sides of it.
* Shared wording is a weak guide to an answer. In a related task in this project, a published reference ranked first in 20 of 65 cases ([series 1](../landscape/map.md)). Wrong choices pull the result towards `NO_CLEAR_ORDER`, which is not evidence that no answers exist.
* An answer that never names the book is missed. So is a question put without a word for purpose or meaning.
* Catalogue dates may be approximate, or inferred from the very references being tested.
* A later explanation may answer a new correspondent and not the earlier passage. Even `FOLLOWED` shows a tendency in order and wording, not intention.
* Copying order is not used, because it is not the order of composition.
* The author label is the catalogue's. The Báb's questions explained by Bahá'u'lláh would be a different study.

## Running it

`python3 -B response.py RAW OUT`

It reads `catalog.csv`, `records.csv` and `forms.tsv`, and stops if OUT already holds its results. Time and memory have not been measured. OUT contains no source wording.

| File | Contents |
|---|---|
| `result.json` | Answers, checks, settings and input hashes |
| `titles.csv` | Counts for each title and author |
| `passages.csv` | Coordinates and role of every mention |
| `answers.csv` | Where each own question is answered |
| `sets.csv` | Questions, controls, chosen explanations and scores |
| `readers.csv` | Mixed list for the readers |

**Next step:** run it, then read BH00085 ¶¶25–26 in full to settle whether it asks a question at all.
