# The fourth verb in the Berlin copy

**The extra alif is visible.** At the right edge of the second line of [Berlin 3655, f. 154r](https://content.staatsbibliothek-berlin.de/dc/1737970457-0311/full/full/0/default.jpg), the first word has a second upright before the suffix **هم**. The first readings in all eight sessions were **واحياهم**. No reader was offered a choice of spellings. The [index at BB00506 ¶118](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=118&lang=original) has **و احیهم**. This suggests a variation between the index and this copy that deserves inspection by a manuscript specialist.

[Forecast before inspecting the page](before-pronoun-plan.md) · [images and controls specified before dispatch](ascenders-plan.md) · [all first answers](trial/ascenders) · [scores](trial/ascender-readings.json)

## What to look for

Read the Arabic across the first two lines. The first line ends with a tightly written upward turn. The second starts at the right margin. The words are separated here for comparison, with normalized letter forms.

| Source | Create | Sustain | Give death | Give life | Raise |
|---|---|---|---|---|---|
| PI, BB00506 ¶118 | خلقهم | و رزقهم | و اماتهم | و احيهم | و ابعثهم |
| Berlin, lines 1–2, working reading | خلقهم | ورزقهم | واماتهم | واحياهم | وابعثهم |
| [PI, BB00003 ¶979](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=979&lang=original) | خلقهم | و رزقهم | و اماتهم | و احياهم | و ابعثهم |
| [Bahá’u’lláh, INBA 38 p. 213](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=215) | خلقهم | و رزقهم | و اماتهم | و احياهم | ثم بعثهم |

For the disputed position, spell out the letters of the word without the first conjunction.

| PI | ا | ح | ي | · | ه | م |
|---|---|---|---|---|---|---|
| Copy | ا | ح | ي | **ا** | ه | م |

The mark **below** the base line near the yāʾ is a different issue. All four narrow readings were of medium confidence. They noted that the dots could be read differently, including as bāʾ. Each still transcribed the alif before **هم**. With two lines in view three were high and one medium confidence. All four broad readings also supplied the first three actions in order. All eight readings of the separately presented fifth word included its own initial alif. The Bahá’u’lláh comparison instead has **ثم بعثهم**. This last word should not be silently made identical to the other readings.

## What the controls prevent us from claiming

One scan, one hand and one model. Eight contexts are not eight manuscript witnesses. With a minimum of three exact primary readings at each width the disputed word clears the numerical requirement, but the full set of checking words **does not**. I do not certify the entire spelling on this test alone.

| Berlin detail | Exact in isolation | Exact with context | What was read |
|---|---:|---:|---|
| Fourth action, line 2 | 4/4 | 4/4 | احياهم |
| Third action, line 1 | 0/4 | 4/4 | اماتهم emerged only with the words before it |
| Fifth action, line 2 | 4/4 | 4/4 | ابعثهم |
| [¶107, f. 152v, line 2](https://content.staatsbibliothek-berlin.de/dc/1737970457-0308/full/full/0/default.jpg) | 0/4 | 0/4 | All gave ديناهم. The forecast دنياهم was an alternative in five replies. Both forms include an alif. |
| ¶119, f. 154r, line 4 | 0/4 | 0/4 | All read الذينهم with a nūn where the index has الذيهم. Neither has the disputed alif. |
| ¶121, f. 154r, line 15 | 4/4 | 4/4 | عليهم without an extra alif |

The expected absence of an intervening alif was readable in a control of the opposite type, **عليهم**, and the positive control displayed an alif but failed as an exact word. The extra nūn elsewhere is a separate observation. I cannot tell from these images alone whether differences are due to the index, the copyist, the exemplar, or the difficulty of reading. In particular the occurrence count in [the fixed search](trial/acts1/first.json) is unchanged. An additional Báb family cannot fill the missing second Bahá’u’lláh family in that test.

## Comparison details outside this document

The remaining 48 judgments concern other witnesses. [Locations and expected readings](ascenders-plan.md) were chosen after my own inspection. This measures how readily a reading can be reproduced, not a blind forecast of unseen text.

| Word or phrase | Exact in isolation | Exact with context |
|---|---:|---:|
| INBA 7, فم مشیت | 1/4 | 4/4 |
| INBA 18, فم مشیت | 1/4 | 4/4 |
| INBA 73, غافلند | 4/4 | 4/4 |
| INBA 51, رضیعند | 2/4 | 4/4 |
| INBA 35, رضیعند | 0/4 | 4/4 |
| Kitáb-i-Badí‘, printed 102, بأعلى | 4/4 | 4/4 |

Both continuations in the [address comparison](addresses.md) can be read in context. In the [quotation study](sun-plan.md) the printed word has an initial bāʾ. The forecast before inspecting the image for that edition was **يا علي**, which missed. Supplying context helped many readers but also permits expectation to influence them.

## Reproduce

[ascenders.py](ascenders.py) with [near_bits.py](near_bits.py) uses the listed source pages and the boxes and hashes in [the manifest](trial/ascenders/sheet.json). It makes a new image directory and a new manifest. Only the manifest is included. Each of 48 isolated Claude Code Opus 5.6 readers, maximum effort requested, received two details from unrelated documents, with a different session for each view. All 96 assigned image reads were checked against prompt, file path and SHA-256. No other reader tools were used. Score with `python3 -B ascender_scores.py trial/ascenders NEW.json`. The detector uses only the primary transcription, normalized forms and one optional leading wāw. Alternatives and the full sequence of words remain available for inspection.
