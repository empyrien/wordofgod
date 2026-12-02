# Can the Persian Bayán’s commentary identify a neighboring Arabic gate?

The reserved ninth unity did not confirm retrieval by exact words. After the Arabic rubric was removed from each Persian query, the same-numbered Arabic gate ranked first for **4 of 9** queries. Among 216 relabelings within adjacent groups of three gates, 72 gave at least four hits (`p = 1/3`, threshold `0.05/3`). In the fifth unity’s development material the same method retrieved **8 of 15** gates. Masking long exact matches reduced that to **7 of 15**. [Protocol](protocol.md) · [Gate-level results and source hashes](results.json)

| Material | Primary | Mask exact runs of four or more words |
| --- | ---: | ---: |
| V.4–18, development | 8/15, 288/7,776 relabelings | 7/15, 1,296/7,776 relabelings |
| IX.1–9, confirmation | 4/9, 72/216 relabelings | 4/9, 72/216 relabelings |

The target is the gate with the **same chapter number within the unity**. The two books can give different material that number. Persian IX.2 introduces fine handwriting, while Arabic IX.2 addresses physicians. Other same-numbered gates are closely aligned. In IX.9 the Persian commentary and the Arabic text share the terms `صلوة` and `فرادی` in a discussion of congregational and individual prayer. The scorer compares spellings. It does not translate Persian terms, match related inflected forms, or judge theological or thematic equivalence. [Persian IX.2, printed p. 313](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=317) · [Arabic IX.2](https://oceanoflights.org/bab-bayan-arabic-009-fa/#bl7b) · [Persian IX.9, printed p. 324](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=328) · [Arabic IX.9](https://oceanoflights.org/bab-bayan-arabic-009-fa/#bl7i)

## Sources and masking

The Persian source is Afnan Library’s transcription of the INBA 62 printed witness. Before scoring, the parser recognized the same summary cue with “Bayán” in place of “gate” in IX.1. IX.7 has no such cue. The parser cuts after its one line of Arabic rubric, where Persian begins. As a post-result check, excluding those two Persian queries, keeping all three candidate blocks and enumerating the same 216 relabelings, gives 3 correct in 7, with 96 of 216 relabelings doing at least as well (p = .444). On the Arabic side, the gate-start ordinal for V.11 uses “one after ten” and IX.2 inserts “you in” before “second.” The parser verifies these boundary forms and excludes them. Page and HTML anchors for each gate are preserved in the results. [Afnan Library catalogue](https://afnanlibrary.org/inba-volume-62/) · [Persian IX.1, printed p. 312](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=316) · [Persian IX.7, printed p. 322](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=326) · [Original Arabic V](https://oceanoflights.org/bab-bayan-arabic-005-fa/) · [Original Arabic IX](https://oceanoflights.org/bab-bayan-arabic-009-fa/)

No Persian query contained paired typographic quotation marks recognized by the parser. The four-word sensitivity deleted 27 positions in V and zero in IX. It detects continuous exact reuse across these candidate gates. Short or modified quotations and conventional religious language may still contribute shared words. Because the digit and written-number mask does not compute numerical values from arbitrary words, the study does not assess whether number-bearing language survives indirectly.

## Reproduction

Save the two original Arabic unit pages as `V.html` and `IX.html`. Save Afnan’s [INBA 62 Word transcription](https://www.datocms-assets.com/74307/1662999340-inba_typed-bwc-062.doc) as `persian.doc` and export it on macOS. The Word file used here has SHA-256 `eace6f1ddbcdab6c29f68108343164a9f6f5275ba44d022630d00921a34bdb61`. Ocean of Lights embeds site material in the file so a later download may have a different hash even with unchanged gate text.

```sh
textutil -convert txt -stdout persian.doc > persian.txt
python3 research/bayan-gate-retrieval/score.py persian.txt V.html IX.html results.json
```
