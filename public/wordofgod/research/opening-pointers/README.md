# Can a shared address predict the first word that follows?

We tested a fixed reading rule on Arabic openings. For each **يا أهل X** (“O people of X”) at the start of a segment in the Báb’s *Qayyúmu’l-Asmáʾ*, we counted how many chapters use each next written word. The word with the unique highest count became the prediction for that address in Bahá’u’lláh’s original-language *Additional Tablets*. The protocol was frozen locally before either corpus was extracted for this query. Both digital sources had already been used for other studies. [Protocol](protocol.md) · [Afnan Library, INBA 3](https://afnanlibrary.org/qayyum-al-asma/) · [Bahá’í Reference Library, Additional Tablets](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/)

**One of five predictions matched.** Across 875 target entries, 20 eligible opening-and-word pairs occurred in 17 entries. The Báb’s text supplied unique predictions for 11 different addresses, of which two occurred in this target. Those two addresses covered five pairs across four entries. The other 15 pairs have no source prediction.

| Opening address | Predicted fourth token | Fourth token in the edition | Result and passage |
| --- | --- | --- | --- |
| يا أهل الأرض | ان | ان | Match. [Entry 110](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668286/1#650479365) |
| يا أهل الأرض | ان | أ | Miss. Interrogative particle before تدعون. [Entry 110](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668286/1#809548381) |
| يا أهل الأرض | ان | ببیانات | Miss. This paragraph continues in Persian. [Entry 457](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/820815874/1#191537904) |
| يا أهل الأرض | ان | لا | Miss. [Entry 639](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668656/1#563568804) |
| يا أهل الفردوس | اسمعوا | الاعلی | Miss. This adjective extends the address to “people of the Most High Paradise.” [Entry 787](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668377/1#416857362) |

In the source, **ان** is attested in 27 of the 79 chapters that use the “people of the earth” address at a segment opening, closely followed by **اتقوا** in 24. Across those chapters, 71 different next tokens follow that address. The matching token combines forms that can have different readings when vowel marks and hamza are expressed. After “people of Paradise,” **اسمعوا** (“hear”) is attested in chapters 27, 75 and 88. Chapter 108 instead reads **علموا** in the transcription. The score compares normalized written tokens. In particular it does not extend the vocative when an adjective follows, and it follows edition spacing when a particle is printed separately. [Source data and exact locators](results.json)

The default prediction **اسمعوا**, the most frequent winner among the 11 source addresses, hit zero of five. For the same-address target baseline, holding out the entire current entry left no unique most frequent word in the other entries for any source-covered case. There is therefore no paired comparison for that baseline. The exact permutation control has only two assignments of the two guessed words. The observed assignment scored 0.5, since one of two pairs matched in one entry. The swapped assignment scored zero, yielding one-sided p = .50. The evidence is too sparse to distinguish this rule from the control, and the single matching particle supplies no ordered reading. [Predictions and controls](results.json)

## Reproduce

Use the Afnan INBA 3 Word transcription and original-language *Additional Tablets* XHTML. From the repository root on macOS, export the Word file to UTF-8 and run the standard-library Python script. The results record both input hashes, every candidate in the source, all 20 target pairs and the outcomes of the prespecified comparisons. The five target excerpts and the example source segments were checked against their digital editions. This experiment does not include a fresh comparison with the manuscript images. [INBA 3 Word transcription](https://www.datocms-assets.com/74307/1662988390-inba-typed-bwc-003.doc) · [Download Additional Tablets](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml)

```sh
textutil -convert txt -encoding UTF-8 -stdout 1662988390-inba-typed-bwc-003.doc > inba003.txt
python3 research/opening-pointers/score.py inba003.txt additional-tablets-bahaullah.xhtml output.json
```
