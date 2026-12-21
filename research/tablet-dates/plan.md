# Can the wording of a tablet tell us when it was revealed?

This plan was written on 21 December 2026 and committed on its own. Until then only the development half was read or scored. For the held-out half I had seen catalogue fields (dates, volumes, recipients) but no text and no score.

## Question

The catalogue of the Partial Inventory gives some tablets of Bahá'u'lláh a plain date, almost all between 1290 and 1309 AH (1873 to 1892). Can a rule learned from the wording of those tablets date other tablets, with an honest margin? If so, what does it say about the tablets that have no date?

**Previous work.** [Year words](../year-words/README.md) asked whether dated texts add up to their own year. They do not. No earlier study in the register estimates a date. The shape of this study follows [recipient clues](../recipient-clues/README.md): learn on one half, test once on the other, then apply.

**Source.** The [pinned collection](../partial-inventory/snapshot.json), read with [`inventory.py`](../partial-inventory/inventory.py).

## What the catalogue holds

Of 11,752 records, 11,661 have a typed text. By the Date field, the texts divide as follows.

| Date field | Texts | Use here |
| --- | ---: | --- |
| Plain year, month or day | 4,256 | 4,246 fall in 1290–1309 and are used for learning and testing |
| With a question mark (“1307 ?”) | 2,690 | Outside check |
| “ca. 1289-1290?” | 693 | Left out |
| “1290 or earlier” | 962 | The question “before 1291?” only |
| Other forms (ranges, “ca. 1285”) | 75 | Those with a period before 1290: the question “before 1291?” only |
| Empty | 2,985 | Tablets to be dated |

Three facts about these fields shape the design.

- **The catalogue's “Volume” is not a manuscript.** It is the cataloguer's own arrangement by date, and it follows from the Date. It is not used, neither as a clue nor as a block. The manuscript volumes are in “Manuscripts” (INBA 51, Or. 15715 and so on).
- **Dates come in batches.** 203 records share “1290-05”. Several British Library volumes run roughly in order of date, and many dates with “?” sit between plain dates of the same year in the same volume. So a shared date may be the date of a batch, and “?” dates look like inferences from neighbours. That is my reading of the lists. The catalogue does not say so.
- **The empty records are not like the dated ones.** Of the 2,985, the Period field puts 1,411 in Baghdad, Adrianople or early 'Akká, before the dated years begin. 829 are 'Akká without a year, and 745 are unknown.

## Dates, blocks and halves

[`common.py`](common.py) reads “1292-05-19 [1875-Jun-23]” as year 1292, month 5, day 19. The date is turned into a decimal year. A missing day counts as mid-month and a missing month as mid-year. A date with “?”, “ca.”, “or earlier”, “after” or a range is not plain.

**Block.** Tablets that share a year and month (or a bare year), or a [text family](../text-families/README.md), are joined, and joined again until nothing more joins. This gives 205 blocks. They are dealt whole to two halves, year by year, largest first, to the half that is behind.

| | Tablets | Blocks | Largest blocks |
| --- | ---: | ---: | --- |
| Development | 2,099 | 104 | 224, 170, 165, 132, 116 |
| Held-out | 2,147 | 101 | 173, 161, 142, 135, 120 |

The halves are in `split.csv`, sha256 `65de9d28e228f1ecea0fbfd1f4313888c16f7c822f49ea3548194b3effefbe27`. No text family is in both.

**Volumes.** Manuscript volumes overlap too much to be dealt to halves. Instead, when a tablet is dated, every training tablet that shares a manuscript volume **or a printed volume** with it is left out of the fit, exactly, for that tablet alone. So the main score never uses a tablet of the same month, family, manuscript volume or printed volume.

## The wording

[`words.py`](words.py) prepares the text.

- Removed: anything an editor put in square brackets, all figures, the names of the Muslim months, the words for year, month and date, and number words in Arabic and Persian (except “one” and the Persian “nine”, نه, which have other common meanings).
- Spelling is folded so that typists' habits count for little: vowel signs, hamzas, maddas, joiners and the two forms of yá', káf and há' are dropped or merged, and «می شود» equals «میشود».

**Features.** Single words and pairs of neighbouring words found in at least three training tablets, weighted (1 + log count) × log inverse document frequency, scaled to unit length.

**Model** ([`model.py`](model.py), [`kernel.c`](kernel.c)). Ridge regression of the decimal year on these features. One number is fitted, the ridge.

**Tuning, on development blocks only, with the full hold-out.** Tried: words, words with pairs, five-letter strings; ridge .1, .2, .4 (and .3, 1 in a first look); an extra effect per block. All the word models came within a tenth of a year or so of one another (median error 1.78 to 1.91). Extra block effects made it worse. Chosen: **words with pairs, ridge .1, no block effect**.

**Interval.** Every development tablet is scored with its own block and volumes left out. For a new tablet, take the 400 such tablets most like it in score and length (distance: difference in score plus half the difference in log length). Where one block has more than 8 of the 400, its tablets are weighted down to 8 together. The 10th and 90th percentiles of their true dates are the 80% interval. The estimate is the model's score, moved to the nearer end if it falls outside the interval. Tried on development: 150 to 400 neighbours and four length weights. The choice covered 79.6% of development tablets.

## Before 1291?

The dating model knows only 1290 to 1309, and would put an Adrianople tablet somewhere in the 1290s. So a second model of the same kind asks a coarser question first: do the words look like 1290 and earlier, or like 1291 and later?

- **Earlier:** records without a plain or queried date whose Period is Baghdad, Adrianople or early 'Akká, and records dated “1290 or earlier”.
- **Later:** plain dates from 1291.
- Halves by a hash of the text family for the earlier group, the split above for the later one. Families that hold a dated tablet are left out of the earlier group. Volumes are left out as above.
- **Rule:** score above .3 counts as 1291 or later. Below −.3 counts as probably earlier. Between is undecided. On development, 5% of the later tablets and 0% to 7.5% of the earlier groups fall on the wrong side of .3.

The Period labels are partly scholars' own inferences, and may rest on wording. “1290 or earlier” seems to rest on dated manuscripts. The groups are therefore reported one by one.

## Dates stated in the text

[`stated.py`](stated.py) finds years from 1260 to 1310 in figures or words, and two-figure years after the word for year. It never looks at the catalogue. A year counts as the tablet's **own** if it is

1. *signed*: the secretary's name خادم stands in the 12 words before it, with a month or the word year,
2. *closing*: at most six words of the whole text follow it, or
3. *heading*: it stands in the first 25 words, with a month or the word year.

If «رسید», received, stands in the 12 words before, it is a *receipt* and not the tablet's own date. Every other year is a *mention*: the tablet is probably not earlier. On development the rule gave a year for 217 tablets, and 216 agree with the catalogue. That is weak evidence for the catalogue, since the cataloguer probably read the same words.

## Test, once

**Main score.** Fit on development, score every held-out tablet with the full hold-out. Report the median absolute error in years, the mean, the share within 1, 2 and 3 years, and the coverage of the 80% interval, by tablet and averaged by block.

**Baselines**, fitted and held out in the same way:

1. constant: the median training date;
2. recipient: the median date of the same recipient's other tablets, else the constant;
3. place: the same with Place;
4. length and language: the median of the 100 tablets of the same language nearest in length;
5. all four together: the same ridge model on recipient, place, language and length class.

As a reference only, and not a baseline to beat: the median of the two dated tablets before and the two after in the same manuscript volume, from other blocks. It uses the manuscript, not the wording.

**Naive score.** The 4,246 tablets are dealt to two random halves one by one, ignoring blocks, and nothing else is left out.

**Success** needs all three. If any fails, no date is published from wording.

- **S1.** The median error is at least one year below the best baseline's, and the 95% interval of the difference in mean error, from 9,999 resamplings of held-out blocks, excludes zero.
- **S2.** The 80% interval covers 70% to 90% of held-out tablets, and at least 70% of those that meet the publishing rule.
- **S3.** At most 10% of the held-out earlier group scores above .3.

**Chance.** The dates of the development blocks are dealt out again among the blocks, 999 times.

**Checks of what the signal is** (reported, not part of success): spelling left as typed; the first 12 words left out; only the 300 commonest words; trained on tablets of the British Library volumes and tested on tablets in none of them, and the reverse.

**Predictions.** Median error 1.6 to 2.3 years. Naive error lower by .2 to .5. Coverage 75% to 88%. The stated-date rule agrees with the catalogue in at least 95% of held-out cases. The first and last two years of the range will be covered badly, since the model pulls everything toward the middle.

## Outside checks

1. **Dates with “?”.** How often does the interval contain the scholars' date? Compare the constant guess. Since these dates seem to come from neighbours in the manuscript, the hold-out of volumes matters here too. Expected: 65% to 88%.
2. **Stated years in tablets whose catalogue date is empty, queried or approximate.** Does the interval from wording contain the stated year? Every such stated year is read by eye and listed with its words and position.

## Dates for undated tablets

For this step both halves are used for fitting and for the intervals, with the same exclusions. A tablet with an empty Date gets a date if

1. the text states its own year by the rule above (**stated in the text**), or
2. all of these hold (**estimated from wording**): the Period field leaves the year open ('Akká without a year, 'Akka2, or unknown); at least 70 words remain; the “before 1291” score is above .3; the words are familiar enough (the share of variance the model explains is not below the lowest 5% of dated tablets); and the 80% interval is **no wider than 8 years**.

Label *narrower* if the interval is at most 6 years, else *wide*. All others are withheld and counted by the first rule they fail. For tablets that the Period puts before 1290, the earlier-or-later score is reported as a summary only.

An interval of up to 8 years within a range of 20 is loose. The aim is an honest margin, not a precise date.

## What would count against the result

A naive score that is good while the held-out score is no better than a baseline. A signal that disappears with folded spelling, or between libraries. Intervals that miss the queried or stated dates. A mistake in the code found later goes into a dated addendum, with the original score kept.

## Addendum, 21 December 2026, after the test

The held-out half was scored once, with the program and settings fixed above. Nothing below changes a score.

1. **Not stated in the plan.** The ridge model for the four catalogue fields together used ridge .3 and fields seen at least twice, chosen on development. A volume's last letter is dropped when it follows a figure, so Or. 15727a and 15727b count as one volume. The shortcut that leaves tablets out keeps the word weights and the overall mean date of the full training set. [`check.py`](check.py) measures what that is worth.
2. **A failed prediction.** The naive score was expected to be better by .2 to .5 years. It was better by .07.
3. **A gap in the stated-date rule.** Two letters write the secretary's name with spaces («خ ادم», «خ ا د م»), so the rule calls their years a mention. The rule was left as it is. Both are described in the README from my own reading.
4. **Added columns.** `predictions.csv` also gives the title and the cataloguer's arrangement, so that a reader can see where the two disagree.
5. **Range of the outside check.** 2,683 of the 2,690 dates with “?” fall in 1290–1309 and were scored.
6. **Later looks.** [`after.py`](after.py) was written after the test, and so was the reading of the King of Martyrs passages. None of it counts toward the result.
