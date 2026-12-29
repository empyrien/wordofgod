# Can the addressees of BH00085 and BH00018 be linked?

Written before any run of [`persons.py`](persons.py). Only the notes in this folder were read. The catalogue and the corpus were not available, so **this file reports no findings about either Tablet**.

## Short answer

**Not from the material in this folder.** None of the notes mentions BH00085 or BH00018 or says to whom they were addressed. The lead is a notice in BH00383, which names two people and does not, in the part quoted, name or quote a Tablet. Whether it means these two texts is open.

## What we have

| Statement | Standing |
|---|---|
| BH00383 ¶6 says «این دو صحیفه یکی است» and asks for the two to be put in one volume | **Evidence**, quoted in the [plan](../one-volume/plan.md) |
| The two are attributed there to the names Nabíl-i-Akbar and Muḥammad before ‘Alí, and one is called another epistle | **Evidence at second hand.** The plan summarizes it. I have not seen the full paragraph. |
| BH00085 and BH00018 open with the supplied words and appear in Ishráqát, pp. 85 and 2, and as BRL_DA#210 and #221 | **Supplied with the question.** The script checks the openings against the catalogue numbers. |
| Both date from about 1889 | **Supplied, approximate.** This cannot show which came first. |
| The two Tablets are the two epistles | **Proposal** |
| Being printed in the same book makes them a pair | **Analogy.** A shared collection reflects its compiler's choices. #210 and #221 are not consecutive, and start pages alone do not show what lies between pp. 2 and 85. |
| «اسم کریم» in the first opening points to someone called Karím | **Analogy.** [Series 90](../landscape/map.md) found related words in 425 of 5,185 openings. Karím is also a divine name. |

## Why other texts could be meant

1. **The letter itself may be one of the two.** "These two epistles" and "another epistle" could mean the present letter and one more. The script lists BH00383 as a candidate and locates any "this" or "other" beside a word for a document, but only reading the paragraph can settle it.
2. **A name is not a person.** Several people were called Muḥammad-‘Alí.
3. **The epistles may be lost, uncatalogued, or catalogued without a recipient.**
4. **The catalogue may name someone else for these Tablets.** The script tests that pair of names separately.

## The names

| Written form | Can be mistaken for | Handling |
|---|---|---|
| محمد قبل علی | | Counts as the name Muḥammad-‘Alí |
| محمد علیک, محمد علیه | "Muḥammad, upon thee", "upon him" | Rejected and counted. علی must be a whole word. |
| محمد علی | "Muḥammad, upon …" | Vowel marks decide if present. Otherwise it needs a title, a call, a blessing or "the name" beside it. If not, it is only possible. |
| علی محمد | "upon Muḥammad" | Needs a title, a call or marks |
| علی قبل محمد | The same names reversed | A different name |
| محمد علی اکبر | A longer name | Kept separate |
| نبیل اکبر | | Counts as Nabíl-i-Akbar |
| نبیل | Other people called Nabíl; "noble" | Possible only |
| نبیل اعظم, نبیل ابن نبیل | Other people | Kept separate |
| محمد قاینی, فاضل قاینی | Another Muḥammad from Qá’in | Counts for Nabíl-i-Akbar, following the plan. Check each one. |
| محمد علی قاینی | The line above | Counts as Muḥammad-‘Alí |
| نبیل قبل علی | | Counted separately, never converted |
| ارض خا | ارض را is usually "the land" as an object | را, با, تا, ها and یا need the article to count as letters |

**No number values are used.** نبیل and محمد both add up to 92. Swapping equal values would turn every Nabíl into a Muḥammad, and نبیل قبل علی into the second person in the notice. That may be what an author meant in a given place, but a source has to say so.

**Background to check, from general knowledge and not from these files:**

- Nabíl-i-Akbar is usually identified as Áqá Muḥammad-i-Qá’iní.
- Quddús, Ḥujjat and a son of Bahá’u’lláh were also named Muḥammad-‘Alí.
- I recall a Shaykh Muḥammad-‘Alí of Qá’in described as a relative of Nabíl-i-Akbar. If a reference work confirms this, he would suit a notice about the land of Khá. This is a lead only.

## The new test: a third letter

The proposal needs a witness that did not suggest it. The script looks in BH, BB and AB for a passage that:

1. is outside BH00383, BH00085, BH00018 and copies of the notice,
2. names both people within 40 words, and
3. has a word for a letter or Tablet within 12 words of each.

ورقه is left out because it also means a "leaf", often a woman believer. کتاب is left out as too general.

A passage like this links the **people**. To link the **texts**, it must also identify them, for example by quoting an opening. The script searches for both supplied openings, and for six-word runs from the first 40 words of every candidate. Runs found in more than three other text families are treated as formulas.

## What could prove the proposal wrong

| Check | It fails if |
|---|---|
| **Catalogue** | It names a different recipient, or firmly dates either Tablet after the notice |
| **Rival pairs** | Any other pair does as well on all seven marks: two names, two dates, two cited openings, one shared manuscript |
| **Decoy names** | Muḥammad-‘Alí is not found near Nabíl-i-Akbar more often than other compound names are (one-sided tail above .01, or fewer than two families) |
| **The Báb's Writings** | "Nabíl-i-Akbar" turns up there. If the title is later, as I understand, the count should be zero. Any hit means the name rule needs checking. |

The decoy test is the independent falsifier. It leaves out the two Tablets, the notice and copies of the notice. Its units are not fully independent, so the tail is a screening limit and not a probability that the proposal is true.

**Company kept.** As a secondary check, the script compares the other people and places in each Tablet with those in Tablets to each catalogued Nabíl-i-Akbar or Muḥammad-‘Alí. It first tries this on unrelated recipients, with their own names removed. Unless it finds the right partner among 20 at least 20% of the time (chance is 5%) in 50 or more trials, ignore the result. It never affects the decision. Many recipients are tried, so one good rank means little.

## Reading the decision

The script reports the first line that applies.

| `decision` | Meaning |
|---|---|
| `self_check_failed` | An invented example was misread. Fix the script first. |
| `check_catalogue_ids` | A supplied opening was not found in its Tablet |
| `notice_not_read_as_described` | The notice, or one of its names, was not found. Read BH00383 directly. |
| `contradicted_by_catalogue` | See `against` in the results |
| `addressees_not_established` | At least one Tablet has no sign of being addressed to the person proposed |
| `other_pairs_fit_as_well` | The proposal is not unique |
| `no_independent_link` | Best pair, but no third letter supports it or the decoy test failed |
| `lead_for_source_reading` | Worth reading in the sources. **This is not an identification.** |

An identification still needs what the plan asks for: a contemporary heading, correspondence, an authorized statement, or a dated copy naming the recipient.

## Limits

- Nothing has been executed. I traced the invented examples by hand only.
- Nearness is not grammar. Two people in one sentence may be unconnected.
- Persian یا also means "or", so some calls will be false.
- Being called in a Tablet is not the same as receiving it. Long Tablets call many people. An opening call matched the catalogue in 671 of 847 cases in [series 91](../landscape/map.md).
- Letters that address someone as جناب without a call are found only through the catalogue.
- Titles outside the short name list are missed. `not_searchable` means a catalogued recipient could not be turned into Arabic forms, not that no letter exists.
- Adjacent manuscript entries can reflect a copyist's order. An unlisted text may lie between them.
- Dates are compared by year, and only years written as 1840–1899 are read.

## Running and reading

`python3 -B persons.py RAW OUT`

1. `results.json`: start with `decision`, `against` and `targets`. The recipient fields there may settle the question quickly.
2. Read BH00383 at the coordinates under `notice`, with the paragraphs on either side.
3. `passages.tsv`: coordinates of every passage naming both people, calls in the two Tablets, repeated openings and shared wording. Open these in the source.
4. `texts.tsv` and `pairs.tsv`: candidate texts and rival pairs (up to 200). `names.tsv`: counts by author, places and origins beside each name, and the decoys.

Recipients and dates are copied from the catalogue. No Tablet wording is written to `OUT`.

Changes made after seeing results belong in a second version, reported separately.
