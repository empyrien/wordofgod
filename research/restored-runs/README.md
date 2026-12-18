# Does the typed INBA 3 restore the Qur’án where both typed texts agree?

The [changed-word reading](../changed-word-reading/README.md) found three places in the commentary on Joseph where the scribe of INBA 3 wrote a changed word and the typed transcription has the Qur’án’s. All three stood where the two typed texts of the commentary disagree. Its Limits left open the places where they agree. This study read a random sample of them in the photographs.

**Result: no hidden departures in 36 runs.** Two readers transcribed each run from the photographs without being shown it. All 36 read as the Qur’án. The same readers, given the three known places mixed in among them without a label, reported the scribe’s changed word at all three. Among the 1,604 runs where both typed texts agree, the share where the manuscript departs from the Qur’án is 0 of 36, with a 95% interval of 0 to 9.7%, or at most about 156 runs. The prediction (0 or 1) held. The census of changed words made from the typed text is not shown to be incomplete at these places, but this sample cannot exclude a rate of a few per cent.

## What was fixed in advance

The [protocol](protocol.md) was written before the sample was drawn and before any sampled page was opened. It fixes the population, the seed, the page lookup, the positive controls, what counts as a departure, the sensitivity rule and the prediction.

- **Population.** Of the 1,683 runs where INBA 3 as typed repeats the Qur’án word for word, the second text (BB00002) has the same wording at 1,604, as in the earlier study. 78 differ and one could not be placed.
- **Sample.** 36 runs drawn with seed 20261215 ([`sample.py`](sample.py), [`key.json`](key.json)). Every drawn run had a page in the [page concordance](../text-families/folios.csv), so none was replaced. Three of them cross a page boundary and were given with both pages.
- **Controls.** Chapter 97 (Qur’án 9:5 and 2:190) and chapter 110 (20:14), shuffled in with the same seed.

## Reading

Each of four readers had about twenty places. Each place was read by two of them, in opposite order. A reader was given page images cut into three bands, up to four typed words before and after the run, and the number of words to expect ([`kit.json`](kit.json), [instructions](reader-instructions.md)). Readers were not shown the run, not told it came from the Qur’án and not told that some places were controls. They were told that this scribe departs from familiar wording and to report the ink.

The readers were Claude Opus 5.5 subagents. [`score.py`](score.py) compares each transcription with the Qur’án under the spelling rules of the earlier study. Vowel marks, hamza, alif, a leading conjunction, the article, dots, a final *tā’* or *yā’*, and word division are not counted.

| Places | Number | Both readers: as the Qur’án | Both readers: the same departure | Readers differ |
| --- | --- | --- | --- | --- |
| Sampled runs | 36 | 36 | 0 | 0 |
| Positive controls | 3 | 0 | 3 | 0 |

At the controls both readers wrote «انا الحق لا اله الا انا» in chapter 110, «قاتلوا في سبيل ذكر الله» and «الاشهر المعلومات» in chapter 97. I confirmed all three on the images ([`confirmations.json`](confirmations.json)). The same verse, Qur’án 20:14, is also in the sample, in chapter 53 (written page 104), and there both readers and the ink have *Allāh*.

The two transcriptions of a sampled run differ in their raw spelling at 10 of 36 places, all in the final *yā’* of «على» or the hamza of «شيء», and agree once those are set aside. Their notes describe the ink: a correction written above the line in Qur’án 9:5 in chapter 101 (written page 208), a word added above the line end in chapters 48 and 67, verse marks, and «والملئكة» spelled with *yā’*. I looked at two sampled places chosen by seed (chapter 27 on written page 47 and chapter 53 on page 104) and the ink matches both readings. Every place with its readings is in [`results.csv`](results.csv), and the totals are in [`results.json`](results.json).

## Noticed afterwards

- The readers repeatedly said the ink has a conjunction *wa-* where the typed anchor words lack one, as in «وهو» for «هو». The typed file has the conjunction, written as a separate word («و هو»). The study’s word splitter in [`text.py`](../changed-word-reading/text.py) folds a detached conjunction into the next word for matching, and `sample.py` took the anchor words from the folded list. So the anchors the readers saw dropped those conjunctions. This is my error and not the typist’s. All 39 places were found anyway, and conjunctions do not count in the comparison.
- Three places end or begin a chapter (chapters 24 and 67 end with the run, chapter 12 begins with it), so one anchor was empty, as the instructions allowed. All three were found.

## Limits

- 36 runs give a wide interval. A rate of 3%, about 50 runs, would give no hit in a sample of 36 about a third of the time. Telling 1% from 3% would need a few hundred places.
- The readers were language models of one family. They found all three controls, but the controls are known changed words in chapter 97 and 110, and a subtler departure, such as one letter of a verb form, might be missed more often. A person who reads Arabic manuscripts has not checked these readings.
- The sample is of runs of four or more equal words, the unit of the changed-word rule. A restored word inside looser paraphrase is outside it, as before.
- Only the standard Afnan Library scan of INBA 3 was read. The question concerns that manuscript and its transcription, not other copies.

## What this changes

The changed-word reading can keep using the typed census with the corrections it already lists. The disagreements between the two typed texts are where the typist’s restorations were found, and they remain the place to look first. The [frontier on Qur’ánic allusions](../frontiers.md) is updated.

## Rerun

Python 3.9 or later, no packages. `inba3.txt` is the typed transcription named in the [changed-word reading](../changed-word-reading/README.md) (SHA-256 `7d3ac420…`), and `COLLECTION` is the pinned Partial Inventory folder. Images were rendered from the Afnan Library’s standard PDF of INBA 3 with [`render.swift`](../forty-two-verses/render.swift) at scale 14. The text band is 0.08–0.64 of the width on odd images and 0.44–0.88 on even ones, in three bands at 0.03–0.38, 0.33–0.66 and 0.61–0.95 of the height.

```sh
python3 sample.py inba3.txt COLLECTION ../partial-inventory .
python3 score.py key.json readings.json confirmations.json results.csv results.json
```
