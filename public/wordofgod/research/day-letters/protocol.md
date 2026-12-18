# Protocol: who is “that Letter” on days 11, 12 and 14 of the Book of Five Modes?

Written on 15 December 2026, before any paragraph of days 11, 12 or 14 was opened in this session.

## The question

The [day-register study](../day-register/README.md) found that the Book of Five Modes (BB00005) calls the figure of each day «ذلك الحرف», “that Letter”, and that the Báb’s register names this figure as the “return” of one of the Holy Family: Muḥammad on day 3, ‘Alí on day 4, Fáṭimah on day 5, Ḥasan on day 6, Ḥusayn on day 7 and Muḥammad son of ‘Alí (al-Báqir) on day 9. For days 11, 12 and 14 the register says only “as before”. That study counted the names of the Imáms that the order implies and found no support (its test 2). It did not read the passages for who is meant, and it left the question open: “Who are the Letters of days 11, 12 and 14?”

This study asks readers who know neither the day nor the register to name the figure from the passages themselves, with the six days the register settles as controls.

## What I know before reading

- The order. Days 3 to 9 follow the Fourteen Infallibles. Days 3 to 16 are fourteen days. If the order goes on, day 11 is Músá al-Káẓim, day 12 ‘Alí son of Músá (al-Riḍá) and day 14 ‘Alí son of Muḥammad (al-Hádí). This is **prediction O**.
- The earlier study’s counts: in the group of day 11 the words موسى and الكاظم occur twice; in that of day 12 «علي بن موسى» and «الرضا» once; in that of day 14 none of the three names for al-Hádí. So the names are seldom or never written out.
- Day 11, from the earlier README only: ¶980 addresses «سمي ذلك الحرف في الفرقان», “the namesake of that Letter in the Qur’ánic dispensation”, and speaks of what befell “the word Ḥá’”; the Persian piece of the same day (¶1077) names Ḥusayn son of ‘Alí as the manifestation of “that light”; the register’s recipient is «حسين وهابي». Read literally, this would make the Letter of day 11 Ḥusayn, not Músá. This is **prediction H** for day 11 only. I have not read these paragraphs myself.
- I have read none of the paragraphs of days 12 or 14, and none of the paragraphs given to readers for the control days, beyond the paragraph numbers listed in the earlier addendum.

## Passages

[`kit.py`](kit.py) takes, from the pinned Partial Inventory collection, every paragraph of BB00005 in the groups of days 3, 4, 5, 6, 7, 9, 11, 12 and 14 (paragraph ranges of the earlier protocol) whose normalized text contains «ذلك الحرف» or «ذلک الحرف» (with or without a leading و, ف, ب or ل), together with the paragraph that follows each. If a day has more than 16 such paragraphs, the first 16 in order are taken, each with its following paragraph. Duplicates are merged. Paragraphs are cut at 1,500 characters. Each day’s set is a **packet**, given a random two-letter code. The divine name of the day, wherever it appears as a heading word (the day’s elative: الأحد, الأحيى, الأقوم, الأبهى, الأجلل, الأجمل, الأنور, الأقدم, الأقرب), is left in, since it names God and not a person. Nothing else is changed.

If a day has no such paragraph, it is reported as not testable and not replaced.

## Readers

Four Claude Opus 5.5 subagents. Each packet is read by two of them. Readers 1 and 2 share one half of the packets and readers 3 and 4 the other, in opposite orders; each half mixes controls and test days. Readers are told the book is by the Báb and that “that Letter” in each packet refers to one figure, who may be one of the Fourteen Infallibles of Shí‘í Islam or someone else. They are not told the day, the register, the order, the predictions, or which packets are controls. They answer for each packet with one of: one of the Fourteen Infallibles (by name), another named person, or “cannot tell”; a confidence from 1 to 3; and up to three quoted phrases as evidence. [`reader-instructions.md`](reader-instructions.md) has the wording.

## Scoring

- **Reliability.** Of the twelve control readings (six control days, two readers each), at least nine must name the register’s figure. If fewer do, the readings of the test days are reported but no day is called resolved.
- **A test day is resolved** when both its readers name the same figure. Otherwise it is unresolved.
- **Prediction O** is supported on a day if that day is resolved to the figure in O. It is contradicted if the day is resolved to another figure. Three days; the chance that two readers agree by guessing on the one predicted figure of fourteen is small, so no p-value is computed for a single day. The count of O-supported days out of three is reported.
- **Prediction H** (day 11 only) is supported if day 11 is resolved to Ḥusayn.
- Quoted evidence is checked against the packet by me. A reader’s answer whose quoted evidence is not in the packet is counted as “cannot tell”.

## Afterwards

Whatever the outcome, I will read the packets of the test days myself and report, separately and as noticed afterwards, what names or allusions they contain. The printed page of the clearest place on each test day may be compared with the scan if time allows; this is descriptive.

## What this cannot show

The result names whom the text means. It is a key the text and register give openly, and it reveals no further text. The edition is a modern handwritten copy; no early manuscript is read.

## Addendum 1: a wider unit, fixed before any packet was read

Written after `kit.py` printed only the number of paragraphs per day, and before any packet was opened by me or a reader. The fixed phrase «ذلك الحرف» stands in one paragraph on days 3, 11 and 14 and in none on day 12, so the packets of the test days would hold two paragraphs or none. Counts of other forms, also seen before reading: «تلك الحرف» and «هذا الحرف» nowhere; any word containing «حرف» in 5, 13, 6, 5, 6, 8, 4, 1 and 3 paragraphs of days 3, 4, 5, 6, 7, 9, 11, 12 and 14.

The unit is therefore widened to every paragraph of the group with a word containing «حرف», with the paragraph after it, cap 16 as before. The paragraphs with «ذلك الحرف» itself are marked in the key. The reader instructions are unchanged, except that they say “that Letter” may be called “the Letter” or a numbered Letter. Day 12 is now testable on one paragraph and the one after it, which is thin, and is reported as such. Everything else stands. The first `frozen.sha256` has the protocol and instructions as they were before this addendum.
