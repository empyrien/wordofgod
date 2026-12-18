# A clue to grouping Tablets

[Overview](README.md) · [Book plan](volumes-plan.md) · [Manuscript plan](archive-plan.md) · [Positions](placement-plan.md) · [Repeated openings](opening-plan.md) · [Parallel sources](opening-audit-plan.md)

Eight consecutive works in the combined edition of *Áthár-i-Qalam-i-A‘lá* (AQA) share a six-word invocation.

<div dir="rtl" lang="ar">بسم ربّنا الأقدس الأعظم العليّ الأبهى</div>

The four names after “In the name of our Lord” recur in the same order. The bodies include both Arabic and Persian. See the [contents](https://bahai-library.com/bahailib/567.pdf#page=22) and each opening in the text, [241](https://bahai-library.com/bahailib/567.pdf#page=452), [242](https://bahai-library.com/bahailib/567.pdf#page=453), [243](https://bahai-library.com/bahailib/567.pdf#page=463), [244](https://bahai-library.com/bahailib/567.pdf#page=499), [245](https://bahai-library.com/bahailib/567.pdf#page=503), [246](https://bahai-library.com/bahailib/567.pdf#page=523), [247](https://bahai-library.com/bahailib/567.pdf#page=524) and [248](https://bahai-library.com/bahailib/567.pdf#page=537). [No. 249](https://bahai-library.com/bahailib/567.pdf#page=538) retains the opening two words and changes the names.

These words identify a family of openings. All 40,320 ways of putting the eight works in a line preserve the same opening sequence. Even reversing the first two names inside one heading leaves the sum unchanged. What else might specify a direction?

## Are actual neighbors unusually similar?

For each of 4,249 items we recorded the distinct [191 candidate names](../order-clues/bridge-titles.txt) present anywhere, allowing a prefixed و. Repeated occurrences contribute once. Similarity is twice the number shared divided by the two list sizes combined. This gives 0 for no overlap and 1 for identical sets. A second score also lets a name match a different one of equal abjad value, with each used at most once.

We kept each book separate and left holes for exclusions. We shuffled within book, broad language, length band and number-of-titles band, using powers of two for the latter two. A comparison enters when adjacent slots are eligible and at least one can change. The INBA panel uses successive catalogued starts no more than four pages apart. These are opportunities to compare two works, not a guarantee that nothing intervenes.

| Collection | Works | Pairs | Mean similarity | Matched shuffle | Adjusted p, spelling | Raw p, additional numerical similarity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AQA 1–7 | 775 | 706 | .27554 | .25503 | .0006 | .7283 |
| Five prayer collections | 380 | 290 | .30835 | .28746 | .0244 | .9122 |
| Official Additional Tablets | 718 | 600 | .25805 | .24050 | .0006 | .3264 |
| INBA manuscripts | 2,376 | 1,694 | .21615 | .19812 | .0002 | .4407 |

The first three collections share a six-test Holm correction. The separate manuscript extension uses two tests. The spelling effect is modest. The official collection is itself indexed by opening text. [Phelps's bibliographic key](https://bahai-library.com/pdf/p/phelps_bibliography_key_sources.pdf) describes length ordering in the first two AQA volumes and the concentration of Qazvín recipients in the fifth. The [publisher's introduction](https://bahai-library.com/bahailib/567.pdf#page=6) explains the retention of the earlier ordering. Topic, audience, date, copying practice and editorial organization all remain possible causes. [Printed and official scores](volume-scores.json) · [Manuscripts](archive.json)

## How much of this is at the beginning?

Constrain the shuffles further to groups of 20 local positions. For the whole-text score the raw p values in table order are .2456, .3932, .0548 and .0001. Keeping only interior names gives .4312, .3443, .0495 and .3149 with changed eligibility. [Local tests](context.json)

To keep the *same* pairs, split each shared name’s contribution between its locations in the first ten words, last ten words and middle. Split credits if a name appears in more than one region. In very short works assign overlap to the nearer end and share an exact tie. Now the nine possible region-to-region contributions add back to the original score. In AQA the opening-to-opening share summed to 32.31 against 23.85 expected, and in INBA 41.90 against 36.08. Both p values are .0005 after correcting five comparisons within each panel. The largest contributor in both was الأقدس. Neither a direction from closing to opening nor any added numerical component passed those comparisons. [Position decomposition](placement.json)

The next test kept every occurrence of a name in the first ten words, in order. An empty list cannot match. The stricter shuffle also matched the exact number of opening names and the first word's class (هو, beginning بسم, beginning بنام, recognized name, or other).

| Collection | Eligible neighboring pairs, stricter test | Identical ordered opening lists | Shuffle mean | Raw p |
| --- | ---: | ---: | ---: | ---: |
| AQA | 420 | 47 | 32.53 | .0001 |
| Prayers | 185 | 34 | 34.74 | .8067 |
| Additional Tablets | 127 | 1 | 1.00 | 1 |
| INBA | 504 | 46 | 47.49 | .8740 |

For the two panels selected from the earlier results, the AQA excess survives the eight planned comparisons (adjusted p = .0008). The INBA effect fades with these controls. Omitting all comparisons involving الأقدس in either opening still gives 25 versus 19.14 in AQA (exploratory p = .0148). [Counts and corrections](openings.json) · [Every list and run](openings-records.json.gz)

## What the printed pages change

The original first-ten test reports a run of **seven** in AQA volume 6. The inventory version of [BH06575](https://portlandiator.github.io/PI_browser/?id=BH06575&paragraph=1&lang=original) reverses الأقدس and الأعظم compared with both printed no. 248 and [a second printing, no. 28](https://bahai-library.com/bahailib/558.pdf#page=48). Substituting the printed order still gives seven. The next phrase reaches العالم at word ten. In إله العالم the word means “world” and shares its unvocalized spelling with a title. This is why the eight actual invocations and the seven matching ten-word lists are compatible. The formal run length of seven was reached by 7.46% of the original local comparison orders including the observed one. It is fixed under the stricter shuffle.

Of 596 whole-text alignments with the official edition, 56 belonged to this AQA panel. In 49 the title lists agreed, including 14 empty in both. Only nine adjacent pairs had parallel texts on both sides. One had an identical nonempty list in both editions. Across all 92 pairs with either side covered, six repeats remain and one disappears. Rebuilding the stricter test with the available substitutions yields 47 against 32.39 over 413 eligible pairs. The unchanged total masks a change in eligibility. Coverage is too low to call this a full replication. [Edition audit](opening-audit.json) · [Paired lists](opening-audit-details.json.gz)

For comparison the longest prayer run is 22, from [ADM3 no. 7](https://bahai-library.com/bahailib/559.pdf#page=18) to [no. 28](https://bahai-library.com/bahailib/559.pdf#page=40), with the same four names. The longest manuscript run is 18 in [INBA 71 p. 6](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=9) through [p. 15](https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=18), just العزيز on the list. Those comparisons give p = .2229 and .0696. Long runs can be common when many works already share a formula.

## Is there an instruction for what follows?

* **Same names in a specific order.** Among all 77 AQA adjacencies with the same nonempty list disregarding order, 76 matched in order. Only eight comparisons could vary when exchanging actual lists with the same names and multiplicities in the same book. Seven of those eight matched (p = .1637). The other panels had only 1, 1 and 2 such variable comparisons. [Conditional test](opening-audit.json)
* **Different spellings, same sequence of numbers.** Just one changed neighboring pair matched number for number in the opening test. In the [address to Varqá](https://www.bahai.org/r/217707589) الأبهى occurs in the salutation. [The next entry](https://www.bahai.org/r/602509301) begins هو الحيّ. Both words give 49 under the stated normalization. Their roles differ, the official panel comparison gives p = .0705 and the correspondence stops there. [Full electronic source](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml)
* **Choose the single most similar work anywhere in the same book.** Among 3,329 eligible adjacent pairs, 39 forward steps were recovered by spellings alone and 36 after allowing numerical equality. Crediting either direction, 72 became 69, five gained and eight lost. These counts use all qualifying neighbors, including those fixed in the earlier shuffles. [Returns](returns.json) · [The 176 exception and its language controls](readings.md)

Names are useful evidence for investigating families of texts. Which of the works within such a family should come first remains unresolved. We separately tried to [recover a known order](witnesses.md) and to [read a different order](paths.md).
