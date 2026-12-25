# Who reports that a Tablet was copied or carried somewhere?

Written before any run of [`deliver.py`](deliver.py). Only the notes in this folder were read. The corpus and catalogue were not available, so **this note has no findings from them**. It sets out a question, fixed rules and a way to check them.

## Short answer

**The notes contain the instruction in BH00383. They contain no report that anyone followed it.** Whether the corpus has such a report is open until the script is run and the passages are read.

The quoted sentence at BH00383 ¶6 says that two epistles are one and should be gathered in one volume ([plan](../one-volume/plan.md)). According to the plan, the context suggests taking them on a visit to the land of Khá. That is one witness to a direction. It does not show that a volume was made, carried or received.

## Evidence and analogy

| Statement | Standing |
|---|---|
| BH00383 ¶6 directs that two epistles be gathered in one volume | Evidence, quoted in the plan |
| They were to go to the land of Khá | The plan's reading of the context. Check it in the original. |
| The two epistles are identified | Not shown. The plan leaves this open. |
| Another Tablet reports copies being sent | Evidence of the practice, once read. Only an analogy for BH00383. |
| Two candidate Tablets stand side by side in a later codex | Compatible with the instruction. A compiler could have grouped them for other reasons. |

## Is this new?

Mostly. The [map](../landscape/map.md) lists two copying directions, one referring back to the other (series 32), and shared orders of works in manuscripts (series 51 and 52). [Units](../ordered-pieces/units.md) looked for directions to combine pieces of text. None of these summaries describes a census of copies being moved. Passages from series 32 may reappear and should be treated as known.

## The distinctive predicate

**A copy of a writing is sent, carried or delivered.** A copying word (سواد, نسخه, رونوشت, استنساخ, or صورت directly before a writing) must stand within 12 words of both a word for a writing and a verb of movement.

"Sent" alone is a poor guide, because the same verbs describe revelation and the sending of messengers. A copying word points to a physical document.

| Label | Rule | Order in the top 30 |
|---|---|---:|
| `copied_and_moved` | The predicate above | 1 |
| `carried_named` | Movement of a writing identified by title or addressee, with a place | 2 |
| `copied` | A copying word and a writing, with no movement | 3 |
| `carried_other` | "This Tablet", or a writing with a bearer, moved with a place | 4 |

Within a label, passages are ranked by a fixed score:

- **Writing:** title 3, addressee 2, "this" 1, letter −2
- **Place:** named or lettered place 2, general place 1, "to" the place 1
- **Other cues:** bearer 1, completed action 1, third-party cue 1, arrival only −1

Ties are broken by a fixed hash. The score only sets the reading order.

The main census covers Bahá'u'lláh and the Báb. ‘Abdu'l-Bahá is searched only for confirmation of BH00383.

### False friends

| Looks like | Usually is | Handling |
|---|---|---|
| سواد الوجه, السواد الأعظم | Blackness; the multitude | Set aside, some used as comparisons |
| ارسلنا الرسل | Sending messengers | Dropped |
| نام برد, ایمان آورد | "Named", "believed" | Dropped |
| نامه … رسید | A letter arriving | Kept out of the named labels |
| قم, شام, فارس, بصره | "Arise", evening, rider, "his sight" | Needs a cue such as "to" or "land of" |
| ایقان, لوح اقدس, لوح مقصود | "Certitude"; "most holy Tablet"; "the desired Tablet" | Not used as titles. كتاب ايقان is. |

## What counts as an independent witness

Pairs must concern the same writing and the same named place. Pairs that share six consecutive words are treated as one text, unless those words occur in more than four families.

| Scope | Level | Conditions |
|---|---|---|
| Across works | `stronger` | Same title, different families, different catalogued recipients, no codex in common |
| Across works | `partial` | One of these is missing or unknown, or only the addressee is shared |
| Within a work | `two_voices_possible` | Different paragraphs, and only one has a third-party cue such as "they wrote" |
| Within a work | `same_voice` | Different paragraphs, no sign of a second speaker |

Two passages in one work are weak witnesses unless someone else is speaking in one of them. The cues only suggest where to look. A person must decide who is speaking and whether both passages concern the same journey. Two Tablets to one addressee may also be different Tablets.

## Was the instruction in BH00383 followed?

The script first has to find the instruction in BH00383. If it cannot, an empty result means little. It then searches Bahá'u'lláh and ‘Abdu'l-Bahá outside that family.

| Grade | What was found |
|---:|---|
| 3 | A writing gathered in a volume, with "two" nearby or both names in the paragraph |
| 2 | A writing gathered in a volume; or both names near a writing and an act; or six words of the instruction repeated |
| 1 | A writing copied or moved near Khá or Khurásán. Bahá'u'lláh only, as background. |

A `possible_report` needs grade 2 or 3, a completed action, no negative, and a catalogue date that is not earlier than BH00383. Undated texts stay in and are marked.

**What would confirm it:** a passage by or quoting someone else, saying that these two epistles were put together or taken to Khá, and identifying them. A general mention of binding Tablets is not enough.

### The manuscripts

The script also applies the adjacency test frozen in the [plan](../one-volume/plan.md). It lists candidate Tablets to Nabíl-i-Akbar and to anyone named Muḥammad-‘Alí that are neighbours in one codex, and the neighbours of BH00383 itself. Candidates dated after BH00383 are removed.

- `strict` needs a known end, with the next work starting on the same or next page.
- `consecutive_items` means consecutive item numbers.
- `possible` means neighbours in the index with an end or side missing.

For comparison, it reports how many neighbours would be expected if each codex were in random order (2ab/n for a codex with n entries, a of one kind and b of the other). Compilers group by recipient, so an excess would not be surprising. It is a description and not a test of the instruction.

## Blind reading of the top 30

The packet has at most 50 items in a fixed shuffled order: 30 census contexts, up to 10 follow-up passages and up to 10 comparisons. The comparisons are false friends and ordinary dispatches. Census and follow-up items that share wording under the six-word rule appear once. Each group takes at most two items from a family.

To keep source wording out of OUT, the packet holds coordinates only. This command prints the original words in the terminal, with the record numbers hidden, and saves nothing:

`python3 -B deliver.py RAW OUT --read`

Two readers work separately, each with their own copy of `marks.tsv`, before anyone opens `key.tsv`:

- **0** Not about copying or moving a writing
- **1** A writing is copied or moved, but it is not identified or has no destination
- **2** A direction or wish that an identified writing be copied for, or taken to, a place
- **3** A report that this was done
- **4** A report that this was done, given by someone other than the main speaker

They also mark whether two writings are put in one volume. For level 3 or 4, or a "yes" on the volume, read the whole paragraph and a second witness, then translate literally.

Report how many of the 30 both readers placed at 3 or 4, how often they agreed exactly, and every disagreement. If both readers place more than 2 of the 10 comparisons at level 2 or above, the scale is not separating the cases and should be revised. That limit is a convention. The top 30 are the best-ranked passages and not a random sample, so their success rate does not apply to the rest.

## Outcomes in `results.json`

| Outcome | Meaning |
|---|---|
| `self_check_failed` | A sample sentence was misread. Correct the script first. |
| `not_calibrated` | The instruction in BH00383 was not recognized |
| `candidates_need_reading` | There are passages to read. This is not a finding. |
| `no_candidate_under_these_rules` | Nothing of this form was found. That is not proof that none exists. |

If no follow-up passage survives reading, say: "This census found no later report that the instruction in BH00383 was followed."

## Limits

- The script has not been executed. Thirteen invented sentences test the labels on every run. I traced them by hand only.
- Nearness is not grammar. A verb within 12 words may govern something else.
- Reports are missed if they say only "it arrived", are split across paragraphs, or say "write it out and send it" without a copying word.
- Titles come from a short list written from general knowledge. The script reports catalogue titles that match, but does not decide which record is meant.
- Lettered places are equated with cities only for Khá, Ṭá, Ṣád, Yá and Sirr. Other letters keep neutral labels.
- ارسل without vowels can be "he sent" or "send!". It is marked `unclear`.
- Hijri years are converted roughly. A date range that overlaps BH00383 is marked `overlap`.
- Manuscript entries in unfamiliar forms are counted and listed. Entries may be fragments, and works missing from the catalogue could lie between two neighbours.
- `format.csv` and the scripts and studies linked from the notes were not in the folder. Column names follow the written description. `forms-index.tsv` is not used.
- Changes to the word lists after seeing results belong in a second, separately reported version.

## Running it

`python3 -B deliver.py RAW OUT`

Read the output in this order:

1. `results.json`: `summary`, `self_check`, `calibration`, then `inputs`. The catalogue counts should match inventory v6.01, and paragraph lengths should agree with `records.tsv`.
2. The blind packet, using `--read` and copies of `marks.tsv`. Then `key.tsv`.
3. `followup.tsv`: every possible echo of BH00383, with possible reports first.
4. `witnesses.tsv` and `volumes.tsv`: paired passages and neighbouring manuscript entries.
5. `coordinates.tsv`: every census passage by record, paragraph and word. Rows with the same `context` number share wording.
