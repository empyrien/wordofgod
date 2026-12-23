# Operational specification

What the programs do wherever [the plan](plan.md) leaves something open. Written by Claude Code Opus 5.6 on 23 December 2026, after the plan was published at 8d5c0b4 and before any archive was opened. The theory, the rule and every threshold are those of the plan. All tests so far use invented data. The plan wanted these notes in the header of the program. They are too long for that.

| File | What it does |
|---|---|
| [`study.py`](study.py) | Passages, joins, the planted check, Test 1 and the search in outside texts |
| [`packet.py`](packet.py) | Reader packets, keys, ratings, Test 2 and the conclusion |
| [`check.py`](check.py) | 18 checks of both, on invented data in memory |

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

What is left is the **matching word**. All lengths, overlaps and spaces count matching words. A lone و or a lone ء leaves nothing and takes no part. When words are printed, a lone و stands with the word after it and a lone ء with the word before it.

Only one و is left out. So وجوه is matched as جوه, but ووجوه as وجوه, and the two do not match. This follows the plan’s wording, and I leave it.

**Breaks.** A run ends at … or three or more dots in a row, at the word انتهى however its last letter is typed, and at the end of a record. The plan names no other sign, so dots with spaces between them, وانتهى and الی آخر are no break. A paragraph break is none either. Nothing crosses a break: no shared string, no stretch, no side, and no place where a text has a join.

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
2. **One round for each join.** `assign` reads only the three finished builds. If several rounds make a join, it goes to the round with the lowest SHA-256 of `opus-third/round/`, the join and the part left out. It has the kind that it has in that round. All this is fixed before a part is opened, so no round can be chosen because it succeeds.
3. **Can the test pass?** `assign` also prints how many joins of each kind there are, and how many new ones must be found to reach p ≤ .01 if no false one is. This is known before anything is opened.
4. **Opening.** Each join is looked for once, in the part left out of its round, by the full clause above. Every match is saved with its place and its written words.
5. **Counting.** Every join counts that has four words on each side and was not seen before. If new and false joins were equally easy to find, p would be the chance of finding at least this many new ones among all that are found.

| Result | Verdict |
|---|---|
| Fewer than ten known joins found | Decides nothing |
| At least five new ones found and p ≤ .01 | Passes |
| The share of new ones is no larger than that of false ones | Fails |
| Anything else, also if there is no new or no false join | Not reached |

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

No join is used twice. No two items come from one passage or one pair of texts, and none have seven words in a row in common. The words that follow a join count here too, so no item shows how another goes on. The program refuses a packet with two equal items.

### What readers see

- Up to ten matching words of the side before the overlap, the overlap, and up to ten of the side after it. A text’s words beyond its side are not shown. The words up to the end of the overlap are in the spelling of the first text, the rest in that of the second.
- One form of kāf and one of yāʾ (ى becomes ي), no vowel marks, tatweel or punctuation. Hamzas stay, and so does the invisible mark that keeps letters apart in Persian words like می‌شود.
- Every written word has a number. A lone و has its own.
- Paragraph breaks are not shown, and readers are told so.

Two texts can type the same words in different ways, and that can betray a join. The key gives the number of overlap words that readers would see typed differently (`typed_differently`).

**Masking.** Items have codes such as Q017. Codes and orders come from a random mask that is made with the packet and kept in `key.json`. The items themselves follow from the public seed alone, so anyone can make the packet again once the key is published. A packet that names a source or a kind of item is refused. Keys go to a folder of their own, and the program refuses a readers’ folder inside it or around it. Give each reader only the two files with their own number. Until all answers are in, publish neither the keys nor the joins of the full build. Their hashes can be published at once.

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
- Each reader has other item names in this round, so exchanged sheets are refused.
- A passage is recovered if the third reader says `yes` and both readers choose its own words. Without ten more words, or without two other choices, it stays `open`.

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

## Outside texts

`outside` runs only with the file of fixed ratings, whose hash it saves. Run it after `finish`, so that no choice of the next words can be affected. It looks for every new join of the full build, by the same clause, in three places.

- Records of ‘Abdu’l-Bahá, chosen as in [`commentary.py`](../order-clues/commentary.py). Their number should be 10,908 and is printed.
- First lines that the catalogue gives for BB and BH works without a text here. Works that the inventory withholds are left out. A first line is too short to have most joins, so one that shares seven words in a row with a passage is listed as a lead. A lead is no match.
- The Qur’án file quran-json 3.1.2, checked by its SHA-256, if the coordinator gives its path. Each sūra is one text.

## Comparison runs

`--k 6` and `--k 9` use six or nine words in place of seven, so shared strings have seven or ten. Nothing else changes. These runs have files of their own, decide nothing and give no packet.

## What is saved

No stage overwrites a file. `log.jsonl` has a line when a stage begins and one when it ends, so a run that stopped is on record too. If a stage stops halfway, move the files it wrote aside, keep them, and start it again. After any change to a program, freeze into a new OUT and keep the old one.

| File in OUT | Content |
|---|---|
| `frozen.json` | SHA-256 of the plan, this file, the programs, and the loaders and label files they use. Every stage stops if one has changed |
| `census.json` | Texts and words by author and catalogue language, families in each part, words left out, and breaks |
| `k7/plant.json` | Every planted piece and the joins it allows |
| `k7/fold-0`, `fold-1`, `fold-2`, `full` | `.jsonl.gz` has every join of every kind, `-passages` the passages, `-smaller` what the rule made and no test uses, `.json` the counts and hashes |
| `k7/assigned`, `opened`, `test1.json` | The rounds, every match, and the counts |
| `k7/outside.json` | Matches and leads in outside texts |

`-smaller` holds changes inside a family, changes with a short side, joins at a fork that some text has, and joins made without a family that no text has. KEYS holds `key.json`, `ratings.json`, `test2.json`, `second.json`, `recovered.json` and `conclusion.json`.

### Checking one join by hand

1. **The two texts.** `left` and `right` give catalogue number, family, and the paragraph and word where the side and the overlap begin and end. `shown` has every written word there, with its flags.
2. **Exact support.** `support` has a row for every place of the unbroken overlap: text, family, place, how many words of the left and of the right side stand there too, and whether the family was left out. `exact` counts texts and families from these rows for the overlap alone, with four words on the left, on the right and on both sides. A family left out is listed and not counted.
3. **Looser matches.** `loose` lists each text that has the join by the plan’s clause, with first and last word and the number of words across that are found in order. It is never mixed with the exact counts.
4. **The steps.** Look up `passage` in the `-passages` file. Step *n* is made of words *n* to *n* + 7, counted from zero. `read_on` and `read_back` have its two letters, and `several` the ways not taken. `stretches` lists each text with its first and last passage word. `cover` names the stretches used, in order.
5. **A false join.** `fork` has the seven words, the direction, and each way with its families and ten-word runs.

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
- **Hashes.** They only nominate. Every match is compared word by word. A forced collision is noticed and the graph starts again.
- **Packets and tables.** No item, control or wording is used twice. Mistakes in sheets are refused, and every row of the two decision tables can be reached.
- **Determinism.** Every run of the finished checks wrote the same 73 files. `check.py` prints the first 16 digits of their joint SHA-256, here 43166a5407e25ef1.

One build of an invented collection with 12,312 texts and 6.2 million words takes about 30 seconds. Memory peaks below 950 MB with every step in one process. The planned stages run one by one and need less.

The archives, the real Qur’án file and the real catalogue were never read. Their loaders were tested with invented stand-ins of the same form. The stages ran only in memory, and of the command lines only the reading of their arguments was tested. So `freeze` and `census` will be the first run on a disk and on real texts.

## Weaknesses known beforehand

- **Few false joins.** A fork needs two ways with two families each, and room on both sides. If there are few, Test 1 cannot reach .01 and Test 2 loses controls. `assign` shows this before anything is opened. It would be no evidence either way.
- **False joins differ from new ones.** They sit where wording serves several passages. Matching evens out only length and number of families.
- **The family index was made from all texts.** It decides which texts are dealt together. The builds know nothing else of the part left out.
- **Families are no independent witnesses.** Two can go back to one source.
- **Words.** Some spellings of one word stay different, and some different words become the same.
- **Language.** The label follows a short word list. In the count of passages by language it is applied to matching words, where an opening و is gone, so a few Arabic passages may be counted as Persian.
- **Readers** may notice a change of typing habits, or a subject that changes where a paragraph ended.
