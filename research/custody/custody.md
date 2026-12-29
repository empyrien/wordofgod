# What had already been written about keeping the Tablets?

Written before any run of [`earlier.py`](earlier.py). Only the notes in this folder were read. The corpus and catalogue were not available, so **this file has no findings from them**.

## Short answer

**The earlier address is not recovered here.** The only coordinate I can support is the reference itself, BH00383 ¶6. Below are the places where the earlier text could be, and what would tell them apart. The script lists the passages to read in each place. If it finds none, that is the result to report.

## What the sentence says

«از قبل در حفظ الواح بآنجناب نوشته شد آنچه که تکرار ذکر لازم نه»

> Earlier, on the keeping of the Tablets, enough was written to you that it need not be mentioned again.

| Point | Standing |
|---|---|
| Something on this subject had been written before | **Stated** |
| It was written to the person called آنجناب, a respectful "you" | **Stated**, if that is the addressee. It could be a third person. |
| Who wrote it | **Not stated.** The verb is passive. It could be a Tablet or a letter from the secretary. |
| Who the addressee is | **Unsettled in this folder.** The [itinerary](../itinerary/itinerary.md) leaves it open. The script takes the catalogued recipient. |
| When, and whether it survives | **Not stated** |
| حفظ here means safeguarding | **Likely.** The sentence follows the instruction to gather two epistles in one volume. That is context, not proof. |
| The earlier text also mentioned the two epistles | **Not stated.** Assuming it would be a forced fit. |

## Where the earlier text could be

These are broad areas, not identifications. The script gives each one a level and lists `PIN:paragraph:word` within it.

| Level | Area | What must be assumed |
|---|---|---|
| A | Same catalogued recipient, dated wholly before BH00383 | The catalogue's recipient and dates are right |
| B | Same recipient, undated or with overlapping dates | Also that it came first |
| C | Similar recipient name, or no recipient but the text names Haydar (before) ‘Alí | Also that this is the same person |
| D | No recipient recorded | Also that the recipient is this person |
| X | Same recipient, later | Cannot be the earlier text. Listed as a check. |
| – | Elsewhere in BH00383 | "Earlier" would mean earlier in this letter. Listed as `elsewhere_in_target`. |
| – | Lost or not catalogued | Cannot be tested here |

Level D is large. By the supplied counts, 2,697 of 11,907 BH rows have no recipient and 3,119 have no date. A match there is weak without further evidence.

## What would tell candidates apart

| Evidence | Weight |
|---|---|
| A later letter quotes or describes the earlier one, or a copy names the recipient and date | Strong |
| The passage tells this person how to keep Tablets in general, at some length | Good. The sentence says enough was said already. |
| Same companions, errand or place as BH00383 | Good, if not a common phrase |
| The passage concerns "the Tablets" (`plural`) and not only "this Tablet" (`this_one`) | Moderate. "Keep this Tablet" may be a common closing. |
| Same speaker, such as the secretary in both | Moderate |
| Both texts in one manuscript (`shared_codices`) | Weak. The number after `~` is the gap between locators, whose units vary. |
| Shared word حفظ, or being the only candidate | Not enough. The inventory is incomplete. |

If several candidates remain level after reading, report them all.

## Keeping, memorizing and other senses

| Written form | Possible sense | Treatment |
|---|---|---|
| حفظ, احفظ, محفوظ دارید | Safeguard or memorize | Labelled by nearby words. `open` if there are none. |
| احفظ near "recite", "heart" or "children" | Memorize | `memorize_likely`, not a candidate |
| از بر + verb | Know by heart | `memorize_likely` |
| Both kinds of cue | Either | `both_possible`, kept for reading |
| لوح محفوظ | The Preserved Tablet | `preserved_tablet`, excluded unless a verb of keeping follows |
| حفظ with people nearer than writings | Protection | `people` or `prayer`, excluded |
| حفظ with laws, counsel or covenant | Observe | `observe`, excluded |
| نگاه داشتن | Keep | Included. نگاه کردن, "look", is not. |
| ضبط | File away, or confiscate | `file_or_seize`. A reader must decide. |
| مستور or پنهان + verb, سپردن, صیانت | Hide, entrust, guard | Included when a writing is nearby |

The memory sense is a real risk. In the Arabic Tablet of Aḥmad, "احفظ" is followed by a command to recite, and the authorized English has "Learn well". This is from general knowledge and was not checked here.

## Other directions of correspondence

`directions.tsv` compares custody language by author and by who is said to have written.

| Label | Meaning |
|---|---|
| `earlier_from_here` | "It was written to you before", as in BH00383 |
| `from_here` | "It was written", with no word for "earlier" |
| `you_wrote` | The correspondent had raised the subject |
| `they_wrote` | A third person, or a respectful plural for the correspondent |
| `none` | No statement about writing nearby |

Groups are the Báb (`BB`), ‘Abdu’l-Bahá (`AB`), Bahá’u’lláh (`BH`) and Bahá’u’lláh's records that contain the word خادم (`BH_servant`). For each, the file counts instructions to gather, copy, send or erase, and mentions of hands.

**A similar instruction in another direction is an analogy.** It can show that the subject was common. It cannot identify the earlier address. A `you_wrote` passage from the same recipient is more useful, since it could show what the earlier letter answered.

## Two comparisons

1. **Is a candidate surprising?** `similar_recipients` takes other people with half to twice as much surviving text and counts how many received a custody instruction. If most did, finding one for this person means little.
2. **Do such references usually lead anywhere?** `other_back_references` takes other Tablets that say custody was written about earlier. It counts how many have an earlier instruction to the same recipient, and how many have a later one. If the two are alike, "earlier" adds little. If few have an earlier one, a gap here is ordinary.

Fewer than ten cases in either is marked `enough: false`.

## Outcomes

| `outcome` | Meaning |
|---|---|
| `self_check_failed` | An invented example was misread. Fix the script first. |
| `target_missing`, `sentence_not_found`, `sentence_misread` | BH00383 or its sentence was not handled as expected. Do not use the rest. |
| `recipient_unknown` | The catalogue names no recipient. Only the wider lists apply. |
| `earlier_candidates_to_read` | Level A has passages. **Not an identification.** |
| `undated_candidates_to_read` | Nothing in A, something in B |
| `uncertain_person_only` | Only level C |
| `none_found_under_these_rules` | Nothing in A to C. It may be lost, uncatalogued or worded differently. |

## Running and reading

`python3 -B earlier.py RAW OUT`

1. `results.json`: check `self_check_failures`, `inputs`, `sentence` and `sentence_reading`. Then compare `target.recipient` with the opening of BH00383.
2. `same_recipient.tsv`: every record to this person, including those with no custody passage.
3. `reading.tsv`: up to 20 candidates mixed with instructions to other people, in shuffled order. Two readers fill it in separately. `python3 -B earlier.py RAW OUT --show PIN:PARAGRAPH` prints a paragraph with word numbers.
4. `candidates.tsv`: open after reading. It gives the level, dates and assumptions.
5. `backrefs.tsv` and `directions.tsv`: the comparisons. `census.tsv` has every place found.

`--show` prints source wording in the terminal only. OUT holds codes, coordinates and catalogue details. `wording` is a fingerprint of seven words, so repeated formulas can be counted once.

## Limits

- The script has not been executed. I traced its invented examples by hand. They run again each time.
- A writing must be within six words of the verb, or fifteen if a pronoun stands for it. Instructions spread over two paragraphs, or that never name a writing, are missed.
- Nearness is not grammar. The object, the sense and the speaker are suggestions for a reader.
- Catalogue dates are compared by year and may themselves be inferred from the contents.
- Recipients match on spelling. One person under two names is split, and two people under one name are joined.
- Passages sharing eight consecutive words with the surroundings of the BH00383 sentence are treated as copies and set aside.
- Changes made after seeing results belong in a second version, reported separately.
