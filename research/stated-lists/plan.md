# Are there enough numbered lists to test?

**This plan asks only whether the study proposed in [assessment.md](assessment.md) can be done.** It counts places where a text states a number and then numbers the items. It says which of them have another typed version. It does not ask whether words are missing, and it proposes none.

**Nothing has been run.** I wrote the rule and [scope.py](scope.py) from the description of the data. RAW and `format.csv` were not in this folder, so I have seen no counts and no original passages. The settings below are choices made in advance, not values fitted to the texts.

## Evidence and analogy

* **Evidence.** In one place an author reconciles two numbers, eighth and tenth, by naming entries left out of the ordinary count (assessment.md:15–39).
* **Analogy.** A list that says “first, second, fourth” after “four” may also lack an entry. The resemblance is a reason to look. It is not support.
* **What this check adds.** A count of places to look at. A large count would not favor the idea, and a small one would not refute it.

## The rule

A place qualifies when all of these hold in one paragraph:

1. A number from 3 to 19 is stated, in Arabic words, Persian words or digits (0–9, ٠–٩, ۰–۹).
2. An ordinal for first or second follows within 60 words. The nearest number before it is taken as the total.
3. At least one higher ordinal follows, each within 250 words of the last. No ordinal above the total is counted.

The same rule applies to every record. The language field is approximate and plays no part.

**Spelling.** Vowel signs, hamza seats, joiners and outer punctuation are ignored for the search. Attached و ف ب ل ك and the article are allowed on Arabic forms, and only و on Persian ones. Otherwise بهشت, “paradise”, would count as eight. The written forms are kept for the reader.

**Not used:**

| Left out | Reason |
|---|---|
| نه, ده, ست, ثلث, بسته, and عشر alone | Common words or fractions with the same letters. Their number is reported |
| Parts of larger numbers, such as 23, 103 or 300 | The stated number is not 3 to 19 |
| A digit that opens a paragraph | It may be a paragraph number |
| Ordinals after واحد, ربيع, جمادى or نقطة, and in “gate … of unit …” | Addresses, months and a title |

خمس, سبع, تسع and ثلثة are used but flagged, because they can also be fractions or other words.

**Example, on an invented sentence from assessment.md:157.** For “four watchmen: the first … the second … the fourth”, the number is word 2 and the ordinals are words 4, 7 and 10. The third is absent, and a later one is present. The script checks this and seven other invented sentences each time and stops if any result differs.

## What each place is called

| Status | Meaning |
|---|---|
| Complete | Every ordinal up to the total is present |
| Short, inside | One to three absent, and a later ordinal is present. The position is known |
| Short, end | One to three absent at the end |
| Larger gap | More than three absent. Recorded, not scored |
| Longer than stated | The next ordinal after the total follows |
| Unclear | An absent ordinal occurs elsewhere in the paragraph or in the next three |

**“Short” describes the ordinals, not the list.** A last item introduced by “and” leaves the ordinals short and the list whole. Only readers can tell the two apart. If a list opens without “first”, that alone is not called a gap.

## Another version in the same family

Two records belong to one work family when they share the main catalogue number. A version is matched when a run of six words before the number and another after the last ordinal both occur in the other record, once in each record, in the same order and not much farther apart.

The script does **not** report whether the versions differ inside the list. That is the outcome of the later test, and seeing it now would spoil the test. A typed version is also not a second witness: it may come from the same copy, or have been corrected by a typist (map.md:203).

Places in one family that share words beside the list count as one passage. It is called short if any of its versions is short, since each version is judged by its own words.

## Exclusions kept from the assessment

| Record | Paragraphs set aside |
|---|---|
| BB00001 | 341 |
| BH00164 | 15–16 |
| BH00415 | 19 |
| BH01252 | 4–5 |
| BH00051 | 52 |
| BH00020 | 22–27 |
| BH00132 | 7–37. The assessment names 7, 35 and 37, and I excluded the whole stretch |

I added three precautions. One paragraph on each side is also set aside, since paragraph numbers can shift between revisions (map.md:215). So is any paragraph, in any record, that shares eight consecutive words with a named passage. If one version of a passage is excluded, all its matched versions are.

**Four exclusions cannot be applied yet**, because this folder gives no catalogue number for them: *Aqdas* ¶29, and the cases from series 158, 249 and 272 (assessment.md:58). The script lists them and does not guess. Someone with the source guide should look them up and add them to `NAMED` in `scope.py` before the shortlist is opened.

## The funnel

`funnel.csv` gives each step separately for the Báb, Bahá’u’lláh and ‘Abdu’l-Bahá:

1. Records, paragraphs and words
2. Stated numbers from 3 to 19, and paragraphs that contain one
3. Those paragraphs with two different ordinals
4. Lists found by the rule
5. Lists set aside because of the assessment
6. Distinct passages, by status
7. Short passages, at most two from a family
8. Short passages with a matching version, before and after the same limit
9. The shortlist

‘Abdu’l-Bahá’s texts are counted for comparison and never shortlisted.

## Files and who may open them

| File in OUT | Contents | For |
|---|---|---|
| `funnel.csv`, `summary.json` | Counts, settings, input hashes, data problems | Everyone |
| `shortlist.csv` | Code, language and length only | Everyone |
| `private/reader.txt` | The excerpts in their written forms, with numbered words | The two readers. **The only file with source text** |
| `coordinates.csv` | Every place: record, paragraph, word positions, status, versions | The coordinator only, until the readings are saved |

Word and paragraph positions start at 1, as in `forms.tsv`. `coordinates.csv` can show that one version is complete where another is short, so nobody who will predict words should see it.

The shortlist holds up to 20 short and 20 complete passages, at most two from a family, in a fixed scrambled order. Short passages with a matching version come first, then those with a gap inside. If there are fewer, it stays shorter. Families in split 4 are counted but not shown, so that some places are still unread when the test itself begins.

## First inspection

Two people who read Arabic and Persian work separately, without being told the purpose. They mark the stated number and where each item begins and ends. The wording may still reveal the source, so ask whether they recognized it.

A passage is **confirmed** only if both agree on the number and on the items, and the items themselves fall short by one to three. Report gaps inside and at the end separately. Report how many complete lists were read as short.

## Deciding about photographs

| Result, for the Báb and Bahá’u’lláh together | Decision |
|---|---|
| Fewer than 20 short passages, at most two from a family | “Could not test” with this rule. Request nothing |
| 20 or more, but readers confirm too few to expect 20 in all | The same |
| 20 or more expected, fewer than 20 confirmed | Prepare another packet with the same rule and order. The script makes only the first, so this needs a small addition |
| 20 confirmed | Ask where independent copies of those passages exist, then request the photographs |

The number to use is the funnel row “Short, at most two from a family”, in the column “BB and BH”. To estimate the total, multiply the short passages by the share that readers confirmed, separately for the two kinds of gap. The thresholds in the assessment stay as they are.

Two needs of the assessment are not measured here: the 20 matched unnumbered lists for Part A, and complete lists elsewhere by the same author for Part B. Both need readers.

## What the rule will miss

* **Lists joined only by “and”.** I do not know how common they are. The gap between steps 2 and 4 of the funnel shows how many stated numbers were left unexamined, not how many lists were missed.
* **Totals given after the list**, lists that run across paragraphs, and numbers in unlisted spellings.
* **Wrong totals.** The nearest number may count something else.
* **Quotations across families.** A passage quoted in another work is counted there again.

A low count therefore means that this rule finds too few. It does not mean that the collection has too few. Any wider rule should be a new plan, with these results kept.

## Running it

```sh
python3 -B scope.py RAW OUT
```

It needs Python 3.9 and no packages, and reads `records.csv`, `forms.tsv` and `records.tsv`. The abjad values in `forms-index.tsv` are not used. OUT must be outside RAW and must not already hold results.

Before using the counts, check in `summary.json`:

* `input_notes`, for rows that could not be used
* `layout_check`, for records whose paragraph lengths differ between the two files
* `excluded_passages_not_found_in_raw`, which should be empty
