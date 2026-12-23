# What the review changed before any text was opened

Sixteen reviewers read [plan.md](plan.md) and the programs of the first version (6b2eb873). They ran nothing and saw no text of the collection. I checked every claim against the code and ran their examples on it as invented text. This log says what was wrong, what is different now, what I rejected and what stays open.

**No text of the collection has been opened.** The plan, its predictions and its limits are unchanged. The reviewers’ examples are now permanent checks on invented text. Each can be run by its name: `python3 -B research/opus-fifth/check.py NAME`.

## In short

- **Confirmed.** Some words were cut wrongly. Another quoting text could pass as the source, and one quotation could have two different ends. Test 2 could take a difference between the authors for reading on. Known sequences could pass as unknown. Results were shown before they were sealed. All this is corrected.
- **Refuted.** Five reviewers feared that a very small p might be stored as 0 and stop test 3. It is rounded up, so the smallest value is one unit. The code guards against it all the same.
- **Two weak points of the plan itself.** The measure of test 2 mixes the authors, and the exact test of test 3 treats sets as independent that share a work. Both stay, as registered. Further measures stand beside them, and support needs all.
- **No correction opens an easier way to support.** Some corrections in the choice of quotations can add usable cases to test 2, which helps a clear answer in either direction. They were decided on examples, before any count.

## Decisions

| Decision | First version | Now |
|---|---|---|
| Test 2 | One difference between all explained and all cited votes | The same, and the difference within works and authors. Support and “against” need both. Support also needs the plan’s literal share of all telling words |
| Planted check of test 2 | Ten more of every 100 words | Also every missing word with a chance of ten in 100. Both must be found |
| Holm’s correction | A test with a failed check could ease the other | It enters with p = 1 |
| Test 3 | The plan’s conditions | The same, and seven cross-checks. They can only take support away |
| Check of places | A reader who always says yes passed | Twenty plain places stand among the sixty |
| Reading | Counted once | Counted again without items that may be known or quoted, and without later finds. Support needs every count |
| Missing answers | A false item without an answer helped the theory | The comparison must also hold if all such items had read |
| No unknown item left | “Ordinary”, even if no reader had answered | “Ordinary” only if every sequence was identified, otherwise no verdict |

Where the plan can be read in two ways, [methods.md](methods.md) says which reading decides and what is printed beside it.

## What each reviewer found

**Words**

| Reviewer | First version | Now |
|---|---|---|
| Spelling, scope | The ه of ة was cut as “his”. ولاية “guardianship” became ولا “and not”, but ولايته became ولايه | Both give ولايه |
| Spelling, scope | للقاء “for the meeting” stayed whole, or became القا “casting” if إلقاء stood elsewhere. للوح was not cut | لقا and لوح |
| Spelling, scope | معنى آنستكه looked ahead and مقصود آنستكه was missed | Both look back, like آنست كه |
| Spelling, scope | أن was written like آن, so in a mixed record معنى أن counted as “that is” | أ and إ are kept. Only a bare ان can stand for آن. Test 1 is scored again without it |
| Scope | تفسيراً and تأويلاً were missed | They look ahead |

*Kept.* The plan’s rule turns some rare words into common ones, such as اماكن “places” into اما “as for”. A list of exceptions would be a new choice after the plan, so the census counts such words and lists every cut. The counts behind the cuts still pool both authors. Persian ش “his” is not cut, but test 1 is scored again with it.

*Checks:* `review_spelling_and_scope`, `cutting`, `phrases`, `scored_apart`.

**Tests 1 and 2**

| Reviewer | First version | Now |
|---|---|---|
| Order | No fault. The row worked out by hand came out as predicted | A permanent check. Two scores that this reviewer asked for are reported apart. The floor of 150 still counts only works that vote, which is the stricter reading |
| Source, reading, detector, resources | A text that quotes the sentence itself could become its source, if its word of saying stood inside the shared words | It is refused |
| Source | One shared word was enough for a source | Half of the sentence |
| Source | Ten words in a row were enough if two more followed | Twelve in a row |
| Source | Seven shared words before a word of saying counted as introduced by it | Only what follows it is introduced |
| Source, resources | If a sentence stood in more than 400 places, quotations were lost, and the source depended on the order of loading | Every partner is compared |
| Reading | One quotation was “explained” in test 1 and “cited” in test 2. Words were counted from word 49 instead of 61 | One end for both tests |
| Reading | A sentence partly repeated in its own explanation excluded both works | No longer in test 2 |
| Reading | Quoted words across the end of a line were counted | They are blanked |
| Randomization, plants | Two authors with a difference of .01 each gave .153, p .0001 and support | The difference within authors is .01, so the test is inconclusive |
| Randomization | Works with equal votes gave p .0001, because shares are rounded down | p = 1 |
| Randomization | One cited work was enough for “against” | A draw without a value counts as the worst case |
| Plants | A decision could be taken without saying whether the checks had passed | It must be said |

*Printed beside the plan’s own numbers:* both ways of planting and what became of the words, trials with nothing planted, trials with whole works traded, and test 2 without each source in turn.

*Checks:* `review_order`, `review_sources`, `review_crowds`, `review_ends`, `edges_of_the_lines`, `review_deal`, `review_plants`, `whole_works`.

**Test 3**

| Reviewer | First version | Now |
|---|---|---|
| Window, detector, look-up, resources | Pieces were joined if they met in one text. One “piece” covered 61 words of the other | They must meet in both. Six words at most |
| Detector | If a word stood twice, the earlier place won. That favoured sets in step | A hash decides |
| Dependence | Four of twenty works in step gave p .000003 and support, though the lower limit of the ratio was .43 | The p is called nominal, and the lower limit must be above 1 |
| Dependence | A draw without a ratio counted as unbounded at both ends | As 0 at the lower end |
| Dependence | “Without the three busiest works” could be read in several ways | Four ways, all must agree |
| Detector, dependence, recovery | Five words are in step by chance six times as often as six words | Compared within one size too, and printed by size |
| Window, safety | Windows after one explanation word overlap, plain ones seldom do. A copy with every third word changed came back through shifted windows | Three cross-checks: plain windows in threes, no set beside a skipped pair, no set whose other words agree in order |
| Detector | Loose quotations were not erased | A cross-check erases them whole |
| Recovery | The rule for lists read the text without the planted words | It reads the altered text |
| Look-up | Only the chosen words were searched for. A verse in 30 other texts could pass as unknown | All rare words of the pieces |
| Look-up | Stock set aside came back with three of its words | Whatever shares three words with it is set aside too |
| Look-up | A sentence quoted loosely in both passages looked unknown | It is marked |

*Checks:* `review_pieces`, `review_ties`, `review_dependence`, `review_reworded_copy`, `review_recovery`, `review_lookup`, `review_stock_through_a_shifted_window`, `random_sets`.

**Seals, readers and memory**

| Reviewer | First version | Now |
|---|---|---|
| Leakage, safety | Results were printed before they were sealed, and a failed stage deleted its output | Printed after the seal. Failed output is kept |
| Leakage | The seals could not show a second run | They still cannot. `freeze` prints a digest to be published before the census. `book` needs a scored run |
| Leakage, safety | The order of the sets could be read from a file of the census | They are stored without places |
| Leakage | A missing plan was passed over | The program stops |
| Leakage, look-up | A sequence found only in another copy of its passage counted like any other find | It has a class of its own |
| Safety | A rejected reply left no trace, and a second one could change its answers | Every reply is kept. The first valid answer stands, field by field |
| Safety | An answer together with “no answer” was accepted | Refused |
| Safety | `debug` tried only some of the stages | All of them, on the five families |
| Safety | Two reworded versions of one text could pass every reader | Two marks, and a count without marked items |
| Mask | Readers were asked for four of the *pieces*, though a row may have only three | Four of the words |
| Mask | Four of five passed sequences were found elsewhere afterwards, and the result stayed “supported” | Counted again. In the example it is inconclusive |
| Mask | A question without an answer counted as recognized | The sequence stays unknown and is marked |
| Mask | An empty translation was accepted | Refused |
| Mask | “Familiar” was stored and not used | Items are counted again without it |
| Resources | Two lists could outgrow the memory | The matches of test 3 are built in batches, and the census keeps one table of windows at a time. For quotations see the next section |

*Checks:* `seals`, `replies`, `first_answers_stand`, `prompts`, `review_readers`, `yes_to_everything`, `table_of_the_plan`, `test_two_rows`.

## What I found on the way

- **Litanies.** Without the shortcut for frequent sentences, two long texts in which only a name changes from verse to verse cost too much. 12,000 and 6,000 words took 12 seconds and 7 MB, and both grow with the product of the lengths. For 300,000 and 110,000 words that means over an hour and about 3 GB. Now each step of a run is taken about twice and no list of runs is kept. 120,000 and 60,000 words took 28 seconds. The full-size trial has litanies too. A slow count from the definitions gives the same answers, and the three large libraries give the same numbers as before (`litanies`, `remembered_answers`, `slow_and_fast_runs`).
- A quotation could be lost if two words of saying stood near its beginning.
- For two works of the same size, an answer could depend on which was named first.
- A row of test 2 too near the end of its record was numbered in the next record. The full-size trial stopped there. The reviewers of leakage and safety had asked for this check.
- One check was lost when I divided the checks into files. It is back (`mixed_family`).

Answers about two works are now kept in stores of their own, apart from the places of each work. `remembered_answers` asks every pair in both directions, in two orders, and with room for a single answer.

## What I rejected

| Suggestion | Reviewer | Reason |
|---|---|---|
| Replace the plan’s measure of test 2 | Randomization, plants | It is registered. Both are needed instead |
| Plant test 1 by whole works | Plants | The plan names the pairs. The other trial is printed |
| Ask for 40 explanation sets instead of 40 in step | Leakage | A registered limit |
| Take the 95th percentile as the upper limit | Randomization | It would make “against” easier. Both are printed |
| Correct for test 3 as well | Randomization | The plan corrects tests 1 and 2. Test 3 counts only after test 1 |
| Draw plain windows only in threes | Window | The plan draws them singly. It is a cross-check |
| Leave other copies out of the look-up | Look-up | The plan says “every other record” |
| Choose hosts that share no run | Recovery | The test would skip such pairs too, so the loss is real. It is told |
| Plant at random distances and repeat words | Recovery | Not built. The planted check stays easier than real texts |
| Leave out each work in turn | Dependence | Not built. Works drawn again and the four ways cover it |

## Checks that expect something else than before

- **Library without any effect.** Test 2 was “against” and is now inconclusive. The second way of planting is found in only 77 of 100 trials, because a quarter of the words already stand there. The study as a whole is still “against”, through test 1.
- Possible versions of one text no longer count as quotations. They are listed as left out.
- A reply with an item that nobody asked for is no longer refused. The item is listed and ignored.
- An empty translation is no answer. The other fields of the item stand.
- If no unknown item is left, the result can be “no verdict”.
- `book` needs a scored run, and spelling keeps أ and إ.
- The invented texts are harder. The small ones have versions of one text, and the full-size one has very frequent sentences and litanies.

## Artificial runs, failures included

**What led to this review.** In an invented library, explanations held three of every four next-line words. The planted check of test 2 then found 3, 11 and 20 of 100 trials at 5, 10 and 15 words. I had answered by planting “ten more” and by making the invented effect weaker, which gave 27, 97 and 100. That hid a weakness. Now both ways are planted, and the strong library is kept as the third of `check.py --large`. There the check finds 22 and 8 of 100 trials at ten words. Test 2 stays undecided, although its p is as small as it can be.

**Failures during this work.** All were corrected before the final runs.

| Run | What failed | Cause |
|---|---|---|
| First complete suite | 4 of 79 checks | My expectations for the new rules were wrong |
| First run of the three libraries | The library without an effect | 77 of 100, see above. I changed the expectation, not the limit |
| First full-size run | Stopped in `score` | The row numbered in the next record |
| Two checks of the shared runs | Too few related works in the invented texts | The texts were enriched |

The state after the first complete run of the three libraries is kept at 5637eb6f. Its numbers for them are the same as now.

## Final runs

All on invented text, on one computer with Python 3.9.6, one process at a time.

| Command | Result |
|---|---|
| `check.py`, twice | 82 checks, 0 failed, 73 seconds. Both times the digest of 217 files is `8eae4f6fa3b829abf9b780f4561d1cad02f294e6efb21fc3ac15ed337052c034` |
| `check.py --large` | “Supported” with all effects, “against” without any, and test 2 undecided where the effect is too strong. 80 to 84 seconds each, at most 783 MB |
| `check.py --timing` | All sixteen stages on 12,312 records with 6.16 million words, 529 seconds, at most 1,170 MB with all stages in one process. An earlier run of the same kind reached 1,308 MB. The limit is 1.5 GB |

The digest covers the programs, the plan and [methods.md](methods.md). This log is not part of it.

## What stays open

- **The programs have never read the archives.** `debug` will be the first time, on five families that count in no test.
- **Test 3 can hardly end as “against”.** Chance alone puts one five-word set in 120 in step, and the plan asks for 40. Without a shared order it will most likely stay inconclusive.
- **Test 2 may stay undecided** if many line words already stand in the texts, or if the effect is very strong.
- A quotation taken up again after a gloss excludes its two works from test 2. That is the plan’s rule, and it loses some texts that read on word for word.
- The hidden sentences of test 3 are easier than real ones. A pass shows that the search works, not how much it misses.
- The limits of the ratio can be up to 1.7 times too wide, and the nominal p can be far too small.
- Words that are only spelled alike are not told apart, and typed spelling varies.
- The marks for reworded versions can miss a pair. Two sessions of one model are not two people.
- The seals prove the order of the stages only if the digest is published first and every run folder is reported.
