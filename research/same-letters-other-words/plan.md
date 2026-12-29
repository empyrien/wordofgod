# Do two passages carry the same letters in different words?

Recorded 21 December 2026 on base `442c7985`, before any letters were extracted for this question.

## Question

If an author carries a fixed series of letters through a prayer, he can choose other words the next time and keep the letters. Two passages would then agree in their initials exactly where their words differ. This can be seen without knowing the series, its language, its key or whether it can be read at all.

Earlier searches asked something else. The [repeated-word search](../letter-streams/README.md) needs the hidden text to occur in a list of known words, and says it would miss a sentence absent from that list. The [acrostic study](../acrostics/README.md) needs the letters to look like Arabic or Persian. The [double search](../nineteen/double-plan.md) compares two positions inside one record. The register has no comparison of letter order between passages whose words differ.

## Exposure

I had read START_HERE, the ranked findings, all 273 series takeaways and the reports linked above. I knew of the abjad alphabets in the prayers of the Lights and of affirmation, the Friday prayers, the six names in BB00038 and the alphabetical visitation BH01570. These are positive controls, not discoveries. The whole collection has been used by other studies. Nothing here is an untouched holdout.

## Inputs

All BB and BH originals at the pinned PI Browser revision `c6ce6b98`, read with `streams.words_of` from the acrostic study (28 abjad letters, variants folded). Words of one letter are left out. No selection by family. Family labels from `text-families/components.csv` are used only to count independent groups.

## Streams

| Family | Slots, in the order of the text | Letter read |
|---|---|---|
| P | Every word of five letters or more that begins with ب and ends with ك (“by Thy …”) | second |
| Q1, Q2 | First word of each paragraph | first, second |
| R1, R2 | Last word of each paragraph | first, second |
| S1, S2 | The word after, and separately the word before, each word that occurs at least 12 times in the text | first, second |

A stream needs at least 8 slots. Streams of a text with identical slot positions are kept once.

## Score

Slide one stream along another without gaps, and compare them slot by slot.

- Same letter, and the next letter of the two words differs: add `−ln p`, with `p` the share of that letter in the family. This is agreement in **different** words.
- Same letter and same next letter: add 0. The words are probably the same or share a root.
- Different letter: subtract 4.

Keep the best segment on each diagonal. It must contain at least seven different letters among the agreements in different words. Diagonals are found from seeds of four agreeing slots with four different letters (P, Q, R) or eight agreeing slots with six different letters (S). Compare streams of different texts, and non-overlapping stretches of one text. Report the two separately.

## Control

Exchange the two letters. Score agreement in the **next** letter where the scored letter differs, with that letter’s own frequencies and everything else the same. The slots, words, parallels and formulas are identical, and nobody would write an acrostic there. The highest control score in each family is the threshold for that family. I also report the number of family groups above every whole score for test and control.

For each segment above the threshold, shuffle the slots of the second text 10,000 times and record how often its best score against the first text is as high.

## Power

Before the real streams are scored, plant pieces of running text of 10, 12, 16, 20 and 25 letters in pairs of unrelated texts. Fill each slot with a random word of that family which has the wanted letter, chosen separately for the two texts. Report the share recovered above the threshold.

## What counts

1. **Known.** At least 80% of a segment follows the abjad or the ا ب ت ث order, or the six names, or the passage is already described in this repository.
2. **Explained.** The two passages are parallel wordings with synonyms or variant spellings, shown side by side.
3. **Candidate.** Neither. List every one. Check order and words in another witness or edition where one can be reached. Then use the series unchanged to predict the letters of a further passage before opening it.

A candidate is a lead and not a message. A reading needs the [standing protocol](../../READING.md). If there is no candidate, the result closes this form of repetition within the measured power, and says nothing about a series used only once, a series with gaps, or slots not listed above.

All segments above the threshold are published, with every deviation from this plan.
