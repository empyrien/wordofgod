# Repeating the two comparisons

The [plan](https://github.com/empyrien/wordofgod/blob/1455b8251547076ab77c45d402a3d71277c1dbba/research/the-four-birds/plan.md) separates an already known observation from a search for another example. Run from this directory in a checkout of the project. No additional Python packages are needed. Python 3.12 was used.

1. Use the original Arabic and Persian archives at the [recorded inventory revision](../partial-inventory/snapshot.json). Use the directory containing the inventory TAR files. The [reader](../every-mountain/compare.py) restricts the two Authors to one inventory representative per family and processes ‘Abdu’l-Bahá separately.
2. Put the DOCX editions named in the [Shaykhí list](../points-and-direction/school-sources.json) in one directory, retaining the final component of each URL as the filename. The code checks the SHA-256 of each normalized text against the earlier record. The Arabographic text after the four metadata positions of each file defines the book for this purpose. The identification of distinct works in composite editions is a limitation.
3. Use [quran-json 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) with SHA-256 `d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4`. Six-word sequences found in the Qur’an are excluded from the comparison of literal quotations.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection /path/to/docx /path/to/quran.json
```

[Verification](verify.py) regenerates and byte-compares the eight data files in a temporary directory. It also looks up every source and destination phrase again using paragraph and within-paragraph coordinates. This checks locations independently of the pairing logic. It cannot verify the fidelity of the digital texts to the manuscripts.

## Four expressions in five collections

[passages.py](passages.py) gives [coverage](collection.json), [locations](passages.csv), [counts](totals.csv) and [order](order.csv). Source paragraphs, words and document offsets are one-based. Each anchor except the closing sequence must be within one paragraph. The passage search uses the inventory normalization, ignores spacing, treats ة and ه alike and allows the two spellings of peacock and the two words for dove. The closing terms are bounded by the word distances specified in the plan.

Only SK006, out of 150 Shaykh Aḥmad and 149 Siyyid Káẓim editions, has all four expressions. The four actions in this order occur in SK006 and BH04736 alone. SK005 has a different sequence twice. The Báb’s quotations give all three expected expressions. The preselected closing rule **misses** BH04736. Its later diagnostic variant, tagged `extra_reverse_close`, reverses the first two terms and locates just that one place. It is deliberately excluded from the main order table. The numbered textual references and the order in the [diagram](directions.svg) include what is legible to a reader.

## Two-ended literal quotation search

[ends.py](ends.py) joins a free-standing conjunction و to its following word inside each paragraph before counting. This changes word positions relative to the preceding concordance. The first and last 10% of the words, rounded down, capped at 800 at each end, produced [87,815 opening and 92,235 closing strings](editions.csv) in 295 of the 299 editions. Each is six consecutive words in one paragraph, ≥22 letters in total, with exactly one occurrence in the entire earlier collection after normalization. [literal.csv](literal.csv) records all 292 later occurrences. Many overlap in a long quotation. They cannot be treated as independent events.

[orders.csv](orders.csv) has one row per pair of earlier edition and later work with at least one hit. Twenty-two beginning and 28 ending windows of SK006 in BB00012 give 616 possible pairs, all derived from two stretches of quotation. The closest eligible starts are 115 positions apart. No other pairing of works has any non-overlapping hit from both ends, at any distance. The comparison reveals a limitation of six-word matching whenever a later writer uses indirect speech.

## What changed when we allowed two places on one side?

[nearby.py](nearby.py) is a follow-up, using the saved matches. It allows two places opening–opening or closing–closing as well as both ends. At least six positions must separate the two starts in each book and at most 250 in the later book. [nearby.csv](nearby.csv) gives the closest example per combination and direction. There are two reversed cases.

* [BH04736 ¶3](https://portlandiator.github.io/PI_browser/?id=BH04736&paragraph=3&lang=original) has first words 94 and 116, leading to words 649 and 24 of SK006. These are the birds and the Point, both in the first 800 words. This result cannot satisfy the test for both ends.
* [BB00037 ¶65](https://portlandiator.github.io/PI_browser/?id=BB00037&paragraph=65&lang=original) has 4019 and 4066, leading to 779 and 557 of [SK110](https://oceanoflights.org/sayyid-kazim-rashti-110-ar/). A Persian attribution to the Commander of the Faithful and words of a transmitted sermon leave the possibility of a common source. A phrase occurring once in this particular set can be a standard expression elsewhere.

No probability of chance discovery has been assigned to the selected examples. The result targets these editions and this definition of literal quotation only.
