# Repeated nouns and the final two pairs

The primary test returned zero in Bahá’u’lláh’s scanned originals. No seven-item run, six-item near miss, or even two-unit run met the literal rule or any of the specified spacing, connector, and spelling sensitivities. The comparison found one other apparent seven in the Báb, but that series continues to twelve when both spelling variants are allowed. The visitation passage is the only seven-item location with the counted antecedent.

## Corpus and counting rules

| Panel | Records | Tokens |
| --- | ---: | ---: |
| Bahá’u’lláh (BH) | 11,417 | 4,275,829 |
| The Báb (BB) | 617 | 1,611,548 |
| ‘Abdu’l-Bahá (AB) | 10,908 | 2,104,844 |
| Shaykh Aḥmad (SA) | 150 | 1,953,272 |
| Siyyid Káẓim (SK) | 149 | 2,431,170 |
| Qur’án (QU) | 114 surahs | 77,429 |

The BB and BH counts use the established inventory representatives. AB comes from the separately attributed originals in the same archive. SA and SK are edition records from the 299 pinned Ocean of Lights DOCX files. The Qur’án is the pinned Arabic JSON. Each record is one stream of joined paragraphs, or joined verses within a surah. The scan never joins different records. Coordinates give the original paragraph or verse number and the one-based normalized token number within it. Digit sequences are retained as in the corpus loader. The coverage is of published transcriptions represented in these files, with varying editorial conventions and some duplicated wording. [Inventory snapshot](../partial-inventory/snapshot.json) · [Representative records](../text-families/components.csv) · [School editions](../points-and-direction/school-sources.json) · [Qur’án JSON 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json)

The scan uses NFKC, removes vowel and other combining marks, taṭwīl and joining controls, folds آ أ إ ٱ to ا, and maps ی ک ى ۀ to ي ك ي ه. Standalone ء and seated ئ or ؤ are otherwise retained. Punctuation and non-Arabic text delimit letter tokens. The two miniature Qur’án reading letters ۥ and ۦ are dropped. The literal three-word pattern is a lexical token of at least two letters, **الا**, then that same token plus **ه**, **ك**, or **ي**. The spelling and syntax screen approximates nouns, with the material hits checked in context. Distinctness uses the normalized stem, and every unit within a run has the same suffix. A run is maximal when it cannot extend without breaking that rule. A change of suffix or repetition of a noun can stop a run. [Scan](scan.py)

| Rule | Additional allowance |
| --- | --- |
| Written | Only the one-token separators لا or ولا |
| Joined | Also accepts detached و لا as the orthographic equivalent of ولا, keeping both token positions |
| Expanded | Also accepts او, فلا, واو, فاو, وولا and فولا, including corresponding detached و or ف before the separator |
| Literal spelling | Identical normalized stem before and after الا |
| Tāʾ | Also accepts final ة changing to ت before the possessive suffix |
| Hamza | Also accepts changing the seat or representing the same final hamza with a bare alif when both forms otherwise have the same letters |
| Tāʾ and hamza | Both spelling allowances |

The written rule is the narrow reading of the preregistered separator. The joined rule tests the material effect of ways editors space و لا. Neither spelling sensitivity repairs missing letters, reconstructs a lacuna, splits a word such as الاعلوه, or changes the address within a run. The quotation screen indexes complete six-unit and longer matches in the comparison panels, with separate columns for normalized verbatim text after connector joining and for shared stem order. There was no eligible BH candidate requiring source adjudication. The screen covers these editions and cannot exclude unattributed quotation from material outside them. [Plan](plan.md) · [Run locations and comparison fields](runs.csv)

## All maximal runs of length two or more

Under the literal written rule, the only run was the three-item series **فعل، حكم، امر** in Siyyid Káẓim. It uses ه and ولا throughout. These are acts, judgments and commands in a passage affirming that they belong to God. It remains a length-three run under every tested rule. BH, AB, SA and the Qur’án have zero under every rule. [SK002, DOCX paragraph 128, tokens 562–572](https://oceanoflights.org/sayyid-kazim-rashti-002-ar/) · [Complete counts by panel, suffix, spelling and separator](run-counts.csv)

The Báb has zero under every written-separator rule. The table gives all joined-separator counts. Expanded connectors add zero in every row. No panel has a maximal six-item run under any pairing of the rules.

| Báb spelling rule with joined separators | 2 | 3 | 4 | 7 | 10 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Literal | 1 | 1 | 1 | 1 | 0 | 0 |
| Tāʾ | 1 | 1 | 1 | 0 | 1 | 0 |
| Hamza | 2 | 2 | 0 | 2 | 0 | 0 |
| Tāʾ and hamza | 2 | 1 | 0 | 1 | 0 | 1 |

The second-person prayer at BB00082 ¶3 starts with hearing, sight, words, manifestations, matters, proofs and stations. It reaches its seventh literal unit at **مقامات الا مقاماتك**. The same chain continues through **مشية الا مشيتك** and **ارادة الا ارادتك**, followed by **قدر الا قدرك**, when ة can become ت. Allowing final-hamza variation adds **قضاء الا قضائك** and then **اذن الا اذنك**. The next clause starts **و لا اجل الا ما قد اجلت** and leaves the three-word pattern. These lengths are three readings of a single series in a prayer asking God by a name in which only God is seen. [BB00082 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00082&paragraph=3&lang=original)

The visitation text BB00349 ¶11 gives a seven-unit run with ه once the joined separator and final-hamza sensitivity are both applied. Its second and third units have normalized **بهاء / بهائه** and **ثناء / ثنائه**. The run extends from **ذكر** to **بطون** and survives the combined spelling rule at length seven. The damaged BB00108 transcription contains the same passage with a fused **الاعلوه** and a discontinuity earlier in the list. It has zero complete seven-item runs. The two transcriptions are witnesses to one passage. [BB00349 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00349&paragraph=11&lang=original) · [BB00108 ¶35](https://portlandiator.github.io/PI_browser/?id=BB00108&paragraph=35&lang=original)

## The repeated word, the marker, and the endings

For each distinct location of a maximal seven-unit run under any rule, the script checks the immediately preceding 80 tokens, stopping at the start of the record if necessary. It first counts literal words of at least three letters occurring exactly seven times anywhere in that window. It then checks for an Arabic or Persian seven cue, including normalized numeral 7, within ten token steps of the last occurrence and after at least one occurrence. The ending proxy checks a punctuation or paragraph boundary, or a following connective or demonstrative such as و, ثم or تلك. It can overcount clause endings, particularly before a word beginning in و. The sole positive group was also read grammatically. [Antecedent positions and contexts](repeated-words.csv)

| Seven-item location | Exactly seven tokens of a word | With nearby seven cue | Seven repeated clause endings |
| --- | ---: | ---: | ---: |
| BB00349 ¶11 (hamza-sensitive) | 1 | 1 | 1 |
| BB00082 ¶3 (literal seven within an extended chain) | 0 | 0 | 0 |
| All other locations | 0 | 0 | 0 |

In BB00349 ¶10, **ذنب** occurs at tokens 55, 59, 63, 67, 71, 76 and 80. **سبعة** is at token 83 in **تلك ابواب سبعة** (“those are seven gates”). The seven occurrences are predicates that close the successive clauses, with the last understood elliptically after **ثم الى هذا**. The repetition, the explicit marker, and the grammatical endings therefore all occur in this one antecedent. The count applies directly to the seven preceding gates. Treating the seven noun units in ¶11 as an echo of that count is an interpretation. The panel totals are descriptive. [BB00349 ¶10](https://portlandiator.github.io/PI_browser/?id=BB00349&paragraph=10&lang=original)

## Final pairs and immediate continuations

The grammatical test fixes the stems **علو دنو ظهور بطون**, same-person suffix within each formula, and **الا** in every unit. It searches each whole pair in either direction and the four-term formula in every order. Here A is علو, D is دنو, Z is ظهور, and B is بطون. There are four matching locations, all with ه and joined و لا. Both exact pair formulas and the full four-term formula are absent from the BH panel. All four continuations are preserved with the original coordinates and twelve tokens of right context. [Paired formulas and continuations](paired-formulas.csv)

| Location | Exact formula | Immediate continuation |
| --- | --- | --- |
| BB00349 ¶11, 34–41 | AD | **و لا ظهور الا ظهوره** then the **بطون** unit |
| BB00349 ¶11, 44–51 | ZB | **و لذا قد امر الله الكل بالرجوع اليه** |
| BB00349 ¶11, 34–51 | ADZB | **و لذا قد امر الله الكل بالرجوع اليه** |
| BB00108 ¶35, 97–104 | ZB | **و لذا قد امر الله الکلّ بالرّجوع الیک** |

In BB00349 the text moves from contrasted divine attributes to God’s command that all return to Him and come to the addressee. BB00108 preserves the same turn and reads **اليك**, “to you,” where BB00349 reads **اليه**, “to Him.” The alternate reading falls after the grammatical test. [BB00349 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00349&paragraph=11&lang=original) · [BB00108 ¶35](https://portlandiator.github.io/PI_browser/?id=BB00108&paragraph=35&lang=original)

## Four-term vocabulary within 48 tokens

The weaker test keeps the four stems and allows attached و and ف, one of ب ك ل, an article including contracted لل, or an attached possessive. It admits no derivative or synonym. The span from the first token to the last is at most 48 inclusive. Every distinct choice of four positions is counted once. All 24 orders compete, including both axis orders, reversal of either or both pairs, and interleaving. The exact bare subset has one tuple each in BB00349 and BB00108, two witnesses to the same visitation passage. [Tuple positions](lexical-quartets.csv) · [Full order counts and overlapping clusters](summary.json)

| Panel | Tuples | Overlapping clusters within records | Observed orders |
| --- | ---: | ---: | --- |
| BH | 0 | 0 | — |
| BB | 39 | 6 | ADZB 33, DZBA 5, ZBAD 1 |
| AB | 0 | 0 | — |
| SA | 3 | 3 | DABZ 2, BZAD 1 |
| SK | 4 | 1 | ADZB 1, ZADB 3 |
| QU | 0 | 0 | — |

The counts are tied to a few passages. Twenty-four of the 33 target-order tuples are choices from the two copies of the visitation text. The remaining nine occur in two places in BB00011. One meditation affirms God’s singularity in manifestation and concealment, after contrasting the height of exaltation and the mote of nearness or lowliness. The other invokes divine oneness and describes outward appearance and inward concealment as grounds for recognizing God. In BB00005 a testimony is described through the reverse order of the two pairs, ZBAD. BB00248 brings the four words into range across adjoining paragraphs of another visitation, with the first and last terms in different clauses. [BB00011 ¶160](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=160&lang=original) · [BB00011 ¶291](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=291&lang=original) · [BB00005 ¶411](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=411&lang=original) · [BB00248 ¶¶18–19](https://portlandiator.github.io/PI_browser/?id=BB00248&paragraph=18&lang=original)

In Shaykh Aḥmad’s *al-Fawāʾid*, the divine is high in its nearness and low in its height, outward through its inwardness and inward through its outwardness. Two DABZ windows are the same wording in the treatise and the commentary. The BZAD window in the commentary likewise discusses the simultaneous compatibility of seemingly opposite divine attributes. Siyyid Káẓim’s four tuples all overlap in one discussion of the origins of paired qualities and of how knowledge is stored, where the two axes belong to different phrases. These passages belong to the same vocabulary of paired attributes. The Qur’án places the Outward and the Inward together at 57:3 with different word forms. [SA014](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-014-ar/) · [SA017](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-017-ar/) · [SK122](https://oceanoflights.org/sayyid-kazim-rashti-122-ar/) · [Qur’án 57:3](https://quran.com/57/3)

As descriptive orientation checks, the uniform reference for all four terms assigns ADZB probability 1/24. Among the eight contiguous-axis orderings, its reference is 1/8. To control for the observed forward order within each conventional pair, hold fixed A before D and Z before B and keep the two axes as blocks. ADZB then competes only with ZBAD, with a reference of 1/2. In BB the observed 33 compares with 39/24, 34/8, and 34/2 under these three conditionings. The ratios are descriptive because the tuples share positions, the same passages account for multiple counts, and two inventory witnesses preserve the starting formula. There is no significance or transfer claim from the weaker lexical test. [Orientation controls](summary.json)

## Reproduction

Run Python 3.12 from this directory in a complete checkout. Supply the PI collection directory, the 299 named Ocean of Lights files in one directory, and the Arabic Qur’án JSON. The loaders check the pinned archives, school-text hashes and Arabic JSON hash. The verifier runs rule-boundary examples, audits key corpus results, and regenerates all six output files in a temporary directory for byte-wise comparison.

```sh
python3.12 -B verify.py PI_COLLECTION SCHOOL_DOCX QURAN_JSON
```

[Scanner](scan.py) · [Verifier](verify.py)
