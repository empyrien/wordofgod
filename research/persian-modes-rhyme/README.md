# Do Bahá’u’lláh’s Persian prayers and tablets end in letters of their own?

**Short answer.** Mostly no. In his Persian and mixed texts the last letter of a paragraph follows the language of the sentence more than the kind of text. Persian verbs give د: it is the most common last letter of 52% of his Persian tablets and 45% of his mixed ones, against 12% of his Arabic tablets. Prayers in the mixed texts still end in ك more often than tablets (17% against 4%, p = .00025), because they are Arabic prayers. Neither prediction for Persian grammar held: prayers do not end in ي, and tablets do not end in د more than prayers. His Persian prayers are too few and too short to test: 11 by their openings, 2 with three paragraphs.

This study follows the [Arabic study](../baha-modes-rhyme/README.md), which found that his Arabic prayers end in ك (71%) and his tablets in ن (49%). It answers that study’s second open question: what a reader of last letters should expect in his Persian.

## What was tested

The [protocol](protocol.md) was written and hashed ([`frozen.sha256`](frozen.sha256)) before any ending of a Persian or mixed text was counted. One addendum, after a classification run that computed no endings, added praise openings such as «حمد مالك» and the heading «بنام خداوند …» to the rule.

- **Sample A:** Bahá’u’lláh’s texts catalogued as Persian, not extracts, duplicates left out: 856 texts, 11 prayers, 86 praise texts and 759 tablets by their openings.
- **Sample B:** his texts catalogued as mixed Arabic and Persian: 4,183 texts, 60 prayers, 741 praise texts and 3,382 tablets.
- **Described only:** the Báb’s Persian and mixed texts, 53.
- **Measure:** as in the Arabic study, the last letter of each paragraph, the most common one in each text (modal letter), with three or more retained paragraphs.
- **Tests,** in each sample, by permuting the labels prayer and tablet within groups of paragraph count, 20,000 permutations, α = .05 / 6 = .0083:
  1. prayers end in ك more than tablets (carried over from the Arabic);
  2. prayers end in ي more than tablets (the Persian second person, «توئي», «هستي»);
  3. tablets end in د more than prayers (the Persian verb, «شد», «باشد», «نمايد»).

## Results

| Sample | Test | Prayers | Tablets | p | Result |
|---|---|---|---|---|---|
| A, Persian | 1, ك in prayers | 0 of 2 | 14 of 290 | 1 | no power |
| A, Persian | 2, ي in prayers | 0 of 2 | 27 of 290 | 1 | no power |
| A, Persian | 3, د in tablets | 1 of 2 | 150 of 290 | .73 | no power |
| B, mixed | 1, ك in prayers | 8 of 47 (17%) | 82 of 2,325 (4%) | .00025 | **hit** |
| B, mixed | 2, ي in prayers | 8 of 47 (17%) | 256 of 2,325 (11%) | .19 | miss |
| B, mixed | 3, د in tablets | 17 of 47 (36%) | 1,024 of 2,325 (44%) | .21 | miss |

Counts are texts with the letter among their modal letters. Full figures are in [`result.json`](result.json), text by text in [`texts.csv`](texts.csv), and the most common last words in [`words.csv`](words.csv).

**Modal letters by kind** (texts, ties shared):

| Sample, kind | Texts measured | First | Second | Third |
|---|---|---|---|---|
| A, tablets | 290 | د 112 | م 45 | ن 44 |
| A, praise | 64 | د 17 | ن 14 | م 13 |
| B, tablets | 2,325 | د 677 | م 478 | ن 473 |
| B, praise | 679 | د 172 | م 130 | ي 129 |
| B, prayers | 47 | د 12 | ن 9 | ي 6 |
| Báb, Persian and mixed tablets | 33 | د 15 | ن 7 | ه 6 |

## Checks made after the result, labelled as such

**The editor’s end mark.** The commonest last word in every kind is «انتهى» (“it ends”), a copyist’s or compiler’s mark that the Arabic study had already noticed. It alone ends 1,379 paragraphs of mixed praise texts, and gives much of their ي. With paragraphs ending in it dropped ([`sensitivity.py`](sensitivity.py), [`sensitivity.json`](sensitivity.json)) test 1 in B still hits (p = .0001), and tests 2 and 3 still miss (p = .77 and .33).

**A fault in my opening rule.** Reading the openings of the 60 mixed “prayers” after the tests showed that about 18 are tablets. After a heading such as «بنام خداوند يكتا», the rule looked for a prayer opening in the first 15 words and found the word «الهي», which in running Persian means “divine” («محبت الهي», “divine love”), not “my God”. The repair in the addendum caused this. With the single words الهي, رب and ربي no longer counted inside an opening, and «انتهى» dropped, 42 prayers remain in B (30 measurable): ك in 8 of 30 (27%) against 82 of 2,331 tablets (4%), p = .00005; ي in 1 of 30, p = .77; د in tablets 45% against 30%, p = .088. The conclusions do not change. In A the corrected rule leaves 7 prayers, none with three paragraphs, so no test can be run. Two of the 42, BH02361 and BH11706 (a curse opening «اللهم العن»), are doubtful prayers by their content.

**Language rather than kind (noticed afterwards, not tested).** Among tablets, د is a modal letter in 150 of 289 Persian texts (52%), 1,049 of 2,314 mixed (45%) and 355 of 3,083 Arabic, as measured in the earlier study (12%). The difference is large, but it was not a planned test.

**What the endings are.** In Persian tablets the commonest last words are «است», «بود», «شود», «شد», the verb that ends a Persian sentence, beside the Arabic close «العالمين», «الحكيم», «الكريم», «القدير», which ends many paragraphs of his Persian too. A Persian paragraph of his therefore ends either on a Persian verb (د, ت) or on an Arabic epithet (م, ن, ر). The Báb’s Persian texts end on «است» most of all.

## What this means for a reader of last letters

- In Bahá’u’lláh’s Persian, a run of د or ت is the verb at the end of the sentence, and a run of م, ن or ر is a closing Arabic epithet. Neither is evidence of a hidden message.
- The baseline should be taken by the language of the paragraph first, then by kind. The ك of his prayers carries over only where the prayer itself is in Arabic.
- His Persian prayers in this collection, such as BH09284 «اي خدا در شبهاي تار …» and BH11652 «الها معبودا محبوبا مقصودا …», are one or two paragraphs long. No baseline of paragraph endings can be built for them from this collection.

## Limits

- **Kind is judged for a whole text from its opening.** Mixed texts change language within a text, often within a paragraph. The tests do not see the language of each paragraph.
- **The opening rule had a fault,** found after the tests and corrected in a labelled rerun. The planned result is reported as planned.
- **Persian prayers are too few.** Sample A cannot test anything about prayers. A miss there is no evidence either way.
- **One digital witness, no manuscript read.** Paragraph breaks are the typists’ and editors’. The end mark «انتهى» shows that some paragraphs end where an editor closed an extract.
- **The Báb’s Persian is described only,** 53 texts.

## What to check next

1. A measure by paragraph language rather than by text: mark each paragraph Arabic or Persian by its function words, fixed beforehand, and compare its last letter with the paragraph’s language and the text’s kind.
2. Any proposed reading of last letters in a Persian passage of Bahá’u’lláh should first be compared with the Persian table here.
3. Persian prayers from a larger source, for a baseline of their endings at the level of the sentence rather than the paragraph.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 measure.py COLLECTION --structure   # classification only, no endings
python3 measure.py COLLECTION               # the six planned tests
python3 sensitivity.py COLLECTION           # checks made after the result
```

Measurement by script by the investigator (Claude Opus 5.5). The openings of all 71 texts classified as prayers and of 20 random tablets were read after the tests. No manuscript was read.
