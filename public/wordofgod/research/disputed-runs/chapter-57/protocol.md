# Protocol: the two places in chapter 57

Written on 15 December 2026, before any photograph of written page 114 was opened.

## Why

The [study of disputed runs](../README.md) could not find two of its places, Qur’án 16:51 (D44) and 4:34 (D33), both in verse 38 of chapter 57. Both readers were sent to written page 112 (image 116), which the page lookup took from the second typed text. That page holds the start of the chapter, with «وكذلك مكنا ليوسف». The typed transcription of INBA 3 itself carries the page heading «ص ١١٤» about ten lines before the passage, and the passage stands on its seventh and eighth lines. In the second text (BB00002 ¶1279) this verse is replaced by a different one, «صراط الله العزيز في السموات والارض … وهو الله كان عليا كبيرا», so the earlier alignment there was not a true match.

## Places

- **D44.** Typed: «يا أَهل الكتاب **لا تتّخذوا إِلهين إِثنين إِنّما** إِله واحد», Qur’án 16:51 «لا تتخذوا الهين اثنين انما هو اله واحد». Anchors before «معروفاً يا أَهل الكتاب», after «إِله واحد خالق السّموات», five words expected.
- **D33.** Typed: «خالق السّموات و الأَرض و هو **اللّه كان عليّاً كبيراً**», Qur’án 4:34 «ان الله كان عليا كبيرا». Anchors before «خالق السّموات الأَرض هو», after «كذلك قد مكنّا هذا», four words expected.
- **Page.** Written page 114, image 118 of the Afnan Library’s standard PDF of INBA 3. Page 113 (image 117) is added so that a reader who does not find the passage on 114 can look there.
- **Controls.** As in the parent study, one positive and one negative control are shuffled in with the same form: D35 (chapter 56, Qur’án 2:165, written page 111, where the ink lacks «الله») and D45 (chapter 84, Qur’án 4:105, written page 169, where the ink is as typed).

## Reading

- Two readers, Claude Opus 5.5 subagents with no access to this repository, the typed texts, the Qur’án file or each other. Each reads all four places.
- The images are cut into six overlapping crops per page (two columns by three bands) with [`crop_pages.sh`](../../forty-two-verses/crop_pages.sh), and this time the crop is checked by its pixel size before the readers start.
- The [instructions](../reader-instructions.md) of the parent study are used word for word, with the anchors as given above, except that the list says the images are crops of the page in two columns and three bands.

## What counts

As in the parent [protocol](../protocol.md) and its [`score.py`](../score.py): **as typed** if both transcriptions equal the typed run under the same folding; **departure** if both report the same difference and I confirm it on the image; otherwise **unresolved**. The departure is classed as *as the second text* only if the second text has the ink’s wording at that place; since the second text has another verse here, any departure is expected to be *other*.

## Decision rules fixed now

- **Sensitivity.** If the readers do not both report the missing «الله» at D35, or if both report a departure at D45, the reading is unreliable and neither place is counted.
- **Prediction.** From the parent study’s rate, 10 departures in 53 resolved disagreements, I expect both places to read as typed (probability about 0.66 that neither departs). A departure at D44 is somewhat more likely than at D33, since the typed text lacks the Qur’án’s «هو» after «انما», which is a sign that the scribe’s wording is already shown here.
- **Totals.** The parent study’s total becomes x of 55 resolved disagreements, with an exact 95% interval. The parent study’s published figures are kept and the new totals are added beside them.
- **The frozen rule.** If a place departs by exactly one substituted word, the changed-word rule of the earlier study is rerun with [`rerun.py`](../rerun.py) on the corrected text, as the parent protocol requires. Chapter 57 is odd-numbered and so one of the development chapters; the registered held-out result cannot change.

## Addendum: chapter 63

Written after the chapter-57 places were read and scored, and before any photograph of written page 125 was opened.

The parent study could not place its run in chapter 63 (Qur’án 4:33, D63 here) on a page. The typed transcription of INBA 3 has the page heading «ص ١٢٥» two lines before it: «… في أَبوابه عُلُوّاً كبيراً * و هو **اللّه كان عَلَي كلّ شيء شهيداً** * و إِذَا قُلْتَ للمشركين تعالوا». The second text (BB00002 ¶1444) has the same verses in another order, and its form of this one lacks «كان»: «و هو الله علي كلّ شيءٍ شهيداً», before «و هو الله كان عن العالمين غنيّاً». So this is a real disagreement, unlike the two in chapter 57.

- **Place.** Anchors before «أَبوابه عُلُوّاً كبيراً هو», after «إِذَا قُلْتَ للمشركين تعالوا», six words expected, written page 125 (image 129) with page 126 added in case the place runs over.
- **Readers and controls.** Two new readers, the same instructions, and the same two controls (D35 and D45) under new labels, shuffled in.
- **What counts and the prediction.** As above. I expect the ink to have the typed wording (probability about 0.8 from the parent rate). A departure that drops «كان» would agree with the second text.
- **Totals.** If this place resolves, the total becomes x of 56 resolved disagreements, with the two chapter-57 places noted as not real disagreements (see the README).
