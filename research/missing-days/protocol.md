# Protocol: is a piece of a missing day among the Báb’s other texts?

Written on 12 December 2026, after the search by fixed phrases and before the body of any candidate was read.

## The question

The printed Book of Five Modes (BB00005) has twelve of its seventeen groups. The Báb’s [register](../day-register/README.md) gives the divine names of the five that are missing:

| Day | Name |
| --- | --- |
| 8 | الأعز |
| 10 | الأعظم |
| 13 | الأكمل |
| 15 | الأحكم |
| 16 | الأقدر |

Each group has five pieces (verses, prayer, homily, commentary, Persian piece), and each piece opens with the name of its day said twice after «بسم الله». Loose pieces may have been catalogued under other titles.

## What was seen before this was written

`find.py` searched the collection, and the typed volumes INBA 3, 29, 36, 37, 49, 61, 62, 69, 1 and five others, for the names and for one fixed phrase of each mode. The phrases were drawn from the sixty known pieces and find 41 of 59 of them. Outside BB00005:

- No text by the Báb opens with the names of days 8, 13, 15 or 16, except one section of a visitation (BB00678).
- Sixteen texts have the name of day 10, «بسم الله الأعظم الأعظم». Twelve are whole texts of their own.
- The only one of these as long as a piece of the book (known pieces: median about 1,600 words) and not a visitation is **BB00654**, 1,842 words, catalogued as “Tafsir al-Hamd”. I have read the beginnings of its first three paragraphs (about 25 words each). Its opening formula, “and the splendour from God be upon the first Váḥid and whoever resembles that Váḥid”, also opens the commentaries of days 9 and 17. That is why it became the candidate, so the opening cannot be counted as evidence.

For day 10 the register has: the return is mentioned, with the same rule as before. It names no figure and no subject.

## Test

**Texts.** All Arabic texts by the Báb in the collection with 700 words or more, without BB00005. Longer texts are cut to their first 1,600 words. The first paragraph and every paragraph that contains a doubled superlative or «وانما البهاء» are removed from all texts, known and unknown, so that opening formulas do not count.

**Measure.** Each text is a vector of its character 4-grams inside words, after `norm`, weighted by tf-idf over all texts. The score of a text for a mode is its mean cosine with the known pieces of that mode. A known piece is scored against the other eleven (or ten), so it never meets itself.

**First check.** The method is used only if at least 9 of the 12 known commentaries, each left out in turn, score higher than 95% of the Báb’s other texts. If it fails, the test is reported as not able to decide.

**Candidates.** The texts of 700 words or more with the name of a missing day in the first three paragraphs: BB00654, BB00243 and BB00264. Each is scored on the mode where its score is highest among the four Arabic modes, and the controls likewise on their own best mode.

**Two comparisons, both needed.**

1. All other texts by the Báb of that length.
2. Only those of the same late style, that is with a doubled superlative in the first three paragraphs. This is the stricter one, since a late date alone could make texts alike.

p = (1 + controls at least as high) / (1 + controls). Holm correction over the three candidates in each comparison.

**A hit** for a candidate is an adjusted p of .05 or less in both. **A miss** is anything else. If there are fewer than 60 controls in comparison 2 it cannot reach .05 after correction, and it is then reported as a rank only.

## Second test: the rule about “that Letter”

For day 10 the register predicts the rule of the earlier days, mention of the Letter five times by day and night. In the known commentaries this stands on days 1, 2, 4, 5, 6 and 7, so about half of them have it. Places with «ذلك الحرف», or with «عدد الهاء» or «خمس مرة», are counted in the three candidates and in all controls. Presence would support the candidate. Absence would not count against it.

## Reading afterwards

BB00654 is then read whole and compared with the commentaries of days 9 and 11: who is addressed, what is commented on, whether the roots ع ظ م are played on as the other commentaries play on their day’s name, and whether it names itself. This is descriptive. The root is counted in the known commentaries first, to see what is normal.

## What this cannot show

A high score shows that a text is of the same kind as the known pieces. It does not prove that the Báb placed it in the group of day 10. He wrote other commentaries under other names in the same months. Only a manuscript that has the piece among the others of its group would settle that.

## Addendum 1: results, and two faults in this protocol

The first check passed, 12 of 12. No candidate passed the comparisons. For BB00654 p = .61 against all texts and p = .78 against those of the late style.

Two faults were found afterwards, and the plan above is left as it was:

- **The rule for candidates was too blunt for a commentary.** Scoring every text on its own best mode lets prayers, which are all alike, set the level. By the same rule none of the twelve known commentaries would have passed after correction. The miss therefore says nothing by itself. `after.py` compares BB00654 on the commentary score alone, where all twelve known pieces stand above 95% of the other texts. This second comparison was chosen after the first result.
- **Two counts above were wrong.** Fifteen texts and not sixteen have the name of day 10 after «بسم الله», one of them the Book of Names. And the words “that Letter” stand in the known commentaries of days 4 to 7 only. Days 1 and 2 state the rule in other words.

In comparison 2 there were 17 controls, so it can only give a rank, as foreseen.

## Addendum 2: what was looked at after reading BB00654

All of this came after the tests and is descriptive. `oceans.py` lists every “ocean of names” and “ocean of creation” in both authors. `dating.py` counts five late expressions by the period the catalogue gives. `rule.csv` and `david.csv` were filled in by hand from the paragraphs they name.
