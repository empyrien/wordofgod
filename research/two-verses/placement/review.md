# BB00675: a blind placement check

This note describes how to test whether the 21 words of BB00675 can be recognized and placed uniquely among unlabelled Arabic couplets. `align.py` carries out the test. It has been read through but not run, and no candidate couplet was available when it was written. No title is proposed here.

## What the folder shows

BB00675 has two lines, quoted as they stand in `public.txt`:

1. وصليت فى الثّانى على خير خلقه محمّد من زاح الضلالة والغلت
2. بنور جلال باذخ وشر نطخ بقدّوس بركوت به الظلمة انجلت

- Line 1 has 11 words and 45 letters. Line 2 has 10 words and 41 letters.
- Both lines end in ـلت (والغلت, انجلت).
- BB00461 (line 8) and BB00674 (line 1) contain closely similar instructions about writing out شعر الاول and شعر الثانى.

Some points are not shown by the folder:

- **The external poem.** The resemblance is reported by colleagues. Nothing here confirms it.
- **A link between BB00675 and the instructions.** The phrase فى الثّانى and the "second" شعر may be related, but that is an analogy. The script does not use it.
- **Why the lines correspond.** Quotation, a shared source, memory and later copying would all look alike to this test.

## Spelling and rare forms

The lexical remarks below are general knowledge, not findings from this folder. They tell transcribers where not to regularize.

| Form | Note |
|---|---|
| وشر نطخ | Printed as two words. شر is an ordinary word, but I cannot parse نطخ as ordinary Arabic. The word division may not be reliable. |
| بركوت | Not a form I recognize as ordinary Arabic. |
| والغلت | غلت is much less common than غلط. The line ending supports ت. |
| زاح | Usually intransitive, but here it appears to take an object. أزاح would be the commoner form. |
| باذخ | A regular word ("lofty"). ذ and ز are easily interchanged in copying, especially by Persian speakers, so keep whichever the source has. |
| فى, الثّانى | Final yeh is written without dots, as in على. |

The script measures rarity only as `verses_with_word`, the number of supplied couplets containing each word. It does this for all 21 words and gives none of them extra weight, so there is no selected word bank.

## The score

Each line is compared with each full couplet, letter by letter and in reading order:

> score = 1 − edits / letters in the longer line

An edit is one letter added, dropped or changed. A score of 1 means the same letters in the same order. Words cannot be moved to improve a match. Spaces are ignored, so an uncertain word division such as وشر نطخ costs nothing, but it is reported.

These differences are not counted as edits:

- vowel signs, shadda, superscript alef and tatweel
- hamza or madda on a carrier (أ إ آ ؤ ئ), and alef wasla
- ى, ی and ي; ک and ك; variant forms of heh

ة, ه and ت remain distinct, as do ذ and ز, ض and ظ, and ت and ط. A free-standing ء counts as a letter. Letters treated as equal despite different spelling are listed under `equated`; dropped marks are not listed.

## Outcomes and ties

The highest score always belongs to some couplet, even if the source is absent. The script therefore applies one further rule, fixed before any candidate was seen.

- **PLACED:** one couplet has the highest score, and twice its edits from the query is less than its edits from any other couplet. The query is then certain to be nearer to it than to any other couplet supplied. For example, if the nearest other couplet is 30 edits away, the query must be within 14.
- **NEAREST_ONLY:** one couplet scores highest but does not meet that condition.
- **TIED:** two or more couplets share the highest score. All are listed, and neither ID nor file order breaks the tie.

Scores are compared as exact fractions, so rounding cannot create or hide a tie. The whole fragment is PLACED only if both lines are PLACED on different couplets.

## Controls

- **Couplets in `verses.tsv`.** The script cannot tell controls from candidates and scores them all alike.
- **Reversed word order.** Each line is also tested with its words in reverse order. If a reversed line is PLACED, word order is not doing the work assumed here, and the run should not be interpreted.

## Preparing `verses.tsv`

1. Choose one named edition or manuscript and record it in a sealed key.
2. Transcribe **every** couplet of the poem. A set limited to promising lines can only show uniqueness within that set.
3. Add control couplets chosen by a written rule before scoring. The most useful have the same metre and the same ـلت ending. Some should also contain a blessing on the Prophet, because the wording of line 1 is partly conventional.
4. Transcribers should work without BB00675 in view and keep odd spellings. Leave out verse numbers, note markers and honorific signs such as ﷺ.
5. Someone else should assign opaque IDs, shuffle the lines and keep the key.
6. Give each independent transcription its own DATA folder and run. Two copies of one couplet in the same file would compete with each other and could prevent placement.
7. Record the file hashes before the first run. `run.txt` repeats them.

## Running and reading the output

`python3 -I align.py DATA OUT`

OUT must not already contain these files:

- **`summary.tsv`** gives the outcome for each line, each reversed control and the whole fragment, with the next-best couplet and the reason.
- **`scores.tsv`** gives the rank, score and edits for every line and control against every couplet. `words_shared_any_order` shows shared vocabulary but does not affect the score.
- **`words.tsv`** gives word and letter positions for every comparison.
- **`run.txt`** gives input hashes and counts. Query letters should read 45,41.

In `words.tsv`, `SEEN@3>SHEEN@5.3` means that letter 3 of the query word is س, where word 5, letter 3 of the couplet has ش. This is an invented example. `ALEF@2>-` marks a letter found only in the query, and `->WAW@5.1` one found only in the couplet. A misspelling should appear as one or two such notes among words marked `same`. A false link should show edits spread through most words.

Several alignments can have the same number of edits. The script reports one by a fixed rule, so positions and `words_same` may depend on that rule in poor matches. Scores, ranks and outcomes do not.

Open the key only after the output is saved. Then check whether the two placed couplets belong to the same poem and are nonadjacent. The script cannot test either point.

## Limits

- The poem was noticed because it resembles BB00675. A placement would confirm and locate the correspondence; it would not be an independent discovery.
- No p-value is given. The couplets are not a random sample, and there is no defensible chance model for lines sharing metre, rhyme and formulas.
- "Unique" means unique among the couplets supplied, in the edition used.
- A difference may come from the tablet, its transcription, the poem's edition or our own copying. The output shows where it falls, not which text is right.
- The result says nothing about meaning, purpose or any intended encoding.
