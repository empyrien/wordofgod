# Do separated pieces of one paragraph read as connected prose?

Readers may accept a rearrangement simply because its pieces come from one place. This test measures how often that happens. `local.py` has not been run, so there are no results here. Everything below was fixed without seeing any passage from the collection.

## What the earlier readings show

These counts come from `table.csv` and `result.json`.

| Sixteen words from | Order | Clear to both readers |
|---|---|---:|
| Continuous text | as written | 20/24 |
| Continuous text | 4321 | 8/24 |
| Continuous text | 2413 | 5/24 |
| Continuous text | 3142 | 3/24 |
| Different works | all four orders | 0/96 |

* The 16 scrambled acceptances come from 9 passages. Three of those passages supply 9 of the 16. Passages should therefore be counted, not cards.
* Eight of the 16 Arabic passages were accepted in some scrambled order, against one of the eight Persian passages. The numbers are small, but the languages should be reported separately.
* Nine of the 96 cards made from different works had three clear links and still no clear whole. Links and wholes need separate marks.

The pieces in those scrambles had been neighbors, so they shared a sentence or a thought. The counts do not tell us what happens when the pieces were never adjacent.

## The three versions

Each triple uses one paragraph of at least 96 words.

| Version | Opening, 16 words | Concealed ending, 8 words |
|---|---|---|
| **Forward** | Pieces 1 2 3 4 | Pieces 5 6 |
| **Scrambled** | The same pieces as 2 4 1 3 or 3 1 4 2 | The same pieces as 6 5 |
| **Intact** | 16 continuous words | The next 8 words |

The map takes four words and skips eight, six times. From word 1 it takes the pieces that begin at words 1, 13, 25, 37, 49 and 61. Every join in the first two versions is new.

2413 and 3142 are the only orders of four pieces in which no two neighboring numbers touch. Each is used for about half the triples. In the full scramble no piece is followed by the next one in the text.

The intact control comes from the same paragraph, at least eight words away from the map. It has the same author, subject and spelling, but different words.

## What is matched

| Feature | Rule |
|---|---|
| Source | One paragraph for all three versions, and one triple per catalogue family |
| Length | 16 + 8 words, with joins after every fourth word |
| Familiar joins | The two words at a join are familiar if they are neighbors in another family. All three versions have the same number in the opening and the same number in the ending |
| Shared wording | No run of four words, as shown, occurs in another family. A run across a new join occurs nowhere in the collection |
| Distinctive content | Each piece has a word outside the 150 most widespread in its language. Each passage has at least ten different ones, and the control is within two of the map |
| Written form | Vowel signs and hamzas are kept. Punctuation is removed from every version, since it could reveal a join |

## How passages are chosen

1. **Exclusions.** Every item in `table.csv` is from split 1 or 3. Only families in splits 0, 2 and 4 are used here, which excludes them all. The seven records named in `map.md` are excluded too. If `sets.tsv` is beside the script, its records are also excluded.
2. **Order.** Families, paragraphs and starting words are tried in SHA-256 order. The first match in a family is taken and nothing is passed over for its wording.
3. **Balance.** Arabic and Persian by Bahá’u’lláh and the Báb take turns until there are 24 triples. If one group runs out, the others continue. The earlier plan suggests that Persian works by the Báb may be few.
4. **Shortage.** With fewer than 20 triples, the script writes the counts and no cards. The rules should not then be loosened for this sample.

`local.json` records how many starting words and maps failed each rule.

## Reading

* **Decks.** There are six, with 12 cards each if the groups fill evenly. A deck never contains two versions of one triple.
* **Openings.** Two fresh sessions read each deck in `opening/`, in different orders. That is 12 sessions.
* **Endings.** Save all opening votes first. Twelve other sessions then read all 24 words of every card in `ending/`, including cards whose openings failed. Do not tell them the earlier votes.
* **Concealment.** Give a session only its own folder. Keep `key.csv` and `local.json` back until all votes are saved. `local.json` lists a SHA-256 for each file, so later changes can be detected.

The instructions are in each `read.txt` and are the same for all versions. Readers give a literal reading before any mark. Each join is marked linked, possible sentence break, does not fit, or undecided. A link must name the two words and their relation.

## Scoring

| Measure | Requirement |
|---|---|
| Opening accepted | Both readers mark the whole Y |
| Ending holds | Both ending readers mark the whole Y, and mark bars 4 and 5 L or S |
| Full pass | Both of the above. A further reader, given only the four literal readings, finds the same main assertion |
| New join linked | Both readers mark that join L |

U counts as not accepted. Report split votes as well.

1. **The main number** is the share of forward openings accepted, with its exact 95% interval from `interval_95` in `local.json`. Give the scrambled and intact shares beside it.
2. **The one test** compares forward and scrambled openings within triples. If *a* triples favor one version and *b* the other, use a two-sided sign test on *a* and *b* at 5%.
3. **Everything else is descriptive:** endings, full passes, linked joins, language, author, scramble and number of familiar joins. Show all of it, including zeros.

If fewer than two thirds of the intact openings are accepted, the readers or cards are too insensitive for low counts elsewhere to mean much.

## Reading the result

| Result | What may be said |
|---|---|
| Forward is often accepted | Pieces of one paragraph can seem connected when they are not. An accepted opening from a method that stays within a paragraph is weak evidence |
| Forward is accepted more than scrambled | Text order helps even across gaps. A selection that runs forward needs a forward control |
| Both are accepted about equally often | No effect of order was detected. This does not show that there is none |
| Both are rare and intact is common | Under these rules readers usually notice the new joins |
| Openings pass and endings fail | The concealed ending is doing useful work and should be required |

**Evidence** here is the number of accepted passages under these rules. **Analogy** begins when that rate is applied to another selection method, a different piece length or a proposed hidden text. An accepted forward passage is a false positive by construction. It is not a discovery, even if it reads well.

## Limits

* **Small sample.** With 24 triples, no acceptances would still allow a true rate of about 14%. The sign test needs at least six differing triples, all in one direction, to reach 5%.
* **Filtered passages.** The rate applies to paragraphs of 96 words or more with unshared wording and matched joins. Formulaic prose may be accepted more often. The filters may also favor certain kinds of join.
* **Order and distance change together.** Scrambled neighbors are usually farther apart in the paragraph than forward ones. The test cannot separate the two.
* **The control has different words.** Only forward and scrambled share the same pieces. Intact measures sensitivity and does not isolate the effect of the gaps.
* **Pieces are runs of four words, not phrases.** Each is grammatical only in the sense that the author wrote it continuously. It may begin or end inside a phrase.
* **One map.** Other gaps and piece lengths are untested.
* **Visible bars.** They may make readers more suspicious of joins, equally in all versions. This is one reason not to compare the rates directly with the earlier 20/24 and 8/24.
* **Machine readers.** Two sessions of one model may share mistakes. The interval covers the choice of passages, not the choice of readers. Human readers would be a separate replication.
* **Exposure.** Other studies in `map.md` used readers too, and most of their records are not identified here. They cannot be excluded by name. A model may also know a passage from elsewhere, so the `known` column matters.
* **Labels and copies.** Language labels are approximate. The shared wording rule catches literal copies under another catalogue number but not paraphrases.

After this run, the families in `key.csv` are no longer unread.

## Running it

`python3 -B local.py RAW OUT`

OUT must be new or empty. The script reads the four supplied files and uses only the standard library. It works through a few hand-calculated examples before opening the data. If the paragraph lengths in `forms.tsv` and `records.tsv` disagree for a record, that record is not used and is listed in `local.json`.
