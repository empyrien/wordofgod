# Before anyone reads the repeated frames

**Do not send the supplied packet to readers.** Its rows cannot be looked up, its coordinates give away the reordered items, and its "matched controls" are more of the same candidates. A small new sample is worth reading if the first output replays exactly and at least eight matched pairs of families remain. `audit.py` checks both conditions and otherwise writes no cards.

I read the plan, the program and the map in this folder. I have not seen the corpus or the first output, and neither program has been run here. Below, **code** means a fact visible in `study.py`, **arithmetic** means it follows from the three reported totals, and **run** means only `audit.py` can say.

## What the totals mean

| Reported | What it counts | Basis |
|---|---|---|
| 10,411 candidates | Frames: three fixed words, one open place, three fixed words, returning at least three times in one record. The open word is never required to vary (`study.py:142`). | code |
| 1,560 continuations | Exactly the frames with 16 or more separate returns. | code |
| 95,174 comparison items | The whole packet, including the 10,411 candidates. That leaves 84,763 comparisons. | arithmetic |

The last line follows because 10,411 candidates allow at most 52,055 reorderings, 31,233 matched items and 1,560 continuations, or 84,848 together. Adding the candidates gives 95,259. The reported total is 85 lower, so **85 matched items should be missing**, provided every candidate received its five reorderings. The saved summary can confirm this.

## Findings

**Coordinates.** `audit.py` finds the frames again by a different method and compares every identifier, record, coordinate and flag. It also checks that each written paragraph has the same number of words as its numbered paragraph. Without that, a correct coordinate could fetch the wrong word. *(run)*

**The packet cannot be used as written.** Each row has an item number and coordinates but no record (`study.py:354`). A reader cannot find the words. If the record were added, the coordinates would still unmask the test: candidates, matched items and continuations always run forward through the text, and a reordered item never does. *(code)*

**Repeated passages enter as candidates.** A passage of 30 words repeated three times yields up to 24 frames, each with the same word in its open place every time. Such a candidate is one word said three times. Its five reorderings are identical to it. The audit counts these cases, joins frames whose windows overlap, and shows how much comes from the largest families. *(code for the mechanism, run for the amount)*

**The continuation rule excludes most candidates in advance.** The opening takes all returns up to eight, and the continuation must be equally long.

| Separate returns | Opening | Continuation |
|---|---|---|
| 3 to 8 | all of them | impossible |
| 9 to 15 | first 8 | refused, and the later words are not reported |
| 16 or more | first 8 | next 8 |

The 8,851 missing continuations are therefore a result of the rule. They are not failed readings. The 1,560 available ones come from the most repeated wording, where stock phrases are most likely. They also have no comparison: no reordered or matched item has a continuation of its own. *(code)*

**"Answered" is too generous.** A candidate counts as answered when its words occur consecutively in any other record (`study.py:266`). That record may be another copy in the same family. If a work lists some names together and then treats them one by one, its copy will "confirm" the reading. Three-word strings also match more easily than eight-word strings, and one repeated word can match itself. The audit separates the same record, the same family and other families, and compares the delivered order with the supplied reorderings. A match shows that the wording exists. It does not show that the separated words were meant to be joined.

**The comparisons are not yet fair.**

| Comparison | Assessment |
|---|---|
| Reordered | The right question, asked with the same words. Useless when the words do not vary, and exposed by its coordinates. |
| Matched | Drawn from the other candidates in the same panel, language and length (`study.py:303`). If the method worked, these would read equally well. The planned advantage over them is close to impossible whatever the truth. They may also share a family or frame with the candidate. |
| Continuation | Available only at 16 returns, with no baseline. |
| Ordinary prose | Mentioned in the plan (`protocol.md:86`) but absent from the packet. |

## The unit of inference

**One catalogue family contributes one frame.** Records in a family may be copies, frames in a record overlap, and reorderings and readers are repeated measurements. None adds an independent case.

Different families can also share a formula. Two families count separately only if they share no frame, no opening string and no eight-word run within ten words of a place used. This is a working safeguard and cannot prove independence. The key also marks selected families that share twenty consecutive words anywhere.

The choice has a cost. Series 267 in the map found that one record per family loses material, so the audit considers every record in a family before taking one frame.

## One follow-up sample

**Question.** Do the changing words of a refrain, in their written order, make a connected statement more often than the same words in another order?

**Why six and six.** `READING.md` describes six varying words and asks whether the relation continues into the next six. That is a reason to use this length. It is not evidence that either author composed this way.

**Eligibility.** Bahá'u'lláh or the Báb, marked Arabic or Persian, at least twelve separate returns, and at least five different words among the first six. The next six are not inspected for variety. Twelve returns admit frames that the old rule refused. A fixed hash chooses among eligible frames. No language score, word value, subject or known match affects selection.

**Matching.** Up to twelve pairs, one family from each panel. Pairs share a language and have the closest available distance between returns. The Báb's families are accepted first, so shared wording is charged to the panel that supplies more works in the map's own counts (series 236).

| Version | Words | What it tests |
|---|---|---|
| Delivered | First six open places, in order | The proposal |
| Reordered | The same six, with no original neighbors | Order |
| Shifted | Six places with the same gaps, moved together outside the frame | Whether the open place matters |
| Prose | Six consecutive words from the same record | Whether readers can recognize real language |

Every version has its own withheld six, chosen by the same rule. There are at most 96 cards in four decks. Each deck has one version of each family, so no reader sees the same words twice. Cards show words without punctuation, source, coordinates or label.

**Reading.** Use two separate readers for each deck and new readers for each deck, eight in all. Give them only their deck and `instructions.txt`. Lock the first answers, then open the withheld words for every card.

A card **reads** if both readers mark a clause, their spans share at least four consecutive words, and a third reader without labels finds that they agree on who does what. In the first three versions, four words cross three separated joins. A list is recorded as a list. `agreements.py` requires seven common units, so it cannot score six-word cards unchanged.

**Decision, fixed now.**

1. Prose must read in at least 80% of families. Otherwise the result is inconclusive.
2. Compare delivered with reordered, using families where only one of them reads. Apply a two-sided exact sign test at 0.05.
3. Only if that passes, compare delivered with shifted in the same way.
4. Report the panels side by side, without a separate claim for either.
5. A lead is a delivered card that reads and whose next six words continue the same thought for both readers. Show it in full, with its gaps and any known wording. Give the other versions the same treatment.
6. If delivered does no better than reordered, stop. A new length or frame would be a new study.

**What 24 families can show.** Six to none is the smallest passing result (p = 0.031). If reordered cards never read, the test succeeds 58% of the time when a quarter of delivered cards read, and 86% when a third do. With the minimum of 16 families, the second figure falls to 45%. A null result would exclude only a large effect.

## Evidence and analogy

- **Evidence:** both authors use refrains and lists. The map records related copies that preserve refrain responses (series 55) and repeated lists that usually keep their order (series 143).
- **Evidence against expecting much:** two plausible refrain openings failed to continue (series 225), and substituted words joined no better in order than in shuffles (series 87).
- **Analogy:** names spelled by separated letters suggest sentences spelled by separated words. Nothing in this folder attests the second practice.

I know the earlier studies only through one-line summaries in the map. I could not tell which records they used, so a selected family may already have been read there. Check the key for this after the answers are locked.

## Reading the audit

Run `python3 -B audit.py RAW OUT` with a new OUT.

| In `results.json` | What to look for |
|---|---|
| `replay` | `exact` must be true. Otherwise no cards are written. |
| `summary_check` | Both lists of differences should be empty. |
| `written_forms` | Unaligned records are excluded from the sample. If the same spelling has two word numbers, find out why before reading. |
| `dependence` | Compare candidates with overlap groups, families and effective families. |
| `comparisons` | Reorderings identical to their candidate, repeated strings, and matched items from the same family or frame. |
| `attestation` | How many "answered" cases survive outside the family with varied words. |
| `sample` | Losses at each step, the number of pairs, and whether cards were written. |

`results.json` and `families.csv` contain no source words. `private/key` identifies the cards and must stay away from readers.

## Limits

The frame rule finds only one-word openings between identical three-word contexts. The sample speaks for families with twelve such returns and some ordinary prose, and not for refrains in general. Shifted words may differ in part of speech from the open words, so the reordered cards carry the main test. Readers may recognize a famous passage. Even a success would show that a selection can be read. Intention, new wording and authority would remain separate questions.
