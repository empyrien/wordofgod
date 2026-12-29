# Protocol: what INBA 3 has where the two typed texts of the commentary disagree

Written on 15 December 2026, before the kit was built and before any photograph of an unread place was opened.

## Question

The [changed-word reading](../changed-word-reading/README.md) found 56 runs where INBA 3 as typed repeats the Qur’án word for word and the second typed text of the commentary (BB00002 in the Partial Inventory) does not (55 that differ and one whose surroundings were not found, [`second-text-runs.csv`](../changed-word-reading/second-text-runs.csv)). Fourteen of them were read in the photographs of INBA 3. At three the scribe wrote a changed word that the typed text replaces with the Qur’án’s, and at a fourth the scribe left out a word that the typist supplied. The other 42 have not been read. The [study of agreeing runs](../restored-runs/README.md) found no restoration in 36 sampled places and named these disagreements as the place to look first. This study reads all 42.

## Places

- **Population.** Every run of `second-text-runs.csv` except the fourteen already read: chapter 4 (22:17), 40 (14:9), 56 (2:165), 70 (9:31), 81 (2:104), 84 (4:105), 90 (6:108), 92 (22:5), 97 (9:5 and 2:190), 105 (4:94), 107 (5:3), 108 (41:37) and 110 (20:14). That leaves 42. No sampling: all are read.
- **Pages.** As in the study of agreeing runs, the BB00002 paragraph of each run is mapped to written pages with [`folios.csv`](../text-families/folios.csv). A run without a paragraph (the one whose surroundings were not found) takes the pages of the nearest run in the same chapter if there is one; otherwise it is recorded as not placed.
- **Controls.** Six of the fourteen places already read are added and shuffled in with the same form: the four where the ink departs from the typed text (chapter 56 on 2:165, chapter 97 on 9:5 and on 2:190, chapter 110 on 20:14) as positive controls, and two where the ink is as typed (chapter 84 on 4:105, chapter 107 on 5:3) as negative controls.

## Reading

- Two readers per place, Claude Opus 5.5 subagents with no access to this repository, the typed texts, the Qur’án file or each other. Four readers, each with about 24 places; every place goes to two of them.
- Each place gives the page images in three bands, up to four typed words before and after the run, and the number of words to expect. The run, the Qur’án, the second text and the role of the place are not shown. The instructions are those of the study of agreeing runs, word for word.

## What counts

Each transcription is compared with the typed run (which equals the Qur’án) and with the second text’s wording at that place, under the spelling rules of [`text.py`](../changed-word-reading/text.py) and the folding used by [`score.py`](../restored-runs/score.py) of the earlier study (vowel marks, hamza, alif, a leading conjunction, the article, dots, a final *tā’* or *yā’* and word division are not counted).

- **As typed.** Both readers’ transcriptions equal the typed run.
- **Departure (restoration).** Both readers report the same difference from the typed run, and I confirm it on the image. Each departure is also classed as *as the second text* or *other*.
- **Unresolved.** The readers differ, or one could not find the place.

## Decision rules fixed now

- **Sensitivity.** If both readers do not report the known departure at three or more of the four positive controls, or if both report a departure at either negative control, the reading is declared unreliable and no count is reported as a rate.
- **Prediction.** The fourteen places read before were mostly one-word differences; these 42 are mostly reworded runs, where the second text adds or reorders words. I predict between 1 and 6 departures among the 42. Zero would mean the typist’s restorations are concentrated in the one-word differences already read. Seven or more would mean the typed text cannot be used for any count of changed words without a full collation against the photographs.
- **Estimate.** Report departures out of resolved places with an exact 95% interval, and the total over all 56 disagreements with the fourteen read before.
- **The frozen rule.** The changed-word rule of the earlier study is run again on a copy of the typed text corrected at every confirmed departure, together with the six corrections the earlier study already applied. Any span that newly qualifies is listed with its half (development or held out). If a held-out span is added, the held-out adjacency score is recomputed with the earlier `score.py` as a sensitivity check only; the registered held-out result stays as it was.
- **No new extraction.** No reading of the departures as a sequence is attempted.
