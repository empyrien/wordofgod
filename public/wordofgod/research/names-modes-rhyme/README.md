# Do the endings of the Five Modes carry over to the Book of Names?

**Result.** Yes, for the three modes predicted. The Báb's Book of Names (*Kitáb-i-Asmá’*, BB00003) treats each divine name in four numbered sections. In the [Book of Five Modes](../five-modes-rhyme/README.md) it had been noticed afterwards that the verses end most often in ن, the prayers in ك and the homilies in ه. Carried over unchanged, that pattern predicts the usual last letter of the first three sections of each name in the Book of Names. All three tests fixed in advance hit (α = .0167 each):

1. **The predicted letters, by position.** In the 56 names whose four sections are all long enough, 106 of 168 sections in positions 1–3 end most often in the predicted letter, where shuffling the sections within each name gives about 49 (p < .0001). Each position holds separately: ن in 56 of 56 first sections, ك in 24 of 56 second sections (about 8 by chance), ه in 26 of 56 third sections (about 15).
2. **Position carries an ending, whatever the letter.** The share of sections with their position's most common letter is .53 (p < .0001).
3. **The first section rhymes most.** Mean rank 1.67 of 4 by the share of adjacent paragraphs ending alike, in the 24 names where every section has at least four paragraphs (p = .00007).

**Before the tests I had seen the openings of the sections in seven names, and so knew the order of the modes.** Section 1 opens with «لا اله الا هو», «شهد الله» or «قل», section 2 with «سبحانك اللهم», section 3 with «الحمد لله الذي قد …». Test 1 therefore tests the letters, and not the order of the modes. No ending was seen before the run. The [protocol](protocol.md) and its addendum say exactly what was seen.

**What this means for reading endings.** The usual last letter is a property of the Báb's mode across two works, and not of one book. Before anyone reads a run of last letters in a passage of the Báb as a message, the passage's mode has to be fixed and its letters compared with the same mode. The tables of [five-modes-rhyme](../five-modes-rhyme/endings.csv) and of [this study](sections.csv) give that baseline for Arabic verses, prayers and homilies. Nothing here concerns a hidden message.

## Why this was asked

[Frontier 2](../frontiers.md) proposed comparing a fixed measure across the modes and, for the four-mode *Kitáb-i-Asmá’*, matching language and length. The five-modes study's first "what to check next" was this comparison. Its letter pattern was noticed afterwards in one work, so it needed a test on text it had not seen before it could serve as a baseline.

## What was done

- **Text.** BB00003, the Partial Inventory text of the Book of Names, 5,377 paragraphs. A unit begins at a marker «[واحد … باب … NAME]», a section at «الاول في الاول» … «الرابع في الرابع» (the text itself says «و له اربع مراتب», "and it has four ranks").
- **Segmentation.** The first structural check found 54 of 176 units with sections 1–4 in order. An [addendum](protocol.md), written before any ending was printed, added the marker forms «و له اربع مراتب الأوّل فى الأوّل» and «و الرّابع فى الرّابع», the misspelling «الرّاربع», a first section without a marker where the unit opens with a heading and its next marker is 2, and the exclusion of editorial notes in brackets. Then 112 units had four sections in order. The other 64 are mostly names with a single section, or with markers missing so that prayers run inside the first section, and stay out. [`units.csv`](units.csv) lists all 176.
- **Measure.** As in five-modes-rhyme: the last letter of the last word of each paragraph, after the project's normalization, with ة folded to ه. Paragraphs of one word or under 15 letters are dropped. A section needs 3 retained paragraphs for a modal letter and 4 for a rhyme share.
- **Null.** The four sections' endings are shuffled among the four positions within each name, independently, 100,000 times (seed 20261216). The [script](measure.py) runs in about 16 seconds. The protocol was hashed before the run ([`frozen.sha256`](frozen.sha256) holds the hash of the protocol without its addendum).

## Results

| Position | Mode by its openings (seen in 7 names) | Most common modal letters (112 sections, ties split) | Mean R | Words per paragraph |
| --- | --- | --- | --- | --- |
| 1 | verses | ن 104.8 | .46 | 84 |
| 2 | prayers | ا 40.4, ك 33.6, ن 11.2 | .17 | 77 |
| 3 | homilies | ه 26.5, ن 14.1, ل 7.2 | .20 | 86 |
| 4 | fourth | ه 25.8, ن 19.0, ا 6.8 | .12 | 86 |

Sections with too few paragraphs have no modal letter, so the counts in a row add up to less than 112. The planned tests used only the 56 units in which all four sections have one. Full figures are in [`result.json`](result.json), section by section in [`sections.csv`](sections.csv), and every measured ending in [`endings.csv`](endings.csv).

**Noticed afterwards.**

- The second section ends in alif more often than in ك. Most of these endings are one refrain, «انك كنت على كل شيء قديرا» (about 70 paragraphs), and «و صورته تصويرا». Its other usual ending is «… و خلقك», addressed to God, as in the Five Modes. So in the Book of Names the prayers close on a fixed formula more often than on the second person. A reader of endings should treat such refrains as a mark of the mode too.
- The fourth section, for which no letter was predicted, ends most often in ه, as the fourth mode does in the Five Modes.
- The verses rhyme in ن in every one of the 56 first sections, as in all 12 days of the Five Modes.

## Limits

- **One digital witness.** The Partial Inventory text of the Book of Names follows a typed transcription. No manuscript was read. Paragraph breaks are the editor's, not necessarily the Báb's verses.
- **The order of the modes was known before the test.** Test 1 is a test of the letters only, and test 3 of the rhyme of a section already seen to be verses. For anyone who knows the genre, the verses' ن is close to certain in advance. Positions 2 and 3, prayers in ك and homilies in ه, are the informative part.
- **Fewer than half the units in the letter tests.** Only 56 of 112 units have four sections with three or more paragraphs each, and 24 have four or more in each section. Short sections are common from Váḥid 8 onwards. The excluded units were not looked at for their endings.
- **The same author and period.** Both works are the Báb's Arabic from his later years. The test says nothing about Bahá’u’lláh's writings, whose modes are not marked in this way.

## What to check next

1. Before reading last letters in any passage of the Báb, name its mode and compare with this table and the Five Modes table.
2. The same measure in Bahá’u’lláh's prayers and verses, where the mode would have to be judged from openings, fixed before endings are counted. Done in [baha-modes-rhyme](../baha-modes-rhyme/README.md): his prayers end in ك and his tablets in ن, as the Báb's modes do.
3. The 64 units left out, with the photographs of a manuscript of the Book of Names, to place their missing section markers.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 measure.py COLLECTION --structure   # segmentation only, no endings
python3 measure.py COLLECTION
```
