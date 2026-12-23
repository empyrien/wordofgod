# What follows وابعثه?

See [the prior copy forecast](actions-copies-plan.md) and [the first passage](https://portlandiator.github.io/PI_browser/?id=BB00003&lang=original&paragraph=152) in the *Book of Names*. Creation, sustenance, death and life each have the same construction, an action, a quality introduced by ب, a second form of that quality and **من عنده**. The index then gives **و ابعثه بمنه منا منه علیه**. The words after the final pronoun are especially hard for me to separate on the first of three images. The upright near the end, the dot under the baseline and the superscript may or may not be the expected reading. I have viewed all these details, including the readings of the preceding paragraph, and have seen the written index before posing this question. The aim is to check what another reader can distinguish. No rescoring of earlier forecasts.

| Code | Image and position |
|---|---|
| B1 | [Princeton 30, image 24](https://iiif-cloud.princeton.edu/iiif/2/85%2Fd6%2F7c%2F85d67cfe170041c8b44ee5a6396bcd6d%2Fintermediate_file/full/full/0/default.jpg), left, lines 8–11 |
| B2 | [Bayanic A, image 45](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA045.jpg), left, lines 3–6 |
| B3 | [Bayanic F, image 61](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-061.jpg), lines 8–10 |
| A1 | Princeton 30, same opening, right, last line |
| A2 | Bayanic A, same opening, right, line 3 |
| A3 | [Bayanic F, image 60](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-060.jpg), last line |

Use 24 isolated Opus 5.6 readers as in the [previous exercise](ordinals-plan.md). Each sees a detail from one copy and a comparison from a **different** copy, without the naming, purpose, expected readings or surrounding documents. Four narrower and four wider views per site. All have the same two transcription requests. Only the first answers count. The comparisons are the three forms of **الا ذات جوهرة** in ¶151, which look clear to me. This is an easier comparison, in a different passage. It is no substitute for a human reading of each line.

Record consecutive **ابعثه بمنه** in both widths. Separately record ابعثه without requiring the next word, بعثه with no alif, and the longer **ابعثه بمنه منا منه عليه** only for the wide views. Keep the full line for any contrary reading or division into words. For scoring normalize like the [previous test](ordinal_scores.py), fold ة to ه, attach a separate conjunction to the next word, allow one initial و, otherwise keep spaces and letters. Require at least three exact two-word answers at each width for each of the three witnesses, plus three exact three-word answers per width for each comparison, to call the two words independently legible on all three. A longer reading on one copy requires three of that copy's four wider views and the same two-word and control conditions there. Missing or unusable responses count against these minima. Agreement concerns legibility in this model alone. Neither filiation nor an emendation follows from it.

Recreate the views from the four public sources, verifying the image and view digests against [the manifest](trial/quality/sheet.json). Dependencies and coordinate conventions as in [ordinals.py](ordinals.py).

```sh
python3 -B quality.py PLATES NEW_ROOT NEW_MANIFEST.json
python3 -B quality_scores.py trial/quality NEW.json
```
