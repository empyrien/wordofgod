# When a word changes meaning at a join

**In the splice کبر و + هوا طائر, the words before the join suggest هوا "desire" and the word after it suggests هوا "air". Each side reads well, but no single meaning serves both.** This test measures how often readers accept such a join, and whether they accept it more or less often than a join at an ordinary word of similar frequency.

`hinge.py` has not been run, the collection is not in this folder, and no reader has seen a card. There is no rate to report yet. The script may find too few matched words. It then writes no cards and lists what was missing for each word.

## The cards

A *bridge* is a word that stands in both source passages, written the same way. A joined card reads one passage up to the bridge and the other passage from the bridge on. No text is invented, and each pair of neighboring words stood together in a source.

| Card | Before the bridge | After the bridge | Meaning of the bridge |
|---|---|---|---|
| **Turn** | Passage 1 | Passage 2 | Two meanings expected, one from each side |
| **Intact** | Passage 1 | Passage 1 | One |
| **Swap** (control word) | Passage 3 | Passage 4 | One, on both sides |
| **Intact** (control word) | Passage 3 | Passage 3 | One |

Each card has 17 words, with the bridge at position 7 to 11. Each ambiguous word supplies one such set of four cards, and so does each control word. The aim is 16 ambiguous words in Arabic and 16 in Persian. Twelve is the minimum for a language to be read.

**No word and no catalogue family is used twice in the whole study.** A long work or a favorite word therefore cannot dominate the result.

## The readers

Four panels of two readers per language. Nobody belongs to two panels.

| Panel | Sees | Establishes |
|---|---|---|
| **L** | Only the words up to and including the bridge | What the bridge means from the left |
| **R** | Only the bridge and the words after it | What it means from the right |
| **W1**, **W2** | Whole cards, half of them intact | Whether the card reads as connected, and what the bridge means there |

W1 reads the turn for every second word and W2 for the others, so no one sees two versions of a passage. The two readers in a panel take the cards in opposite orders. Every card also asks about words other than the bridge. Readers are told that some cards combine passages. They are not told that the study concerns double meanings.

## What is matched

| Concern | Treatment |
|---|---|
| Frequency | The control word occurs in at least half and at most twice as many families, with the same article and attached "and" |
| Familiar neighbors | On turn and swap cards, the pairs on each side of the bridge fall in the same band: found in 1–2 families, 3–9, or 10 or more |
| Strong cues | On both cards, each side has a cue word within four words of the bridge. The cue stands that close in at least three families, and four times as often as chance |
| Known phrases | The three words across each join occur nowhere in the collection. On intact cards they occur in no other family |
| Copies and formulae | No five-word run from a source half occurs in another family. ‘Abdu’l-Bahá's texts are included in this check but supply no cards |
| Author and language | Both passages, and the control pair, come from one author and one language |
| Typing | Halves with different letter codes, or with full vowel signs on one side only, are not joined. The bridge has no vowel signs |
| Shared vocabulary | The halves share no uncommon word, on joined and intact cards alike |
| Choice of passage | Fixed SHA-256 order. The first match is used |

Cards come from splits 0, 2 and 4. Splits 1 and 3 remain for a replication.

## Before reading

1. Ask someone who knows both languages to check the lists at the top of `hinge.py`. They hold 29 Arabic and 33 Persian counted entries, 46 different words, with their cues. I compiled them from general knowledge, without a dictionary or the collection. Any change should be made before the first run and recorded.
2. A custodian runs the script and keeps `KEY.tsv`, `supply.tsv`, `report.json` and this page from the readers.
3. The custodian checks each source for quotations, headings and wrong language labels, and notes them before anyone reads. All cards stay in.
4. Choose readers who know this register and have not worked with these passages. Two sessions of one model count as one reader measured twice. Report people and machines separately.

## Scoring

First, two sorters receive each bridge word with all the meanings readers gave for it, in random order and without card labels. They group the answers that mean the same thing. If they disagree, the word is left out.

**Confirm the halves, using only panels L and R.** All four half-readings must be marked `C`, with a single meaning given for the bridge. The two L readers must agree, and so must the two R readers.

* An ambiguous word is *confirmed* if L and R give different meanings.
* A control word is *confirmed* if they give the same meaning.

If a half allows both meanings, accepting the card requires no change of sense. List these words separately.

**Then open the whole cards.** A card is *accepted* when both of its readers enter `C`.

| Report | Calculation |
|---|---|
| **Main rate** | Accepted turns out of confirmed ambiguous words |
| Control rate | Accepted swaps out of confirmed control words |
| Ceiling | Accepted intact cards, for each kind of word |
| Main comparison | Sets where both words are confirmed and exactly one of turn and swap is accepted. Count how many favor the turn |
| Change of sense | Accepted turns where both readers give the same single meaning. It must conflict with what one half-panel read |
| Noticed | Accepted turns where a reader names both meanings |

`chances.tsv` gives exact 95% limits for any count and the two-sided sign test for the main comparison. That is the only test. Fewer than six differing sets can never reach 5%. Show Arabic and Persian separately beside the total.

## How common is it?

Two numbers are needed, and they should not be merged silently.

1. **Opportunity.** `report.json` gives the expected number of such places per million random joins, computed from the collection. A place counts when one of the last four words before the join suggests one meaning, and the next word is a listed word followed within four words by a cue to another. Families have equal weight.
2. **Acceptance.** The main rate above.

Their product is a rough estimate for random joins and this word list only. The list omits words and cues, which lowers the first number. A cue four words away may not connect grammatically, which raises it. Earlier decks that chose joins with familiar neighbors may meet these places more often than random joins do.

## What each result would mean

| Result | What may be said |
|---|---|
| Turns and swaps are both often accepted | A shared word is often enough to carry a join. A change of meaning adds no clear protection. Lack of a difference does not show the rates are equal |
| Swaps are accepted more often | Readers often notice the change of meaning. The main rate says how often they do not |
| Turns are accepted more often | Unexpected. Check the balance table and the cue words before interpreting it |
| Few of either are accepted | Readers usually catch such joins, and the reported splice was unusual |
| Fewer than half the intact cards are accepted | The test misses too much real prose to interpret low rates. The line at half is a working choice |
| Fewer than 12 confirmed words in all | A pilot. Even no accepted turns in 12 would leave an upper limit of about 26% |

If turns are often accepted, a reader's verdict on a splice should be accompanied by the meaning they gave the word at the join. Comparing that meaning with separate readings of the two halves would expose the problem.

## If the script stops

A language needs 12 complete sets. `supply.tsv` has one line per word and meaning, with the number of usable halves before and after copies are removed.

| Outcome in `supply.tsv` | Evidence that would be needed |
|---|---|
| No usable passages showing one meaning before the word and another after it | More passages with a cue on the required side, or a reviewed addition to the cue list. The counts show which side is empty |
| Passages exist, but no pair passes the join checks | Two such passages by the same author, from different families, with the same spelling of the bridge and no existing phrase across the join |
| Joins exist, but no matched control | A single-meaning noun with the same frequency, article and familiarity of neighbors |

Using splits 1 and 3 as well would add material but leave none for replication. Any relaxed setting makes a new test.

## Evidence and analogy

**Evidence in hand:** the report of one accepted splice. I have not seen its passages. In particular I do not know whether the pride passage itself continued with هوا.

**Evidence this test could give:** counts in this collection, and what eight readers per language enter on fixed cards.

**Analogy:** the step from these cards to other splices, or to words selected at a distance. On these cards the bridge belongs to both passages. If the pride passage did not contain هوا at that point, the original join was looser than any tested here.

The word هوا suggested the study. The script makes a set for it if it can, omitting passages with کبر or طائر nearby. It is marked `n` in the key and is never counted.

## Limits

* The cue lists only propose a meaning. Panels L and R decide, and some words will be lost at that step.
* Some pairs of meanings are far apart (*lion*, *milk*). Others are related (*moon*, *month*). A few cross from noun to adjective or name. With one set per word these cannot be compared reliably.
* The turn changes the meaning and usually the topic. The swap changes the passage and the cue but may stay closer in topic. Part of any difference may be topic.
* Control words may have secondary meanings I did not consider.
* These authors sometimes play on double meanings deliberately. `supply.tsv` counts families where cues to different meanings already surround the word in the original. Some are wordplay and others are misleading cues.
* Passages with repeated phrasing are excluded, so litanies are underrepresented.
* Eight readers support a statement about these cards. A second set would be a replication, scored separately.

## Running it

`python3 -B hinge.py RAW OUT`

It reads `records.csv` and `forms.tsv` only.

| Output | Contents |
|---|---|
| `ar-W1a.txt` … `fa-Rb.txt` | One file per reader, eight per language, only for a language with at least 12 sets |
| `KEY.tsv` | Custodian only. Card, kind, expected meanings, cues and source positions |
| `supply.tsv` | Custodian only. Usable passages and outcome for every word |
| `report.json` | Status, opportunity counts, balance of turn and swap cards, settings, input digests |
| `chances.tsv` | Exact limits and sign-test values |

Positions are given as paragraph:word. The script checks a few worked examples first. Before writing cards it repeats the main matching conditions on the final choice and stops if one fails.
