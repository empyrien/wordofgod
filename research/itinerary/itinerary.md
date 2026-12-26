# Did Haydar before ‘Alí leave the land of Ṣád?

Written before any run of [`trace.py`](trace.py). Only the notes in this folder were read. The corpus and catalogue were not available, so **this file has no findings from them**.

## Short answer

**Nothing in this folder answers the question.** The notes contain no dated confirmation, no report after the journey and no earlier warning. They do not mention Haydar or Ibn Abhar at all. The script looks for all three and lists passages to read.

## What the evidence is

| Statement | Standing |
|---|---|
| BH00383 tells Haydar before ‘Alí to leave the land of Ṣád or not linger there, to consider visiting the land of Khá, and to let Ibn Abhar stay in that land | **Supplied in the request.** I have not seen the original words. The script checks for them. |
| BH00383 ¶6 concerns two epistles, perhaps to be taken on a visit to Khá | **Evidence at second hand**, from the [plan](../one-volume/plan.md) |
| He made the journey | **Unknown.** An instruction does not show that it was followed. |
| Another "Haydar" in another Tablet is the same man | **Assumption**, recorded on every row |
| Ṣád is Iṣfahán and Khá is Khurásán | **Usual reading, from general knowledge.** Not used to merge places without saying so. |
| Other people were given directions and later reported as having travelled | **Analogy.** It shows how often such reports survive, not what Haydar did. |

Three points to settle when reading BH00383:

1. **Is Khá a city?** If it means Khurásán, it is a province. An arrival in any of its towns could then be the visit, and the script would not connect them.
2. **Which is "that land"?** The script gives the last place named before the phrase. It does not decide.
3. **Who is being addressed?** If the Tablet was sent to someone else, a reply may appear in a later Tablet to that person. Tablets with the same catalogued recipient are marked.

## Names

| Code | Written form | Use |
|---|---|---|
| `haydar_before_ali` | حیدر قبل علی | Main form |
| `haydar_ali` | حیدر علی | Counted, with `name_form` as an added assumption |
| `recipient_haydar_ali` | Catalogue recipient, nobody named near the verb | Counted, assuming the addressee is the traveller |
| `haydar_alone` | حیدر | Listed separately |
| `ali_before_haydar`, `haydar_other` | Reversed or longer names | Not counted |
| `haydar_epithet` | حیدر کرار | Usually Imám ‘Alí. Not counted. |
| `ibn_abhar` | ابن ابهر | Listed separately |

Titles and places of origin beside a name are recorded, since they can separate two people. `persons.tsv` lists every catalogued recipient called Haydar or Ibn Abhar.

## Verbs, direction and speaker

Each row joins a place to its nearest suitable verb (within 12 words) and to the names near that verb (within 30).

| Column | Values |
|---|---|
| `action` | `LEAVE`, `GO`, `ARRIVE`, `STAY`, `LETTER_FROM`, `UNCLEAR` |
| `negative` | "Do not stay" is `STAY` with `yes` |
| `mood` | `direct` (told or advised), `report` (completed), `present`, `plan`, `unclear` |
| `speaker` | `calls_person`, `letter_or_report`, `quoted_speech`, `unmarked` |
| `servant_in_text` | خادم occurs somewhere in the record, so the secretary may be speaking |

Direction comes from the preposition: از or من is "from", به or الی is "to", در or فی is "in". The speaker label is only the nearest cue in the 40 words before. A reader must decide who is speaking.

| `role` | Bearing on the question |
|---|---|
| `report_left_first` | Says he left Ṣád |
| `report_second` | Says he set out for Khá, was there, wrote from there or left it |
| `warning_first` | Tells him to leave Ṣád, or not to go or stay there |
| `seen_in_first` | Places him in Ṣád |
| `contrary` | Points the other way, such as telling him to stay in Ṣád |

The column `assumes` lists what must be granted before a passage bears on BH00383. Fewer is better. Every row needs at least the same person and the same place.

## Dates

- **The date of BH00383 stays unknown.** The script discards its catalogue date on loading. It also hides the dates of passages that share ten consecutive words with it, and any Hijri year in its text.
- Other dates are kept as ranges. One passage is earlier than another only if the ranges do not overlap.
- If one person and one journey are granted, the earliest dated report gives a **latest possible date** for the instruction. If a later passage puts him back in Ṣád, no limit is given.
- There is no earliest date. Being in Ṣád at some time does not show when he was told to leave.

You can compare that limit with the catalogue afterwards. The catalogue date may itself have been inferred from the contents, so agreement would not be fully independent.

## An earlier warning

There are two places to look:

1. **Other Tablets:** `warning_first` rows. Because BH00383 is undated here, a dated warning is only shown to be earlier than other dated passages.
2. **Inside BH00383:** words such as "before" or "repeatedly" are listed by coordinate. The "before" in the name itself is skipped. از قبل can also mean "on behalf of", so each case must be read.

## Paired controls

For every other "X before Y" name in Bahá’u’lláh’s Tablets with a dated direction to go to, stay in or leave a place, the script asks:

| Question | Compared with |
|---|---|
| Is there a later dated report of the same movement? | An **earlier** report of it |
| Is there a later report for the same name? | A later report for another name mentioned about as often |

Each name, place and direction counts once. Fewer than ten such units is reported as `too_few_units`. The first figure to read is how many have a later report. **If few do, silence about Haydar means little.** These names can also cover several people. More surviving texts from later years would favour "later", which is why the second comparison is needed.

## Outcomes

| `outcome` | Meaning |
|---|---|
| `self_check_failed` | An invented example was misread. Fix the script first. |
| `target_missing` | BH00383 was not found |
| `instruction_not_recognised` | The instruction was not detected. Read BH00383 before using anything else. |
| `reports_to_read` | Possible reports of the journey. **Not a finding.** |
| `warnings_to_read` | Possible warnings elsewhere, but no report |
| `no_candidate_under_these_rules` | Nothing of this form was found. That does not prove there is none. |

**What would confirm the journey:** a passage outside BH00383, not a copy of it, that says he left Ṣád or reached Khá, has a date, and identifies him by more than the shared name. Examples are the same companions, the same errand or the two epistles.

**What would count against it:** a later report that he stayed in Ṣád, or went elsewhere instead.

## Running and reading

`python3 -B trace.py RAW OUT`

1. `results.json`: check `outcome`, `self_check_failures`, `target` and `inputs`. Catalogue counts should match v6.01.
2. Read the paragraphs listed under `target`: `python3 -B trace.py RAW OUT --show BH00383:6` prints one with word numbers. Use the paragraph numbers given.
3. Give two readers `reading.tsv` (each their own copy) and the output of `--read`. It mixes up to 30 census passages with up to 15 about other people, and hides the recognised names. Open `key.tsv` only afterwards.
4. `timeline.tsv`: dated passages in order, then undated ones.
5. `census.tsv`: every row, including copies and less likely names. `unread.tsv` lists paragraphs with a name and one of the places but no recognised movement.
6. `controls.tsv` and `places.tsv`. The second counts how often each lettered place shares a paragraph with a named city or province. That helps identify a place but does not settle it.

`--show` and `--read` print source wording in the terminal only. OUT holds codes, coordinates and catalogue details.

## Limits

- The script has not been executed. I traced its invented examples by hand. They run again each time.
- Nearness is not grammar. The nearest name may not be the traveller.
- Reports spread over two paragraphs, or that say only "he arrived", are missed. So are people identified only by a title or initials.
- ‘Abdu’l-Bahá’s texts are reported separately, as possible later recollections.
- Letters such as را and یا after "land" are usually ordinary words. Without a written hamza or article they are counted as `ambiguous`, which also loses some real references to Yá.
- `format.csv` was not in the folder. Column names follow the written description.
- Changes made after seeing results belong in a second version, reported separately.
