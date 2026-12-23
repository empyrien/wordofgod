# Operational specification

What the programs do wherever [the plan](plan.md) leaves something open. Written by Claude Code Opus 5.6 on 23 December 2026, after the plan was published at 8d5c0b4 and before any archive was opened. The theory, the rule and every threshold are those of the plan. All tests so far use invented data. The plan wanted these notes in the header of the program. They are too long for that.

| File | What it does |
|---|---|
| [`study.py`](study.py) | Passages, joins, the planted check, Test 1 and the search in outside texts |
| [`packet.py`](packet.py) | Reader packets, keys, ratings, Test 2 and the conclusion |
| [`check.py`](check.py) | 20 checks of both, on invented data in memory |

## Corrections after review, before any input

The coordinator reviewed the programs on invented data and named five faults. I found the last four myself while mending them.

| Fault | Now |
|---|---|
| A lone و or ء could be printed across an omission, and was lost at a paragraph break | [One rule](#words-left-out) says where each belongs. Two stretches side by side share no word and lose none |
| Support was counted once for each text, at one place | Every place has a row. This was right in the reviewed version and now has a test of its own |
| A match was called unbroken or not after looking at one place in a text | [`exact`](#one-place-or-the-whole-text) lists every unbroken place in the text |
| Two of the three continuations could be the same | [All three differ](#same-meaning-and-what-comes-next), or the item is open and the reason is given |
| A join listed twice in one build stopped `assign` without an account | [It cannot happen](#can-one-build-list-a-join-twice). If it did, every row would be saved and nothing chosen |
| A new and a known join could come from one passage under two names | Passages are compared by their words |
| Ordinary stretches were not checked against fragments.csv | They are |
| `conclude`, run early, blocked the real conclusion | What is said before the readers answer has a file of its own |
| Packets did not prove which build and ratings they came from | Every outcome names its files by SHA-256, and a changed one is refused |

None of this changes a match, a passage or a count of Test 1. On the invented collection of full size the passages file is the same as before, byte for byte. Only the known joins and ordinary stretches chosen for a packet can differ, by the sixth and seventh points.

## Choices to review before the freeze

These could change a result, and a careful reader might have chosen otherwise. Each was made without seeing any text.

| The plan leaves open | Decision | Reason |
|---|---|---|
| How many false joins a fork gives | Both crossings, at forks met reading on and reading back, for the first pair of ways that can make one | “A text of the first pair” fits either way. A fork with many ways should not count many times |
| New joins are found more often than false ones, but fewer than five or with p above .01 | “Not reached”, and the outcome is inconclusive | It is not support, and the plan’s “no more often” is not true either |
| Too few known joins are found, and too few new ones exist | Inconclusive | The plan calls the first inconclusive without exception |
| “The same author” for a join between two authors | The author of the first text. A control with the same second author is preferred | The reader meets the first text first |
| The list that marks Persian contains به, which is also Arabic *bihi* | The plan’s label stands. A finer label (Persian, only به, Arabic) decides between controls that are otherwise allowed | Otherwise an Arabic stretch with *bihi* could get a Persian control |
| Which known joins are shuffled | Eight are set aside before controls are chosen | With 30 known joins, which the plan calls enough, the controls could leave none to shuffle, and that would void the reading |
| How items are masked | A random mask, kept with the keys, gives codes and orders | The program and the seed are public. Anyone could undo a mask made from them |
| What a lone ؤ is | After folding it is a lone و, so it is left out like one | The plan folds first and then leaves out a و that stands alone. An opening ؤ stays, because it is no “and” |

## Texts and families

- [`inclusion.readings`](../all-records/inclusion.py) reads every record. It stops if an archive differs from its pinned SHA-256.
- The program stops unless `components.csv` has 12,312 records, 12,034 families and 6,155,977 words, every record is there, and each has the family and number of words that the index gives. A build from all families also needs 651 records of BB and 11,661 of BH.
- A family is the `main` label of the index. Two texts are unrelated if their labels differ. Two texts of one family always count as one voice.
- All counts of families are made inside the build at hand. If a part or a family is left out, it does not exist there, also for the limit of 24 families.
- The author is the BB or BH of the catalogue number. Joins from one author to the other count in every test, like all others. They are also reported apart.

## Words

A written word passes through these steps in this order.

1. The project’s `normalize`.
2. An opening و is left out if two or more letters follow it. ء is not counted among them. Only a و that is written as such counts, not a folded ؤ.
3. ة ؤ ئ پ چ ژ گ are written ه و ي ب ج ز ك, and ء is dropped.

What is left is the **matching word**. All lengths, overlaps and spaces count matching words. A lone و or a lone ء leaves nothing and takes no part.

Only one و is left out. So وجوه is matched as جوه, but ووجوه as وجوه, and the two do not match. This follows the plan’s wording, and I leave it.

**ؤ at the start.** ؤمن is matched as ومن and keeps its first letter. If folding leaves nothing but و (ؤ, ؤء or وء alone), the word is a lone و and is left out. It is still printed as typed, and its flags `f` and `W` tell it from a written و. The census counts these words apart, so their number is known before anything is built.

**Breaks.** A run ends at … or three or more dots in a row, at the word انتهى however its last letter is typed, and at the end of a record. The plan names no other sign, so dots with spaces between them, وانتهى and الی آخر are no break. A paragraph break is none either. Nothing crosses a break: no shared string, no stretch, no side, and no place where a text has a join.

### Words left out

Every lone و and lone ء belongs to exactly one matching word of its run, or to none.

1. A ء right after a matching word, or after such a ء, belongs to that word.
2. Any other word left out belongs to the next matching word of the run.
3. If a break or the end of the text comes first, it belongs to no word.

Paragraph breaks do not matter for this. Breaks do. A stretch is printed with the words that belong to it, so two stretches side by side share no word and lose none. A و that belongs to no word is not printed in a stretch. It would only say that the text once went on.

In these examples ¶ is a paragraph break, and · parts the stretches of single matching words.

| Written | Printed with a matching word | Belongs to none |
|---|---|---|
| و…سبق…ء حروف و ¶ كتاب ء | سبق · ء حروف · و كتاب ء | the first و |
| قبل و ¶ بعد ¶ ء نور | قبل · و بعد ء · نور | |
| و انتهى آية انتهى ء | آية | و and ء |
| شي ء ء و ء و كتاب | شي ء ء · و ء و كتاب | |

**Flags.** Every printed word keeps its written form, matching form, paragraph, word number and these flags.

| Flag | What happened to the word |
|---|---|
| `w` | An opening و was left out for matching |
| `W` | A lone و, left out for matching |
| `f` | Letters were folded for matching, or ء was dropped |
| `h` | A lone ء. Nothing is left for matching |
| `n` | `normalize` changed a letter or a compatibility form |
| `m` | Marks, tatweel or joiners were removed |
| `c` | Something else stands in the same chunk, such as punctuation or a numeral |
| `E` | انتهى, which ends a run |
| `b` | Left out, belongs to the matching word before it |
| `a` | Left out, belongs to the matching word after it |
| `u` | Left out, belongs to no word |

Every word left out ends with `b`, `a` or `u`. `census.json` counts them by kind and by this last flag. The program stops if the words matched, left out and closing do not add up to the published number.

Word numbers count all words of a paragraph as `normalize` divides them, from one, with every و that stands alone.

## Reading on and reading back

A **shared string** is eight matching words in a row that two families have. A step leads from its first seven words to its last seven. In the saved files each step has a letter for each direction.

| Letter | Case |
|---|---|
| `1` | One word follows in two families. It is read, however short its continuation |
| `t` | Several words follow, and only one has ten words that two families share |
| `v` | Several are left, but they are variants of one passage. The stronger is read |
| `0` | No word follows in two families |
| `e` | Several follow, and none has ten shared words |
| `f` | A fork |
| `s` | A stock phrase |

- **Ways.** The ten words begin with the new word and run in the direction of reading. They must follow the seven words without a break, and two families must have all ten. One way can have several such runs.
- **Variants.** Two ways are variants if any run of one and any run of the other have three words in a row in common, at any distance from the start. A way that is a variant of two others joins them in one group.
- **Strength.** The families that have at least one shared run of the way. A tie goes to the way whose lowest catalogue number is lower, then to the word that comes first in Unicode order.
- **Stock phrases.** Seven words in more than 24 families, whatever comes after them. Reading stops there in both directions, so no passage contains one.

A step belongs to a passage only if reading on and reading back both choose it. A **passage** is the longest chain of such steps. Any seven words belong to one passage at most. A chain that returns to its start is dropped and counted.

## Joins

A **stretch** is the longest unbroken run of at least eight words that a text and a passage have in common at one place. The passage is covered as the plan says. If two stretches reach equally far, the lower catalogue number goes first, then the earlier place in the text.

- **Overlap.** It runs from the first word of the second text’s stretch to the last word of the first text’s stretch. It is the longest possible: one word earlier, the second text leaves the passage, and one word later, the first text does.
- **Sides.** The left side is what the first text’s stretch has before the overlap. The right side is what the second one’s has after it. Words outside the passage never count.
- **Not a join.** A change inside one family, or with fewer than four words on a side. Reading goes on after it, and the change is listed among the smaller outcomes.
- **Identity.** A join is its four nearest words, its overlap and its next four, as matching words. Its number is the SHA-256 of these words with spaces between them. The same words from other texts or another round are the same join. A join that is one word longer is another one, so joins with eight words in a row in common also share a `group` label.

### When a text has a join

The text must have, one after the other and between two breaks:

- three of the four words on the left, in order
- four fifths of the overlap, rounded up, in order
- three of the four words on the right, in order

All this must fit in a space of 5/4 of the words across, rounded down, from the first word that matches to the last. No word serves twice.

| Overlap | Words needed | Longest space |
|---:|---:|---:|
| 7 | 6 | 18 |
| 8 | 7 | 20 |
| 10 | 8 | 22 |
| 15 | 12 | 28 |
| 20 | 16 | 35 |

**No text can be missed.** At most one left word may be lacking, so of any two left words a text has at least one. The same holds for any two right words, and for any *n* + 1 overlap words where *n* may be lacking. The search takes the rarest of these three groups, goes to every place of its words, and tests the space around each. No word and no run of words is required. At one place it finishes the left words as early as it can, then the overlap, then the right words. An earlier start never makes the next part end later, so this finds the shortest space.

Other spellings that the word rule folds count as the same word. A spelling that it does not fold, such as صلوة for صلاة, is a missing word.

### One place or the whole text

A text has a join if there is one such place. The search stops there, near the beginning of the text. A better place farther on is not looked for, so the saved fields say what they describe.

| Field of a match | It describes | What it is |
|---|---|---|
| `from`, `to`, `written` | One place | Where the text has the join by the clause, as short as the clause allows |
| `in_order` | One place | Words across found in order there, with the word before and the word after looked at too. A word farther off, or a better place in the text, is not counted |
| `unbroken` | One place | Whether all words across stand in a row around it |
| `exact` | The whole text | Every place where all words across stand in a row, by first and last word. An empty list means that there is none |

Suppose that a text has thirteen of the fifteen words in one paragraph and all fifteen in the next. Then `in_order` is 13, `unbroken` is false, and `exact` gives the second paragraph. Only the clause decides if a join is found. `test1.json` counts the joins with an exact place apart.

### The kinds

| Kind | Test in the program |
|---|---|
| **new** | Made from all families of the build. No text of the build has it |
| **held** | Made from all families, and some text has it. Listed, and in no test |
| **known** | Made with one family left out. No other text has it, and a text of that family does |
| **false** | Made at a fork. No text has it |

A text has a join by the looser clause in every one of these tests. Unbroken support is counted apart and decides nothing.

**Known joins without building 12,034 graphs.** Every number consulted at a step counts texts that have its seven words. A family without those seven words changes none of them. So if family F is left out, a step can change only at seven words that F has, and a stretch can vanish only from a passage with such words. The program reads again every passage through seven words of F, or through their old neighbors on either side. All others stand as they are, with their joins. Two cases follow, and the file names which it is:

- `rebuilt`: the passage was read again without F and makes the join
- `unchanged`: the passage has no seven words of F, so it is the same without F. A text of F has the join only in the looser sense

F supports no step of a known join and supplies none of the words shown. The checks compare this with graphs built from scratch without the family’s texts.

**False joins.** At each fork the pairs of ways are tried from the strongest: first the two strongest ways, then the third with either of them, and so on. Families that go both ways are set aside, and each way needs two families of its own. The left text is the one of its way that has come furthest, the right text the one that goes furthest, along shared strings without a stock phrase. Ties go to the lower catalogue number, then the earlier place. The overlap grows in both directions as long as the two texts agree. The left text needs four more words before it, the right text four more after it. The first pair that can make a join is used, with both its crossings if both have the words. Only then does the program ask if a text has them. A join met at a second fork counts once.

**Seen before.** A passage that shares eight matching words in a row with [fragments.csv](../lost-words/fragments.csv) is marked `exposed`. Its joins are saved and counted apart. A false join is judged by its own words, sides included.

## Planted check

- Families go in SHA-256 order of `opus-third/plant/` and their label. The first 60 that have 60 matching words in a row, no eight of which stand in another family, give one such stretch each. The seed 20261222 picks the place.
- All texts of these 60 families are hidden.
- The other families go in SHA-256 order of `opus-third/host/` and their label. Each stretch takes the next six, and the text with the lowest catalogue number in each receives one piece. The length of the piece (20 to 35 words), its start and the place where it is put in are random.
- A separate calculation from the end points of the pieces says which joins the rule must make. A join is left out of it if one piece reaches three words beyond the overlap on both sides, because that text would have it.
- The check passes if the rule makes at least four fifths of them, and at least one is due. No later build starts otherwise.

## Test 1

1. **Building.** The three parts follow the plan. A build loads the texts of two parts. The others are dropped by their family label before a word is counted. The files are hashed, and a later stage refuses a file that has changed.
2. **One round for each join.** `assign` reads only the three finished builds. If several rounds make a join, it goes to the round with the lowest SHA-256 of `opus-third/round/<join>/<part left out>`. All this is fixed before a part is opened, so no round can be chosen because it succeeds.
3. **Can the test pass?** `assign` also prints how many joins of each kind there are, and how many new ones must be found to reach p ≤ .01 if no false one is. This is known before anything is opened.
4. **Opening.** Each join is looked for once, in the part left out of its round, by the full clause above. Every match is saved with its place and its written words.
5. **Counting.** Every join counts that has four words on each side and was not seen before. If new and false joins were equally easy to find, p would be the chance of finding at least this many new ones among all that are found.

| Result | Verdict |
|---|---|
| Fewer than ten known joins found | Decides nothing |
| At least five new ones found and p ≤ .01 | Passes |
| The share of new ones is no larger than that of false ones | Fails |
| Anything else, also if there is no new or no false join | Not reached |

### What the assignment uses

It uses the words of a join, through its number, and the numbers of the rounds that make it. It does not use the kind, the overlap, the families, the authors, the language, whether the join was seen before, the order of the rows, the seed 20261222 or any text of the part left out. No file with matches exists at this point. There is no tie to break, because the round is part of what is hashed.

A join can be new in one round and known in another. It counts with the kind, families and exposure that it has in its own round, whichever that is. `assigned.json` says how many joins this concerns, from which kinds to which. For every round that makes a join, `assigned.jsonl.gz` gives the kind, the line of the row in the build’s file, and the hash. `assigned.json` also has the seed and the SHA-256 of the three builds and of `frozen.json`.

### Can one build list a join twice?

No, not among the kinds that are tested. A join is meant here by its words across, as in its number.

1. **New and held** joins are made from all families of the build. Any seven words have at most one step on and one step back that both directions choose. So they stand in one passage at most, and there only once, because a chain that comes back to them is a circle and is dropped. The words of a join contain at least nine such strings. So they have one place in one passage. Two changes of text cannot have the same overlap there, because each stretch of the cover ends farther on than the one before.
2. **Known** joins: point 1 holds for the graph without family F as well. All texts with the join are of family F, so F is the same for every row of it. A join cannot be both `rebuilt` and `unchanged`. If it was rebuilt, its seven-word strings were read again, and `unchanged` is given only to passages in which none was.
3. **False** joins are compared with one another. The second one with the same words is counted and passed over.
4. **Known** and any other: a text of the build has a known join, and no text has a new or false one. The same texts were asked.
5. **New and false:** the words of a false join contain the seven words of its fork and the next word in the direction of reading. A passage with all of them would take that step. But at a fork no step is taken.

`held` is not tested. A join can be held with all families and known without one. Then the file has both rows, and only the known one counts.

`assign` still looks. If a build did list a tested join twice, with one kind or two, it would choose nothing, write every row concerned to `repeats.jsonl.gz` and stop before scoring. The checks look for such a join in 62 invented collections and in the three rounds of the invented study, and find none.

### Reading the result

**Known against false.** Test 1 sets no threshold between them. The share of known joins is printed beside the other two, and apart for `rebuilt` and `unchanged` ones. It says how often a real passage is found in a third of the texts. In Test 2 the two are compared by the plan’s 30 points.

**Matched pairs.** New joins choose in SHA-256 order. Each takes the false join of its round with the smallest sum of two differences: length of overlap, and number of families that have the overlap unbroken. Ties go to the nearer overlap, then the lower SHA-256. None is used twice. If false joins run out, the other new ones have no partner. The result gives the number of pairs, how many joins of each kind are found in them, and a p of its own. It decides nothing.

**No independence is claimed.** Joins share families, passages and wording, and a family can supply several matches. p only applies the plan’s threshold. For separate reports on groups and pairs, the files give for each join its `group`, both texts, every supporting family and its partner. `test1.json` also counts found and unfound groups, supporting families, unseen families with a match, and the most matches in one family.

## Test 2

### Which joins are shown

All come from the build of all families, with at least eight words on each side, and not seen before.

- **New.** One list for each author of the first text, in SHA-256 order. They take turns, and BB begins. When one list ends, the other goes on, up to 32.
- **Shuffled.** The first eight known joins in SHA-256 order that show at least 21 matching words. The shown words are cut into pieces of five, the last one shorter if need be. The first and last piece stay in place. Of 999 random orders of the others, those in which a piece keeps its follower are passed over. The one is taken whose new neighbors stand side by side elsewhere in the most cases, then in the most places. The families of the two texts and the family left out are not elsewhere.
- **Controls.** Each new join, in turn, takes a known and a false join with the same first author and language. Those that also agree in second author and finer language label come first. Then the smallest sum of differences decides, as in the matched pairs. If none is left, the new join has no control of that kind.
- **Ordinary.** Eight stretches, each like one of the first eight new joins in first author, finer label and number of words. No seven words in a row of them stand in another text. Their families occur in no other item. Texts go in SHA-256 order of `opus-third/ordinary/` and their number, and the seed picks the place.

These rules hold for every item.

- **Once.** No join is used twice, and no pair of texts.
- **One passage, one item.** A passage that is made again without a family gets another name. So two passages count as one if they share seven words in a row anywhere. A false join has no passage, and only the next rule applies to it.
- **No common words.** No two items have seven words in a row in common. The ten words that follow a join count too, so no item shows how another goes on.
- **Not seen before.** No item shows eight words in a row of fragments.csv. For a join made from a passage, the whole passage counts.

A shuffled order that breaks one of the last two rules by chance is passed over. The program tests both once more on the finished packet and refuses it if one is broken.

### What readers see

- Up to ten matching words of the side before the overlap, the overlap, and up to ten of the side after it. A text’s words beyond its side are not shown. The words up to the end of the overlap are in the spelling of the first text, the rest in that of the second.
- One form of kāf and one of yāʾ (ى becomes ي), no vowel marks, tatweel or punctuation. Hamzas stay, and so does the invisible mark that keeps letters apart in Persian words like می‌شود.
- Every written word has a number. A lone و has its own.
- Paragraph breaks are not shown, and readers are told so.

Two texts can type the same words in different ways, and that can betray a join. The key gives the number of overlap words that readers would see typed differently (`typed_differently`).

**From the packet back to the texts.** For every shown word the key has the paragraph, the word number and the text (`from_text`: 0 for the first of `texts`, 1 for the second), in shuffled items too. `split` names the last word from the first text and the first word from the second.

**Masking.** Items have codes such as Q017. Codes and orders come from a random mask that is made with the packet and kept in `key.json`. The items themselves follow from the joins, the texts and the public seed, so anyone can make the packet again once the key is published. A packet that names a source or a kind of item is refused. Keys go to a folder of their own, and the program refuses a readers’ folder inside it or around it. Give each reader only the two files with their own number. Until all answers are in, publish neither the keys nor the joins of the full build. Their hashes can be published at once: `full` prints that of the joins, `make` those of the key and the reader files. `make` also leaves a line in the log of OUT each time it is run, so a second packet cannot go unnoticed.

### Ratings

- `fix` checks both sheets and names the first mistake. Every item needs a translation and an answer. `two` needs the word where the second place begins, and `one` must not have it. The same sheet cannot be given twice, and the ratings cannot be replaced afterwards.
- An item reads on if both readers say `one`.
- The reading is good if the share of known joins is at least 30 points above that of false ones, in exact fractions, and eight ordinary and eight shuffled items were there, of which at least six and at most two read on.
- A reader who says `two` has found the join if the second place begins anywhere from two words before the overlap to three words after it. Any word of the overlap is right, because both texts have it. This is reported and decides nothing.
- An item is recognized if either reader fills that cell with anything but `no`, `none`, `n/a` or a dash. The counts without these items are given beside the first ones, which decide.
- Unattached words, lists, set phrases and agreement between the readers are counted for each kind, and every answer is kept as written.

### Same meaning, and what comes next

This covers every new and known item that reads on, after `fix`.

- The third reader sees the two translations in random order. A catalogue number in one of them is replaced by […], and that is recorded.
- The ten words that follow are taken from the text that the passage uses there. The two other choices are the next words of other new or known items in the same language. Those with the same finer label come first, then those used least.
- All three must look different to a reader and have different matching words. Another way of typing the same words is no other choice. A choice that equals an earlier one is passed over, and the next in order is taken.
- Each reader has other item names in this round, so exchanged sheets are refused.

| The third reader | The next words | `recovered` |
|---|---|---|
| says `no` | anything | `false` |
| says `yes` | both readers choose the right ones | `true` |
| says `yes` | a reader chooses others | `false` |
| says `yes` | the passage has no ten further words | `open: no ten further words` |
| says `yes` | no two other choices can be found | `open: fewer than two other continuations that differ` |

`second.json` lists the items that are not asked, each with its reason, and `recovered.json` counts the two reasons apart.

A reader could notice that some groups of words are offered more than once. The plan takes them from other items, so I leave that. Chance is one in three for one choice and one in nine for both.

## The conclusion

`conclude` takes the first line that applies.

| Case | Outcome |
|---|---|
| The planted check fails | Inconclusive |
| Fewer than 30 known joins with eight words on each side | Inconclusive |
| Test 1 decides nothing | Inconclusive |
| Fewer than 12 new joins with eight words on each side | Against |
| Test 1 fails | Against |
| Test 1 is not reached | Inconclusive |
| The readers cannot tell the controls apart | Inconclusive |
| Test 2 fails | Against, for the passages that no text has |
| Both tests pass | Supported |

Joins seen before count neither among the 30 nor among the 12.

The outcome names one reason. `conditions`, in the same file, has all twelve things that the plan asks for, each with the number found and whether it holds. So if fewer than ten known joins are found and there are fewer than 12 new ones, the outcome is inconclusive and both show. If `conclude` is run before the readers answer, the conditions on readers are empty and the file is `conclusion-before-readers.json`.

## Outside texts

`outside` runs only with the file of fixed ratings, whose hash it saves. Run it after `finish`, so that no choice of the next words can be affected. It looks for every new join of the full build, by the same clause, in three places.

- Records of ‘Abdu’l-Bahá, chosen as in [`commentary.py`](../order-clues/commentary.py). Their number should be 10,908 and is printed.
- First lines that the catalogue gives for BB and BH works without a text here. Works that the inventory withholds are left out. A first line is too short to have most joins, so one that shares seven words in a row with a passage is listed as a lead. A lead is no match.
- The Qur’án file quran-json 3.1.2, checked by its SHA-256, if the coordinator gives its path. Each sūra is one text.

## Comparison runs

`--k 6` and `--k 9` use six or nine words in place of seven, so shared strings have seven or ten. Nothing else changes. These runs have files of their own, decide nothing and give no packet.

## What is saved

No stage overwrites a file. `log.jsonl` has a line when a stage begins and one when it ends, so a run that stopped is on record too. If a stage stops halfway, move the files it wrote aside, keep them, and start it again. After any change to a program, freeze into a new OUT and keep the old one.

Every `.json` outcome in OUT has the seed and the SHA-256 of `frozen.json`. Every outcome in KEYS names the files it was made from, with their SHA-256. A later stage refuses a file that has changed since, and `conclude` refuses keys that come from another build.

| File in OUT | Content |
|---|---|
| `frozen.json` | SHA-256 of the plan, this file, the programs, and the loaders and label files they use. Every stage stops if one has changed |
| `census.json` | Texts and words by author and catalogue language, families in each part, breaks, and words left out by kind and by where they belong |
| `k7/plant.json` | Every planted piece and the joins it allows |
| `k7/fold-0`, `fold-1`, `fold-2`, `full` | `.jsonl.gz` has every join of every kind, `-passages` the passages, `-smaller` what the rule made and no test uses, `.json` the counts and hashes |
| `k7/assigned`, `opened`, `test1.json` | The rounds with their source rows, every match, and the counts |
| `k7/repeats.jsonl.gz` | Only if a build listed a tested join twice: every row concerned |
| `k7/outside.json` | Matches and leads in outside texts |

`-smaller` holds changes inside a family, changes with a short side, joins at a fork that some text has (with those texts), and joins made without a family that no text has. KEYS holds `key.json`, `ratings.json`, `test2.json`, `second.json`, `recovered.json` and `conclusion.json`.

### Checking one join by hand

1. **The two texts.** `left` and `right` give catalogue number, family, and the paragraph and word where the side and the overlap begin and end. `shown` has every written word there, with its flags.
2. **The split.** It lies between the last row of the left `shown` and the first row of the right one. `after` says how the first text goes on from there: up to its next matching word, or up to the break that stops it. `before` says the same for the second text and the first word of the overlap, going back. Each of the two texts can be read through the split without a missing word, and one sees that the overlap could not be longer.
3. **Exact support.** `support` has a row for every place of the unbroken overlap: text, family, place, how many words of the left and of the right side stand there too, and whether the family was left out. `exact` counts texts and families from these rows for the overlap alone, with four words on the left, on the right and on both sides. A family left out is listed and not counted.
4. **Looser matches.** `loose` lists each text that has the join by the plan’s clause. It gives the first and last word of one place, the number of words across found in order there, and the number of places in the whole text where all of them stand in a row. It is never mixed with the exact counts.
5. **The steps.** Look up `passage` in the `-passages` file. Step *n* is made of words *n* to *n* + 7, counted from zero. `read_on` and `read_back` have its two letters, and `several` the ways not taken. `stretches` lists each text with its first and last passage word. `cover` names the stretches used, in order.
6. **A false join.** `fork` has the seven words, the direction, and each way with its families and ten-word runs. The runs are in the order of the text, also where the fork was met reading back.

`nearest` is the place that comes closest without a break: the most words on its shorter side, then the most in all.

## Order of work

```
python3 -B research/opus-third/check.py
python3 -B research/opus-third/check.py --timing
python3 -B research/opus-third/study.py freeze OUT
python3 -B research/opus-third/study.py census COLLECTION OUT
python3 -B research/opus-third/study.py plant COLLECTION OUT
python3 -B research/opus-third/study.py fold COLLECTION OUT --part 0
python3 -B research/opus-third/study.py fold COLLECTION OUT --part 1
python3 -B research/opus-third/study.py fold COLLECTION OUT --part 2
python3 -B research/opus-third/study.py assign OUT
```

Scoring starts here.

```
python3 -B research/opus-third/study.py open COLLECTION OUT
python3 -B research/opus-third/study.py test1 OUT
python3 -B research/opus-third/study.py full COLLECTION OUT
python3 -B research/opus-third/packet.py make COLLECTION OUT READERS KEYS
python3 -B research/opus-third/packet.py fix KEYS READER1.csv READER2.csv
python3 -B research/opus-third/packet.py second KEYS READERS2
python3 -B research/opus-third/packet.py finish KEYS MEANING.csv NEXT1.csv NEXT2.csv
python3 -B research/opus-third/study.py outside COLLECTION OUT --ratings KEYS/ratings.json --quran FILE
python3 -B research/opus-third/packet.py conclude OUT KEYS
```

For the comparison runs, repeat `fold`, `assign`, `open`, `test1` and `full` with `--k 6` and `--k 9`. OUT, READERS and KEYS are three separate folders outside the archives.

## What was tested

Everything ran on invented words, in memory, with Python 3.9.6.

- **The rule.** A second, plainly written version of it shares only the clause for having a join, which has a test of its own. Both give the same new, held and false joins on 32 invented collections, with overlaps of six, seven and nine words. Known joins agree on the six of these where the plain version leaves out every family. In 2,000 small cases every step agrees, in both directions, and in half of them also with each family left out.
- **Known joins.** On 30 more collections the short way gives the same joins as a graph built without the family’s texts.
- **The clause.** It agrees with trying every division of the space in 1,500 cases, with missing, changed, repeated and scattered words. The search agrees with trying every run in 60 collections. All fifteen words of a join are found in other spellings, and none of them is indispensable.
- **No early knowledge.** If the texts of the part left out are replaced, the build stays the same byte for byte. The loader never counts them: with something unreadable in their place it still works. Reversing the order of the texts changes no join.
- **Words left out.** Sixteen texts have the result that I worked out by hand, seven of them from the coordinator. In 1,200 random texts a plain version of the rule agrees. Every way to cut a run in two gives the run back, and every written word is matched, left out with a flag, or closes a quotation, exactly once.
- **The split.** For every new, known and false join of the invented study, both texts can be read through the split without a gap, and no longer overlap is possible.
- **Exact places.** They agree with looking at every place, in random texts and in all matches of the invented study. A text whose first place is broken still shows its whole one.
- **Support.** The coordinator’s five texts give three for each side and none across. They are now a fixed test.
- **The assignment.** Other kinds, families, exposure and order of rows deal every join to the same round. A build with a join listed twice is refused with all its rows.
- **Hashes.** They only nominate. Every match is compared word by word. A forced collision is noticed and the graph starts again.
- **Packets and tables.** No join, passage or wording is used twice. An item of any kind that was seen before gives way to another. The three continuations differ even if most items go on in the same words. Mistakes in sheets are refused, every row of the two decision tables can be reached, and all conditions show if several fail.
- **Determinism.** Every run of the finished checks wrote the same 76 files. `check.py` prints the first 16 digits of their joint SHA-256, here 48ae9ada0f3b02a8. Hashes of the programs and this file are left out of it.

One build of an invented collection with 12,312 texts and 6.2 million words takes about 30 seconds. Memory peaks at about 950 MB with every step in one process, and varies by a few megabytes from run to run. The planned stages run one by one and need less.

The archives, the real Qur’án file and the real catalogue were never read. Their loaders were tested with invented stand-ins of the same form. The stages ran only in memory, and of the command lines only the reading of their arguments was tested. So `freeze` and `census` will be the first run on a disk and on real texts.

## Weaknesses known beforehand

- **Few false joins.** A fork needs two ways with two families each, and room on both sides. If there are few, Test 1 cannot reach .01 and Test 2 loses controls. `assign` shows this before anything is opened. It would be no evidence either way.
- **False joins differ from new ones.** They sit where wording serves several passages. Matching evens out only length and number of families.
- **The family index was made from all texts.** It decides which texts are dealt together. The builds know nothing else of the part left out.
- **Families are no independent witnesses.** Two can go back to one source.
- **Words.** Some spellings of one word stay different, and some different words become the same.
- **One place for each match.** `from`, `to` and `in_order` describe the first place, not the best. Only unbroken places are looked for in the whole text.
- **Seen before in one round only.** A passage can share eight words with fragments.csv in one build and be shorter in another. Its join counts as in its own round. `assigned.json` gives the number.
- **Language.** The label follows a short word list. In the count of passages by language it is applied to matching words, where an opening و is gone, so a few Arabic passages may be counted as Persian.
- **Readers** may notice a change of typing habits, or a subject that changes where a paragraph ended. A stretch and its next words mostly come from one text, so its habits could also point to the right continuation.
