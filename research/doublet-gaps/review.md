# Review of the blind fill-in cards

**Result.** The two readers completed 6 and 3 of the 20 blanks exactly. Every success was a two-word blank. The
automatic method met its own criterion on 1 of 20, a stock phrase that both readers also gave. The cards show that
some short conventional phrases can be guessed from their surroundings. They give no support to a doublet key, and
no unknown wording was recovered.

Both readers were AI sessions, named here after their files: `claude` and `sol`. I am also a Claude model, so I am
not a neutral judge of the first. No human reader took part.

**The counts below were made by hand. `score.py` has not been run.** If its output differs, use the output.

## Criteria

- **Fill, readers and two-word link cards:** every withheld word, in order.
- **Fill, same-root cards:** the rule names one word, which must stand somewhere in the blank (`study.py:433-439`).
- **Continue (cards 5 and 18):** ordered overlap with the fifteen words after the blank. No pass mark was set.
- **Equality:** the study's main spelling rule (`study.py:46-55`). Every word counted as in place also agrees in the
  stricter written letters (`study.py:58-62`).

Partial matches are listed separately and earn no credit.

## Counts

| Fill cards | claude | sol | automatic |
|---|---|---|---|
| Criterion met | **6 of 20** | **3 of 20** | **1 of 20** |
| Cards | 2, 8, 12, 15, 20, 22 | 8, 20, 22 | 8 |
| Words in the right place | 21 of 83 | 12 of 83 | see next table |
| Of these, function words | 13 | 8 | |
| Right words anywhere in the blank | 30 | 21 | 3 (28 words offered) |
| Blanks of two words: complete; words in place | 6 of 13; 15 of 26 | 3 of 13; 9 of 26 | |
| Blanks of 4–12 words: complete; words in place | 0 of 7; 6 of 57 | 0 of 7; 3 of 57 | |

In the seven longer blanks, every word in the right place was a function word. "Function word" follows a short list
of my own in `score.py`, because the study's list needs files that are not here.

**The same task for all three** exists only on the eight two-word link cards:

| Link cards | claude | sol | automatic |
|---|---|---|---|
| Adjacent in the Báb (1, 2, 3, 16): complete; words in place | 1 of 4; 3 of 8 | 0 of 4; 2 of 8 | 0 of 4; 0 of 8 |
| Not adjacent, the control (8, 12, 15, 20): complete; words in place | 4 of 4; 8 of 8 | 2 of 4; 5 of 8 | 1 of 4; 3 of 8 |

The automatic method's only success is on a control card. On the 12 same-root cards its word was never in the blank.
On the two doublet cards (19, 22) it also failed, while both readers completed 22.

**Confidence.** All five fill answers marked high were correct (claude 2, sol 3). For medium, claude had 3 of 4 and
sol 0 of 9. For low, claude had 1 of 14 and sol 0 of 8.

**A simple reference.** If each reader's two-word answers are moved to the other two-word cards, an average of 0.75
(claude) and 0.83 (sol) words fall in place, against 15 and 9 on the right cards. The answers therefore depended on
the card and were not just common words. This is descriptive, not a significance test.

## Partial matches, not counted above

| Kind | Cases |
|---|---|
| Same word, different attached particle | Card 7, both readers |
| Same word, different number, tense, definiteness or ending | claude: 9, and two in 19. sol: 1, 6 |
| Different word from the same root | sol: 9, 19. automatic: 22 |

The first kind is found by the study's own rule. I judged the other two by hand, for content words only. They are
listed by position in `score.py`, so anyone can dispute them.

Eight content words were offered for a blank but stand **after** it: claude 7 (two), 11, 19 (two); sol 3, 7, 10. The
two in card 19 are also partial matches.

## Card by card

Wording is described in English glosses. Scores are words in place for claude / sol. For the automatic method, "in
place" applies to link cards and "absent" means the predicted word is not in the blank.

| Card | Blank | Readers | Automatic | Observation |
|---|---|---|---|---|
| 1 | 2 | 1 / 1 | 0 | The text has "and" with the plural "tents". sol gave the singular, the closest miss of all. claude gave "banner", a different noun from the same imagery. |
| 2 | 2 | **2** / 1 | 0 | Two divine names. sol had the second right and chose a different first. |
| 3 | 2 | 0 / 0 | 0 | Two superlatives. claude gave one superlative and a plain adjective, sol two superlatives, none of them the right ones. One of sol's stands just after the blank. The automatic answer is a prepositional phrase. |
| 4 | 2 | 0 / 0 | absent | Both expected "and" with a second verb. The text has "before the faces of". A second verb comes only after the blank, and it is not either reader's verb. |
| 6 | 8 | 0 / 0 | absent | The text breaks off into praise of the One who adorned the tablets. Both readers continued with phrases about a kingdom of utterance. sol has "by His name" where the text has "by the name of", in another position. |
| 7 | 8 | 0 / 0 | absent | Both foresaw bounty followed by "no god but Thou". The text adds two more nouns before the formula, so every word is displaced: five of claude's words and four of sol's are present, none in place. sol also detached a conjunction that this extract attaches. |
| 8 | 2 | **2** / **2** | **2** | "And to Thee", repeating a phrase the readers say is visible. Parallelism is enough to explain it. |
| 9 | 4 | 3 / 0 | absent | claude has the right formula with "wills" for "willed". That one verb form makes the blank a miss. sol used a noun from the same root in a different phrase. |
| 10 | 6 | 0 / 0 | absent | The text says that this is better for the person addressed, with God. claude expected testimony about a wronged Youth, sol a sign of God. The shared words, "this" and "God", have different roles or places. |
| 11 | 12 | 2 / 1 | absent | The text speaks of making the Cause manifest and causing things to speak of God's oneness. claude has the same outline, "We have … and We …", but its verbs are hearing and answering. Only "already" and "and" match. sol wrote about a person who reads and hears. |
| 12 | 2 | **2** / 0 | 0 | claude repeated a parallel phrase, "upon the highest". sol followed the banner image instead. |
| 13 | 2 | 0 / 0 | absent | Both gave "and Possessor of". The text has "in truth" and then begins "all". The readers agree with each other and are both wrong. |
| 14 | 2 | 1 / 0 | absent | claude foresaw a closing epithet and a new sentence. The sentence opening is right, the epithet is not. sol read it as one continuous phrase. |
| 15 | 2 | **2** / 1 | 1 | "In His prison". sol and the automatic method have only "in". |
| 16 | 2 | 0 / 0 | 0 | The text has two less usual epithets, "soaring" and "subtle". Both readers began with the common "Mighty". |
| 17 | 7 | 0 / 1 | absent | The text speaks of degrees of divine will and power. Both readers expected a definition of terms. The only shared word is "and". |
| 19 | 12 | 1 / 1 | absent | claude foresaw First and Last. The text has both ideas as "a first … a last" in another construction, and the familiar definite pair comes just after the blank. sol wrote a witness formula, with a noun related to "Ancient". |
| 20 | 2 | **2** / **2** | 0 | "From the direction of", which both readers call a common form of address. |
| 21 | 2 | 1 / 0 | absent | claude has the second epithet. sol has the same epithet in the first place, where it does not count. |
| 22 | 2 | **2** / **2** | absent | Two divine names. The rule chose a superlative. The text has a participle from the same root. |

**Continue cards.** These two were selected for having the highest overlap (`study.py:954-960`), so they cannot measure
how often overlap occurs. The study records one shared content word for each.

- **Card 5.** claude 1, sol 0. claude's one match is "and". The passage turns to someone who claims faith while
  hiding denial. Neither reader suggested that. sol missed the recorded shared word, and claude almost certainly did,
  since "and" should be on the study's list of excluded common words.
- **Card 18.** claude 1, sol 1. claude's match is "from/of", used in a different sense. sol's is "for you", used in the
  same sense. The passage is a command to be silent, which neither reader suggested. I cannot tell whether either
  match is the recorded shared word.

Counting the withheld words themselves on these two cards would add only another "and" for claude on card 5.

## Why the near misses are wrong

1. **A formula recognized but inflected differently** (1, 9, 19). The task asked for exact words.
2. **Right words, wrong length** (7). Missing one pair of nouns moves everything after it.
3. **Right kind of word, wrong word** (2, 3, 14, 16, 21). Divine names are largely interchangeable in these closings.
   Naming the class shows a feel for the register, not knowledge of the text.
4. **The expected word or idea arrives later** (3, 4, 7, 10, 11, 19). It does not fill the blank.
5. **The passage says something else** (6, 10, 11, 13, 17). Here the readers supplied familiar phrasing where the author
   did not. These cards show most clearly how plausible prose can be wrong.

## Evidence and analogy

**Evidence:** the exact matches, their positions and the listed partial matches.

**Analogy only:** banner and tent; "lit" and "shone" in card 4; the shared outline in card 11; First and Last in card
19 beyond the two listed forms. They describe a reader's expectations. They are not partial recoveries of the text.

Agreement is not evidence either. The readers gave the same complete answer on four cards. Three were right (8, 20,
22) and one was wrong (13).

## Limits

- **The packet was too small by its own standard.** It has 22 cards where the study wanted at least 24, with 2 of 10
  planned doublet cards and none of the 5 control continuations. Comparisons between conditions are descriptive.
- **The contest was unequal.** Readers saw up to 25 words before the blank's left-hand neighbour. The automatic method used only the two
  neighbouring words and the Báb's text. A higher reader score does not show a better theory.
- **Memory cannot be excluded.** These are published texts, and an AI model may have met them. A correct answer could
  come from memory, from formula or from context, and the cards cannot separate these.
- **Not checked.** `cards.md` and `coordinates.csv` are not in this folder. I could not see what the readers saw,
  confirm that the Continue answers use words from the first text, or verify that the sessions were isolated. Remarks
  about visible context rest on the readers' stated reasons.
- **Instructions.** All 40 fill answers have the required number of words, and all four Continue answers stay within
  five. The one lapse I found is sol's detached conjunction in card 7.

## Running the check

`python3 -I -B score.py KEY_DIR RESPONSES_DIR PUBLIC.csv`

The CSV has one row per card and responder, then totals. It holds counts and word positions only. The script stops if
any original-script character would reach the output, and it will not overwrite an existing file. The hand judgments
apply to these two response files and no others.

## Wording the results support

> Two AI readers completed 6 and 3 of 20 blanks exactly, all of them two words long. The automatic method succeeded
> once, on a conventional phrase in a control card. The cards illustrate how predictable some phrases are. They do
> not support the proposed key, and they recovered no unknown text.
