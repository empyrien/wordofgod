# Protocol: does the typed INBA 3 restore the Qur’án where both typed texts agree?

Written on 15 December 2026, before the sample was drawn and before any photograph of a sampled place was opened.

## Question

The [changed-word reading](../changed-word-reading/README.md) found that the typed transcription of INBA 3 has the Qur’án’s wording at three places where the scribe wrote a changed word. All three were found where the typed text and a second text of the commentary (BB00002) disagree. Its Limits say that places where the two typed texts agree on the Qur’án’s wording were not checked. This study checks a random sample of them, to estimate how many changed words a search of the typed text cannot see.

## Population and sample

- **Population.** The 1,683 runs in [`concordance.csv`](../changed-word-reading/concordance.csv) where INBA 3 as typed repeats the Qur’án word for word (`different_words` = 0), restricted to those that [`second_text.py`](../changed-word-reading/second_text.py) classes as “same wording” in BB00002. The count is expected to be 1,604.
- **Sample.** 36 runs drawn without replacement with Python’s `random.Random(20261215)` from that list in file order. No run is replaced after it is drawn, except a run whose page cannot be identified, which is recorded and replaced by the next draw.
- **Page.** The BB00002 paragraph of each run is mapped to written pages with [`folios.csv`](../text-families/folios.csv). Where the paragraph crosses a page boundary, both pages are given. Images come from the standard Afnan Library PDF (the local copy of `inba_v003.pdf`), using `standard_pdf`.
- **Positive controls.** The three places where the photographs already showed the scribe’s changed word under a typed Qur’ánic wording: chapter 97 (Qur’án 9:5, *al-ḥurum* / “known”), chapter 97 (2:190, *Allāh* / “the Remembrance of God”) and chapter 110 (20:14, *Allāh* / *al-Ḥaqq*). They are shuffled in among the sample with the same seed and given to readers in the same form.

## Reading

- Two readers per place, language models without access to this repository, the typed texts, the Qur’án file or each other. Each place is presented by page image(s), the typed words just before the run and just after it (four words on each side, taken from INBA 3 as typed), and the number of words to expect. The run itself is not shown, and the reader is not told that the passage is Qur’ánic.
- Readers are told that this scribe often departs from familiar texts, that the task is to report the ink and not what the words “should” be, and to mark letters they cannot read.
- Readers return the words between the two anchors as written, a confidence, and a note on any uncertain letter.

## What counts

The readers’ transcriptions are compared with the Qur’án’s words under the spelling rules of the earlier study’s `text.py` (vowel marks, hamza forms, alif, final *tā’ marbūṭa* and the article are not counted).

- **Departure (hit).** Both readers give a word, or an added or missing word, that differs from the Qur’án at the same place in the same way, and I confirm it on the image.
- **Agreement (miss).** Both readers’ transcriptions equal the Qur’án under those rules.
- **Unresolved.** The readers differ, or one cannot read the place. Reported separately and counted both ways in a bound.

## Decision rules fixed now

- **Sensitivity.** If both readers report the changed word at fewer than two of the three controls, the audit is declared insensitive and no rate is reported as a bound.
- **Estimate.** Report hits out of resolved sample places with an exact 95% (Clopper–Pearson) interval, and the implied number among the 1,604 runs.
- **Prediction.** The earlier study found three restorations among sixteen places where the two typed texts disagree. Where they agree, a restoration needs the scribe of INBA 3 alone to depart from the Qur’án and the typist to restore it. I predict 0 or 1 hits in 36 (under 3%). Three or more would mean the typed census of changed words is materially incomplete, and the full set of agreeing runs should be read in the photographs before the changed-word rule is used again.
- **No new extraction.** Any departure found is listed with its place. It is not added to the 28 held-out words, and no reading of the departures as a sequence is attempted here.
