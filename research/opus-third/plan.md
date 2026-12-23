# Where one text stops, does another go on?

Third design by Claude Code Opus 5.6, 22 December 2026, at 442c798. The collection is unopened and no program exists yet.

**Theory.** The Báb and Bahá’u’lláh repeat passages from text to text, and stop at different places. Where one text leaves a passage, unrelated texts go on with it. By changing texts at the words they share, a reader can follow connected language that no single text has.

The structure is repetition with unequal stops. The rule takes every word from a source, keeps the order and decides where to stop. No word, name or subject is searched for.

## What suggests it

- **One saying, two lengths.** Four works quote a saying of the Báb’s about waiting until nine. [BH00005 ¶223](https://portlandiator.github.io/PI_browser/?id=BH00005&paragraph=223&lang=original), [BH00006 ¶23](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=23&lang=original) and [BH00008 ¶86](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=86&lang=original) stop after فتبارک اللّه احسن الخالقین, “so blessed be God, the best of creators”. [BH00004 ¶224](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=224&lang=original) goes straight on with و اشهد انّ, “and bear witness that”. An earlier study found no text of the Báb’s here with this wording ([report](../lost-words/README.md), [the four places](../lost-words/fragments.csv)).
- **A writer who says there is more.** At [BH00008 ¶240](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=240&lang=original) another sentence of the Báb’s breaks off with الی آخر, “to the end”.
- **Plenty of shared wording.** 323,098 pairs of records share a run of seven words that stands in at most 24 records ([index](../text-families/results.json)).

No source tells a reader to change texts. That is my hypothesis. The first example would not pass my own rule, because the [family index](../text-families/README.md) groups three of its four works.

**Ordinary explanations.** Two texts may quote one earlier text. A joined passage is then a recovered stretch of that text, and no hidden message. Or two set phrases meet by accident, and the passage is nothing. The tests are there to tell the second case from the first.

## Four ideas

| Idea | What suggests it | What would count against it | Decision |
|---|---|---|---|
| **1. Read on from text to text.** Where one text leaves a repeated passage, follow the texts that go on. | The quotations above. | Unseen texts never have the joined words, or readers see the break. | **Chosen.** It gives continuous language word by word, and texts kept apart can prove it wrong. |
| **2. A text that turns back.** Its last part answers its first, the next to last its second, and so on to the middle. | When descent is complete and ascent begins, the Báb says [“make the first last”](../points-and-direction/ranks.md). | Passages equally far from the middle share no more rare words than passages equally far from any other point. | A good next study. It pairs passages and gives no new text to read. Letters also open and close alike. |
| **3. The first unit as a mirror.** Read gate *n* of every unit of the Bayán with gate *n* of the first. | The Báb’s “mighty rule” for the Bayán is to [make the first Unity a mirror](../letter-instructions/README.md) and all else its appearances. | Gates with the same number are no more alike than others. | Not first. Few works have units of nineteen, and he may mean nineteen persons, not chapters. |
| **4. Two lists, one table.** The third member of one list belongs to the third of the next. | A prayer lists four rivers, then four devotions. [Another work pairs them](../reading-checks/prayer.md) in that order, four of four. | Members in the same place are found together elsewhere no more often than others. | Not first. Each reading ends after a few words, and a customary order would explain a match. With the colors only two of four agree. |

## Closest earlier work

| Earlier work | What it did | What is new here |
|---|---|---|
| [Related records](../text-families/README.md), series 21 | Used shared strings to group records | Follows the shared words out of one record into another |
| [Words of the Báb known only from Bahá’u’lláh](../lost-words/README.md), 109 | Listed sentences that several works quote, one at a time | Joins quotations that overlap |
| [Gaps restored from parallels](../parallel-gaps/README.md), 22.10 | Supplied up to eight words between two fixed edges | There is no gap. Reading goes on until the texts disagree |
| [Second anchors](../last-gate/extracts.md), 26.7, and [matched passages](../alignments/passages.md), 56.4 | Asked if two texts that share a passage also share what follows | Here the two texts part, and other texts decide |
| [Study 1](https://github.com/empyrien/wordofgod/pull/16) | Read the Arabic of one text across its Persian | Nothing is skipped, and the next words come from another text |
| [Study 2](https://github.com/empyrien/wordofgod/blob/13dafd0cb0d8696c6c615fbb027a44137494b417/research/opus-second/plan.md) | Changed the dots of each word | Every word stays as written |
| [PR 15](https://github.com/empyrien/wordofgod/pull/15) | Tried 1,424 rules that pick words by position | No position is chosen |

## Exposure

More than forty register searches and a search of the study files found no test that joins texts in this way. I have read the setup files, the one-line map, part of the plan index, the accounts of studies 1 and 2, and about 35 reports and plans. I know PRs 11–15 only by description. Of the texts themselves I have seen only what these reports quote. The inventory has been searched often by other rules.

I have seen the wording in [fragments.csv](../lost-words/fragments.csv), which includes both examples above. Passages that share eight words with it are listed apart and count in no test.

Recovering lost works from quotations is an old method, and genomes are read by joining overlapping fragments. I have not searched the literature for an earlier use on these Writings.

## The rule

**1. Texts.** Read all 12,312 records (651 of the Báb, 11,661 of Bahá’u’lláh, 6,155,977 words) with [`inclusion.readings`](../all-records/inclusion.py). None is left out. Two texts are **unrelated** if they belong to different families. There are 12,034 families.

**2. Words.** Apply the project’s `normalize`. For matching only, write ة as ه, ؤ as و, ئ as ي and پ چ ژ گ as ب ج ز ك, and drop ء. Leave out و when it stands alone or opens a word with two or more letters after it. No length below counts it. Keep the written form, record, paragraph and number of every word. A run may cross a paragraph break. It may not cross the end of a record, a printed omission (… or three dots), or انتهى, “it is ended”, which closes quotations.

**3. Reading on.** Take the last seven words read. Find the words that follow them in at least two unrelated families.

- **One such word.** Read it and go on.
- **None.** Stop.
- **Several.** Compare the next ten words each way, as far as two unrelated families share them. A way without ten such words is dropped. If two ways have three words in a row in common, they are variants of one passage, and the one in more families stays. If one way is left, follow it. If none is left, stop. If two or more are left, this is a **fork**. Stop there too.

Seven words found in more than 24 families are a **stock phrase**. Stop there as well. The family index uses the same limit for records.

**4. Passages.** Reading back works the same way. A passage is a run in which reading on and reading back agree at every step. Each step therefore rests on eight words that two unrelated families share. A run that returns to its own beginning is dropped.

**5. Joins.** Start with the text that has the opening of the passage and reaches furthest without a break. Where it stops, change to the text that has at least the last seven words and reaches furthest. Go on like this to the end. A change between unrelated texts is a **join**. The words that both texts have there are its **overlap**. A join needs at least four more words on each side. Ties go to the lower catalogue number.

A text **has** a join if it has, in order, three of the four nearest words on each side and four fifths of the overlap, in a space at most a quarter longer.

**Example on unrelated words.** Four letters quote a famous speech.

| Letter | Quotation |
|---|---|
| 1 | four score and seven years ago our fathers brought forth on this continent a new nation, conceived in liberty |
| 2 | seven years ago our fathers brought forth on this continent a new nation, conceived in liberty |
| 3 | forth on this continent a new nation, conceived in liberty, and dedicated to the proposition that all men |
| 4 | on this continent a new nation, conceived in liberty, and dedicated to the proposition that all men are created equal |

The passage runs from “seven years ago” to “that all men”. Any eight words in a row of it stand in two letters. Letter 1 stops at “liberty” and letter 3 goes on, so the overlap is “forth on this continent a new nation, conceived in liberty”. No letter has the join.

**6. Three kinds of join.**

| Kind | How it arises | What it is for |
|---|---|---|
| **New** | The rule makes it. No text has it | The claim |
| **Known** | Leave out one family. The rule makes the join from the others, and none of them has it. A text of the family left out does | A real passage, reached by the same steps |
| **False** | At a fork, two unrelated families go each way. Take the words that lead up to it in a text of the first pair, and the words that follow in a text of the second. The overlap has seven words or more, and no text has the join | The same kind of wording, where the texts themselves show that the passage goes elsewhere |

All three are made of wording that unrelated texts repeat, so familiar wording alone should not favor the new ones. The unit in every count is the distinct join.

## Test 1. Do unseen texts have the new joins?

Deal the families into three parts by SHA-256 of `opus-third/` and the family label, modulo 3. Build passages from two parts. Each new join is now a forecast of at least fifteen words that none of these texts has. Open the third part and ask if any text there has the join. Do the same for the known and the false joins made from the same two parts. Leave out each part once. A join that arises in several rounds counts once.

Support needs both of these:

- at least five new joins are found this way
- a larger share is found than of the false joins (one-sided Fisher exact test, p ≤ .01)

The known joins show how often a real one can be found. If fewer than ten of them are, the parts are too small and the test decides nothing. The comparison is also reported with false joins matched one to one in length of overlap and number of families.

## Test 2. Can readers find the join?

Now build from all families. The new joins that remain are in no text at all, so only sense and outside sources can judge them.

**Items.** Take up to 32 new joins with at least eight words on each side, in SHA-256 order of their words, alternating between the two authors, one from each passage and each pair of texts. For each, take the known and the false join of the same author and language that are nearest in length of overlap and number of families. A stretch is Persian if it has a word from an [earlier list](../lost-words/addendum.md), without آن. Show ten words before the overlap, the overlap and ten after, or as many as there are.

- Nothing marks the join. The words on each side come in the written form of the text they are taken from, for known joins too.
- All items use one form of kāf and yāʾ, without vowel marks or punctuation. Hamzas stay.
- Mix in eight stretches of ordinary prose that no other text repeats.
- Mix in eight unused known joins with their inner five-word pieces reordered. Of 999 random orders, take the one whose new neighbors most often stand side by side elsewhere.

**Readers.** The coordinator supplies them. Two work apart, each with the items in a different order. They see neither this plan nor the sources, and I do not rate. For every item they translate literally, name words that do not attach, and say if all the words come from one place or from two. If two, they mark where the second begins. They also say if they recognize the wording, or if it is a list or a set phrase. Results are given with and without the items that either reader recognizes. The first count decides.

An item **reads on** if both readers say one place.

- **Is the reading any good?** Known joins must read on at least 30 points more often than false ones. At least six of the eight ordinary stretches must read on, and at most two of the shuffled ones.
- **Support** needs new joins to read on more often than false ones (one-sided Fisher exact test, p ≤ .05), and at least half of the new ones to read on.

**Continuation.** Do this for every new and known item that reads on. A third reader, who sees only the two translations, says if both make the same statement across the join. The first two readers then choose the next ten words of the passage from three continuations, two of them taken from other items in the same language. A new passage is **recovered** if it passes both steps. If it has no ten further words, the second step stays open and the report says so.

## Outside texts

After the ratings, look for every new join in these places:

- the 10,908 records of ‘Abdu’l-Bahá in the same archives ([loader](../order-clues/commentary.py)), which take no part in any build
- the first lines that the catalogue gives for works whose text is missing here
- the Qur’án file used by [earlier studies](../quotation-windows/README.md), and printed editions, by the coordinator

The program has no Qur’án to consult. Any Qur’ánic passage it joins is therefore a check with a known answer. A new passage found in print is a success for the rule and not a new text.

## Can the tests find a real passage?

- **Planted.** Before any real join is printed, take 60 stretches of 60 words that only one family has. Hide their own texts, and put six pieces of 20 to 35 words from each into six unrelated records. Where the pieces cover every eight words twice and none has the join, the rule must make it in at least four cases of five. This checks the program.
- **Real.** The known joins are passages that the texts themselves cut at different places, with all their variants. At least 30 of them, with eight words on each side, are needed for a fair trial.

## What counts for and against

| Result | Conclusion |
|---|---|
| Planted and known joins are found, but fewer than 12 new ones have eight words on each side | Against. The texts stop together, or one of them has the whole |
| Unseen texts have new joins no more often than false ones, though they have known ones | Against. Set phrases meet, and no passage stands behind them |
| Test 1 passes, but in a valid reading Test 2 fails | Against, for the passages that no text has |
| At least 12 such new joins, and both tests pass | **Supported.** Each recovered passage is published with its sources as a forecast for manuscripts and printed editions |

Both tests must pass, so neither p-value needs a correction. Support would show that quotation carries connected language from text to text. Quoting in part is an ordinary habit. It would not show a second meaning, or that anyone meant the pieces to be joined.

**What I expect.** The rule will rebuild known passages, and Test 1 may well pass. I am unsure about the passages that no text has. Many may be prayers, closing formulas and verses of the Qur’án.

## Limits

- A new join needs at least four texts, two on each side. Rarer quotations are out of reach.
- Families catch close copies only. Two unrelated texts can still go back to one source, so they are not two independent witnesses to its wording.
- The final new joins are what is left when every join that some text has is taken away. They will be less reliable than Test 1 suggests. That is why they are read.
- Passages whose every join is in some third text are longer than any one text’s share, but contain no new join. They are listed apart and count in no test.
- The typed texts were not checked against manuscripts. BB and BH are catalogue labels. Some texts are in a secretary’s words or quote other people.

## Order of work and stopping

1. Write `study.py`, `packet.py` and `check.py`. Test them on invented text only: the example above, a fork, a variant, a way that ends early, a stock phrase, a loop and a join inside one family. State in the header anything this plan leaves open. Log the SHA-256 of each file and the seed 20261222.
2. Open the archives with the loader that verifies their checksums. Print the records, families, words, shared strings, stock phrases, forks, passages and joins of each kind, by author and language.
3. Run the planted check, then Test 1, then the full build. Save every join of every kind with its sources, positions, overlap and nearest text, whatever the outcome. Report each author, and joins that pass from one to the other.
4. Write the packet and its key. Stop for the readers.
5. Decode the ratings, look in the outside texts and report.

Nothing is tuned on the collection, and no number here changes after step 2. A fault found later is reported with both results. Overlaps of six and of nine words are run for comparison and decide nothing.

The outcome is **inconclusive** if the planted check fails, if there are fewer than 30 known joins, if Test 1 finds fewer than ten of them, or if the readers cannot tell known joins from false ones.

The program uses the Python 3.9 standard library in one process, under 1.5 GB. It stores runs of words as 64-bit hashes and checks every match word by word. A timing trial on invented text comes first.
