# Preregistration: who does what, when the same Persian words change order

**Status:** proposed. No items have been selected and no results exist.

## Question

Can the readers used in the earlier study tell who acts and who is acted on in original Persian sentences, when every word stays the same and only the order changes?

The test measures the readers. It does not search for new readings, and none of the 9,257 paths is used.

## Why this is a different test

| Earlier design | This test |
|---|---|
| Asked whether words read as connected | Asks who performs the action |
| No correct answer beyond the type of card | One correct answer, fixed by a visible particle |
| Compared a path with rearranged steps, which changes the words | Keeps the same twelve words in every form |
| Shuffles usually destroy the grammar | Four of the five forms remain grammatical |

I checked this only against the one-line summaries in `map.md`. The closest entries are series 39 (alternative orders), 183 (exchanged nouns), 223 (who acts in a phrase) and 277 (sixty orders judged as sentences). None describes this design. Their full reports should be checked before the plan is frozen.

## The contrast

In Persian, را follows a definite direct object. It shows who is acted on even when the usual order is reversed. Arabic is left out because its case endings are usually unwritten.

Here is the pattern in a sentence I composed. It is not a quotation and will not be used as an item. Host is میزبان and guest is میهمان.

| Form | Twelve words | Who praises? | Order |
|---|---|---|---|
| 1 | میزبان آن شب نیز میهمان را پیش همه یاران به نیکی ستود | Host | Doer first |
| 2 | میهمان را آن شب نیز میزبان پیش همه یاران به نیکی ستود | Host | Object first |
| 3 | میهمان آن شب نیز میزبان را پیش همه یاران به نیکی ستود | Guest | Doer first |
| 4 | میزبان را آن شب نیز میهمان پیش همه یاران به نیکی ستود | Guest | Object first |
| 5 | را میزبان آن شب نیز میهمان پیش همه یاران به نیکی ستود | Not settled | Particle misplaced |

For each real item, the doer in the original takes the place of the host. Form 1 or form 2 is therefore the author's own wording. The other forms are altered.

Simple shortcuts fail on two of the four grammatical forms:

- choosing the first noun fails on 2 and 4
- choosing the noun nearer the verb fails on 1 and 3
- repeating the roles of the original fails on 3 and 4

## Selecting the sentences

**Pool.** Persian-labelled records of the Báb and Bahá’u’lláh in the study's inventory. Leave out ‘Abdu’l-Bahá, whose prose trained the scoring program, unlabelled records and every paragraph used for the earlier cards.

**Order.** List every standalone را. Sort by SHA-256 of `role-order-v1/record/paragraph/word`. Work down the list and record a reason for each rejection.

**Accept a sentence only if all of these hold:**

1. را marks the direct object of an active, finite verb. Exclude uses meaning "to", "for" or "belonging to".
2. The doer is stated in the same clause, before the verb.
3. Doer and object are each one to three words, move as whole phrases and take the same verb form.
4. The clause opens the card, alone or after a conjunction. Both phrases, را and the verb fall within its first twelve words, and no other را does.
5. At least one word stands between the two phrases and belongs to neither. Without it, two nouns can be read as "the A of B".
6. Exchanging the phrases gives a grammatical statement that a reader could understand, even if it is untrue.
7. Neither phrase names God, a sacred figure or any other person.
8. The source family has not already supplied an item.

**Human check.** Two people who read classical Persian answer all five forms independently, without seeing the key or the source. Keep the item only if both give the expected answer each time. AI readers may not stand in for them. If two such people are not available, do not run the test.

**Number.** Stop at 40 accepted items, after 1,500 occurrences or at the end of the list. With 35 to 39, use the first 35. With 30 to 34, use the first 30. With fewer than 30, report that the test was not feasible and give the rejection counts. Do not relax the rules. I cannot estimate the yield from this folder.

## Reading

Each card shows twelve words, the verb and the two phrases. The order of the two answers is set by hash.

> Read the twelve words exactly as written. They may stop before the sentence ends. Do not repair them or rely on a source you recognize.
>
> 1. Do they read as connected Persian? Y, U or N.
> 2. Who or what performs the marked action? (a) … (b) … (c) The words as written do not settle it.

- **Packets.** Make five, numbered 0 to 4. Item *i* appears in packet *k* as form ((*i* + *k*) mod 5) + 1. No packet contains two forms of an item.
- **Sessions.** Each packet goes to one fresh session of `claude` and one of `sol`. With 40 items this is 10 sessions and 400 cards.
- **Models.** Use the versions from the earlier packets. If they are unavailable, the result describes only the versions used.
- **Incomplete answers.** Repeat an incomplete packet once in a fresh session. Keep and report both. A question still blank counts as wrong.

## Primary result

An item **passes** when a reader label gives the right doer in all four grammatical forms.

The primary reader is `claude`, which read 8,128 of the 9,257 original paths. Report `sol` separately, and do not pool them.

| Items | Adequate | Partial | No evidence of using را |
|---:|---:|---:|---:|
| 40 | 37 or more | 6 to 36 | 5 or fewer |
| 35 | 33 or more | 6 to 32 | 5 or fewer |
| 30 | 28 or more | 5 to 27 | 4 or fewer |

- **Upper limit.** "Adequate" means that a true pass rate of 80% or less would produce such a result less than 5% of the time. The 80% standard is a choice. A judge that misses more than one in five known sentences is a poor basis for strong negative claims.
- **Lower limit.** Forms 1 and 4 have the nouns in the same order but opposite answers. So do forms 2 and 3. A reader who ignores را can pass at most 1 item in 16 on average, if its sessions are independent. The lower limit is a 5% test against that rate.
- **Power with 40 items.** A true pass rate of 95% would be called adequate about 86% of the time. At 90%, the figure is about 42%, so a partial result does not prove that a reader is poor.

I worked these figures by hand. Recompute them exactly before freezing the plan.

## Secondary results

These help explain errors. They cannot change the primary result.

| Possible cause | Pattern expected |
|---|---|
| Difficulty with word order | More wrong answers on forms 2 and 4 than on 1 and 3 |
| Pull of the original roles | More wrong answers on forms 3 and 4 than on 1 and 2 |
| – from a formula | That pull is concentrated in recurring items |
| – from memory of a passage | That pull is concentrated in recalled items that do not recur |
| Distance | More wrong answers when the first phrase is far from the verb, in all four forms |

**Definitions, fixed before reading:**

- **Recurring:** at least four consecutive words of the original card, including the verb or one of the two phrases, occur in three or more other source families.
- **Recalled:** after the main reading, a fresh session of the same label sees the original twelve words and gives the next three exactly. Failure to do so does not prove that the text was unknown.
- **Near and far:** at most four words, or at least seven, between the first phrase and the verb in the original.

Use an exact two-sided sign test across items for the first two rows, each at 0.025. Report the other rows as counts, and compare groups only when each has at least ten items.

**The old question.** Count Y, U and N for each form. If form 5 receives Y about as often as the grammatical forms, the old question does not notice one displaced particle.

**The old scoring program.** If its original data are available, score all five forms unchanged. Report how often the original beats form 5, counting ties as half, and how often exchanging the nouns leaves the score unchanged.

## What each result would allow us to say

| Result | Permitted conclusion |
|---|---|
| Adequate | This reader usually recovers marked roles in continuous Persian of this kind, in either order |
| Partial | It sometimes does. Its N marks on Persian passages with unusual order need caution |
| No evidence of using را | Its marks should not be used to judge Persian word order |
| Too few items | The question remains open |

**No result changes the count of readable paths.** Those paths join words across skipped text, while these sentences are continuous. Applying the result to them would be an analogy, even for the 1,475 paths labelled Persian. It would say nothing about Arabic.

## Limits

- The human check keeps clear sentences. Performance on obscure ones may be worse.
- The altered forms are not the author's words and may state things the author did not say. Label them as altered, never cite them as quotations and do not circulate them without the original.
- A reader may answer correctly from را alone and still miss the wider sense. This is a test of one necessary skill.

## Order of work

1. Check the novelty of the design and recompute the thresholds.
2. Select the items and complete the human check.
3. Fix the item list, key, packets, model versions and this plan, and record their SHA-256 hashes.
4. Run the readers, then the recall sessions.
5. Open the key once. Report every item, replacement and rejection count, whatever the outcome.

Any script written for this must use only the Python 3.9 standard library, run offline and start no other process.
