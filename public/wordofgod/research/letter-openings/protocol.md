# Protocol: the multiples of 171 on openings that were not used to find them

Written on 12 December 2026, before any opening outside the commentary on Joseph was listed and before any of the 87 remaining openings was read in the photographs.

## The lead

In the *Qayyúmu’l-Asmá’* most chapters open with a group of detached letters. Three distinct groups add up to a multiple of 171 (*المق*, *الميص*, *المعرا*). Among the groups that begin with *alif–lām–mīm* and go on, that is 3 of 25, p = .052 ([earlier count](../headers-review.md)). The number 171 was picked out after looking at these openings, so they cannot confirm it. A [test on the *Kitāb al-Rūḥ*](../abjad-transfer/eligibility.md) was planned and never scored.

## Part 1. Openings in the Báb’s other works

**Texts.** Every original text of the Báb in the pinned Partial Inventory collection (IDs BB and five digits), except BB00002, which is the commentary itself. The *Kitāb al-Rūḥ* is BB00009.

**Places.** The first word after each occurrence of the full invocation «بسم الله الرحمن الرحيم», in the same paragraph or the next one. Spelling is normalised as in `header_review.py`. A run of single letters typed apart is joined. Words of one letter, or of more than ten letters, are left out.

**Which are detached letters.** Two language-model readers get every distinct word found this way, with the words that follow it, in random order. They are asked only whether it is a group of detached letters like those that open some suras, or an ordinary word. They are not told about sums, 171 or the purpose. A word counts as detached letters if both say so. Words on which they differ are reported, and the result is given with and without them.

**Fresh strings.** A string that also opens a chapter of the commentary, in the typed INBA 3, the second text or the photographs, is not new evidence. It is listed and left out of the test.

**Count.** Distinct fresh strings whose Eastern abjad value is a multiple of 171.

**Tests.** The same exact null model as in the earlier count: each string keeps its length, and its letters are drawn without replacement from the pooled letters.

1. Main test: strings of *alif–lām–mīm* with at least one more letter. The first three letters are held fixed.
2. Second test: all fresh strings.

One-sided, Holm correction over the two, threshold .05. Other moduli are not tested. If fewer than ten fresh strings qualify for the main test it is reported as not testable.

**Reading the result.** At or below the threshold, the lead has been confirmed once on fresh text and the openings need checking against manuscripts. Above it, the lead has failed its first fair test. The chance of passing if the true rate were that of the commentary (3 in 25) is computed from the number of strings and reported, so that a miss on a small sample is not overstated.

## Part 2. The remaining openings in the photographs of INBA 3

Twenty-four chapters in which two typed texts differ were read [earlier](../changed-word-reading/README.md). The other 87 have not been read.

**Reading.** Two language-model readers for each chapter, working apart. They are told where the chapter is and what words stand before and after the letters. They are **not** shown either typed reading. They write down the letters they see.

**What counts.** A typed opening is confirmed if both readers give its letters, and corrected if both give the same other letters. Anything else is unsettled, and is looked at again by the author of this study, who knows the typed reading. Such places are marked and the totals are given without them too.

**Prediction.** Both typed texts agree at these chapters, so at least 80 of the 87 should be confirmed or have no letters in either. Two or more corrected openings would mean that a shared slip is common enough to matter.

**Recount.** The 171 count and the two null models are repeated on the photographs’ openings. This is a correction of the old count and not a new test.

## What this cannot show

A multiple of 171 is a property of the headers. It is not a reading rule and gives no message.

## Addendum, written after Part 1 was scored and before the wider list was made

Part 1 found 19 groups of detached letters in the Báb’s other works. Only one of them is fresh, begins with *alif–lām–mīm* and goes on, so the main test could not be run. The search may have been too narrow, because it looked only straight after the full invocation.

**Wider search.** The first word of every paragraph, in every original text of both authors except BB00002, if it begins with *alif–lām–mīm* and has four to ten letters. The same joining of single letters, the same question to two readers, and the same exclusion of strings found in the commentary. The two authors are counted apart.

**Test.** The main test only, for each author with at least ten fresh strings. Holm correction over every test scored in this study. With fewer than ten, the question is closed as not testable on this collection.

## Second addendum, written after the photographs of INBA 3 were read and before any opening was looked up in Princeton 41

Result of the wider search: no fresh string, so the main test is closed as not testable.

Both readers of INBA 3 gave «الميس» (141) where the typed texts have «الميص» (171) in chapter 21. Both also gave «المر» for «الم» in chapters 73, 89, 94 and 111. I then compared the letter shapes. The scribe writes the last letter of «بسم», in the heading of chapter 2, with the same loop and sloping tail, so those four are not accepted as corrections. The strict rule is still reported as run.

**Part 3.** The six chapters whose typed opening is a multiple of 171 (16, 17, 21, 27, 65, 105) are looked up in a second manuscript, Princeton 41, viewed online. Six other chapters with an *alif–lām–mīm* opening serve as fillers (5, 24, 54, 78, 92, 96). Two readers, no reading offered. A string counts as supported by Princeton 41 if both readers give it in at least one of its chapters. The lead keeps three strings there only if all three are supported. This checks the text. It is not a new significance test.
