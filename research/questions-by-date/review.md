# Does a question that names a work point to a later answer?

**Not known yet.** The corpus files were not in the folder, so neither `response.py` nor the new `check.py` has been run. This page audits the first by reading it, compares the literary forms, and explains the second.

Three things matter most:

1. `response.py` can give a passage **another Tablet's date**. Its result depends on dates, so this has to be measured before the result is used.
2. It treats "reflect on the purpose of that Book" as a question. A direction like that suggests the explanation **already exists**, which is the opposite of what is being tested.
3. It ignores the `split` column, so running it on the full RAW **opens every holdout**.

## Errors in `response.py`

Found by reading the code. How often each occurs is unknown. Where a name is given in the last column, `check.py` counts it under `audit_of_response_py`, using its own title list.

| Lines | What happens | Effect | Count |
|---|---|---|---|
| 612–614 | The date is looked up under the family label first, then under one chosen passage. The explanation itself may be in a different version. Families can cross authors | Earlier and later can be reversed, and `sets.csv` can print one record beside another's date | `records_given_a_borrowed_date`, `records_given_a_different_date`, `records_moved_to_a_certainly_different_time` |
| 574, 581 | A work is recognised as itself only if its own ID or its family label matches. Other versions in the family stay in | A book can "explain" itself, and versions of the example pair can enter the test | `other_versions_of_the_work_kept` |
| 52 | كتاب بيان فرموده, "has explained in the Book", is read as the Book of the Bayán | False titles, in the very phrase used for explaining | `verb_read_as_the_bayan` |
| 208–209 | هر چه باشد ("whatever it be") and اگر چه بوده ("although it was") are read as questions | False questions | `relative_chih_read_as_question` |
| 138, 206 | The same for هر كدام ("each") and چرا كه ("because") | False questions | `each_read_as_which`, `because_read_as_why` |
| 144–145, 224 | سائل is always "questioner". In prayers it is often "petitioner". This rule overrides all others | Explanations and passing mentions are lost as "reported questions" | `petitioner_read_as_questioner` |
| 142, 212 | Hamzas are removed before the test for إلّا ("except"), so ألا ("lo") cancels a question too | Missed questions | Not counted |
| 195–200, 238 | معنى ("meaning") counts only directly before the title, and never as an answer in place. `response.md` says within 10 words | "…? Its meaning is…" stays an open question | Not counted |
| 640–648 | Questions whose answers cannot be dated still count in the total | `MINORITY` can result from missing dates alone | See `places` in its own output |
| 358, 651 | Repeats are removed only between a question and an explanation | One excerpt used in several Tablets can count as several questions or explanations | Compare the two `families_…_removing_repeats` entries |

Two choices are documented but limit what the test can show:

* "You asked about…" is never tested (line 651), although it is the plainest kind of question about a named work.
* A question with only later explanations is dropped (line 364). That is the simplest form of the claim. `check.py` has the same limit, because one side alone cannot show an order.

**No fault found** in the relabelling test, the interval formula, the handling of ties, or the coordinates. I worked its own invented examples through by hand and they should pass.

The method is fixed, so I have not changed it. To protect the holdout, remove the held-out families from copies of **both** `records.csv` and `forms.tsv` before running it.

## The literary comparison

The first four rows come from general knowledge and were not checked against texts here. The last uses [inspection.md](../one-volume/inspection.md).

| Form | Who asks? | Where is the explanation expected? |
|---|---|---|
| Reply letter: "as to what you asked about…" | A correspondent | In the next sentences |
| *Questions and Answers* on the Kitáb-i-Aqdas | Zaynu'l-Muqarrabín | Directly after each question. It is later than the *book*, not than a question in another Tablet |
| Commentary written on request | A correspondent | The commentary is the answer. The named text is older |
| Qur'anic وما أدراك ما…, "what will tell thee what … is?" | The text itself | Directly after. A remark attributed to Ibn ʿUyayna, which I recall from Bukhārí, says this wording is followed by an explanation and وما يدريك is not. **Check the reference** |
| BH00085 ¶¶25–26, "refers the reader to the purpose" | Perhaps nobody | If it is a direction, the explanation should already be available |

So the usual forms put the answer **in the same text**, or point back to something that exists. An answer in a later Tablet would be the unusual case and needs its own evidence.

**The example pair does not supply it.** Both Tablets are dated about 1889, so neither is known to be later. They also cite nearly the same words on another subject (¶26 and ¶65), which a common source would explain. "Refers the reader to" is the inspector's phrase, and the passage still has to be read.

### Keeping three explanations apart

| Explanation | What it predicts | What would count against it |
|---|---|---|
| **Dependence**: the later text answers the earlier | It quotes or echoes that question in uncommon words, or says it is replying | The same words are found in many works, or in the earlier explanation as well |
| **Convention**: of the genre or of editors | The same markers and formulas appear around passing mentions too. Headings and copying order vary between sources | A difference that remains against matched mentions |
| **Novelty**: something new is said about the work | An idea found in neither the question nor earlier explanations | An earlier parallel. New *wording* alone does not show a new idea |

A new explanation need not be an answer, and an answer need not be new.

## What `check.py` does

It uses the written forms wherever a hamza changes the sense.

| Use | Markers |
|---|---|
| Purpose | مقصود، مراد، منظور، مقصد followed by از، من، اين، آن or the title |
| Meaning | معنى before "this", "that" or the title |
| Gloss | يعنى، أعنى، عبارت از |
| Opening an answer, used only within the same text | اعلم، بدان، بدانكه، جواب |
| Left out | أي ("that is"), because without marks it looks like أيّ ("which") and Persian اى ("O") |

**Questions** are the writer's own, or reported ones tied to the title by a word such as "about". Directions to reflect are counted separately and never tested as questions.

**Dates** come only from the passage's own record. Approximate dates are widened by two years each way. "Later" means the ranges do not overlap. Passages dated before the named work existed are set aside, using deliberately early years from general knowledge. The test is repeated with exact dates only. That repeat is reported but does not decide anything.

**Repeated excerpts** are reduced to one. Two passages on the same title that share eight words in a row count once, at the earliest dated appearance. An explanation is dropped as a copy only when its explanatory marker lies inside the shared words, so an answer that *quotes* its question is kept.

**Holdout.** Split 4 is closed: no passage, role, date or score from it is reported. The brief did not say which split is reserved, so **confirm this before running**. It is `held_out_splits` at the top of the script.

### Two separate tests

1. **Same text.** Are explanatory markers commoner after a question than before it, in equal stretches of 48 words, leaving out the 12 nearest the title? Passing mentions give the usual balance.
2. **Later Tablet.** For each open question, take the closest later explanation in wording and the closest earlier one, and subtract. Compare with up to five passing mentions of the same work, by the same author, in the same language label, dated within two years.

`response.py` asks which way the single best match points. This asks how much closer the later side is. Shared settings keep the same values so that they cannot explain a difference between the two.

| `explained_in_a_later_tablet` | Meaning |
|---|---|
| `LATER` | Questions lean to later explanations more than mentions do, p ≤ .025, and still do without any one title |
| `EARLIER` | The reverse, by the same standard |
| `NO_ORDER` | Neither, although planted answers were detected |
| `TOO_WEAK` | Planted answers, made with half the words of a real explanation, were missed too |
| `TOO_FEW` | Fewer than 10 sets or 4 titles |
| `DATES_UNREAD` | More than 20% of stated dates could not be read |

`explained_in_the_same_text` gives `AFTER`, `BEFORE`, `NO_ORDER` or `TOO_FEW`.

**Expected before seeing any data:** `AFTER` in the same text, and `NO_ORDER` or `TOO_FEW` for later Tablets. This follows from the forms above and may be wrong.

### Wording labels in `pairs.csv`

| Label | Rule |
|---|---|
| `quotes` | Eight words in a row shared, with the explanatory marker outside them |
| `echoes` | A four-word phrase shared that occurs in at most three open families |
| `formula` | Shared phrases, all of them commoner than that |
| `none` | No four-word phrase shared |

Phrases containing title words do not count towards `echoes` or `formula`. `phrases_found_nowhere_else` measures new wording among the open records only. These labels are leads for readers and decide nothing.

## What may be claimed

"A question about a named work points to a later answer" needs **all** of these:

1. `LATER` from `check.py` and `FOLLOWED` from `response.py`.
2. `usable: true` in both, and no question or chosen explanation in `response.py`'s `sets.csv` whose date came from another record.
3. Two readers of Arabic and Persian, working separately from full paragraphs without dates, IDs or labels, agree that the passage asks and that the chosen text answers it. `readers.csv` lists the passages in mixed order.
4. The same result on the holdout, opened once, with nothing changed.

If the holdout shows no order or the reverse, the claim fails. If it is too small to decide, the claim stays unconfirmed. Even success would show a literary tendency, not intention or authority.

## Limits

* Few questions may survive these rules. `TOO_FEW` is quite possible and would not count against the idea.
* An answer that never names the work is invisible, as is one without a listed marker.
* A question answered in place without a marker is treated as open. Readers must catch these.
* "Ask of God" can look like a reported question. بدان can mean "to that" as well as "know".
* Stock phrases of eight words around a title can merge different passages. This loses evidence but does not invent it.
* A reply that reuses an old explanation counts at the older date.
* Catalogue dates may have been inferred from the references being tested. The `Notes` column should be checked for every pair relied on.
* The catalogue's author label cannot tell Bahá'u'lláh's words from those of a secretary or a quoted letter.

## Running it

`python3 -B check.py RAW OUT`

It uses `catalog.csv`, `records.csv` and `forms.tsv`, and will not overwrite its own results. OUT holds counts and coordinates, no source wording. I traced the built-in examples by hand. Their first real test is the run itself, and any failure appears under `problems`.

| File | Contents |
|---|---|
| `result.json` | Results, audit counts, settings and input hashes |
| `titles.csv` | Counts for each title and author |
| `passages.csv` | Coordinates, role, marker and date of each mention |
| `sets.csv` | Questions, matched mentions and scores |
| `pairs.csv` | Closest explanations for each open question, with wording labels |
| `readers.csv` | The same pairs without dates, order or labels |

**Next step:** confirm the reserved split, run `check.py`, and look at `problems`, `unread_date_shapes` and `audit_of_response_py` before either test result.
