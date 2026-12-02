# Five attributes in the Persian Bayán

In III.8 the Báb gives five examples of qualities manifested in the Bayán and attributes each to Him Whom God shall make manifest. The sequence on printed p. 84 is **عادل، فاضل، سلطان، عالم، قادر**. In Eastern abjad the five base spellings give **105, 911, 150, 141, 305** in that order. The numbers were inputs to the experiment. The passage presents examples of qualities and explains them through the image of the sun seen in mirrors. [Persian Bayán, INBA 62, printed p. 84](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=88) · [Protocol committed before inspecting INBA 61](protocol.md)

## Order in INBA 61

The 1901 prayer collection contains six eligible occurrences of **سلطان**, 25 of **عالم**, and two of **قادر**. We found zero exact forms of **عادل** and **فاضل** using the registered allowances for an article, one preceding وَ or فَ, and a final accusative alif. There were therefore **zero opportunities** to compare the complete five-name order or its cyclic rotations among 71 pages or 70 consecutive page pairs. All first-occurrence orders and overlap lists are empty. [Afnan Library catalogue](https://afnanlibrary.org/inba-volume-61/) · [All eligible forms and positions](results.json)

The Word transcription begins with printed p. 2, joins pp. 23–24 and 69–70, mislabels some printed pages, and ends at p. 71. We compared the questionable markers with the scan, split the two joined passages at the first words of the new pages, corrected the labels, and transcribed the last page from the scan. The script uses the resulting 71 numbered pages of prayer text, pp. 2–72. The scan places printed p. 2 at PDF p. 5. The last page's printing date is outside the running prayer. [Start of prayer text](https://www.datocms-assets.com/74307/1659042247-inba_v061.pdf#page=5) · [Printed p. 24](https://www.datocms-assets.com/74307/1659042247-inba_v061.pdf#page=27) · [Printed p. 70](https://www.datocms-assets.com/74307/1659042247-inba_v061.pdf#page=73) · [Printed p. 72](https://www.datocms-assets.com/74307/1659042247-inba_v061.pdf#page=75)

## Five consecutive word values

The search kept each normalized word intact, including particles, and compared all five-word windows within the specified page or anchored paragraph. No window matched the sorted multiset **105, 141, 150, 305, 911** in any of the three corpora. There was therefore no matched start word to compare with **عادل**.

| Search corpus | Pages or anchored paragraphs | All five-word windows | Windows with five mapped values | Multiset matches |
|---|---:|---:|---:|---:|
| INBA 61 | 71 | 9,353 | 9,353 | 0 |
| INBA 49 | 363 | 50,973 | 50,962 | 0 |
| Additional Tablets, 875 tablets | 10,153 | 875,417 | 875,193 | 0 |

The planted order **فاضل عادل سلطان عالم قادر** matched once and began with **فاضل**. The match shows that the numerical test allows a different order. In the second control, adding alif to **عادل** changed its value from 105 to 106 and the window stopped matching. The real search found no instance of this five-number sequence as a multiset in the tested editions. [INBA 49 catalogue](https://afnanlibrary.org/inba-volume-49/) · [Additional Tablets, original-language collection](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/date-added)

## Reproduce

Save the Afnan Library Word editions of [INBA 62](https://www.datocms-assets.com/74307/1662999340-inba_typed-bwc-062.doc), [INBA 61](https://www.datocms-assets.com/74307/1662926669-inba_typed_061.docx), and [INBA 49](https://www.datocms-assets.com/74307/1662988866-inba_typed-bwc-049.doc). Export plain text with `textutil -convert txt -stdout` on macOS. Download the complete original-language Additional Tablets HTML from the library catalogue. Run from the repository root with the plain-text exports and the HTML as arguments. The final-page transcription is bundled with the scorer. [Scorer](score.py) · [Final-page transcription](inba61-page72.txt) · [Machine results and input hashes](results.json)

```sh
python3 research/attribute-pointers/score.py inba62.txt inba61.txt inba49.txt additional-tablets-bahaullah.xhtml
```
