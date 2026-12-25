# Independent phrase audit

Run `python3 -B audit.py RAW OUT` with prepared inputs (including catalog.csv) and a new output directory. The audit expects the supplied local files and needs no installed packages. `results.json` gives 1-based paragraph and token start positions, plus lengths. The textual summary is `contexts.txt`. All positions are as tokenized in the corpus, with words in joined spellings occupying one position. The universe is 11,658 nonempty numbered BH records. The numeric index and independent normalization of written forms returned identical hit coordinate sets.

| Search | Occurrences | Distinct paragraphs | Distinct works |
|---|---:|---:|---:|
| Persian one-volume | 6 | 6 | 6 |
| Land of Khā, either spelling | 117 | 104 | 76 |
| Explicit Land of Khorasan | 0 | 0 | 0 |
| Khorasan anywhere | 2 | 2 | 2 |
| Arabic one-volume, two orders | 0 | 0 | 0 |
| Alternative Persian one-volume using mujallad | 1 | 1 | 1 |
| Persian in-one-volume | 2 | 2 | 2 |

No phrase occurrences straddled tokenized paragraph boundaries. Two works contained both Persian one-volume and Land of Khā, each within a single paragraph. BH00383 ¶6 positions 8 and 64 (56 start-position tokens apart, 54 intervening tokens); BH01084 ¶8 positions 48 and 59 (11 start-position tokens apart, nine intervening tokens). The alternate Persian expression and standalone Khorasan had no overlap with land and one-volume respectively. The two exact in-one-volume examples are BH00107 ¶35 and BH00383 ¶6; only the latter also has the land phrase.

BH00383 has no explicit date in the catalog; it appears in the ‘Akká period with recipient Ḥaydar Qabl-i-ʿAlí et al. Examination of ¶6 shows first an instruction concerning travel toward the Land of Khā, followed by instruction to gather two epistles in one volume, described as revealed for Nabíl-i-Akbar and Muḥammad Qabl-i-ʿAlí. Further mention of suras and tablets extends the collection idea. The earlier place expression and collection instruction are in separate clauses. BH01084 is cataloged 1889-Nov-29, for Mullá Muḥammad Qá’iní (Nabíl-i-Akbar). In ¶8 the place is in a list of destinations for distributing copies, after which a distinct statement announces dispatch of one volume of the divine book. Thus only BH00383 combines the specific collecting and in-one-volume instruction with the place expression in the same paragraph.

Other one-volume hits: BH00045 ¶24 refers to sending a copy of the Kitáb-i-Íqán for copying; BH00107 ¶35 concerns biblical writings already collected together; BH00129 ¶43 refers to requesting one copy to be sent to Sháhverdí; BH00202 ¶44 adds an instruction to arrange a book and send one copy to Sháhverdí. Alternate one-volume BH00570 ¶16 concerns a requested volume of Persian tablets.

Notes: search tolerates separated and joined spellings, common attached conjunctives and prepositions, Persian and Arabic ya/kaf, diacritics, hamza forms, and zero-width joiners. The Persian noun for volume can also signify skin or other senses and the Arabic terms can mean flogging or fortitude. Written-context interpretation is required. Exact Land of Khā results may include different places abbreviated with the letter Khā, and the abbreviated place cannot be expanded mechanically to Khorasan. Paragraph and token boundaries come from the supplied edition. The alternate expressions tested are limited and do not capture all possible paraphrases, manuscript variants, or entities without a searchable transcription.
