# The three disputed runs that were not found

The [study of disputed runs](../README.md) read in the photographs of INBA 3 the Qur’ánic runs where the two typed texts of the commentary on Joseph disagree. Three of its places stayed open. Neither reader found Qur’án 16:51 and 4:34 in chapter 57, and the run on Qur’án 4:33 in chapter 63 could not be put on a page. This follow-up finds all three and reads them.

**Result: all three are as typed.** The scribe of INBA 3 wrote the Qur’án’s wording at each, as the typed text has it. Both chapter-57 places stand on written page 114, two pages after the page the readers were given. The chapter-63 place stands on written page 125. The predictions fixed in advance held. The total of the parent study becomes 10 departures in 56 resolved places (18%, 95% interval 9–30%).

Noticed afterwards, the two chapter-57 places were never real disagreements. The second typed text has the same verse with both runs, in BB00002 ¶1300. The earlier collation matched it instead to ¶1279, the opening of chapter 57, which ends in the same words «وهو الله كان عليّاً كبيراً». Leaving them out, the typed text hides the scribe’s wording at 10 of 54 resolved disagreements (19%, 95% interval 9–31%), against 0 of 36 places where the two typed texts agree.

## What was fixed in advance

The [protocol](protocol.md) was written before written page 114 was opened. It names the page from the typed transcription’s own page heading, «ص ١١٤», adds page 113 in case, and keeps the parent study’s rules: two blind readers, the same [instructions](reader-instructions.md), the same folding of spellings, and a departure counted only where both readers report it and I confirm it on the image. One positive control (chapter 56 on Qur’án 2:165, where the ink lacks «الله») and one negative control (chapter 84 on 4:105) were shuffled in.

Chapter 63 was added in an addendum to the [protocol](protocol.md) after the chapter-57 places had been scored, and before page 125 was opened. Its page also came from the typed page heading, «ص ١٢٥». Two new readers read it with the same two controls under new labels.

The pages were cut into six crops each, two columns by three bands, with [`crop_pages.sh`](../../forty-two-verses/crop_pages.sh), and the crop was checked on a page I had seen before. The parent study had given its readers whole pages because of a crop error.

## Readings

| Place | Chapter, Qur’án | Page | Typed | Reader 1 | Reader 2 | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| D44 | 57, 16:51 | 114, line 7 | لا تتّخذوا إِلهين إِثنين إِنّما | لا تتخذوا الهين اثنين انما | لا تتخذوا الهين اثنين انما | as typed |
| D33 | 57, 4:34 | 114, line 8 | اللّه كان عليّاً كبيراً | الله كان عليا كبيرا | الله كان عليا كبيرا | as typed |
| D63 | 63, 4:33 | 125 | اللّه كان عَلَي كلّ شيء شهيداً | الله كان على كل شيء شهيداً | الله كان على كل شي شهيدا و | as typed |
| D35 (control) | 56, 2:165 | 111 | مِنَ النَّاسِ مَنْ يتّخذ مِن دون الله أَنداداً | ومن الناس من يتخذ من دون اندادا | (four readers, all without «الله») | departs, as known |
| D45 (control) | 84, 4:105 | 169 | أَنزلنا إِليك الكتاب بالحقّ | انزلنا اليك الكتاب بالحق | (two read «نزلنا») | as typed |

[`readings.json`](readings.json) has every answer as the readers gave it, [`results.csv`](results.csv) the comparison, and [`confirmations.json`](confirmations.json) my own reading of the image. On page 114 the ink has «يا اهل الكتاب لا تتخذوا الهين اثنين انما اله» at the end of line 7 and «واحد خالق السموات والارض وهو الله كان عليا كبيرا ه وكذلك قد مكنا هذا يوسف» on line 8. Like the typed text, it has no «هو» after «انما», where the Qur’án and the second text have one. That difference stands just outside the run and so is not counted. On page 125 a line ends «في ابوابه علوا كبيرا ه وهو الله» and the next opens «كان على كل شئ شهيدا ه واذا قلت للمشركين».

Both controls behaved in both rounds. All four readers left «الله» out at chapter 56. At chapter 84 both readers of the second round read «قد نزلنا» where the typed text and the Qur’án have «أنزلنا». On the image the words run together, with an alif after the unjoined *dāl*, so they can be read either way. The parent study’s folding does not count a leading alif, so the control stays as typed. A count that did would have to settle this place first.

## Noticed afterwards

- **The second text has the chapter-57 verse.** BB00002 ¶1300 reads «يا اهل الكتاب لا تتّخذوا الهين اثنين انّما هو الله واحد خالق السّموات و الارض و هوالله كان علياً كبيراً». The collation of the [changed-word reading](../../changed-word-reading/README.md) took ¶1279 for this verse. That paragraph is the chapter’s opening, «حمرا صراط الله العزيز في السموات والارض … و هوالله كان عليّاً كبيراً», which INBA 3 also has as the chapter’s second verse. The page lookup then sent the readers to the chapter’s first page. So two of the 56 places listed as disagreements were alignment errors. The 1,604 runs where the two texts agree may include a few more places like these, which were scored as disagreements by mistake. This does not change the [restored-runs](../../restored-runs/README.md) sample, which was drawn from the agreements.
- **Chapter 63 is a real difference of order.** The second text (¶1444) has this verse earlier and without «كان», «و هو الله علي كلّ شيءٍ شهيداً», and then «و هو الله كان عن العالمين غنيّاً». The ink of INBA 3 has the order of its typed text. Here the two witnesses differ, and the typist did not.
- With all places read, the comparison with the agreeing runs is 10 of 54 against 0 of 36, one-sided Fisher p = .004. That comparison was not fixed in advance in either study.

## Limits

- The readers were language models of one family (Claude Opus 5.5), and I am the only other check. A person who reads Arabic manuscripts has not seen these pages.
- Only the Afnan Library’s standard scan of INBA 3 was read.
- The chapter-63 reading was planned after the chapter-57 result was known. Its page, anchors and prediction were written down before the page was opened.

## What this changes

All 56 Qur’ánic runs where the two typed texts were listed as disagreeing are now read in the photographs. Two were not real disagreements. Of the other 54, the typist restored the Qur’án at 10, and 7 are open only by a lone verse mark. The parent study’s advice stands: a count of the scribe’s departures from the Qur’án should use the [corrected text](../rerun.py). None of the three places here is a single changed word, so the frozen changed-word rule and its registered result are unchanged. Chapter 57 is a development chapter in any case.

## Rerun

Python 3.9 or later, no packages. The page crops were made from the Afnan Library’s standard PDF of INBA 3 with [`render.swift`](../../forty-two-verses/render.swift) and [`crop_pages.sh`](../../forty-two-verses/crop_pages.sh), for written pages 111, 113, 114, 125, 126 and 169. The kits ([`kit-A.json`](kit-A.json), [`kit-B.json`](kit-B.json), [`kit-C.json`](kit-C.json), [`kit-D.json`](kit-D.json)) list what each reader was given. [`key.json`](key.json) holds the places with the corrected pages.

```sh
sh crop_pages.sh 111 113 114 125 126 169
python3 score.py key.json readings.json confirmations.json results.csv results.json
```
