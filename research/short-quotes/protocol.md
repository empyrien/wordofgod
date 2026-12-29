# Protocol: short quotations of the Báb in Bahá’u’lláh’s texts

Written on 14 December 2026, before any passage in the sample was read.

## The question

The [study of quoted passages](../bab-quoted/README.md) found Bahá’u’lláh’s quotations of the Báb by ten or more shared words. The [study of the name Joseph](../joseph-name/README.md) then found a comment of his on the Báb’s commentary on Joseph that this missed, because the quotation had fewer than ten words. Short quotations are where a verse is most often taken up and explained in a sentence or two.

1. **Are any of the Báb’s words, quoted briefly, explained by letters or numbers?** Earlier studies of [asked sentences](../asked-sentences/README.md) and of the [Báb’s own answers](../bab-answers/README.md) found that steps by letters or numbers come where the explained words themselves name a letter, a number or a count. This study tries that finding on fresh places.
2. **How many short matches are real quotations?** A list of the places where Bahá’u’lláh takes up the Báb’s words briefly, with his application, is wanted for trying future reading rules on places with a known answer.

A step by letters from words that name no letter would be a lead. It would not be a decoding.

## What was seen before this was written

The protocol and results of the earlier studies, and the fact that one short quotation, in BH00135 ¶9, comments on the commentary on Joseph. No match of the kind sampled here was looked at. Only counts are seen before the readers’ codes are in.

## Sample

`extract.py` compares every text of Bahá’u’lláh in the pinned collection with every text of the Báb, under the spelling rule of the [changed-word study](../changed-word-reading/README.md).

- A match is five or more words in a row shared with a text of the Báb, where the five words are not in the Qur’an, not in more than four of the Báb’s texts and not in more than twelve of Bahá’u’lláh’s. Five-word runs at most three words apart are joined.
- A match is **short** if it covers 5 to 9 words. A longer one belongs to the earlier study and is left out, as is any match in a paragraph that the earlier study sampled.
- A text of which more than half is matched to the Báb is a copy and is left out.
- A match enters if a word of saying, sending down or a title of the Báb (the list `CUE` of the earlier study) stands among the 40 words before it.
- Each paragraph of the Báb’s counts once, one use drawn at random with seed 20261214. If more than 150 remain, 150 are drawn with the same seed.
- **Marked** places are fixed by script before reading: the matched words contain a letter-name, «حرف», «حروف», «عدد», «حساب», a figure, or a number word from the list `NUMBER_WORDS` in `extract.py`. All others are **unmarked**.

## Reading

Two model readers, started afresh, are not told the author, the question or what is being counted. Each reads all places in a mixed order, with the matched words between ⟦ and ⟧, 60 words before and 90 after. Each gives, for every place:

- **quoted**: A, Q, T, U or W as in the [earlier instructions](../bab-quoted/reader-instructions.md).
- **explains**: Y if the writer says what the marked words mean or whom they concern, beyond only quoting them; N otherwise.
- **means**: P, M, L or 0 as in the earlier instructions (L = letters, a letter’s position or the number of a word).
- **about**: the earlier code list for whom the writer takes them to concern.
- **note**: up to 25 words for M and L.

## Tests

A place counts as an explained quotation if both readers code it as quoted (A, T or U) and explained (Y). Its letter score is the share of the two readers who give L.

1. **Main test, a prediction that can fail.** The earlier finding holds on fresh places if the letter score summed over **unmarked** explained quotations is at most 1, that is, no more than one place given L by both readers or two places by one. More than that counts against it, and every such place is read in full and reported as a lead.
2. **Marked against unmarked.** If at least three marked places are explained quotations, a one-sided Fisher test on places given L by at least one reader, marked against unmarked. Otherwise reported as unable to decide.

Only these two tests are made, and Holm’s correction is applied over them.

## Reported without a test

- The share of short matches that both readers find quoted from the Báb (A), and the share found to be the writer’s own flow (W): how well a short match finds a quotation.
- Agreement between readers, as Cohen’s kappa for quoted, explains and means.
- Every place given M or L, read by me in full, and a list of explained quotations with the Báb’s place and Bahá’u’lláh’s application, for future reading rules.
- Places in the commentary on Joseph (BB00002 and other catalogue numbers of the *Qayyúmu’l-Asmá’*) separately.

## Limits known in advance

Five words can be shared by chance or by common formula, which the cue and the caps reduce but do not remove. The readers are models; no person checks the codes. Typed texts only.

## Stage 2, written after stage 1 was scored and before stage 2 was drawn

Stage 1 found that both readers take 116 of the 150 short matches for the writer’s own flow, and only 18 for quotations. Its main test had ten places to work on. To reach more real quotations, a second stage narrows the cue. Nothing of stage 2 was seen before this was written.

- **Sample.** The same short matches as stage 1, without the 150 places of stage 1, where a title of the Báb stands among the 40 words before: a word of the family «نقطه», «نقطة» or «مبشر» (the Point, the Herald). One place for each paragraph of the Báb’s, drawn with seed 20261215; at most 150, drawn with the same seed. Marked as in stage 1.
- **Reading.** Two new readers, with the same instructions and sheet layout as stage 1.
- **Test.** The same prediction as test 1, on the unmarked explained quotations of stage 2 alone: a letter score summed to at most 1. Test 2 again, if at least three marked places are explained quotations. These two tests are added to the two of stage 1, with Holm’s correction over the p-values of all tests that have one.
- **Reported.** The precision of the narrower cue, as in stage 1, and the full list of explained quotations of both stages.
