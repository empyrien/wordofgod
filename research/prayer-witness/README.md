# Nineteen letter prayers in INBA 1

**The photographed copy supports the sequence** بسم الله الامنع الاقدس, with spaces supplied. There are nineteen successive prayer openings with explicit letter names. The count survives uncertain ordinal headings. This checks [the inventory result](../order/README.md) against its cited source, so the two readings do not constitute independent manuscript witnesses.

The [Afnan Library volume](https://afnanlibrary.org/d/inba_v001/?page=70) has 82 PDF images. [BB00070](https://portlandiator.github.io/PI_browser/?id=BB00070&paragraph=1&lang=original) gives INBA01:129.05–147.08 and links to viewer page 131. Use [PDF images 70–79](https://www.datocms-assets.com/74307/1659038320-inba_v001.pdf#page=70) to find the passage. R and L mean the right and left text blocks as displayed, read in that order. These locators avoid assuming a constant offset or independently verified manuscript pagination.

## Reading map

The table locates the **letter**. Three openings cross a page boundary. The first identifier uses يوم and the rest use حرف. Letter names are normalized. Positions count physical units without sorting by the headings.

| PDF | Position | PI body ¶ | Name in order | Observation |
|---|---|---|---|---|
|70R|1|2|الباء|Second heading low on 70R|
|70L|2, 3|4, 6|السين، الميم|Second identifier at top, third heading near middle|
|71R, L|4, 5|8, 10|الألف، اللام|Fourth and fifth|
|72R, L|6, 7|12, 14|اللام، الهاء|Similar headings on facing pages|
|73R, L|8, 9|16, 18|الألف، اللام|Eighth and ninth|
|74R, L|10, 11|20, 22|الألف، الميم|Eleventh heading low on 74R|
|75R|12, 13|24, 26|النون، العين|Twelfth heading low on 74L|
|75L|14|28|الألف|Continues onto 76R|
|76R, L|15, 16|30, 32|اللام، الألف|Fifteenth opens هو الله|
|77R, L|17, 18|34, 36|القاف، الدال|Eighteenth heading on 77L|
|78R|19|38|السين|Followed by a different instruction on 78L|

## What the headings establish

* **70R, first line.** PI ¶1 reads اربعة عشر (fourteen). The compressed hand is compatible with that reading, with moderate confidence. Its scope is unclear. On 75L–76R the fourteenth prayer runs into the fifteenth in the same format. I see no closing formula or new collection heading there. The images establish neither why the numeral occurs nor whether the last five were added later.
* **72R and 72L.** Both headings appear to read السادس (sixth), with similar final strokes. PI ¶13 gives السابع (seventh) on the left. Treat the apparent repetition as probable, pending a second reader. The two bodies clearly distinguish lām and hāʾ.
* **74L and 77L.** PI ¶¶23 and 35 both give الثامن قبل عشر. The former looks closer to الثاني قبل عشر (compare الثاني on 70R), but the letters run together. Confidence in that distinction is limited. Retain PI's reading in the data. The nūn at the top of 75R and dāl on 77L are distinct whatever the ordinal.
* **78L–79R.** PI ¶39 directs that the following prayer be read after each day's prayer. The next line of text after the invocation includes حروف تسعة قبل عشر (¶40). This supports nineteen letters. The text tapers to a close on 79R at the end of ¶41. I did not find ¶¶42–43 in this continuous passage. They do not enter the count.
* **Later identification on [80L](https://www.datocms-assets.com/74307/1659038320-inba_v001.pdf#page=80).** The end of ¶42 occurs at the top of this page and ¶43 in lines 4–7, followed by the identification of the Prayer of Light. Compare [the separate text](https://oceanoflights.org/bab-inba-058-027-030-ar/) and [INBA 58, p. 30](https://www.datocms-assets.com/74307/1659042403-inba_v058.pdf#page=32). The wording varies. This supplies a witness for the later words, with no change to the nineteen items above. [Why this matters for the verb تفتح](https://github.com/empyrien/wordofgod/blob/a38c21cc186504f46407bd44cbf6218df1b779c7/research/when-four-hundred/records/bounty.md).

## Repeat the comparison

From the site root run Python 3.9 or later with the [pinned collection](../partial-inventory/snapshot.json).

```sh
python3 -B research/prayer-witness/check.py ../PI_browser/data/collection
```

The script checks manual readings against the first named marker in every matching PI paragraph and prints the preceding heading. It does no handwriting recognition. For visual review use the linked library PDF (SHA-256 `69fe57e6879d8921e9f97725e45763906b23e1cfd8fa8df9afff41f616b79ac2`) and render locally with `pdftoppm -f 70 -l 79 -scale-to 2200 -png inba_v001.pdf spread`. No scans are redistributed.
