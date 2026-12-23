# Witness comparison without supplied answers

The [center plan](center-plan.md), [additional positions](ordinal-plan.md), [VII.10 check](variant-plan.md) and [extension](ucla-plan.md) were recorded before inspecting the relevant evidence. This stage tests whether words previously identified by the editor can be read **without telling another reader what to look for**. The editor has deliberately selected these windows knowing the disputed words. No new claim of a blind prediction is made. The photograph, and never a reader vote, is the evidence.

Five new sessions receive the [same directions](line-instructions.txt), different opaque [source windows](line-views.csv), no names or numerical suggestions, and only their own three images. No model instance sees two versions of the same line. Each version of the Persian Bayán appears with two unrelated samples. Window orientation remains original. We have not trained a recognizer. The model may recognize a published passage or complete it from familiarity. Report recognition and weak readings as given.

| Passage | What to check in the returned transcription | Packets |
|---|---|---|
| Persian Bayán VII.10 | Is there a visible دو before هزار? Is اسم on the line or inserted? Preserve all other variants. | G INBA 24, H INBA 96B, I UCLA, J INBA 62, K Ocean of Lights |
| Qayyúmu’l-Asmá’ | Every word from the expression with “center” through the name Muḥammad. Is the first intervening من visible? Does حرف have a plural? | G Princeton 41, H INBA 3, I Bayanic |
| Treatise on prophecy | Muḥammad, Aḥmad, mīm, center and alif. Respect honorifics, intervening words and uncertain strokes. | G INBA 40, H INBA 14, I Ocean of Lights |
| Kawthar | Alif, ordinal and preposition before “first word” after the nūn. | J INBA 53, K Bayanic |
| Tablet mentioning Muḥammad | Distinction of one mīm and the other, and center. Typeset readability comparison only. | J PI, vol. 73 |
| Commentary on letters | الملك, the comparison of the name Muḥammad with it, and the final quantity. | K INBA 69 |

Capture the returned lines and notes intact before mapping the answers, including an unreadable or mistaken one. No new attempt for a poor reading. Make exclusions for an unreadable window explicit. We will compare these with the first, unblinded observations in [the earlier notes](ucla-plan.md). This task is a reading check on known pages and does not produce a new literary passage. Nothing in it changes [the six-name judgments](pairs.csv). Each case tests a reading of one textual location. Reproductions of a copy are not additional manuscripts.

## Local recreation

[Pages and exact coordinates](pages.csv) include SHA-256 of each local public source. The two `embed` scans use the first JPEG stored in the PDF. A `render` page is drawn at the indicated scale in pixels per PDF point and `jpeg` uses the full-size photograph. Then take x, y, width, height from the top left and apply the stated integer enlargement. The script uses macOS sips, pypdf 6.21.4, pypdfium2 5.13.0 and Pillow 13.0.0. PNG file checksums depend on library versions. The script strips source metadata and colour profile chunks. No drawing, sharpening, thresholding or reconstruction. The file hosts may change content. Do not check third-party scans into this project.

```sh
python3 -B research/opus-pentacle/line-views.py .work/plates .work/local-witnesses
diff research/opus-pentacle/line-views.csv .work/local-witnesses/line-views.csv
```
