# Notes on the open part

Written after `prediction.md`. I had the tables and the program, not the passages. Recalculations are by hand from `summary.json` and `positions.csv`. Nothing here changes the fixed rule.

## What this really tests

The title asks whether an unrepeated verb *keeps* a request open. The program asks something narrower: **when the next join arrives, has a request clause already appeared?**

"Held open" needs two things: no request before the join, and one within 64 words after it. In BH the second is almost always met.

| BH joins | Open at the join | Of those, completed in reach |
|---|---:|---:|
| carried | 550 of 638 | 541 (98%) |
| repeated | 25 of 135 | 25 (100%) |

So the two forms differ in what comes *before* them, not in what follows. The program's own check agrees: among joins still open, the difference is -1.5 points.

What the open part does show is a habit of composition. While a request is pending, Bahá'u'lláh nearly always adds the next by-phrase without the verb (550 of 575). After a finished request, the verb with its own by-phrase is the commoner of the two forms (110 of 198).

## Size and direction in BH

The raw rates are 85% and 19%, a gap of 66 points. Most of that is distance, because carried joins come early and repeated ones late. At matched distance 11.3 points remain:

| Words from the verb | Carried | Repeated | Difference | Contribution |
|---|---:|---:|---:|---:|
| 1-8 | 375/383 | 14/14 | -2.1 | -0.4 |
| 9-16 | 142/152 | 8/10 | +13.4 | +1.8 |
| 17-32 | 24/66 | 1/35 | +33.5 | +10.8 |
| 33-64 | 0/37 | 2/76 | -2.6 | -0.9 |

The result rests almost wholly on 101 joins at 17-32 words. The outer bands hold 54% of the weight, and there both forms sit together near the top or the bottom. That makes 15 points a demanding target. It is not a reason to lower it after seeing the data.

The matching is also loose inside the band that matters. Carried joins there average 23.1 words from the verb and repeated joins 27.0.

- At 17-22 words: carried 16/32, repeated 0/6.
- At 23-32 words: carried 8/34, repeated 1/29.

Splitting only that band there lowers the main difference from 11.3 to about 8.8. The direction survives, but some of the size is still distance.

## The Báb and ‘Abdu'l-Bahá

BB has 18 carried and 7 repeated joins, and AB has 5 and 0. Neither can be judged. BB's shuffle result (50%), its author comparison with BH and its variants, which run from -9 to +100, should not be interpreted.

BB's +43 over parallel pairs does not rescue the idea either, for the reason given under "Formula" below.

## After a repeated verb: pause or shared syntax?

The overall 19% averages two different uses:

- **1-16 words: 22 of 24 held open.** One request serves two or more asking verbs. Arabic grammar has a name for verbs sharing a complement, *tanāzuʿ*. Emphatic repetition is another possible reading. Only the passages can decide between them.
- **17-64 words: 3 of 111.** This is no higher than the "no join yet" rate at the same distance by any useful amount (2.9% against 4.0%, then 2.6% against 0.4%). The verb is opening a new petition.

So at short range repetition does not close the sentence. It can share a request just as an added by-phrase does. This goes against a simple reading of my chosen idea.

The reminder idea gains little. With a request open, repeats are 3.5%, 5.3% and 3.8% of joins in the first three bands. The last band has two cases.

**Pauses are not measured.** There is no punctuation, verse ending or recitation mark in these files. "No join yet" is an arbitrary point in the sentence, not a pause. The program also does not record whether a repeated verb has و before it, which would help separate a coordinated verb from a bare restart.

## My most important criticism

**The outcome is close to being built into the order of the clauses.** A prayer made of cycles (verb, by-phrases, request, then verb again) would give this result even if the added by-phrase told the listener nothing. BH has that shape: in 436 of 469 runs of asking verbs, every verb has its own request before the next. The study can support "the verb tends to return after a request". It cannot support "leaving it out keeps the request open".

The shuffle does not answer this. It breaks the order of verb and request altogether, and it moves long final stretches into the middle, which changes the distances. Beating it shows only that the clauses have an order.

## Syntactic link or formula?

The parallel-only comparison cannot separate them. Those paragraphs have no asking verb, so nothing in them calls for a request clause. Carried joins were almost bound to win.

There is also a formal difficulty. In BH 2,258 of 3,090 request clauses begin with بأن, so the request itself looks like one more by-phrase. A series of بـ phrases ending in بأن could be a sentence structure, a cadence, or both.

| | Syntactic link | Formula |
|---|---|---|
| Rare or unique by-phrases | behave like common ones | the effect weakens |
| Requests with unusual wording | still arrive | mostly stock requests arrive |
| Remove the added by-phrase | the sentence still parses, with the same request | a familiar pairing is broken |
| What governs وبـ | أسألك, shared with the first by-phrase | may be another word altogether |

To test the first two rows, group joins by whether the by-phrase and the first words of the request recur across several works. "Same shape" does not do this: "by Thy mercy" and "by Thy power" share a shape but no wording. The two explanations can both be true. A formula can have perfectly regular syntax.

The reserved part will not settle this. It has the same authors and the same stock phrases, so a formula would replicate as well as a rule of grammar.

## Problems in the calculations and positions

I found no arithmetic error. The BH difference recomputes to 11.3, and no row is marked both complete before the join and held open. These points affect interpretation:

1. **"Inside single works" is not matched for distance.** Its 68 points resemble the raw 66, not the 11.3. Of the 37 works, only 10 have both forms in the same band. Eight of those show no difference and two favour carried. This does not rule out the refrain idea.
2. **Runs of repeated verbs count more than once.** The 25 held-open repeated joins lead to only 20 requests. In five works (BH02026, BH08527, BH10576, BH06567, BH05404) two joins share one request. A run of added by-phrases counts once.
3. **Two variants pass 15 points for one-sided reasons.**
   - "No nearer by-phrase" (16.1) filters carried joins only. It removes 45 of their 88 already-complete cases and 25 of their 541 successes.
   - "Request before another asking verb" (17.9) turns the first join in each of those five shared runs into a failure. That alone accounts for the rise.
4. **Many returning verbs are outside the main test.** In BH 167 verbs return without a by-phrase, 165 of them after a finished request. Counting them as repeated would give about 16 points. The plan set them apart, so this shows how much the definition matters. It is not a pass.
5. **`request_word` is easy to misread.** It gives the first request *after* the join. When `complete_before_join` is 1, the request that did the completing is not recorded, so those rows cannot be checked from the file.
6. **Join positions differ by one word.** Where و is a separate word, a carried join is placed on the و and a repeated join on the verb. This can move cases across a band edge.
7. **Some "added" by-phrases may not depend on the asking verb.** BH has 31 cases of و بالاجابه. From general knowledge of Arabic prayer, I suspect the closing وبالإجابة جدير, "and worthy to answer", where the phrase depends on جدير. BB's و بالعسل, "and by honey", also looks unlike an oath. Both need checking in the text.
8. **Two counts to confirm.** Only four of the six example works were set aside as main records (BB 3, BH 1). If the other two are filed under another family number, that text may still be included. Also, BB lists 13 repeated passages left out, while BH and AB list none. That may be correct, but it is surprising for prayers.

## One practical diagnostic

Read the 101 BH joins at 17-32 words from the **open** part. They produce nearly all of the effect. The pins and word numbers are in `positions.csv`. For each join, show the passage from the asking verb to 15 words past the join, and mark what the by-phrase or verb belongs to:

- **A:** the first أسألك
- **R:** a word inside the finished request
- **F:** a closing formula, such as one with جدير
- **N:** a new petition
- **U:** unclear

Two readers should mark them separately, without seeing the held-open column.

The 42 carried joins that were *not* held open matter most:

- **Mostly R or F:** the program is counting by-phrases that never depended on the asking verb, and the 11 points understate the contrast.
- **Mostly A:** a by-phrase can return to أسألك after its request is finished. Those are real counterexamples to the idea.

This is a check on the open part and a guide for a later study. It should not change how the reserved run is scored.
