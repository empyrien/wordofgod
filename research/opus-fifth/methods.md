# How to run the fifth study

[plan.md](plan.md) is the frozen design. This file gives the commands and every choice the plan leaves open. It was written before any text was opened. The programs have run on invented text only.

## Commands

Run them from the repository root with Python 3.9. `RUN` is a new folder outside the repository, `COLLECTION` is `PI_browser/data/collection` at the pinned commit, and every set of replies gets a folder of its own.

```sh
python3 -B research/opus-fifth/check.py
python3 -B research/opus-fifth/study.py debug  --run RUN --collection COLLECTION   # the five families only
python3 -B research/opus-fifth/study.py freeze --run RUN
python3 -B research/opus-fifth/study.py census --run RUN --collection COLLECTION   # no order is shown
#   two readers answer 03-census/prompts
python3 -B research/opus-fifth/study.py places --run RUN --replies REPLIES/places
python3 -B research/opus-fifth/study.py plant  --run RUN --collection COLLECTION
python3 -B research/opus-fifth/study.py lines  --run RUN --collection COLLECTION
python3 -B research/opus-fifth/study.py score  --run RUN --collection COLLECTION   # tests 1 and 2
python3 -B research/opus-fifth/study.py sets   --run RUN --collection COLLECTION   # test 3 and the sequences
python3 -B research/opus-fifth/study.py lookup --run RUN --collection COLLECTION
python3 -B research/opus-fifth/study.py third  --run RUN --collection COLLECTION
python3 -B research/opus-fifth/packet.py sources --run RUN
#   one reader for each file in 11-sources/prompts. Look the sequences up in outside texts as well:
python3 -B research/opus-fifth/packet.py search --run RUN --collection COLLECTION --texts QURAN.txt BIBLE.txt --to outside.json
python3 -B research/opus-fifth/packet.py items    --run RUN --collection COLLECTION --replies REPLIES/sources --outside outside.json
python3 -B research/opus-fifth/packet.py compare  --run RUN --replies REPLIES/items
python3 -B research/opus-fifth/packet.py stories  --run RUN --collection COLLECTION --replies REPLIES/compare
python3 -B research/opus-fifth/packet.py evaluate --run RUN --collection COLLECTION --replies REPLIES/stories
python3 -B research/opus-fifth/packet.py report   --run RUN                          # --outside later.json, see below
```

- **A stage runs once.** It checks the SHA-256 of every file of all stages before it. If one is missing or changed, or a program was changed after `freeze`, it stops. Only `debug` may be repeated, until `freeze`. Any change to a file here needs a new `debug`.
- **A stage that fails leaves no output.** The reason is in `RUN/failed`. Time, memory and the SHA-256 of each seal are in `RUN/log.txt`.
- `debug` opens all archives, because the loader checks them whole, but keeps only the five families.
- `outside.json` names the texts that were searched and what was found. Add finds made by hand: `{"searched": [{"name": "..."}], "found": [{"id": "S0001", "where": "..."}]}`. For `report` it may hold only sequences that passed and were found in an outside text afterwards. They then no longer count as unknown.
- `study.py book --texts FILE [FILE ...]` runs test 1 on another commentary, such as the *Sharḥ al-Ziyāra*. Each file is one work.

## Readers

- Each file in a `prompts` folder is for one fresh session without tools, and without a word added. With 40 items of each kind that makes about 120 sessions, 60 of them for the two orders.
- Save the reply as bare JSON under the same name, for example `read-07.json`.
- The first well-formed reply counts. A malformed one may be asked for again in a fresh session, but never because of what it says. Keep it and report it.
- A reader without an answer writes `"answered": false`. It counts against the item and stays in the denominator. Anything missing, doubled or misspelled stops the stage, and all problems are listed at once.

## Files

| Folder in a stage | Content |
|---|---|
| `index` | Numbers, catalogue numbers and places, no running text. For publication |
| `held` | Results that must not be looked at before a later stage. From `held/sets.json` the order can be read off |
| `local` | Text from the archives, replies |
| `prompts`, `key` | What a reader sees, and what its codes stand for. A key must never reach a reader |

Places count from 1 inside a record, in the words of the project’s `normalize()`, where a و that stands alone is a word. Shares are whole numbers, 10¹² for one. `result_decimals.json` has the same numbers for people.

| Stage | Index files |
|---|---|
| census | `counts.json` every denominator · `records.csv` · `set_aside.csv` · `explanation_words.csv` with the reason a place is left out · `plain_places.csv` · `quotations.csv` with partner and source · `windows.csv` |
| places, plant | `places.csv` · `hidden.csv` the hidden sentences · `result.json` |
| lines | `lines.csv` every quotation with a source, both places, and why it is left out |
| score | `order_places.csv` · `order_works.csv` · `reading_rows.csv` · `reading_works.csv` |
| sets, lookup | `sets.csv` with the places of every word · `sequences.csv` · `lookup.csv` |
| items | `items.csv` · `fate.csv` what became of every unknown sequence |
| evaluate, report | `readings.csv` · `copies.csv` · `report.md` |

## What the plan leaves open

**Words**

1. The letter table keeps آ apart from ا, so that آن and ان can be told apart. In records catalogued as Arabic, معنى ان looks ahead. In others it counts as آن.
2. A listed word also counts with a joined و or ف, and in these spellings: معنای, آن است and این است as two words, فرموده‌اند, می فرماید. The words قوله, حديث, مذكور and مسطور also count with a preposition or the article.
3. Cuts are made in this order: و or ف, preposition (لل becomes ال), article, one pronoun. Each result is compared with the form before the cut. A noun that is commoner with its article therefore keeps it. Counts come from the counted texts alone.
4. Final اي becomes ا only in words of four letters or more.

**Test 1.** The limits are the 2.5th and 97.5th percentiles of 9,999 draws, in which whole works are drawn again within each author. A family under both prefixes belongs to the author with more of its words. A word’s neighbours have changed if both differ, the one before and the one after.

**Quotations.** Twelve words must agree exactly. Then the run is followed both ways, with up to two words more on either side. A و never breaks a run and is not counted. If the shared run itself begins with a word of saying, within eight words, the quotation begins after it. Overlapping runs of one record are one quotation, the longest. If twelve words stand in more than 400 places, only the partner that agrees longest is followed.

**Test 2.** A word is not counted if it stands in the sentence or in both lines, or is not telling for both authors. Both lines need all 40 words and a telling word, and there must be 140 words to look at, the same room as in test 1. When the kinds are dealt out again, the two votes of one work swap or stay. The other works of an author share out their kinds, and the numbers stay the same.

**Test 3.** A window needs all 240 words. Plain windows begin on every 80th word. If an author and language have too few, the shortage is printed. The three works with most sets are counted over both kinds. For the limits of the ratio, works are drawn again, and a set counts as often as both of its works were drawn. Fisher’s test treats sets as independent, as the plan registers it. Read its p with these limits, since sets that share a work are not independent.

**Planted checks.** “Found” means that the registered decision is support, with every limit and the stricter step of Holm’s correction, from 999 deals and 199 draws. A hidden sentence is 24 words with six to eight telling words. Each work serves once, as home or as host.

**Look-up.** The two passages themselves do not count, except words blanked there as quoted. The rest of their records and other copies do, because a sentence is often quoted just before its explanation. `lookup.csv` marks such finds.

**Items**

- *False* sequences pass the same look-ups as unknown ones and also go to the session for sources. Each unknown item gets one with the same number of pieces, or the nearest.
- *Genuine* sentences begin where the typed text begins a sentence or paragraph. Author, language, number and length of the pieces are those of the unknown item. A piece may move by two words to hold a telling word. No work serves twice.
- *Rival order.* Neighbours are attested if they stand in this order within ten words in another work.
- *Wrong pieces* have the length of the right one and, while there is a choice, none of the item’s telling words.
- A reader may also call a row nothing, besides statement, list or story.
- Only items that can still read go to the further reader. The report counts all.
- A passage fails if more than half of its stretches do not explain.
- A typed copy is a record with at least half of the passage’s runs of seven words.

## Where the plan can be read in two ways

Please check these before `freeze`.

| In the plan | Taken as |
|---|---|
| “more than a quarter of their different words” | A quarter of all different words of the two windows together |
| Lists, “three of the words in a row” | Three of all the shared words that qualify, before the six-word rule. Words chosen by that rule can never stand in a row |
| Two versions, a run “with no word of saying” | No word of saying in either text |
| Genuine pieces of the same “distance” | The distances that words of known sequences keep in the text where they were found, or one to five words if fewer than ten are known. The distances in the two passages are the length of the explanations, and pieces that far apart would not come from one sentence |
| “10 of every 100 next-line words set into place” | Ten more than already stand there |
| The coordinator’s look-up, named before the reading and again after it | Both. `items` needs it, `report` can take a second one |

## Checks

`check.py` needs under a minute. It covers every limit on both sides, recounts tests 1 to 3 and the quotations with slow programs written from the plan, and compares each chance with a full count of all cases. It runs all sixteen stages twice, with the records in another order, and compares every file. Two runs must print the same digest. It covers the programs and this file too, so any edit changes it.

- `check.py --large` drives two invented libraries of 480 works through the real gates. With the effects in place the result is “supported”, without them “against”.
- `check.py --timing` runs every stage on 12,312 invented records with 6.16 million words, plus a third author. It took under five minutes and at most 1.16 GB in one process. The limit of 100 works therefore stays.
- `check.py --show` prints samples of the prompts and results.

## Known weaknesses

- The archives have never been read by these programs. The way through the project’s loader was tried with invented stand-ins only.
- Set phrases of seven words, such as openings and closing praises, set two works apart in tests 2 and 3. If long works share many of them, few pairs stay. The planted check of test 3 shows whether enough are left.
- If explanations read on very strongly, the votes scatter so much after the kinds are dealt out again that the planted check of test 2 can fail. The test is then inconclusive, never support.
- Two spots 60 words apart can belong to ordinary prose. A pass in test 1 is ordinary commentary and says nothing about intention.
