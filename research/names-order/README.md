# The order of three derived names in the Báb’s Book of Names

In many first-mode openings of the Arabic *Kitáb al-Asmá’*, the double epithet in the invocation predicts three later word forms in a fixed order. In VIII.1, the repeated epithet `الأرشد` gives the written consonants `ر ش د`. After the first `إنه كان` the text reads `رشادا راشدا رشيدا`. The corresponding written forms for consonants X, Y and Z are `XYاZا`, `XاYZا` and `XYيZا`. The rule recovers an omitted word in the electronic INBA 29 transcription and helps identify a first-mode opening whose heading lost a word in that transcription. [Afnan Library, INBA vol. 29](https://afnanlibrary.org/inba-volume-29/) · [Lambden’s introduction and transcription history](https://hurqalya.ucmerced.edu/node/3681)

Arabic roots and repeated derived forms were already known features of the work. Nicholson’s catalogue describes series of derived forms in Browne F.18. Lambden identifies the four modes, cites the ordered VIII.1 triplet, and renders an analogous triplet in Dorn’s printing from the Khanykov manuscript for XII.1. The contribution here is a reproducible test of the exact order at a defined location, a comparison with the other labeled modes, and the collation of exceptions. [Nicholson catalogue, pp. 60–61](https://digital.soas.ac.uk/content/LO/AA/00/56/59/00001/PDF.pdf#page=82) · [Lambden on VIII.1](https://hurqalya.ucmerced.edu/node/3681) · [Khanykov-Dorn XII.1 and Lambden’s provisional translation](https://hurqalya.ucmerced.edu/node/4171)

## INBA 29 count

The script matches normalized `أربع مراتب الأول في الأول` and selects the next `بسم الله` within 50 tokens. The primary test requires two identical six-letter epithets of the written form `الأXYZ`, with X, Y and Z drawn from the 25 Arabic letters excluding alif, wāw and yāʾ. Free hamza and tāʾ marbūṭa are outside the template. Repeated root consonants qualify. This is a spelling filter. It includes some forms with derivational irregularities and leaves weak and hamzated spellings for separate philological work. The script scores the three words after the first `إنه كان` in a 60-token window following the epithets, stopping at the next extracted opening if it occurs earlier. The controls use the same predictions and window at line-leading invocations with an explicit second-, third-, or fourth-mode marker in the preceding ten tokens. [Extraction and scoring](check.py)

| Sample | All openings | Eligible epithets | Anchor in window | Exact triplets |
| --- | ---: | ---: | ---: | ---: |
| First mode, after discovery in VIII.1 | 79 | 51 | 51 | 42 |
| Other explicitly labeled modes | 175 | 126 | 1 | 0 |
| Line-leading openings without a recognized mode label | 8 | 4 | 1 | 1 |

All five alternative word orders scored zero on the 51 first-mode cases. The three word slots respectively matched 47, 45, and 47 times. Matching anchors began at body words 32–41, most often at word 39 (23 matches). These are descriptive results from repetitions of a shared formula. Each repetition gives evidence of where the formula was used or varied in this witness. The repeated formula makes these observations dependent. [Results](results.json) · [All opening records](openings.csv)

The first two predicted words contain the same letters in a different order. In ordinary abjad they therefore have equal values, and the third value is nine higher because it exchanges one written alif (1) for yāʾ (10). The VIII.1 example gives 506, 506, 515. The numerical relation follows from the word forms and leaves the first two positions unresolved.

## Manuscript collation

The score uses the Word transcription unchanged. Manual readings of the facsimile show that some discrepancies arise in the electronic transcription and others occur in the handwritten witness.

The clearest comparison is on manuscript page 132. Find the sixth line of the left page, beginning on the right with انه كان. Reading right to left, the middle of the three following words is شارفا. On manuscript page 535, the parallel position preserves ذاهبا. A search for the page-132 correction in Arabic and transliteration and a check of the library record and published studies linked here yielded no earlier notice. The search cannot establish who first noticed the difference in an unpublished collation. [Manuscript p. 132, PDF p. 67](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=67) · [Manuscript p. 535, PDF p. 269](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=269) · [Word transcription](https://www.datocms-assets.com/74307/1662988693-inba_typed-bwc-029.doc)

| Location | Word transcription | Facsimile reading |
| --- | --- | --- |
| Manuscript p. 132, PDF p. 67 left, line 6 | `شرافا شريفا` | `شرافا شارفا شريفا`. The prediction identifies the missing middle word. |
| Manuscript p. 170, PDF p. 86 left | `فطا فاطرا فطيرا` | The same shortened first form. The rule predicts `فطارا`. |
| Manuscript p. 383, PDF p. 193 right, line 4 | `ذراعا زارعا زريعا` | The same initial `ذ` in the first word. The heading has `الأزرع`. |
| Manuscript p. 509, PDF p. 256 right, line 1 | `وله مراتب الأول في الأول` | `وله أربع مراتب الأول في الأول`. The exact `رتابا راتبا رتيبا` triplet identifies the first-mode opening even with `أربع` missing from the transcription. The Afnan contents lists `الأرتب` as entry 63. |
| Manuscript p. 535, PDF p. 269 right | `ذهابا هبا ذهيبا` | `ذهابا ذاهبا ذهيبا`. The prediction identifies the full middle word. |
| Manuscript p. 85, PDF p. 44 right | `بسم الله الأسلم الأسلم` | The same invocation appears below a first-mode heading and is followed by `سلاما سالما سليما`. `الأسلم` is absent from the modern Afnan contents. |

macOS `textutil` and LibreOffice independently reproduce the p. 132 omission when extracting Afnan’s Word file and yield identical rows for all 263 openings. The earlier invocation count included the line 9637 spelling `بسم اللله`, which has an extra lām. This study requires the exact normalized phrase `بسم الله`. The handwritten p. 170 and p. 383 exceptions warrant collation with other manuscripts before assigning them to the author or a scribe. [Collation data](collation.csv) · [Afnan scan](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf) · [Afnan table of contents](https://www.datocms-assets.com/74307/1676160647-bab-inba-029_index.pdf)

## Separate witness

A separately published electronic edition of INBA 29 on Ocean of Lights carries the same omission of شارفا on its page 100. On its page 393 the middle word is ذهبا, a spelling between Afnan’s هبا and the manuscript’s ذاهبا. Both published pages were checked visually. They represent the same manuscript and do not count as independent manuscript witnesses. [Ocean of Lights p. 100](https://oceanoflights.org/file/Bab-INBA-029.pdf#page=100) · [Ocean of Lights p. 393](https://oceanoflights.org/file/Bab-INBA-029.pdf#page=393)

The Internet Archive manuscript has numbered chapter headings and text variants that distinguish it from INBA 29. Its opener VIII.1 is already cited by Lambden. VIII.3 was also examined early, with `عمادا عامدا عميدا` visible on PDF p. 11. Three additional predictions were recorded before reading their target passages in this witness, using chapter numbers and epithets known from INBA 29. Both observable passages matched exactly. VIII.4 on PDF p. 17 has `شهادا شاهدا شهيدا`. VIII.5 on PDF p. 24 has `بشارا باشرا بشيرا`. VIII.2 is unscored. PDF p. 7 ends during mode three of VIII.1 and p. 8 resumes during mode one of VIII.2. The same discontinuity appears across the corresponding spread in the two-page edition. These checks compare independent manuscript readings of shared passages. Lambden’s description of the Khanykov-Dorn XII.1 passage supplies a further example from a different vahid, based on his reading of the Arabic printed edition. [Recorded predictions](independent-predictions.csv) · [Observed readings](independent-readings.csv) · [Internet Archive manuscript](https://archive.org/details/Kitabul-Asma) · [Khanykov-Dorn XII.1](https://hurqalya.ucmerced.edu/node/4171)

The results support a local compositional rule. Different gates use the same order to elaborate a name through its root. This gives a philological constraint for recovering words and checking section boundaries. A claim about a second message would require variation that survives comparison across manuscripts and a reading rule that predicts text outside the discovery passages.

## Reproduce

Download the [original Word file](https://www.datocms-assets.com/74307/1662988693-inba_typed-bwc-029.doc). From the repository root, run the following. Python 3 uses the standard library.

```sh
textutil -convert txt -stdout inba29.doc > inba29.txt
python3 research/names-order/check.py inba29.txt
```

Textutil output SHA-256 is `4b66895c7ad2398447f46a7b99255b798ff3dc0b430d50fd559dceb993862bcc`. The Word file SHA-256 is `15007526ce80c427fd4b741d9cfb4b7b3bdda03c8d7bd31f443f468601f23e0e`. LibreOffice `--headless --convert-to txt:Text` yields `e1ed88f20d4e8360c4d849169de0a7bdc8516a049580316c1d1e691ce6d3bfdc` and the same opening rows.

The tokenizer uses NFKC, removes combining marks, tatwīl and the joiners, folds `أإآٱؤئىیک` into `ااااويييك`, and treats punctuation and whitespace as boundaries. Line numbers refer to the exported file. Page markers are skipped as tokens. Keep handwritten source and PDF page numbers distinct when checking readings. The [INBA facsimile](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf) has SHA-256 `6debbb38146519d42f6a00ae623f2d627c45efa832c7a74ced8b0688cf84d46c`. The [Internet Archive single-page text-layer PDF](https://archive.org/download/Kitabul-Asma/kitabiasma_manuscript_text.pdf) has SHA-256 `3a8bff93cbe960960c40615e4eaad3a7a43849b1595ef88d04643aed285ea627`.
