# How to run the fifth study

[plan.md](plan.md) is the frozen design. This file gives the commands and every choice the plan leaves open. It was written before any text of the collection was opened. The programs have run on invented text only. [audit.md](audit.md) tells what sixteen reviewers found in the first version and what became of it.

## Commands

Run them from the repository root with Python 3.9. `RUN` is a new folder outside the repository, `COLLECTION` is `PI_browser/data/collection` at the pinned commit, and every set of replies gets a folder of its own.

```sh
python3 -B research/opus-fifth/check.py
python3 -B research/opus-fifth/study.py debug  --run RUN --collection COLLECTION   # all stages, on the five families only
python3 -B research/opus-fifth/study.py freeze --run RUN                           # publish the digest it prints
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

- **Publish the digest that `freeze` prints, with the date, before `census`.** It stands for the programs, the plan, this file, the loaders and the checksums of the archives. The seals cannot show that somebody made another run in another folder. So report every run folder as well.
- **A stage runs once.** It checks the SHA-256 of every file of all stages before it, and of the log. If one is missing or changed, or a program was changed after `freeze`, it stops. Only `debug` may be repeated, until `freeze`, and the old one is kept. Any change to a program, to the plan or to this file needs a new `debug`.
- **Nothing is shown before it is sealed.** If a stage fails, `RUN/failed` gets the reason, and beside it what had been written and what was about to be shown. Every seal, failure and reply is a line in `RUN/log.txt`, with time, memory and SHA-256.
- `debug` opens all archives, because the loader checks them whole, but keeps only the five families. It rehearses every later stage on them with made-up answers, so that each program has met typed text before the freeze.
- `outside.json` names the texts that were searched and what was found. Add finds made by hand: `{"searched": [{"name": "..."}], "found": [{"id": "S0001", "where": "..."}]}`. For `report` it may name any unknown or false item that was found in an outside text afterwards. Everything is then counted again without them, and both results are printed.
- `study.py book --run RUN --texts FILE [FILE ...]` runs test 1 on another commentary, such as the *Sharḥ al-Ziyāra*. Each file is one work. It needs a run whose tests are scored, and leaves its result in `RUN/books`.

## Readers

- Each file in a `prompts` folder is for one fresh session without tools, and without a word added. With 40 items of each kind that makes about 120 sessions, 60 of them for the two orders. Nothing from the other folders may reach a reader.
- Save the reply as bare JSON under the same name, for example `read-07.json`. It is stored in `RUN/replies` as it came, before anything is checked.
- **The first valid answer stands, field by field.** If something is missing, doubled or of the wrong kind, the stage stops and lists every problem. The same prompt may then go to a fresh session, but only what had no valid answer is taken from it. Fields that belong together, such as the four numbers of a comparison, are taken together. Never ask again because of what an answer says.
- An empty translation is not valid, nor is a “yes” without its source. An item that nobody asked for is listed and ignored.
- A reader without an answer writes `"answered": false` and nothing else. The item stays in the denominator and counts against itself.

## Files

| Folder in a stage | Content |
|---|---|
| `index` | Numbers, catalogue numbers and places, no running text. For publication |
| `held` | Results that must not be looked at before a later stage. The sets of test 3 are stored there without the places of their words, and a checksum shows later that they are the same |
| `local` | Text from the archives, replies |
| `prompts`, `key` | What a reader sees, and what its codes stand for. A key must never reach a reader |

Places count from 1 inside a record, in the words of the project’s `normalize()`, where a و that stands alone is a word. Shares are whole numbers, 10¹² for one. `result_decimals.json` has the same numbers for people.

| Stage | Index files |
|---|---|
| census | `counts.json` every denominator · `records.csv` · `set_aside.csv` · `explanation_words.csv` with the reason a place is left out · `plain_places.csv` · `quotations.csv` with partner and source, possible versions marked · `windows.csv`. In `local`, `cuts.tsv` has every cut |
| places, plant | `places.csv` · `hidden.csv` the hidden sentences · `result.json` |
| lines | `lines.csv` every quotation with a source, both places, and why it is left out |
| score | `order_places.csv` · `order_works.csv` · `reading_rows.csv` · `reading_works.csv` |
| sets, lookup | `sets.csv` with the places of every word · `sequences.csv` · `lookup.csv` |
| sources, items | `unknown.csv` · `items.csv` · `fate.csv` what became of every unknown sequence |
| evaluate, report | `readings.csv` · `copies.csv` · `report.md` |
| all that take replies | `replies.csv` every attempt and how much was taken from it |

## What the plan leaves open

**Words**

1. The letter table keeps آ, أ and إ apart from ا. So آن “that” is never confused with أن or إن. A bare ان after معنى, مضمون, مراد or مقصود counts as آن and looks back, except in records catalogued as Arabic. The census counts these places, and test 1 is scored again without them.
2. A listed word also counts with a joined و or ف, and in these spellings: معنای, آن است and این است as two words, آنستکه and اینستکه as one, فرموده‌اند, فرموده‌است, می فرماید. The words قوله, حديث, مذكور and مسطور also count with a preposition or the article. The other uses of معنى, تفسير and تأويل include a preposition, the article, a pronoun and the accusative (تفسيراً).
3. Cuts are made in this order: و or ف, preposition, article, one Arabic pronoun. Each result is compared with the form before the cut. A noun that is commoner with its article therefore keeps it. The ه that stands for ة, or for a ت counted as ة, is no pronoun. لل is ل before a word (للقاء) or ل with the article (للشمس, للغة), and the commonest reading that passes is taken.
4. The counts behind the cuts come from the counted texts alone, both authors and all languages together.
5. Final اي becomes ا only in words of four letters or more.
6. The two works that a telling word needs may be by either author. “Its author” is the prefix of the record. A family under both prefixes is one work and votes with the author who has more of its words.

**Test 1**

- The limits come from 9,999 draws, in which whole works are drawn again within each author. A draw from which nothing can be formed counts as the worst case at either end. This holds for all three tests.
- Every fortieth word is counted from the beginning of each record.
- Shares are rounded down. Works that differ by rounding alone count as equal, and equal counts against the theory.
- A word’s neighbours have changed if both differ, the one before and the one after.
- Reported apart, besides what the plan names: without the words that explanation phrases are made of, which can stand in explained sentences but never in plain ones. With one place only where explanation words stand within 24 words of each other. With Persian ش and شان cut as pronouns.

**Check of places.** Twenty plain places stand among the sixty. Both readers must accept 45 explained places, and a larger share of these than of the plain ones.

**Quotations**

- Twelve words must agree in a row. Then the run is followed both ways, with up to two words more on either side. A و never breaks a run and is not counted in it.
- The word of saying stands within the eight words before the run, or among the first eight words of the run itself. In the second case the quotation begins after it, if twelve words in a row still agree there. Of several, the last such word counts.
- Overlapping runs of one record are one quotation if they share half of the shorter one. The longest sets its bounds.
- The source is the longest match that has at least half of the sentence, with no word of saying before it or among its own first eight words. Then the lowest number. Every partner is compared, however many there are.
- A possible version of the quoting text can be neither partner nor source. A quotation found only in such texts is listed as left out.
- The quotation ends where the longest partner or the source ends, whichever is later. From there an explanation word is looked for and words are counted.
- “More than three works” counts the quoting work and all that have twelve words of the sentence in a row.

**Test 2**

- A telling word of a line is counted if it is telling for both authors, stands in one line only and not in the sentence. The plan’s literal share, over all telling words of a line, is scored as well. The larger p of the two is taken, and support needs at least 5 in 100 by both.
- Both lines need all 40 words and a telling word, and there must be 140 words to look at, the same room as in test 1.
- Two words in a row are blanked if they stand so in a line, one word beyond its ends included. They are compared by their letters and by their cut forms.
- When the kinds are dealt out again, the two votes of one work swap or stay. The other works of an author share out their kinds, and the numbers stay the same.
- This deal compares works with themselves or within one author. The plan’s measure also takes in differences between the authors, if one of them has more explained quotations. So the difference within works and authors is measured too, with limits of its own. **Support and “against” need both.** If they disagree, the test is inconclusive and both are printed.

**Test 3**

- A window needs all 240 words. Plain windows begin on every 80th word. If an author and language have too few, the shortage is printed. The language is the catalogue’s label for the whole record, and “mixed” and “other” are languages of their own.
- If two pairs of windows hold the same words, a hash decides between them, so that no order is favoured.
- Sets are gone through from the best down, and each that shares three words with a better one is dropped. Lists and stock take part in this, so their words cannot come back through a neighbouring window.
- For the limits of the ratio, works are drawn again, and a set counts as often as both of its works were drawn.
- Fisher’s test treats sets as independent, as the plan registers it. They are not if they share a work, so its p is nominal. **Support also needs all of these cross-checks. They can take support away and never give it.**

| Cross-check | What it is for |
|---|---|
| The ratio among sets of the same size is at least 2 | Five words are in step by chance once in 120, six words once in 720 |
| The lower limit of the ratio, with works drawn again, is above 1 | Sets that share a work |
| The direction holds without the three busiest works, in four ways | Counted over both kinds or over explanations alone, and repetitions dropped anew or not |
| Followed runs erased whole | Loose quotations in both passages |
| Plain windows taken in threes, 80 words apart | Windows of one explanation word overlap, plain ones seldom do |
| Without sets beside a pair of windows too much alike | A reworded copy that comes back through a shifted window |
| Without sets whose other words also agree in order, more than in 95 of 100 sets in no common order | Reworded copies again |

The last four must meet the plan’s conditions for ratio, p and mirrored sets once more. Sets by size, sets linked by a common work, and the number that chance alone would put in step are printed as well.

**Planted checks**

- “Found” means that the registered decision is support, with every limit and the stricter step of Holm’s correction, from 999 deals and 199 draws. Nothing is planted in some trials, to see how often the tests find something there.
- A test whose checks failed enters Holm’s correction with p = 1, so it cannot ease the other test. It has no corrected p.
- Test 1 is planted as the plan says. Pairs of one place share their words, so turning each pair by itself makes the votes steadier than real ones. A second trial trades the two sides of whole works. It decides nothing.
- Test 2 is planted in both ways that the plan’s words allow, and both must be found: ten more of every 100 line words, and every missing word with a chance of ten in 100. What became of the planted words is printed.
- Test 3 hides sentences of 24 words with six to eight telling words. Each work serves once, as home or as host. If two hosts share an unannounced run, the test would skip them, and the sentence counts as lost.
- Sets in random order, 1,000 times, show how often chance alone meets the plan’s conditions for test 3.

**Look-up**

- All rare words of the pieces are searched for, the neighbours included.
- The two passages themselves do not count, except words blanked there as quoted. The rest of their records does, because a sentence is often quoted just before its explanation.
- Other copies of a passage count, as the plan says “every other record”. A sequence known from such a copy alone is named as such and listed. A copy is recognized if half of the runs of seven words in and around the find stand in the passage.
- If four of the words stand within 40 words in both passages, both may quote the sentence loosely. This is marked.

**Items**

- *False* sequences pass the same look-ups as unknown ones and also go to the session for sources. Each unknown item gets one with the same number of pieces, or the nearest.
- *Genuine* sentences begin where the typed text begins a sentence or paragraph. Author, language, number and length of the pieces are those of the unknown item. A piece may move by two words, the first by four, to hold a telling word. No work serves twice, and none that gave a sequence.
- *Rival order.* Neighbours are attested if they stand in this order within ten words in another work.
- *Wrong pieces* have the length of the right one and, while there is a choice, none of the item’s telling words.
- A reader may also call a row nothing, besides statement, list or story.
- Only items that can still read go to the further reader. The report counts all.
- A passage fails if more than half of its stretches do not explain.
- A typed copy is a record with at least half of the passage’s runs of seven words.

**Counting the reading**

- First all items are counted. Then they are counted without those that may be known or quoted: the question for the source had no answer, both passages may quote it loosely, the passages may be versions of one text, or a reader of its own order called it familiar. If some were found in outside texts after the reading, both counts are made once more without these. **Support needs every way of counting**, each with 24 unknown items.
- An absent answer counts against its item. For a false item that would help the theory. So the comparison must also hold if every false item that could still have read had read.
- If no unknown item is left, the result is “ordinary” only if every sequence was identified. Otherwise there is no verdict.

## Where the plan can be read in two ways

Please check these before `freeze`.

| In the plan | What decides | Beside it |
|---|---|---|
| “Upper 95% limit” | The 97.5th percentile | The 95th is printed |
| “150 works with both kinds of place” | Works with a scored place of both kinds | All works that have both are counted |
| “The telling words of each” line | Words of one line only. Support needs the literal share too | Both are printed |
| “Next minus previous after explained quotations, less the same after cited ones” | The mean over all works and the difference within works and authors | Both are printed, by author |
| “10 of every 100 next-line words set into place” | Ten more of every 100, and every missing word with a chance of ten in 100. Both must be found | Both are printed |
| Two versions, a run “with no word of saying” | No word of saying in either text. Test 2 speaks of a *further* run, so there a repeated piece of an introduced sentence does not count. In test 3 it does | The census counts the pairs |
| “Without the three works that have most sets” | All four ways | All are printed |
| “More than a quarter of their different words” | A quarter of all different words of the two windows together | |
| Lists, “three of the words in a row” | Three of all the shared words that qualify, before the six-word rule. Words chosen by that rule can never stand in a row | |
| Genuine pieces of the same “distance” | The distances that words of known sequences keep in the text where they were found, or one to five words if fewer than ten are known. The distances in the two passages are the length of the explanations, and pieces that far apart would not come from one sentence | The report says which was used |
| The coordinator’s look-up, named before the reading and again after it | Both. `items` needs it, `report` can take a second one | Results before and after |

## Checks

`check.py` needs a little over a minute. It covers every limit on both sides, recounts tests 1 to 3 and the quotations with slow programs written from the plan, compares each chance with a full count of all cases, and holds the examples of the sixteen reviewers. It runs all sixteen stages twice, with the records in another order, and compares every file. Two runs must print the same digest. It covers the programs, the plan and this file too, so any edit changes it.

- `check.py --large` drives three invented libraries of 480 works through the real gates. With the effects in place the result is “supported”, without them “against”. In the third, explanations read on so strongly that the planted check of test 2 fails, and the test stays undecided.
- `check.py --timing` runs every stage on 12,312 invented records with 6.16 million words, plus a third author. One verse stands in more than a thousand records, and four records begin with litanies of up to 80,000 words, in which only a name changes from verse to verse. It takes about nine minutes and at most 1.3 GB, with all stages one after the other in one process. A real run starts a new process for each stage. The largest is the census, and alone it needed 1.05 GB. The limit of 100 works therefore stays.
- `check.py --show` prints samples of the prompts and results.

## Known weaknesses

- The archives have never been read by these programs. The way through the project’s loader was tried with invented stand-ins only.
- **Test 3 can hardly end as “against”.** The plan asks for 40 explanation sets in step, and chance puts one five-word set in 120 there. If two explanations share no order, the test will most likely stay inconclusive.
- The second way of planting is strict. If many line words already stand in the texts, or if explanations read on very strongly, test 2 stays undecided, however small its p.
- A quotation that is taken up again after a gloss of more than two words is a further run without a word of saying. The plan then leaves the two works out of test 2, so some texts that read on word for word are lost.
- Set phrases of seven words, such as openings and closing praises, also set two works apart in tests 2 and 3. If long works share many of them, few pairs stay.
- The limits of the ratio are up to 1.7 times too wide if no two sets share a work.
- The hidden sentences of test 3 are easier than real ones. They lie inside one window, stand once, are at least eight words apart and have the same form in both texts.
- The rule for cuts can turn a rare word into a common one, such as اماكن “places” into اما “as for”. The census counts them. Words that are only spelled alike are not told apart: مراد من may be “what I mean” or “my desire”. معناه looks back and معناها ahead.
- If a sequence rests on two reworded versions of one text, every reader may accept it. Two marks are meant to show this. They cannot prove it.
- Two spots 60 words apart can belong to ordinary prose. A pass in test 1 is ordinary commentary and says nothing about intention.
