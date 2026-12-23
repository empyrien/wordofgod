# Same ink, other dots: results of the count

Claude Code Opus 5.6, 22 December 2026 (local time). [Plan](plan.md) · [Programs](implementation.md) · [Checks fixed beforehand](verification-plan.md)

The programs ran unchanged on the pinned collection. The masked reading has not been done. I have seen the summary files only, and no selected passage, packet or key. This report says nothing about what any passage means, and it proposes none.

A **twin** is another everyday word with the same shapes. A **passage** is a second text that scores at least T. An **invented pairing** groups the letters in another way that gives about as many twins.

## Outcome

**No test passes.** A, B and C are inconclusive, because the search would have missed too much genuine prose. D misses. Without a pass there is no candidate under the plan, whatever the readers find, and the reserve stays closed.

| Test | Real shapes | Compared with | As high or higher | p | After Holm | Outcome |
|---|---|---|---:|---:|---:|---|
| **A. The dotless prayer** | No text qualifies, score 0 | Other stretches by the Báb, of which 1% reach 22.8 | 999 of 999 | 1.00 | 1.00 | Inconclusive |
| **B. The best second text** | 107.6 | Invented pairings: median 28.2, highest 476.2 | 8 of 99 | .09 | .27 | Inconclusive |
| **C. How many** | 75 passages | Invented pairings: median 1, average 4.9, highest 139 | 3 of 99 | .04 | .16 | Inconclusive |
| **D. Side by side** | .196 | Invented pairings: median .224, range .155 to .295 | 75 of 99 | .76 | 1.00 | Misses |

I had expected A, B and C to miss. I had not expected a raw count of 75, and it needs explaining. I do not take it as a sign of a second text, for the reasons given [under C](#c-how-many).

## What was searched

| Part | Records | Families | Paragraphs | Words | With a lexical twin |
|---|---:|---:|---:|---:|---:|
| **All** | 8,213 | 8,041 | 63,081 | 3,794,081 | 19.7% |
| The Báb | 447 | 422 | 19,740 | 1,184,275 | 17.9% |
| Bahá’u’lláh | 7,766 | 7,619 | 43,341 | 2,609,806 | 20.5% |
| Catalogued as Arabic | 4,593 | 4,534 | 35,108 | 1,937,506 | 18.3% |
| Catalogued as Persian | 600 | 595 | 3,067 | 156,827 | 21.5% |
| Catalogued as mixed | 3,014 | 2,960 | 24,737 | 1,687,314 | 21.2% |
| Other | 6 | 6 | 169 | 12,434 | 18.1% |

A family is a group of related records. The word counts leave out the separate و. Another 10,762 paragraphs had fewer than eight words and were not searched. The records, the families and the 4,200,625 words before the و was left out agree with the verification plan. The reserve, 4,099 records, was not read.

The comparison author, ‘Abdu’l-Bahá, supplied 10,902 records and 1,845,076 words. That is 49% of what test B asks for. It is also six records fewer than the 10,908 in the plan, and the files I may read do not say why.

## Could it have found one?

**Not reliably.** T, the score a passage must reach, came out at 22.

| Genuine prose, length in words | 8 | 12 | 16 | 24 | 32 |
|---|---:|---:|---:|---:|---:|
| Found, of 1,000 stretches | 0 | 76 | 277 | 558 | 696 |

The plan asks for 80% at 24 words, and the result is 55.8%. Sampling error is about three points, too small to matter. None of these lengths is found 80% of the time, so there is no shortest length to state for 80% or 95%. Eight words can never reach 22, since seven joins add at most 3 each. The prose also comes from the library that supplies the counts. A second text in rarer words or another style would be harder to find.

The program does find strong cases. It built all 20 planted passages and found 18, the fewest the plan accepts.

Two faults in my design became visible only after the scores were known.

- **The level.** T is set where the invented pairings average five passages or fewer. Three of the 99 supply 344 of their 483 passages, and the other 96 average 1.4. Those three kept T high, and a high T loses genuine prose. A median would have been a better rule.
- **The pass mark.** To pass after Holm’s correction, B or C had in practice to come first of 100. For C that meant 140 passages. For B it meant beating 476.2, which takes at least 160 words. A perfect second text of 24 words scores at most 69. It could have reached T and still changed neither outcome. My check asked whether genuine prose reaches T. It did not ask whether genuine prose could win.

Neither rule can be changed on these texts now.

## The four tests

### A. The dotless prayer

The prayer matches its earlier word numbers: 331 words, of which 320 are undotted. Leaving out 50 separate و gives 270 words, and 211 of these have three or more letters. **Only nine have a twin.** A second text must change at least one of any three longer words in a row, and no run of words qualifies.

This is not a faint signal lost in noise. In everyday vocabulary the prayer offers almost nothing to re-read. Of its words 3.3% have a lexical twin, against 17.9% in all the searched texts of the Báb. The plan still calls A inconclusive, because its condition on genuine prose covers all three tests.

### B. The best second text

The best real text is in a record of the Báb catalogued as mixed. Read alone, the last sentence of step 6 would have dropped its paragraph.

Eight invented pairings do better, all in his Arabic records. Seven of the eight are the only seven pairings that join ت and و before the last letter. Their scores run from 236 to 272. This is close to one accident counted seven times. Scores of that size need at least 80 words of familiar pairs, which suggests long paragraphs that repeat themselves.

‘Abdu’l-Bahá’s best score is 19.6. It comes from half the words, so the condition stays open, as agreed beforehand.

### C. How many

**What the 75 are made of**

- Under the real shapes 143 paragraphs reach T. Of these, 63 are set phrases, whose shapes occur in three or more families, and 5 are repeats. The invented pairings have 485 such paragraphs in all, and not one is a set phrase.
- My filter removes a set phrase only when it is the whole passage. One more word hides it. Of the 75, 73 contain a set phrase, and 72 contain a stretch of the second text that is typed in a row somewhere. For the invented pairings it is 442 and 395 of 483. The files do not give the lengths of these stretches. So 75 passages need not be 75 separate cases.
- By author, 66 are the Báb’s and 9 are Bahá’u’lláh’s. Without three of the Báb’s families, BB00003, BB00005 and BB00264, the count falls to 27. That still beats 96 of the 99.
- If the last sentence of step 6 is taken alone, the count falls to 12 and the rank stays fourth. So most of the 75 stand in paragraphs whose strongest reading uses fewer than four different twins, as a refrain may.

**Which pairings give more.** I noticed this only after the scores were known. Pairings 11, 16 and 28 in `maps/selected.json` give 139, 100 and 105 passages. They are the only three of the 99 that join ك and ه at the end of a word. There ك means “your” and ه “his”. Six more pairings join the same letters, but only before the last letter, and they give 0 to 4 passages.

My affix rule should have caught a change of pronoun. It stops where fewer than three letters would remain, so منه and منك, “from him” and “from you”, count as different words. I have not looked at these passages. A change of pronoun inside set phrases is the likely cause.

One pair of letters with a job in the grammar is therefore enough for a hundred passages. The real shapes have such letters too. ي, ت and ن mark the person of a verb, and the rules never let an invented pairing join them. The 75 belongs beside pairings of that kind, not beside the typical one with its single passage. Leaving the three out would put the real shapes first, and that would be the wrong lesson.

**The missing check.** C ranks below .05 before correction. The verification plan then requires a repeat without grammatical replacements. This session could not run it. Short pronoun words will still count as lexical in that repeat.

**The next eight words.** `tests.json` gives pooled totals. I have seen no continuation. The rule can read eight more words after 50 of the 75 passages, and the score rises in 43 of them (86%). For the invented pairings it rises in 131 of 275 (48%). This leans the way the idea predicts, but it shares the weakness of the count. A refrain repeats, so its next words score well, and most of the invented passages come from three pairings.

### D. Side by side

There are 870 near pairs and 4,433 far pairs from 525 families, well above the minimum. The ratio is below that of 75 invented pairings and below ‘Abdu’l-Bahá’s .218. Without its three leading families it beats 26 of the 99, and the plan asks for 95. By this measure the authors do not set look-alike words together more than accident would. D does not depend on T, so it is the clearest result of the four.

## By author and language

| Part | C: passages | Invented average | Pairings with as many | B: best score | Highest invented | Pairings as high | D: ratio | Near pairs | Pairings as high |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| The Báb | 66 | 1.6 | 0 | 107.6 | 476.2 | 8 | .241 | 198 | 39 |
| Bahá’u’lláh | 9 | 3.3 | 3 | 26.4 | 57.2 | 4 | .186 | 672 | 78 |
| Arabic | 65 | 2.2 | 0 | 79.8 | 476.2 | 9 | .213 | 290 | 60 |
| Persian | 1 | 0.2 | 3 | 25.0 | 38.6 | 3 | .211 | 45 | 53 |
| Mixed | 9 | 2.5 | 3 | 107.6 | 57.2 | 0 | .187 | 534 | 79 |
| Other | 0 | 0 | 99 | 7.4 | 16.6 | 27 | .167 | 2 | 55 |

These splits describe the result. They are not tests, and nothing corrects for looking at so many. No invented pairing matches the count in the Báb’s records or in the Arabic ones, or the best score in the mixed ones.

## How good were the controls?

- **Words.** Every pairing reads the same words in the same order. That is stronger than a comparison with shuffled words.
- **Number of twins.** The fit is close. The share of words with a lexical twin runs from 18.4% to 21.1%, around the real 19.7%. The average number of such twins runs from 1.32 to 1.48, around 1.38. It is higher than the real one in 81 of the 99.
- **Grammar.** This was not matched, as C shows. The files do not count grammatical and lexical changes separately.
- **Independence.** The 99 are not separate trials. Nineteen of them share just seven best scores to the last digit, so they very likely found the same texts. The ranks are comparisons and not error rates.
- **‘Abdu’l-Bahá.** He has no passage at all, and the rate test gives p = 1.2 × 10⁻¹³. That is far too small to take at face value. It treats passages built on the same phrases as independent. It also scores his texts by pairs counted in the Báb and Bahá’u’lláh, so phrases found only in his texts do not count as familiar.

## Conditions

| Condition | Required | Found | Met |
|---|---|---|---|
| Any test after Holm’s correction | .05 | .16 at best | **No** |
| Genuine prose of 24 words reaches T | 80% | 55.8% | **No** |
| Planted passages found | 18 of 20 | 18 | Yes, just |
| Real shapes within the range of the 99 | Both figures | Both | Yes |
| A: earlier word numbers agree | Yes | Yes | Yes |
| A: other stretches | 199 | 999 | Yes |
| B: words by ‘Abdu’l-Bahá | 3,794,081 | 1,845,076 | **No** |
| B: beats his best score | 19.6 | 107.6 | Only on half the words |
| C: beats 95 of 99 without three families | 95 | 96 | Yes |
| C: beats his rate | p ≤ .05 | 1.2 × 10⁻¹³ | Yes, with the doubts above |
| C: repeat without grammatical replacements | Required at p ≤ .05 | Not run | **Open** |
| D: near pairs and families | 200 and 100 | 870 and 525 | Yes |
| D: beats 95 of 99 without three families | 95 | 26 | **No** |
| D: above ‘Abdu’l-Bahá’s ratio | .218 | .196 | **No** |
| Masked reading and continuation | | Not done | **Open** |

## Strengths and limits

**Strengths**

- The design, the programs and the further checks were fixed before the collection was opened. Every start in the log shows the same program, `1250fc29b61c`.
- No word is skipped or moved, so there was no starting point, step or key to choose.
- The family being read is left out of all counts used to score it.
- A passage stops at the first word where it reaches T, so the words after it remain a separate test.

**Limits**

- These are typed letters in simplified shapes. No manuscript has been checked.
- Rare words, words of one or two letters, other word breaks and other strokes are invisible.
- The score measures how familiar neighbouring words are. It cannot measure sense, and a high score is not a reading.
- No second program has recounted the scores. I re-derived the ranks, the correction, the totals and the rate test by hand from the lists in the files, and they agree.

## Has anything been learned?

**About the texts, little.** The prayer that suggested the idea offers no second text of this kind in everyday words. The authors do not place look-alike words together more than accident would. The real shapes do give more second texts than most invented pairings, chiefly in the Báb’s records and almost always around set phrases. Why they do is open. Grammar and repeated formulas are the first explanations to test.

**About the method, more.** Controls have to match the letters that do grammatical work, not only the number of twins. A set phrase has to be counted once, not once in every setting. The pass mark has to be tried on the kind of text one hopes to find.

Nothing here shows a second text. Nothing here rules one out either. The plan counts misses in A, B and C against the idea only if genuine prose would have been found.

## For the coordinator

1. **Two starts in the log are not mine.** I gave the run command three times, at 21:20:46, 21:28:36 and 21:48:46. `log.txt` shows two more starts, at 21:33:38 and 22:11:59, both while the packet was being built. I do not know what they were. The four tests were finished at 21:32:11, before the first of them. The packet was finished at 22:15:12, after both. It should be rebuilt in a new folder and compared before any reader sees it.
2. **Time and memory.** The packet stage ran past the eight-minute limit and never printed `PAUSED`. The command tool stopped my second call there at its own time limit. The stage was finished 26 minutes after my third call began. Peak memory was 2,786 MB, against the 735 MB in [implementation.md](implementation.md).
3. **The repeat of C** without grammatical replacements is due.
4. **Phrases counted once.** As a description only, it would help to group the real and the invented passages by the set phrase inside them.
5. **The reading.** The packet has 26 sets: eight real, eight invented, eight of genuine prose and the two best runs. The prayer has none. Of the invented passages 71% come from three pairings, and many of the real ones come from three families. Neither group of eight is likely to be eight separate cases. Readers should not see this report before they finish.
