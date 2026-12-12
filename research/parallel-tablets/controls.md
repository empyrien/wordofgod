# Which royal addresses have a second form?

The [search rule](royal-plan.md) was chosen after the comparison with the Czar tablet. It asks whether a second text might preserve an extensive passage of the same work, with substantial differences interspersed throughout. A new application of this rule found [two Persian forms of an answer on assistance](persian.md). Both forms are explicitly introduced as answers to an earlier question. The result does not establish another change of intended listener like the one suggested by [the Arabic passage](README.md).

## Scope of the search

The [pinned original-language collection](../partial-inventory/snapshot.json) supplied 12,312 inventory records. Substituting the 111 chapters of the Báb’s commentary on Joseph for BB00002 yields 12,422 units. The source list comprises six addresses of the Báb and seven of Bahá’u’lláh, plus five comparisons. For QA sources the targets are restricted to other QA chapters. The basmalas of the 111 chapters are excluded. Other records include their opening words. Digital spacing changes are handled by matching continuous normalized letters. There is no extra deletion of alifs.

The index finds 1,046 directed pairs with at least one eligible 24-letter sequence. Each seed occurs once in each member of the pair and in at most six units altogether. Extend each match in both directions. Select nonoverlapping matches in forward order with at most 500 intervening letters on either side, maximizing total coverage. Of [31 chains covering at least 120 letters](addresses.json), 20 begin in the thirteen addresses. None of those 20 begins in the six BB records. That result is confined to these witnesses, languages and minimum lengths.

| Source and target | Letters in order | Reversing order of matches | Matches | Passes full screen |
|---|---:|---:|---:|---|
| Czar to BH08663 | 757 | 98 | 15 | Yes, motivating example |
| Shah to BH01931 | 697 | 70 | 18 | Yes |
| Shah to Sarráj | 727 | 70 | 18 | No, small part of target |
| Second Napoleon tablet to Epistle to the Son of the Wolf | 4,644 | 384 | 47 | No, part of explicit quotation |
| Queen Victoria to Epistle | 1,937 | 301 | 21 | No |
| Czar to Epistle | 1,000 | 181 | 13 | No |
| BH00457 to its prologue | 914 | 194 | 10 | No |
| BH00457 to BH00008 | 896 | 139 | 20 | No |
| QA 96 to 101 | 1,226 | 123 | 25 | Yes, known comparison |

The remaining requirements are at least four matches, 180 letters covered, 100 unmatched interior letters on each side, two individual gaps of at least 15 letters on each side and coverage of at least half the target including the gaps. Using BH08663 and QA 101 as sources in the corresponding opposite directions also passes. That accounts for the five directed flags. Reversal preserves each match intact and is a diagnostic of order. Ordinary quotation also scores much better forward. The table gives no significance test.

## Searching for a composite

The full [clause list and hits](clauses.json) include shorter formulas even when no 24-letter seed survives. Fourteen records share the opening about hearing the call from prison without “again.” Only BH08663, BH01042 and BH00005 share the longer link between patience and power. The precise Qurʾān clause and the clause beginning قل البيان occur only in BH08663 under this comparison. These are counts of exact normalized sequences. Other mentions of these scriptures are common.

Starting with ¶3 in BH08663, I also checked every 24-letter window without any rarity filter. Among 18 other units with hits, the royal address yields 506 letters in order. The next best results are **32** letters each in BH00152 ¶38 and BH06605 ¶3. Both are words of thanks for being remembered in prison. The passage in the [Tablet to the Pope, BH00347 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00347&paragraph=2&lang=original) actually uses the **royal** contrast between palaces and ruined houses. A few lines of prayer and a familiar contrast could easily recur. No other extended source emerged. Variants and missing originals remain limitations.

## Positive controls on quotation

- [BH10905 ¶¶3–4](https://portlandiator.github.io/PI_browser/?id=BH10905&paragraph=3&lang=original) joins a passage to the king of Iran to one addressed to the king of Paris. Both are named in the transitions. The two chains are 209 and 143 letters. The two sources could be found without the titles.
- The [prologue BH03710 ¶4](https://portlandiator.github.io/PI_browser/?id=BH03710&paragraph=4&lang=original) introduces the substance of a report. Paragraphs 5–8 parallel the [Lawḥ-i-Mubáhilih](https://www.bahai.org/r/119537332), BH00457 ¶¶9–16. An explicit break at the end of ¶8 skips the end of ¶16, ¶17 and part of ¶18. The parallel resumes in ¶9. In [BH00008 ¶¶204–215](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=204&lang=original) a quotation is also introduced and closed. Yet where BH00457 ¶12 and the prologue ¶6 use کفّی and للعالمین, BH00008 ¶208 uses یدی and للناظرین. Even the clause about the staff has three different verb forms in the digital texts. A prediction of every word from the prologue would fail.
- In BH03710 ¶¶14–17 a separate communication is introduced, with a new invocation and an appointment at the mosque. The words لیأتیهم الغلام locate it elsewhere in **BH06776**, outside both of the previous long parallels. In the prologue the days are joined by **و**, Sunday and Monday, as in [Juan Cole’s translation](https://bahai-library.com/bahaullah_cole_divine_test). The [separately published text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668785/1) has **او**, Sunday or Monday, and continues across the ellipsis. The distinction already appears in the descriptions and translations. See the [Leiden List, item 230](https://bahai-library.com/mcglinn_leiden_list). This locates a known source. It cannot establish what was originally said on either occasion.

## Reproduction

Use Python 3.9 or later from the repository root with the collection at the [pinned commit](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9). Each program compares the regenerated result against the corresponding saved file. The inventory loader checks the archive hashes.

```
folder=../PI_browser/data/collection
python3 research/parallel-tablets/addresses.py "$folder"
python3 research/parallel-tablets/persian.py "$folder" --score
python3 research/parallel-tablets/clauses.py "$folder"
python3 research/parallel-tablets/skips.py "$folder"
```

In the chain files each span gives the two starting letters, length and the two starting paragraph numbers in that order. In the clause file each hit gives the text, first letter and first and last paragraphs. A hit can start within a word. The Persian bounds are pairs for the Shah, Sarráj and target respectively. Edit coordinates give inclusive ranges for forecast and target within each interval, with an empty range represented by an end preceding its start. All positions are one-based. Normalization folds variant alifs and forms of yā and kāf, strips combining marks, and joins isolated wāw and fā to the next word as in [the quotation study](../quotation-windows/windows.py).

[Recorded choices for the manuscript readings](plan.md) · [Edition check](edition-plan.md) · [Sources of images](witnesses.csv) · [Testing the chapter joins](skips.md)
