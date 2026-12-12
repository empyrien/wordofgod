# Which verse should be read?

In [the Princeton extract, ¶¶7–9](https://portlandiator.github.io/PI_browser/?id=BB00373&paragraph=7&lang=original), a question about offspring introduces a direction to read a particular verse. The verse on beauty follows. The same sequence appears at [BB00003 ¶¶3994–3996](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3995&lang=original) within a section headed **أسمق**, not an opening with **أجمل**. This is an example of a passage explicitly introducing another formula inside it. It gives us a way to test what a reference to a verse might mean elsewhere.

## An actual verse and a candidate index

[The guess of I.4](key.md) was wrong. The short series places اجمل at **I.9**. The [short verse](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=55&lang=original) does give the predicted ذا جمال, سلطان جماله and جمالا جاملا جميلا. The excerpt and short verse agree in all seven selected words after removing the common framework. Both longer passages have an extra clause on creation. The Princeton manuscript on [image 157, right, top](https://iiif-cloud.princeton.edu/iiif/2/2f%2Fb7%2F9c%2F2fb79c8faf1d44299de4d0290f4db519%2Fintermediate_file/full/full/0/default.jpg) supports the predicted مليك where the electronic excerpt has ليك. A thumbnail was previously available.

For each occurrence of قل الله اجمل فوق كل with an ending within 55 words we measured token edit distance against all 361 verses, also keeping only the name, demonstrative, noun, possessive after سلطان and final three words. Zero is identical. The seven-word comparison is sensitive to spaces and missing words. It was designed after seeing the passage.

| Source | Whole distance to I.9 | Other best | Seven fields to I.9 | Other best |
| --- | ---: | ---: | ---: | ---: |
| BB00373 ¶8 | 9 | 13 | 0 | 6 |
| BB00003 ¶3995 | 14 | 13 | 6 | 6 |
| BB00005 ¶839 first | 6 | 10 | 3 | 6 |
| BB00005 ¶839 second | 3 | 6 | 3 | 6 |

The long inventory reading includes ذي اجمال and جما لا جاملا جميل. The extra space changes which three tokens count as the ending. The forecast for exact جمالا جاملا جميلا in that text fails even if the space is removed. The forecast ذرية طيبه has the two final spellings reversed in ¶3994. The praise at the end of ¶9 remains with the preceding text in ¶3996. The phrase ايام حملها and the final five words both locate it. There is no exact الاجمل الاجمل anywhere in the searchable gate bodies.

[Another instruction on appropriate verses](https://portlandiator.github.io/PI_browser/?id=BB00305&paragraph=9&lang=original) parallels [BB00003 ¶4927](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4927&lang=original). The short list has the exact noun after ذا or ذي for three of five terms, ignoring the article. بهاء at ¶52 has ابهي as predicted, علم at ¶63 and عز at ¶54. The alternatives غني at ¶141 and علو at ¶75 are related to wealth and highness but miss the exact tests for غناء and علي.

The [further prediction](fifteen.md) required يخلق ما يشاء بامره before انه كان and the matching triplet. Outside the two main works, [BB00005 ¶583](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=583&lang=original) has three starts with ابهي and [BB00276 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00276&paragraph=4&lang=original) one with اعلي. Two of four have the triplet. **Zero** have the whole forecast. The other three names were unavailable. The wider search without BB00016 found 211 BB and three BH starts with قل الله X فوق, of which 160 and one have a known name followed by فوق كل. Of those, 101 and zero have a matching triplet, and 54 and zero also have the extra clause. Reuse of a form is clear. The identification of one exclusive source for all such verses is open.

## Where the Princeton text changes sources

The [Princeton catalogue, items 31–34](https://figgy.princeton.edu/iiif/lookup/ark:/88435/f7623h70m) already distinguishes extracts and prayers. The [inventory](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1&lang=original) also gives overlapping manuscript references. We tested whether the parts of the prayers can be assigned more precisely.

Each score counts different sequences of three or five normalized words occurring under only one of the 176 literal gate headings. Adjacent sequences overlap. We exclude headings, keep the other text and stop sequences at paragraph breaks. The two numbers in each score are the best and runner-up counts. The table follows [BB00373](https://portlandiator.github.io/PI_browser/?id=BB00373&paragraph=2&lang=original).

| Paragraph | Strongest locations in BB00003 | Three | Five |
| --- | --- | ---: | ---: |
| 1 | 5358 | 2 / 0 | 0 / 0 |
| 2 | 5361 | 40 / 1 | 49 / 0 |
| 3 | 5362 | 3 / 1 | 0 / 0 |
| 4 | 4419, X.16 | 8 / 0 | 7 / 1 |
| 5 | 4391, X.15 | 20 / 2 | 18 / 2 |
| 6 | 3690, IX.9 and 3740, IX.10 | 7 / 7 | 5 / 3 |
| 7 | 3994–3995, X.1 | 4 / 1 | 2 / 1 |
| 8 | 3995, X.1 | 2 / 0 | 1 / 0 |
| 9 | 3996, X.1 | 13 / 1 | 17 / 1 |

The [first continuity prediction](selection.md) failed for all three phrases in ¶¶4392–4394 and both nearby control ranges. The split reading in ¶6 was [predicted after the tie](joins.md). The first part on the day of independence is in [¶3690](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3690&lang=original), the later part in [¶3740](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3740&lang=original). In the short record, words 5–9 and 17–22 are covered by five-word matches unique to the first gate. Words 30–38 locate the second gate. They contribute two and one nonoverlapping blocks in order. No block crosses the predicted boundary after word 24. This leaves **23–29** unresolved by the mechanical test. Words 39–44 also match a generic closing under heading ¶5114. The three-gram tie by itself would have been misleading.

The first passage has ذلك اليوم in PI against ذلك الاسم in the excerpt. Compare [INBA 29, p. 219](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=111) with the lower part of [Princeton 3, left page 150](https://iiif-cloud.princeton.edu/iiif/2/b3%2F40%2Fe0%2Fb340e08139d846dabc55963797e2038b%2Fintermediate_file/full/full/0/default.jpg). The other passage ends the gate across [pp. 231–232](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=117). No predicted opening يا مميت there. The excerpt has it at the end according to PI. A reader of the image alone gave different vocatives. The uncertain word at 25 cannot safely be turned into a key to the passage.

The preceding [BB00305](https://portlandiator.github.io/PI_browser/?id=BB00305&paragraph=7&lang=original) also changes sources. Paragraphs 3–6 meet the predicted threshold of ten unique five-word matches with X.8. Paragraph 7 has 24 with IV.12 and 16 with another section. Paragraph 8 has eleven with XI.8. Paragraphs 9–11 have 15, 28 and ten with XI.13. [BB00539](https://portlandiator.github.io/PI_browser/?id=BB00539&paragraph=2&lang=original) fails the same ten-match threshold for XIX.8. Its best paragraph has four with XIX.7. Short repeated introductions compete. A rank alone does not move the work to that gate.

## Did nineteen expand into a written square?

The [five-word rule](matrix.md) found 43 starts in 1,639,670 BB words and zero in 4,516,307 BH words. The only runs with four or more clauses begin in BB00003 ¶5030 at word 18, ¶5361 at word 1 and BB00373 ¶2 at word 1. Lengths are **5, 19 and 19**. At the first location, keeping the pair الواحد الغياث predicts the next four pairs. The verb changes. The forecast from the nineteen prayers scores zero of nineteen, as do all rotations and reversal. Beyond the calibration text there is one complete window. It fails both the exact pair order and the looser repeated-word test. No full series of 361 or dispersed expansion was found under this rule.

The [numbered-copy test](numbered.md) confirmed digits 1–19 immediately after قل in the short record. The required 15 pairs fail. Only positions 2, 8–13, 15, 16 and 18 agree, **10 of 19**. The best other rotation gives two, reversal one, repeating the first observed pair zero of the remaining eighteen. Slots 4 and 19 now differ. Slots 11 and 12 still agree. The phrase تسعة عشر دعاء survives but the exact introduction and longer multiplication wording fail. Neither the nine nor the eleven-year phrase follows here.

The copies are strikingly different. [INBA 29 p. 633](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=320) has nineteen, starting with الواحد البهاء and ending الباهي البهيان. A dot needed for the digital variant تغززت at 16 is uncertain. The Princeton sequence has small numbers and opens with الواحد القهار. [Bayanic E 2](https://bayanic.com/lib/scan/sacred/Point/Asma/four/ASMA-E-002.jpg) gives the stated total of nineteen but only **twelve** visible clauses. A reader without the target count also counted twelve, one on the right and eleven on the left. Exclude the catchword. The reason for the shorter list is unknown.

In Princeton a wide space at تشكرون precedes the material about the hands. A reader favored العقيق, tentative support for that forecast. The other restorations تجلب, تتعبون and اتيناكم remain uncertain or disputed. The reader favored نمسكه at the disconnected-letter mnemonic. This agrees with [the known count of 693](../word-steps/sources.md) against PI’s تمسكه. The following attributes حفيظا and يرفع were predicted in [INBA 29, p. 409](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=206). Neither was confirmed. That page passes from يحفظ to a clause ending عليما in a shorter series. The heading المثال on the following Princeton image separates the material after ¶9. [Princeton 2, image 77](https://iiif-cloud.princeton.edu/iiif/2/e0%2Fb7%2F99%2Fe0b79971a0414a13824db71ebd33299e%2Fintermediate_file/full/full/0/default.jpg) begins an al-Abhá section on the right. It does not establish the numbered list here.

## Can the next words be recovered from a distant parallel?

[The transfer rules](transfer.md) use two nine-word anchors each occurring exactly twice in the corpus. The long source must be at least four times longer, with source starts at least 256 words apart, and in a different [record group](../text-families/README.md). We tested the first qualifying pair per ordered record pair. Of 5,813,880 distinct nine-word strings, 95,387 occur twice. After the filters, 612 BB pairs and 5,911 BH pairs have a first anchor. Only 34 pairs have the required second anchor. The calibration pair BB00373 and BB00003 fails these filters. No pairs crossing authors entered.

| Direction in longer work | Pairs | Next six from second anchor | Last three words as prompt | Linear continuation or copying |
| --- | ---: | ---: | ---: | ---: |
| BB forward | 12 | 0 | 2 | 0 |
| BB backward | 18 | 2 | 1 | 0 |
| BH backward | 4 | 1 | 1 | 0 |

The sole improvement on a particular case over the short prompt is the sequence of attributes in [BB00271 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00271&paragraph=2&lang=original) and [BB00005 ¶611](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=611&lang=original). [BB00312 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00312&paragraph=10&lang=original) continues a profession of faith seen in 392 other records. [BH04776 ¶2](https://portlandiator.github.io/PI_browser/?id=BH04776&paragraph=2&lang=original) shares a longer phrase with [the Tablet of Joseph, ¶2](https://portlandiator.github.io/PI_browser/?id=BH00414&paragraph=2&lang=original). Both have the imperative to take flight in the air of detachment, then the six words باسم ربك مالك الابداع كذلك يامرك. A three-word prompt identifies the same passage. Three wins in all against four by that simpler rule. Neither adjacent paragraph nor linear continuation recovered **any** of the 34 second anchors. Selection favors jumps by construction. There is no evidence here for a rule choosing distant passages.

[Reproduction instructions](README.md) · [Run counts](matrix.json) · [Clause and source comparisons](sources.json) · [All five-word positions and disjoint chains](joins.json) · [Complete transfer trials](transfer.json) · [Code for runs](matrix.py) · [Gate scores](sources.py) · [Joins](joins.py) · [Transfer](transfer.py)

Each row of the join data lists one-based positions in the extract, source paragraph and source word. In the transfer data, the four six-word indicators are second source, linear continuation, direct repetition and final three words. The nine-word indicators are next paragraph, previous paragraph and linear continuation. Paragraph starts for the transfer are within the record, and anchor positions count tokens from the beginning of that record. See [the original predictions](witness.md) and [the 361-position rule](key.md).
