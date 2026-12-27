# Three short changes of position

Seven groups in the [five-word comparison](moved-plan.md) need three explanations. One comes from a marginal correction, five from a passage in a different position and one from a recurring expression. None earned a new join under the [original test](data/moved-check.csv). The checks below followed inspection of the results.

## A note beside Hāshim’s name

On [INBA 23 p. 255, left, line 9](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=135), the main text names Muḥammad Hāshim and continues “remember your Lord.” Three short lines at the left supply [BH00453 ¶16, words 7–16](https://portlandiator.github.io/PI_browser/?id=BH00453&paragraph=16&lang=original), beginning لیقرّبه الذّکر and ending یا هاشم. The companion transcription places them first on the page. It marks the note and the place after Hāshim with the same numeral 2. Removing numerals for comparison obscured the link.

Putting the 43 normalized letters there reduces the full edit count from **151 to 65** and clears the flag on words 11–15. A second copy on [p. 118, right, lines 15–16](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=71) gives the longer wording in line. Its typed version skips the intervening words. The two occurrences of Hāshim could explain a skip.

## The unfinished pool

In [BH00594 ¶8](https://portlandiator.github.io/PI_browser/?id=BH00594&paragraph=8&lang=original), words 31–77 mention a house, an unfinished pool and the address to Jerusalem. In INBA 27 the end of ¶4 leads straight into ¶9 on [p. 498, right](https://www.datocms-assets.com/74307/1663714855-inba-v027.pdf#page=250). The pool occurs **after ¶13**, between two fresh topic openings on [p. 501, left, lines 5–9](https://www.datocms-assets.com/74307/1663714855-inba-v027.pdf#page=251). The next line introduces the engraver of ¶14. The wording varies. Reading the pool passage before ¶¶9–13 reduces local edits from 453 to 112.

The whole match was weak. The automatic interval runs 1,477 letters past the next opening, below the closing dated 27 Shawwāl 1304 on [p. 502, right](https://www.datocms-assets.com/74307/1663714855-inba-v027.pdf#page=252). Stopping at the new opening leaves all five flags. Separately, the last 3,365 letters from [¶14 word 16](https://portlandiator.github.io/PI_browser/?id=BH00594&paragraph=14&lang=original) agree within four edits with [BH00324 ¶10 word 27 onward](https://portlandiator.github.io/PI_browser/?id=BH00324&paragraph=10&lang=original). The prepared data already group these records together. We have not examined the catalogue’s other leads, British Library Or 15717 at .236 and .261. The source of the shared ending and the original position of the pool passage remain uncertain.

## Two letters sent

[BH00042 ¶44](https://portlandiator.github.io/PI_browser/?id=BH00042&paragraph=44&lang=original) reports a reply for Muḥammad Shafīʿ. Words 71–76, ارسال شد انشآءاللّه بآن فائز شوند, mean roughly “It was sent. God willing, they will receive it.” The sequence occurs seven times in typed INBA 31, once within the matched interval. There it concerns [Luṭf-ʿAlī Khān, ¶37](https://portlandiator.github.io/PI_browser/?id=BH00042&paragraph=37&lang=original), on [p. 61, right, lines 9–10](https://www.datocms-assets.com/74307/1659043611-inba_v031.pdf#page=34). After ارسال شد the inventory introduces the enclosed text of ¶¶38–40. The manuscript adds the wish and proceeds to ¶41. At the Shafīʿ notice across [pp. 62–63](https://www.datocms-assets.com/74307/1659043611-inba_v031.pdf#page=35), the manuscript omits و ارسال شد and retains the wish.

Printed [p. 370](https://bahai-library.com/bahailib/567.pdf#page=409) and [p. 372](https://bahai-library.com/bahailib/567.pdf#page=411) follow this pattern. The [separate copy for Luṭf-ʿAlī](../manuscript-units/catalogue-note.md) helps identify the enclosure. A shared dispatch formula cannot establish that a passage moved between recipients.

## Repeat the comparisons

Run [the script](moved_other.py) from this directory with the same prepared inputs as [moved_check.py](moved_check.py) and an existing output directory.

```sh
python3 -B moved_other.py "$RAW" "$PREP" data "$OUT"
```

The [table](data/moved-other.csv) gives zero-based, half-open letter ranges in reading order and inclusive paragraph.word references. The script checks the [saved displacements](data/moved-shifts.csv). Reading the ink and identifying the boundaries remain separate judgments.
