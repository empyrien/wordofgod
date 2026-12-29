# Do Bahá’u’lláh’s prayers and tablets end in the letters of the Báb’s modes?

**Result.** Two of three planned tests hit, for both authors. In Bahá’u’lláh’s Arabic, a text that opens as a prayer to God most often ends its paragraphs in ك, and a text that opens otherwise, a tablet, most often in ن. The Báb’s Arabic, classified by the same rule as a control, does the same. Tablets do not rhyme more than prayers in either author. The usual last letter thus follows the kind of text in Bahá’u’lláh as in the Báb, and a run of last letters in one of his texts has to be compared with texts of the same kind. Nothing here concerns a hidden message.

| Test (α = .0167 each) | Bahá’u’lláh | The Báb (control) |
| --- | --- | --- |
| 1. Prayers end in ك more than tablets | **Hit.** 217 of 307 prayers (71%) against 190 of 3,083 tablets (6%), p = .00005 | **Hit.** 60 of 122 (49%) against 39 of 294 (13%), p = .00005 |
| 2. Tablets end in ن more than prayers | **Hit.** 1,521 of 3,083 tablets (49%) against 50 of 307 prayers (16%), p = .00005 | **Hit.** 162 of 294 (55%) against 26 of 122 (21%), p = .00005 |
| 3. Tablets rhyme more than prayers | **Miss.** Mean R .317 against .283, p = .095 | **Miss.** .307 against .338, p = .64 |

A text counts for a letter when that letter is its most common paragraph ending, or tied for most common. R is the share of adjacent paragraphs that end in the same letter. p is one-sided, from 20,000 permutations of the labels within groups of texts with a similar number of paragraphs. p = .00005 is the smallest value the permutations can give.

**Test 1 is mostly grammar.** A prayer speaks to God in the second person, and «ـك» (“thy”, “thee”) ends many of its sentences. The informative result is test 2: Bahá’u’lláh’s tablets, like the Báb’s verses, carry a rhyme letter of their own, mostly the plural ending «ـين» of words such as «العالمين», «الارضين» and «العارفين».

## Why this was asked

The [Book of Five Modes](../five-modes-rhyme/README.md) and the [Book of Names](../names-modes-rhyme/README.md) showed that in the Báb’s Arabic each mode has a usual last letter: verses ن, prayers ك, homilies ه. The second study named the same measure in Bahá’u’lláh’s prayers and verses as its next step. His texts are not divided into numbered modes, so the kind of text had to be judged from its opening, and fixed before endings were counted. Several earlier tests of this project read last letters of paragraphs in his texts as streams ([acrostics](../acrostics/README.md), [recipient-names](../recipient-names/README.md), [name-acrostics](../name-acrostics/README.md)). Their controls shuffled paragraphs within a text, which keeps its kind, so this result does not change them. It gives the baseline a new rule would need.

## What was done

- **Texts.** Every Arabic text of the pinned Partial Inventory collection that is not an extract: 6,082 by Bahá’u’lláh and 550 by the Báb, after duplicates. The Báb’s two works measured before, BB00003 and BB00005, are left out.
- **Kind from the opening.** Short headings such as «هو الله» or «الاقدس الاعظم» are dropped. A text is a **prayer** if it then opens «سبحانك», «فسبحانك», «الهي», «اللهم», «لك الحمد», «يا الهي», «يا رب», «يا من», «قل سبحانك» and the like. It is **praise** if it opens «الحمد لله», and a **tablet** otherwise. The exact list is in the [protocol](protocol.md). This gives 780 prayers, 134 praises and 5,168 tablets by Bahá’u’lláh, and 131, 90 and 329 by the Báb. Praise was described and not tested.
- **Measure.** As in the two earlier studies, the last letter of the last word of each paragraph, after the project’s normalization and with ة folded to ه. Paragraphs of one word or under 15 letters are dropped. A text needs 3 retained paragraphs for a usual letter and 4 for R. So the tests use only texts of several paragraphs: 3,390 of Bahá’u’lláh’s prayers and tablets for tests 1 and 2, 2,654 for test 3.
- **Order of work.** The protocol was written and hashed before any ending was computed ([`frozen.sha256`](frozen.sha256)). A first run that classified the texts without endings showed headings the rule did not drop and 67 openings «فسبحانك اللهم». An addendum, written before any ending was printed, added them. The [script](measure.py) runs in about a minute.
- **Check of the classification, after the run.** I read the first ten words of 15 randomly chosen prayers and 15 tablets of Bahá’u’lláh. All 30 were classed correctly: the prayers address God, the tablets speak in God’s voice or to a person.

## The baseline by kind

Usual last letters, ties shared, with the share of texts. Full figures in [`result.json`](result.json), every text in [`texts.csv`](texts.csv), and the 25 most common last words of each kind in [`words.csv`](words.csv).

| Author | Kind | Texts with a usual letter | Most common usual letters | Mean R |
| --- | --- | --- | --- | --- |
| Bahá’u’lláh | prayer | 307 | ك 52%, م 16%, ن 8% | .28 |
| Bahá’u’lláh | praise | 113 | ن 25%, م 19%, د 16% | .14 |
| Bahá’u’lláh | tablet | 3,083 | ن 38%, م 20%, ر 9% | .32 |
| The Báb | prayer | 122 | ك 40%, ا 28%, ن 13% | .34 |
| The Báb | praise | 89 | ن 50%, ه 15% | .24 |
| The Báb | tablet | 294 | ن 49%, ا 14%, ك 10%, ه 10% | .31 |

**Noticed afterwards.**

- **The second letter differs by author.** Bahá’u’lláh’s tablets and prayers often close on a divine epithet in ـيم or ـير, such as «الحكيم», «الكريم», «العظيم», «القيوم», «القدير» and «الخبير». So م is his second letter in both kinds. The Báb’s prayers close on accusative refrains in alif such as «قديرا», «عزيزا» and «عليما», as in the Book of Names. A reader of endings should compare an author with himself.
- **His prayers end on the same epithets as his tablets.** The most common last words of his prayers are «الحكيم» and «الكريم», the close of formulas such as «انك انت المقتدر العزيز الحكيم». The ك comes from many different words, such as «امرك» and «فضلك».
- **An editor’s end mark.** «انتهى» (“it ends”) closes 50 paragraphs in 28 of Bahá’u’lláh’s praise texts, and 39 elsewhere. It belongs to a copyist or compiler and not to the text. A rule that reads last letters should drop it.
- **Praise rhymes least.** Bahá’u’lláh’s texts that open «الحمد لله» have the lowest R of any kind, .14.

## Limits

- **Kind is judged for a whole text.** Many tablets contain a prayer, and many prayers contain verses. A text is counted under its opening only, which mixes kinds within texts. This makes the differences smaller, not larger.
- **The tests see only texts of several paragraphs.** 473 prayers and 2,085 tablets by Bahá’u’lláh have fewer than three retained paragraphs. Paragraph breaks are the typists’ and editors’, not necessarily the author’s.
- **One digital witness, no manuscript read.** The endings are those of the typed Partial Inventory texts.
- **Tablets are everything that is not a prayer or praise.** For the Báb this includes visitations, commentaries and letters, not only verses. That may be why tablets did not rhyme more than prayers in the control, while in the Book of Five Modes and the Book of Names the verses rhymed most.
- **Arabic only.** Persian and mixed texts, 5,414 by Bahá’u’lláh, were not measured.

## What to check next

1. Before reading last letters in any passage of Bahá’u’lláh, name its kind from its opening and compare with this table, with his own texts and not the Báb’s.
2. The same measure for his Persian texts, where address to God ends in «ـت» or «ـى» rather than «ـك». Done in [persian-modes-rhyme](../persian-modes-rhyme/README.md): in his Persian the last letter follows the language, د from the verb, more than the kind.
3. A measure at the level of the passage rather than the text, with the kind marked where a tablet turns to prayer.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 measure.py COLLECTION --structure   # classification only, no endings
python3 measure.py COLLECTION
```
