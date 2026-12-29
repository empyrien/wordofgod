# Can two named times serve as labels for pairing passages?

Rules for [`times.py`](times.py), fixed before any run. **The script has not been executed and there are no corpus counts here.** Only the notes in this folder were read. They contain no full source texts, and `format.csv` was not among them.

## 1. Answer so far

1. **No precedent has been shown yet.** No quotation in these notes assigns two numbered texts to two named times. The census is designed to find such passages if they are in the supplied texts.
2. **The instruction as described gives a schedule.** "First" and "second" already tell the two writings apart. Thursday and Tuesday say when each is to be written. Nothing in that form says that a passage elsewhere belongs with one of them because it shares a day.
3. **A time can still name a text.** "The Friday prayer" is an ordinary example. Naming one text is different from pairing two, and pairing needs its own statement.

So using the days as pairing labels is, for now, an analogy.

## 2. What the folder contains

| Source | What it says | Bearing |
|---|---|---|
| `seam.md`, line 17 | BB00461 ¶8, words 33–70, and BB00674 share a passage containing یوم الثلثآء, "Tuesday" | Possibly the motivating instruction. **This is my inference from "Tuesday" alone.** Thursday is not quoted anywhere in the folder. |
| `map.md`, series 35 | "Seven days, sixteen headings"; the last six change order across copies | A lead on texts arranged under days. The wording and author are not given. |
| Series 92, 93 | The Báb's day register, and missing days in the Book of Five Modes | A lead on texts arranged by day. No instruction is quoted. |
| Series 18 | Two paired Friday prayers | Two texts share a day. The row does not say who paired them. |
| Series 32 | A later copying direction refers back to an earlier one | Two linked instructions about copying. No times are mentioned. |
| Series 192, 193 | Works compared by catalogue month; exchanged words did not reliably supply a month | A cataloguer's date is not the author's label. |

BB00461 and BB00674 count as one source, since they share the passage.

**Outside leads, from general knowledge and not checked here.** Devotional books such as *Dalāʾil al-Khayrāt* are divided by weekday, the Qur'an is traditionally divided into seven daily portions, and amulet manuals often specify a day or hour for writing. These could show that days label portions or schedule writing. They are not evidence about these authors.

## 3. Classes

Each time is paired with the next different time of its own kind, such as weekday with weekday, within 30 words. It is also paired with the very next time if that is of another kind and at least three words away, so "Friday morning" is not split in two. Each pair gets one class, tested in the order shown. The last two rows are separate searches for a time used to join texts, so they can repeat a passage already classed above.

| Class | Rule |
|---|---|
| `ritual.numbered` | Two numbered prayers, prostrations or similar acts |
| `direct.order` | Two numbered texts, one near each time, with an imperative or stated duty to write or read |
| `direct.possible` | The same with a present-tense verb or verbal noun, which may prescribe or only describe |
| `date.numbered` | Two numbered texts beside a year, date word or dated month, with no such verb |
| `direct.stated` | Two numbered texts and two times, with neither of these |
| `direct.unnumbered` | Two texts without numbers, two times, and a verb of writing or reading |
| `label.list` | Two texts, each named directly by a different time |
| `day_night` | "Night and day", "morning and evening" and similar pairs, side by side |
| `date.list` | Other pairs beside a year, date word or dated month |
| `ritual.list` | Other pairs near a ritual noun, a repetition, or a verb of writing or reading |
| `other` | Everything else |
| `label.pair` | Two texts named by the **same** time within 60 words |
| `link.time` | One time, not a part of the day, within 6 words of a word such as مقابل or مطابق ("corresponding to") and 12 words of a text noun |

- **Times** are weekdays, months, parts of the day, some festivals, planetary hours, and weekdays and months of the Badíʿ calendar. "First day" and "second night" are numbered, not named. They are recorded but kept out of the main count.
- **Numbered texts** use first to tenth, or "one of them … the other". An ordinal must stand within 10 words of its time. If it has no noun, a text noun or a verb of writing or reading must be within 12 words. That case is marked `context` and is weaker.
- **Arrangement** is recorded as `UTUT` (first, Thursday, second, Tuesday), `UUTT` (first and second, Thursday and Tuesday) and so on.
- **Removed ambiguities** include the ordinal in ربيع الأول or in "the fifth of Rajab", "the First and the Last", اولى الالباب, and أكتب ("I write") where the hamza is written.

The **main count** covers `direct.order` and `direct.possible` with two named times, outside the source and its copies, leaving out adjacent day-and-night pairs. It counts passages to read, not precedents.

## 4. Reading

Two people who read both languages work separately from `private/contexts.txt`, without the key or this note. The questions and levels are printed at the top of that file. They copy the words for each text, time, joining word and verb, then give every level that applies.

| Level | What the passage itself says |
|---:|---|
| 0 | Times are mentioned, but nothing is assigned to them |
| 1 | An act, prayer or event is assigned to a time |
| 2 | One text is assigned to a time, or the same text to two times |
| 3 | Two different texts are assigned to two times, without numbers |
| **4** | **Two numbered texts or writings are assigned to two named times** |
| 5 | A time is used as the name of a text |
| **6** | **The passage says that texts belong together because of their times** |

Level 4 is a precedent for the *form* of the instruction. **Only level 6 is a precedent for pairing by time.** Several cases at levels 4 and 5 do not add up to one at level 6.

Readers also say whether the passage has two texts or two *occasions* of writing one text. In the second case the days cannot tell passages apart. Ask this first of the motivating instruction, in `private/source.txt`.

## 5. Decisions fixed now

| Result after reading | Wording to use |
|---|---|
| Level 6, with both readers copying the same texts, times and joining words | "A stated precedent for pairing by time", with its coordinates. Check a second copy. |
| Level 4 but no level 6 | "The form of the instruction has a precedent. Use of the times as pairing labels does not." |
| Level 5 but no level 6 | "Times name texts here. No passage pairs texts by them." |
| Only levels 0 to 3 | "This census found no stated precedent." |
| Readers disagree | Report both readings. Do not count the passage. |

A precedent must come from another family and must not copy the source. Passages sharing a run of five words count as one formula. Report ‘Abdu’l-Bahá separately from the Báb and Bahá’u’lláh.

## 6. Checks

- **Self-check.** Thirteen invented phrases are classified first. A failure does not stop the run, but it sets the status to `self_check_failed`.
- **Calibration.** The search should find Thursday then Tuesday in BB00461 or BB00674. If it does not, the status is `not_calibrated`. Read `source.txt`. If I chose the wrong passage, correct `SOURCE` at the top of the script and rerun into a new folder.
- **Accidental pairs.** In records of at least 620 words, all times are moved together by 19 equal steps through the record, and numbered texts near two times are counted again. If the shifts often give as many, nearness alone means little. This is a description, not a significance test, because passages share wording.
- **Missed cases.** Up to 20 formulas each are sampled from `ritual.list`, `date.list`, `day_night` and `other`. If none of 20 proves to be level 4 or 6, up to about 14% of that class's formulas could still be (one-sided 95% limit). A class with a miss needs a wider search.
- **Reserved texts.** Split 4 is counted, but its contexts are in `reserved.txt`. Open that file after the readings of the first set are final.

## 7. Running

    python3 -B times.py RAW OUT

OUT must be absent or empty. Running time and memory have not been measured.

| File | Contents |
|---|---|
| `public/summary.json` | Status, checks, counts by class and author, shift comparison, coverage, file hashes |
| `public/pairs.csv` | Every pair: record, paragraph and word of each time and text, class and flags |
| `public/labels.csv` | Every text named directly by a time |
| `private/contexts.txt` | Numbered passages in the original script, without source or class |
| `private/reserved.txt` | The same for split 4 |
| `private/source.txt` | The passages taken to be the motivating instruction |
| `private/key.csv`, `private/answers.csv` | Key to the numbers, and a blank answer sheet |

The public files give codes and coordinates with no source wording. Paragraphs and words count from 1, as in `forms.tsv`.

**Read first:** `status`, `calibration` and `input_checks`. Then compare the observed and shifted figures inside `shift_check`. They cover all numbered texts near two times in long records, with or without a verb, so they should not be set against `main_count`. In `calibration`, note the class given to the source. If it is not `direct.order`, the word lists miss how that instruction is phrased, and an empty result elsewhere means less.

All distinct passages in the numbered classes and `label.pair` are shown. `direct.unnumbered`, `label.list` and `link.time` stop at 40 formulas each, with the number available also reported.

## 8. Limits

- **The search for level 6 is narrower than the search for level 4.** A pairing rule in general terms, such as "join what belongs to the same day", will be missed unless it names a time and uses a listed linking word. The linking words also occur in ordinary date equivalents.
- "Say" (قل) is not treated as a verb of reading, because it is too common. Instructions phrased only with it may fall under `direct.stated` or a ritual class.
- Texts numbered above ten, numbered by figures or letters, or carrying a possessive ending will be missed. So will times more than 30 words apart, and pairs with a repeated or third time of the same kind between them.
- The Arabic names for Sunday and Monday need a word for "day" or "night" before them, since الاحد is also "the One" and اثنين is "two". "Day of the One" could still be counted as Sunday.
- The Badíʿ day and month names are also divine attributes. Treat those matches with caution.
- Chapter titles such as سورة الجمعة are marked in `labels.csv` and left out of the label classes. They are names of chapters, not times of reading.
- The word lists come from general grammar and these notes. Changes made after seeing results belong in a second, separately reported version.
- The supplied texts cover three authors. An empty result would say nothing about earlier Arabic and Persian literature, including the outside leads in section 2.
- No result here bears on hidden meaning or religious authority.
