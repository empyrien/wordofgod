# Can readers tell a sentence from six well-formed pairs?

**Any two neighboring words from a real text usually fit each other. Six such pairs in a row may look like a sentence without being one.** This test measures how often readers accept a real twelve-word passage, and how often they accept one whose last two pairs came from elsewhere in the same work.

`method.py` has not been run, and no reader has seen a card. There are no results here.

## The cards

Each card has twelve words, read as six units of two. Words 1–8 are the opening. Words 9–10 and 11–12 are the ending.

| Card | Opening | Ending |
|---|---|---|
| **Written** | Eight consecutive words | The next four words of the same passage |
| **Placebo** | The same eight words | Two other units from the same record, each at least 50 words from the passage and from each other |

Both words of every unit stood side by side in the source, so grammar inside a unit is preserved on both cards. Only the connections between units differ, at words 8–9 and 10–11. Units are counted off by position. A unit may therefore cut across a phrase, equally on both cards.

There are 24 passages from 24 catalogue families, giving 24 written and 24 placebo cards. All words come from Bahá’u’lláh or the Báb. A placebo is still an assembly that neither of them wrote, so **never quote a card as scripture.**

## Who reads what

| | Panel 1: readers 1 and 2 | Panel 2: readers 3 and 4 |
|---|---|---|
| Twelve passages, half rare and half familiar | written | placebo |
| The other twelve | placebo | written |

Each panel reads 24 cards, 12 of each kind. No card or reader belongs to both panels, and nobody sees both endings of a passage. Every card gets two separate readings. The second reader in a panel takes the cards in reverse order.

## Rare and familiar prose

A word's familiarity is the number of catalogue families that use it. A passage is scored on the rarer six of its twelve words. Within each author and language, the lowest quarter is *rare* and the highest quarter is *familiar*. The middle half is not used.

| | Rare | Familiar |
|---|---:|---:|
| Bahá’u’lláh, Arabic | 4 | 4 |
| The Báb, Arabic | 4 | 4 |
| Bahá’u’lláh, Persian | 4 | 4 |

The Báb's Persian works are left out. `proposal.md` lists only eight in the two test splits, too few to fill these groups. Half of each group comes from split 1 and half from split 3.

## What is matched

| Concern | Treatment |
|---|---|
| Repeated formulae and copies | Every four-word run in a written passage occurs only once in the whole collection. ‘Abdu’l-Bahá's texts are included in this count but supply no cards |
| Known phrases at the tested joins | No three-word run crossing either join occurs anywhere else, on either card |
| Familiar pairs | Both joins and both ending units fall in the same band on the two cards: found in no other family, in 1–4, or in 5 or more |
| Rare words as a clue | Each placebo unit is within a factor of two of the unit it replaces, in families per word |
| "And" as an easy link | A unit beginning with و is replaced by one beginning with و, and the reverse |
| Echoes | Each replacement unit repeats as many opening words as the original unit did |
| Subject and spelling | Both endings come from the same record |
| Punctuation | Removed from the cards. Letters, hamzas and vowel marks stay |
| Choice of examples | Draws follow a fixed SHA-256 order. The first match is used, never the best or worst |

If any group cannot be filled, the script writes only `report.json`. Do not loosen a setting to fill it without recording the change as a new test.

## Before reading

1. One person, the custodian, runs the script and keeps `KEY.tsv`, `report.json` and this page from the readers.
2. In `report.json`, look at `balance_of_ending_words`. If marks or letters per word clearly differ between written and placebo cards, note it now as a possible clue.
3. Compare the 24 written passages with their sources. Note any quotation, heading, editorial wording or wrong language label. Keep the card and record the note before anyone reads.
4. Choose four readers who know this register and have not worked with these passages. For machine readers, use a new session for each reader and record the model. Two sessions of one model count as one reader measured twice.
5. Give each reader only their own `openings` file. Release the `endings` file after the openings are handed in.

## Instructions for reading

These also appear at the top of each reader's files.

**Openings.** Work alone, in the order given, without searching for the text. Cards were cut by counting words, so an edge may fall inside a sentence. For each card give a literal translation, mark it connected (`C`), undecided (`U`) or not connected (`N`), and say if you recognize it. Hand in all the cards.

**Endings.** The same cards return with four more words. Some endings are original and some are not. Judge every card, whatever you said before.

| Entry | What to write |
|---|---|
| Reading | A literal translation of all twelve words |
| Verdict `C` | One connected statement, request or address runs through to word 12 |
| Verdict `B` | The parts read well, but a new sentence starts at word 9 or 11 and nothing ties it to what came before |
| Verdict `N` | The words do not fit together. Give the first word that does not fit |
| Verdict `U` | You cannot decide |
| `9-10 to` | The word among 1–8 that these words complete, describe, depend on or are joined to by "and". Enter 0 if none |
| `11-12 to` | The same, choosing among words 1–10 |
| Recognized | "no", or the likely source |

A phrase cut off at word 12 is not a reason for `N`.

An invented example, in English for clarity: *1 the 2 teacher 3 wrote 4 a 5 letter 6 to 7 his 8 brother*. With *9 and 10 sent 11 it 12 today*, enter `C`, `9-10 to: 3`, `11-12 to: 10`. With *9 the 10 river 11 is 12 wide*, enter `B`, `9-10 to: 0`, `11-12 to: 10`.

## Scoring

**A card passes when both of its readers enter `C`, the same number for 9–10 and the same number for 11–12, with no zeros.** Open the key only after all the endings are handed in.

For each passage, compare its two cards. Set aside passages where both pass or both fail. Among the rest, count how many favor the written card. This is an exact two-sided sign test at 5%:

| Passages that differ | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Must favor written | 6 | 7 | 8 | 8 | 9 | 10 | 10 | 11 | 12 | 12 |

| Passages that differ | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Must favor written | 13 | 13 | 14 | 15 | 15 | 16 | 17 | 17 | 18 |

With fewer than six, the test cannot succeed. This is the only test. Report the following beside it, without further p-values:

* passes for written and placebo cards, out of 12, in rare and in familiar prose
* the same table counting only two `C` verdicts, without the numbers
* the same table without passages that anyone recognized or the custodian marked
* how many cards of each kind received `B`
* cards where both readers entered `C` but translated different statements

Rare and familiar prose have 12 passages each. A gap of fewer than five passes out of twelve could not reach 5% even in the most favorable case, so describe a smaller gap as unresolved.

## What each result would mean

| Result | What may be said |
|---|---|
| Written cards win, in both kinds of prose | These readers use connections between units, beyond the grammar inside them |
| Written cards win, but only in familiar prose | A failed reading of rare prose says little about the text |
| Many placebos pass | Well-formed pairs are often enough to suggest a sentence. A reader's acceptance is weak support |
| Fewer than 12 of 24 written cards pass | The test misses too much real prose for a failure to count against a new passage. The line at half is a working choice |
| Written cards do not win | This test, with these readers, does not separate the two |

To use it on a new passage made of two-word units, mix its card among these before reading and score it in the same way. Report the placebo pass rate beside it. Even 0 passes in 24 leaves an upper 95% limit of 14%, and every candidate tried adds another chance.

## Evidence and analogy

**Evidence:** counts of words and phrases in this collection, and what four readers enter on 48 cards.

**Analogy:** the step from these cards to a passage chosen by a numerical or other rule. Here the first eight words are always real prose. A selected passage may have a break at every unit, or an opening that was already chosen because it reads well.

A pass shows that readers found a connection. It does not show that the connection was intended, or that a passage is new or has authority.

## Limits

* Placebo units are matched for familiarity, not for grammar at the join. Some will fit by chance. That is part of the rate being measured.
* A real sentence may end at word 8 or 10. Such a written card should receive `B` and will not pass. Excluding known phrases at the joins may make these cases more common.
* The cards represent prose whose wording is not repeated elsewhere, from records of at least 500 words. Litanies and short Tablets are underrepresented.
* A scriptural or traditional quotation that appears only once in the collection can get through. The custodian and the readers are the only check.
* Rare words may include misprints or names. Language labels are approximate, and Persian works contain Arabic passages.
* Earlier plans in this folder also draw on splits 1 and 3. Readers who took part in those studies should not read here.
* Each card is judged by one pair of readers. A second set of four would be a replication and should be scored separately.

## Running it

`python3 -B method.py RAW OUT`

| Output | For |
|---|---|
| `reader-1-openings.txt` … `reader-4-endings.txt` | The four readers, eight files |
| `KEY.tsv` | Custodian only. Card, kind, tier, record and source positions |
| `report.json` | Custodian only. Settings, input digests, counts at every step and the balance table |

Positions are given as paragraph:word, as in `forms.tsv`. The script checks a few hand-worked examples first. Before writing any cards it recounts every matching condition from the final 48 and stops if one fails.
