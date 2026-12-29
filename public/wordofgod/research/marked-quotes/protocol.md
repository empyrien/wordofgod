# Protocol: the Báb’s words that name a letter or number, as Bahá’u’lláh takes them up

Written on 15 December 2026, before any passage in the sample was read.

## The question

Earlier studies of [asked sentences](../asked-sentences/README.md) and of [the Báb’s own answers](../bab-answers/README.md) found that a step by letters or numbers comes where the explained words themselves name a letter, a number or a count. The [study of short quotations](../short-quotes/README.md) tried this on fresh places. Bahá’u’lláh explained none of its 47 unmarked short quotations by letters or numbers, but only 4 of its explained quotations were marked, too few to compare. It proposed a search aimed at marked places, without a cue.

**When Bahá’u’lláh takes up words of the Báb that name a letter, a number or a count, does he explain them by letters or numbers more often than he does other words of the Báb?**

A yes would confirm where a reading rule should start. It would not decode anything. A no would mean that even marked words are mostly applied as they stand.

## What was seen before this was written

The protocol, results and codes of the earlier studies. For this sample, only counts were seen: the number of matches, of marked matches, of the Báb’s paragraphs and texts, and of each marker word. Two marker words, «يك» and «عين», were dropped from the list after these counts showed that they made up 36 of 69 sampled places. In Persian «يك» is mostly the article “a”, and «عين» mostly “eye” or “essence”. No passage was read.

## Sample

`extract.py` compares every text of Bahá’u’lláh in the pinned Partial Inventory collection with every text of the Báb, as in the short-quotation study.

- A match is five or more words in a row shared with a text of the Báb, where the five words are not in the Qur’an, not in more than four of the Báb’s texts and not in more than twelve of Bahá’u’lláh’s. Runs at most three words apart are joined. A text more than half matched is a copy and is left out.
- Matches of 5 to 40 words count. Any match in a paragraph sampled by the [study of quoted passages](../bab-quoted/README.md) or by either stage of the short-quotation study is left out.
- **No cue is required.** Whether a word of saying stands before the match is recorded, not used.
- A match is **marked** if its words contain a figure, a letter name (other than «الف» and «عين»), «حرف», «حروف», «احرف», «عدد», «اعداد», «حساب» or «عده», or a number word from the list of the short-quotation study without «نه», «ده», «احد», «ست», «الف», «دو», «سه» and «يك». Only marked matches enter.
- Each paragraph of the Báb’s counts once, one use drawn at random with seed 20261215. This gives 33 places in 22 texts of Bahá’u’lláh.

## Reading

Two model readers, started afresh, read every place in a shuffled order. They are given the instructions of the short-quotation study unchanged except for the number of items and the id letter ([`reader-instructions.md`](reader-instructions.md)). They are not told the author, the question, or that the places were chosen for numbers or letters. The marked words stand between ⟦ and ⟧, with 60 words before and 90 after. Each reader gives quoted (A, Q, T, U, W), explains (Y, N), means (P, M, L, 0), about and a note.

## Test

A place is an **explained quotation** if both readers code it quoted (A, T or U) and explained (Y). It is **given L** if at least one reader codes L.

The comparison group is fixed now: the 47 unmarked explained quotations of the short-quotation study, stages 1 and 2, read under the same instructions. None of them was given L by either reader.

1. **Main test.** If at least five places here are explained quotations, a one-sided Fisher test of places given L, marked here against the 47 unmarked. The finding is supported if p < .05. With 0 of 47 in the comparison, that needs 2 of 5 to 10 marked places, or 3 of 11 to 20. Fewer than five explained quotations: reported as unable to decide.
2. **Both readers.** The same test with L from both readers. Reported beside test 1. Holm’s correction over the two.

The comparison group was read earlier by other readers of the same model. A difference could come from the readers and not from the places. Every place given L here is read by me in full, and whether the step really comes from the marked words is reported.

## Reported without a test

- How many marked matches are quotations of the Báb at all, and how many the writer’s own flow.
- Agreement between readers (Cohen’s kappa).
- Every place given M or L, read in full, with the step taken.
- The 15 marked places of the short-quotation study, already read, pooled with these as a check that was seen in part before.
- A list of the explained quotations, added to the lists with known answers.

## Limits known in advance

The sample is small and cannot be made larger in this collection under these rules. A test with 5 to 10 explained places can only detect a large difference. Number words are often ordinary words, so some marked places mark nothing. The readers are models; no person checks the codes. Typed texts only.
