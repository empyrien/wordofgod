# Which copy do the quotations follow? Rules fixed in advance

Written on 12 December 2026, before the three-text count below was made and before any of the disputed places was looked up in the photographs of Princeton 41 or the Bayanic scan.

## What was already known

The [changed-word study](../changed-word-reading/README.md) collated the passages in which Bahá’u’lláh and ‘Abdu’l-Bahá quote the Báb’s commentary on Joseph with the typed transcription of INBA 3. They differ at 16 places. The second text, BB00002 in the Partial Inventory collection, has the quotation’s wording at 11 of them, INBA 3’s at four, and its own at one. [Frontier 5](../frontiers.md) proposed that two photographed copies, Princeton 41 and the Bayanic scan, would have the quotation’s wording at those eleven places, and that this would point to their family of copies as the one the quotations follow.

That count looked only at places where a quotation **differs** from INBA 3. It left out the places where the quotation agrees with INBA 3 and the second text differs. Those places were not counted, and I have not seen how many there are. Without them the 11 cannot say which text the quotations are nearer to.

There is a second weakness in the proposal. When the quotation and several copies agree against INBA 3, the simplest explanation is a slip in INBA 3. Copies that share a correct reading need not be related. Kinship shows only where copies share a reading that is probably a change, and a quotation belongs to their family only if it shares such changes too.

## Part 1. Three texts side by side

- **Passages.** Paragraphs by Bahá’u’lláh or ‘Abdu’l-Bahá that share a run of seven or more words with the commentary, at least one of them a word form the Qur’án lacks. The earlier search looked for runs shared with INBA 3, which favours passages that agree with INBA 3. The search is repeated with the second text in the place of INBA 3, under the same rules, and the two lists are joined. Only passages with at least ten compared words count in the primary result. The shorter ones are mostly formulas of praise and are reported separately.
- **Places.** The quotation and the second text are each aligned with INBA 3 by the existing script, `collate.py`, which ignores vowel signs and the spelling differences listed in the earlier protocol. Stretches that differ are places. Overlapping stretches are one place. A place quoted in several texts counts once. If the quoting texts disagree with one another, it is listed as divided and not counted on either side.
- **INBA 3** is corrected at the places where the earlier photograph check found the typed transcription wrong.
- **Classes.** (a) Quotation and second text agree against INBA 3. (b) Quotation and INBA 3 agree against the second text. (c) INBA 3 and the second text agree against the quotation. (d) All three differ.
- **Prediction, if the quotations follow the second text’s branch.** Class (a) is at least twice class (b), and (a) exceeds (b) in more than half of the chapters that have either. If not, the count gives no support to the idea.

## Part 2. The two photographed copies

- **Places.** All 16 places of the earlier list, and every place of class (b) in the primary passages. If class (b) has more than 12 places, 12 are drawn with Python’s `random.Random(20261212).sample` from the list in chapter order.
- **Readers.** Two language-model readers for each copy. Each gets the words before and after and two or three wordings in random order, labelled A, B and C. They are not told where a wording comes from, what is predicted, or that some places differ in kind from others. They decide from the ink, and may answer “neither” or “unclear”. A place is settled only when both readers of that copy give the same answer.
- **Prediction 1 (from Frontier 5).** Both copies have the quotation’s wording at all eleven places. For each copy, nine or more of the eleven is close to the quotations; three or fewer is close to INBA 3; anything between is mixed. Unsettled places are reported and not counted as agreement.
- **Prediction 2.** At the four places where the quotation differs from both typed texts, neither copy has the quotation’s wording. If a copy does have it, that copy is a better candidate than either typed text.
- **The test that could reject the idea.** At the places of class (b), where the quotation agrees with INBA 3, see whether the two copies have the second text’s wording. If both copies share it at two or more places in different chapters, the family has readings that the quotations lack, and the quotations do not follow the text that the three copies have in common.

No p-value is planned. Places in one sentence are not independent, and the sentences are few. Counts are given by place and by chapter.

## What no outcome can show

Agreement here cannot identify the sheet of paper that Bahá’u’lláh or a secretary used, and a quotation from memory or a later edited text could produce any of these patterns. The result concerns which copy to use when comparing the two authors’ words. It is not evidence for or against a cipher.

## Addition: Part 3, the quoted passages of Princeton 41 read in full

Written the same day, after Parts 1 and 2 were complete and before this reading began. Part 2 looked only at places where two typed texts already differ. Any wording peculiar to Princeton 41 would be missed, so Part 2 cannot say whether that copy is closer to the quotations than INBA 3 is. Its readers mentioned three such wordings in passing, so I know that some exist.

- **Text.** The nine stretches of the commentary that the primary passages quote, in chapters 4, 24, 28, 29, 30, 54, 57, 58 and 93.
- **Readers.** Two new language-model readers each transcribe every stretch from the photographs of Princeton 41. They are given its first and last words and no other text, and are told to write what is there and not to complete it from memory.
- **Count.** Each transcription is aligned with each quotation in the same way as the typed texts. A place counts as a difference when both readers have the same wording there and it differs from the quotation. Places where the readers differ from each other are unsettled and listed.
- **Prediction.** Princeton 41 is closer to the quotations than INBA 3 if it has at most half as many differences from them, counted over the same words in the same way. If it has more than half as many, closeness is not shown. Both totals are given by chapter. INBA 3 is the typed transcription with the one correction stated in Part 1.
