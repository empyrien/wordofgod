# What do the two verses of BB00461 ¶8 refer to?

This is a source review and a fixed search plan, written before any corpus result was seen. I read three files: `original.txt`, `silks-plan.md` and `inscriptions-plan.md`. There was no `format.csv` in the folder, so the input layout follows the written description. `study.py` has not been run.

The subject is the wording and where it comes from. Nothing here is a recommendation to do what the text describes.

## The passage

After a formal close in ¶7, ¶8 begins again with "then take the pen". The part that matters is words 33–60:

> اکتب شعر الاول یوم الخمیس علی حریر الخضرآء مع عشر عینات و اجعله عندک ثم اکتب شعر الثانی فی یوم الثلثآء و اغسله بالمآء و اشربه علی حبک

Literally: "write the first verse [or poem] on Thursday on green silk with ten ʿayns, and keep it with you; then write the second verse on Tuesday, wash it with water and drink it, for [or upon] your love".

## What the words establish without interpretation

1. **No verse is supplied.** شعر occurs twice in the eight paragraphs, both times in ¶8 (words 34 and 49), and no poem is quoted or introduced.
2. **The two verses are treated differently.** Green silk, the ten ʿayns and keeping belong to the first. Washing and drinking belong to the second. Thursday goes with the first and Tuesday with the second. A source that gives both verses the same colour and letters does not match.
3. **The ten ʿayns are not shown or explained.** The text gives a number and a letter name. It does not say where they go, what they stand for or whether they form a row.
4. **Only one colour is named.** No colour order can be tested here.
5. **"A hundred and its equal and its third" is not a whole number** if read as a sum. Neither 100 nor 200 divides by three. The unmarked letters of عدلها and ثلثها can also be read as commands, "even it out and triple it", which would match the commands around them. The text does not settle this.
6. **¶8 may be a postscript or a separate piece.** ¶7 is a complete closing doxology. ¶¶4–6 address a crowd ("O concourse"), while ¶8 addresses one person ("with you", "your request").

### Cautions about the transcription

At least six words look like slips: فعیله, لجمعین, الرج and اجمغین in ¶3, اللهمن in ¶6, and الاوام in ¶8, where الانام ("mankind") is expected. An image of the manuscript should therefore be checked for عینات, ثلثها and شعر before much is built on them. شطر ("half", "hemistich") is close in shape to شعر, so the search includes it.

"First verse" is itself a slightly free translation. شعر usually means poetry or a poem, and بیت is the usual word for a line. The phrase شعر الاول also lacks the expected article, as does حریر الخضرآء.

## How likely is an external referent?

"External" covers several different claims, which need separate answers.

| Possibility | Support in the words | What would settle it |
|---|---|---|
| Outside the supplied text | Strong: two definite verses, neither given | A fuller witness containing them |
| Known to the recipient, from an earlier letter or an enclosure | Good: one addressee, "that hundred", and a bearer of the letter in ¶5 | The recipient's letter, or a manuscript with an enclosure |
| An older text with a named authority | Some: "according to the ruling of the lord of [mankind] … God's proof over Arabs and non-Arabs" | A quotation with the verses and an attribution |
| Another work by the same author | None direct | A parallel in another catalogue family |
| Lost or damaged text | Some: the break at ¶8 and the slips | A second witness |

The attribution is weaker than it first looks. It comes before "write the first verse" and may belong only to the "inscribed book" clause. "God's proof" suggests a Prophet or Imam, but no one is named.

My judgement, not a calculated result:

- **Outside the supplied text:** close to certain, if the transcription is complete.
- **An independent, older original:** open, and no better than even. Something shared privately between writer and recipient explains the same words equally well.

## The main limit of a corpus search

The corpus holds the writings of three authors. An older hadith, poem or manual would not be in it, except where one of them quotes it. So:

- A match in the Báb's other works is a parallel by the same author, not an independent source.
- A match in Bahá'u'lláh or 'Abdu'l-Bahá is probably later. It may preserve a shared source, but cannot be assumed to be one.
- Only a passage that names or quotes an earlier source points to an independent original.

A failed search therefore says little about whether such an original exists. If *p* is the chance beforehand that one exists, and *q* is the chance that this corpus would quote it recognisably, the chance after a failed search is *p*(1−*q*)/(1−*pq*). Starting from 0.5, that gives 0.47 if *q* is 0.1 and 0.33 if *q* is 0.5. These values only illustrate the formula, since *q* is unknown.

## Analogues in the two plans

I know these passages only from the plans' descriptions.

- **BB00004 ¶400** is reported to pair green silk and red silk with devotional verbs. It shares green silk with our passage, but no numbered verses, weekday or ten ʿayns are reported.
- **BB00004 ¶512** is reported to say what to inscribe on four stones. It is closer in form, since it joins a surface to a text, but again no first and second verse are reported.

Both are analogies. They show that the author elsewhere links materials with words, and they do not identify these verses. The colour orders in the plans should not be carried over to a passage with one colour.

As a method, the plans allow many routes to a match: 24 orders, several directions, windows of up to 150 words, and colour words added after earlier results. Any later claim should state how many routes were tried. This study tests no order and uses no letter values.

## The fixed search

Spelling is folded (hamza, yāʾ, kāf, tāʾ marbūṭa, vowel marks), and common joined prefixes are allowed. The lists are in `study.py` and should not be extended after results are seen.

| Term | What counts |
|---|---|
| First verse | شعر, بیت, شطر, مصرع or مصراع directly beside a word for "first" |
| Second verse | The same noun beside "second" within 150 words, or "second" alone within the next 40 |
| Colour | Green, counted separately from white, yellow, red, black and blue |
| Letter group | A number from three to ten directly before a plural letter name; ten ʿayns counted separately |
| Example | One letter written three or more times in a row, or هکذا, صورته or مثاله |
| Verbatim reuse | Any four consecutive words of ¶8, ignoring "and"; only sequences with a distinctive word count as a trace |

Silk, Thursday and Tuesday are reported as supporting details. "These two verses" (the dual) is listed as a lead only. Washing and drinking are left out because they were not among the requested features and are likely to be too general.

Known false matches are separated in advance: "the first House founded" (Quran 3:96), since بیت also means "house"; "twelve springs" (Quran 2:60 and 7:160), since عین also means "spring"; and the double ع ع, which is too short to count as a row. These Quran references are from memory.

### Grades

- **Complete:** first and second verse, colour, letter group and example, all within 150 words of the first verse.
- **Partial:** first and second verse, with a colour or a letter group.
- **Pair only / no pair:** kept for the comparison below.

BB00461 itself should grade as **partial**, because it gives no example. This is the control. If the script does not find it, the result is "not assessed".

### A decisive quotation

A complete match is only a candidate. On reading, it must meet all of these:

1. It lies outside the BB00461 family.
2. It gives the words of both verses, or enough to identify them.
3. It attaches the colour and the letter group to the first verse, not merely nearby.
4. It shows or describes the letters that accompany the verse.
5. It names or quotes a source that does not depend on BB00461.

A passage that meets 1–4 but not 5 is a strong parallel of unknown direction.

### A failed trace

The trace fails if, outside the BB00461 family, there is no complete or partial match, no "two verses" lead with a colour or letter group, no ten ʿayns and no distinctive reuse. It also fails if every candidate is rejected on reading. The conclusion would then be: "no quotation of the source was found in this corpus with these terms". It would not be that no source exists. Words run together without a space, paraphrase and unlisted synonyms would all be missed.

## A useful comparison

The script lists every "first verse" in the corpus. For each one outside the BB00461 family, a reader marks whether the verse is given in the same record and whether a source is named. This shows how often these authors mention a numbered verse without quoting it, and what it then refers to. Report it as a plain fraction of catalogue families. With few cases it is a description, not a probability.

Two readers should mark the contexts separately and record disagreements.

## Output

Run as `python3 -B study.py RAW OUT`.

- `counts.json`: counts by author panel, records and families, with the control and input checks.
- `coordinates.tsv`: record, paragraph and word positions, with distances from each first verse to the other terms.
- `private_contexts.tsv`: the exact written words, with empty columns for the reader's decisions. Not for circulation.

Catalogue families are the unit for any comparison, since copies of one work are not independent. The outcome printed by the script is provisional until the contexts have been read.
