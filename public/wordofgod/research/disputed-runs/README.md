# What INBA 3 has where the two typed texts of the commentary disagree

The [changed-word reading](../changed-word-reading/README.md) found 56 Qur’ánic runs where INBA 3 as typed repeats the Qur’án word for word and the second typed text of the commentary on Joseph (BB00002) does not. Fourteen were read in the photographs of INBA 3 then, and at four of them the typist had restored the Qur’án’s wording where the scribe wrote something else. The [study of agreeing runs](../restored-runs/README.md) found no such restoration in 36 places where the two typed texts agree, and named these disagreements as the place to look. This study reads the other 42.

**Result: the typist restored the Qur’án at six more places, and every one agrees with the second text.** Of 41 places that could be found on a page, both readers and my own check of the image show the scribe departing from the Qur’án at 6. At 26 both readers have the typed wording, and at 7 more they have it once a lone verse mark is set aside. Two places in chapter 57 were not found, and one place could not be put on a page. The prediction fixed in advance (1 to 6) held, at its upper edge. With the fourteen read before, the typed text hides the scribe’s wording at 10 of 53 resolved disagreements (19%, 95% interval 9–32%), against 0 of 36 where the two typed texts agree. The frozen changed-word rule finds no new span in the corrected text, so its registered result is unchanged.

## What was fixed in advance

The [protocol](protocol.md) was written before the kit was built and before any photograph of an unread place was opened. It fixes the places (all 42, no sampling), six controls, what counts as a departure, a reliability rule, the prediction, and a rerun of the frozen rule on a corrected text.

- **Places.** [`sample.py`](sample.py) takes the 56 runs of [`second-text-runs.csv`](../changed-word-reading/second-text-runs.csv) by the collation of the earlier study, leaves out the 14 read before, and maps each to written pages with the [page concordance](../text-families/folios.csv). The one run whose surroundings the collation could not find (chapter 57, Qur’án 4:34) took the pages of the nearest run in its chapter, as the protocol allowed. One run (chapter 63, Qur’án 4:33) has no matching paragraph in the second text and no other run in its chapter, so it was not placed. That leaves 41 ([`key.json`](key.json)).
- **Controls.** Four places where the earlier check had found the scribe’s departure (chapter 56 on 2:165, chapter 97 on 9:5 and 2:190, chapter 110 on 20:14) and two where the ink is as typed (chapter 84 on 4:105, chapter 107 on 5:3) were shuffled in without a label.
- **A first draft of the place list** counted 78 differing runs, because it took every run the collation marks as different, including 23 that differ only in spelling or an ending, and it let a second run of a controlled verse in as a control. Both were corrected before any image was opened, by restricting the list to the rows of `second-text-runs.csv` and dropping runs of the same verse that the second text repeats.

## Reading

Four readers had 23 or 24 places each, and every place was read by two of them, in opposite order. Each was given the page images, up to four typed words on each side and the number of words to expect ([`kit.json`](kit.json)). They were not shown the run, the Qur’án, the second text or which places were controls. The [instructions](reader-instructions.md) are those of the study of agreeing runs, word for word. The readers were Claude Opus 5.5 subagents.

The images were meant to be cut into three horizontal bands, as in the earlier study. Because of a shell quoting error the crop was not applied, and each reader was given the whole page three times, at the same scale (14) from the Afnan Library’s standard PDF of INBA 3. The page is legible at that size, as my own checks below show, but this is a departure from the protocol and may explain the three places that a reader did not find.

[`score.py`](score.py) compares each transcription with the typed run under the spelling rules of the earlier studies (vowel marks, hamza, alif, a leading conjunction, the article, dots, a final *tā’* or *yā’* and word division are not counted).

| Places | Number | As typed | Both readers: the same departure, confirmed on the image | Readers differ | Not found by a reader |
| --- | --- | --- | --- | --- | --- |
| Unread runs | 41 | 26 | 6 | 7 | 2 |
| Positive controls | 4 | 0 | 4 | 0 | 0 |
| Negative controls | 2 | 1 | 0 | 0 | 1 |

All four positive controls were reported by both readers, and neither negative control drew a departure, so the reading meets the reliability rule fixed in advance. The control departures had already been confirmed on the image by the [earlier check](../changed-word-reading/manuscript-check/results.csv), and I did not look at them again.

## The six departures

I looked at each on the image ([`confirmations.json`](confirmations.json)). At all six the ink has what the second text has.

| Chapter, typed verse | Qur’án | INBA 3 as typed | INBA 3 in the photographs | Written page |
| --- | --- | --- | --- | --- |
| 7, 2 | 12:6 | إنّ ربّك **عليم حكيم** | ان ربك **حكيم عليم** | 13 |
| 8, 18 | 20:98 | فسبحان **الله** الذي لا إله إلا هو | فسبحان الذي لا اله الا هو | 15 |
| 9, 23 | 6:108 | الذين يدعون **من دون** الله | الذين يدعون **من** الله | 16 (PDF image 242, a leaf out of order in the scan that bears «٢٣٨» at its head) |
| 61, 25 | 2:231 | ولكن الله بكلّ شيء عليماً | ولكن الله **كان** بكل شيء عليما | 121 |
| 64, 10 | 4:126 | وإنّ الله بكلّ شيء محيطاً | وان الله **كان** بكل شيء محيطا | 127 |
| 76, 5 | 20:14 | **إنّني** أنا الله لا إله إلا أنا فاعبدني | **اني** انا الله لا اله الا انا فاعبدني | 153 |

None of these is a changed noun or verb of the kind the changed-word rule looks for. Two add «كان», as the commentary does throughout in its refrain «وهو الله كان…». One reverses a pair of divine names. One drops «الله» after «سبحان». One drops «دون», which reverses the sense: those who call *on* God rather than *besides* God. One has the shorter form *innī* for *innanī*. In every case the typed text has the familiar verse and the scribe does not.

## The frozen rule on the corrected text

[`rerun.py`](rerun.py) imports the earlier study’s `align.py` and `extract.py` unchanged and runs them on a copy of the typed text corrected at the six earlier places and at these six ([`rerun.json`](rerun.json)). As typed, 55 spans qualify. With the earlier six corrections, 56, as the earlier study reported (the extra one is «المعلومات» in chapter 97). With all twelve, still 56: no span is added and none is lost. The new departures are insertions, omissions, a reversal and one change of form inside a word that the rule sets aside, so none is a single substituted word in a gapless run. The 28 held-out words and their score stand as registered.

## Not resolved

- **Lone verse marks.** At seven places one reader wrote a «ه» or «و» standing alone at the edge of the place and the other did not. The «ه» is the scribe’s small circle that ends a verse, which the earlier study also met. Set aside, all seven read as typed. This rule was made after the readings were seen; the protocol’s count treats the seven as unresolved, and the 6 of 32 interval above uses it. Counted as read, the share is 6 of 39 (95% interval 6–31%).
- **Chapter 57.** Neither reader found Qur’án 16:51 or 4:34 in chapter 57 on written page 112. The second text and INBA 3 differ widely in this chapter (86% of words matched), and the page lookup for 4:34 was borrowed from a neighbouring run, so the page may be wrong. *Since read:* both stand on written page 114 and are as typed, and neither is a real disagreement ([follow-up](chapter-57/README.md)).
- **Chapter 63, Qur’án 4:33.** Not placed on a page. *Since read:* it stands on written page 125 and is as typed ([follow-up](chapter-57/README.md)).
- **The negative control in chapter 107** was not found by one reader. The other read it as typed, as the earlier check had.

## Noticed afterwards

- The comparison with the agreeing runs was not fixed in advance. Ten departures in 53 resolved disagreements against none in 36 agreements gives a one-sided Fisher p of .004. The two typed texts agreeing is good evidence that the typed wording is the scribe’s; their disagreeing is a strong signal that it may not be.
- At 33 of the 39 resolved places the second text differs from the ink of INBA 3, so it is not a copy of this manuscript; where the two typed texts disagree, INBA 3’s typist and the second text’s source are both candidates for the change. At the six places above the source of the second text and the scribe of INBA 3 agree against the typed text.

## Limits

- The readers were language models of one family, and I am the only check on the six departures. A person who reads Arabic manuscripts has not seen them.
- Each reader saw whole pages rather than the bands the protocol named.
- The places are runs of four or more equal words, the unit of the changed-word rule. Restorations inside looser paraphrase are outside them.
- Only the standard Afnan Library scan of INBA 3 was read.

## What this changes

All 56 disagreements between the two typed texts at Qur’ánic runs are now read, except three. Those three have [since been read](chapter-57/README.md): all are as typed, two of them were not real disagreements, and the total is 10 of 54 resolved disagreements. The typist restored the Qur’án at ten. Any count of the scribe’s departures from the Qur’án made on the typed text of INBA 3 will miss about one in five of the places where the second text disagrees, and very few where it agrees. For the changed-word rule this makes no difference, because none of the six new places is a single substituted word. A future rule that also counts added, dropped or reordered words should be run on the corrected text in [`rerun.py`](rerun.py), not on the transcription as typed. The [frontier on Qur’ánic allusions](../frontiers.md) is updated.

## Rerun

Python 3.9 or later, no packages. `inba3.txt` and `quran.json` are the files named in the [changed-word reading](../changed-word-reading/README.md), and `COLLECTION` is the pinned Partial Inventory folder. Images were rendered from the Afnan Library’s standard PDF of INBA 3 with [`render.swift`](../forty-two-verses/render.swift) at scale 14, whole page.

```sh
python3 sample.py inba3.txt COLLECTION ../partial-inventory .
python3 score.py key.json readings.json confirmations.json results.csv results.json
python3 rerun.py inba3.txt quran.json results.csv rerun.json
```

[`results.csv`](results.csv) has every place with both readings, the verdicts and my notes; [`results.json`](results.json) has the totals.
