# Eight bearers and upright forms in the sampled texts

The scan covers 11,417 Bahá’u’lláh texts, 617 Báb texts, 10,908 ‘Abdu’l-Bahá texts, 299 earlier editions and 114 Qur’an sūras. The PI corpus supplies search text and coordinates. The MAS4 print and Bahá’í Reference Library readings enter the graphic comparison as separate transcriptions. An ID is a corpus record, and related editions and quoted material can recur within the corpus.

[The machine-readable totals](inventory.json) include alif and lām distributions, variant values and boundary changes. [The reference file](references.jsonl) stores one record per line with normalized text and 1-based paragraph and token positions. Earlier edition paragraph numbers refer to the DOCX paragraphs, including the four header paragraphs omitted from the scan. Qur’an positions are sūra and verse. A missing count in the totals is zero.

## Throne and number screens

Both orders count. Span widths are inclusive and can cross consecutive paragraphs within a work. The two-fours screen uses 24 positions and the carrying screen uses 12 positions. The explicit lexeme lists in the scanner include Arabic and Persian inflections, digit forms, and specified split or fused forms. Pair totals include overlapping matches.

| Corpus | Eight and throne within 24 | Eight and letters within 8 | Four and four within 24 | Carry and throne within 12 |
| --- | ---: | ---: | ---: | ---: |
| Bahá’u’lláh | 4 | 3 | 27 | 30 |
| The Báb | 18 | 57 | 199 | 13 |
| ‘Abdu’l-Bahá | 12 | 2 | 41 | 11 |
| Shaykh Aḥmad | 14 | 36 | 417 | 102 |
| Siyyid Káẓim | 50 | 120 | 664 | 195 |
| Qur’an | 1 | 0 | 1 | 2 |

- [BH00335 ¶11](https://portlandiator.github.io/PI_browser/?id=BH00335&paragraph=11&lang=original) passes both eight screens and the carrying screen. The cue window includes geometry and seals.
- [BH00892 ¶9](https://portlandiator.github.io/PI_browser/?id=BH00892&paragraph=9&lang=original) brings eight, throne, a seal and the Beloved’s name into proximity. The text presents the numerical request in a correspondent’s words and reports that the request was laid before the throne. The other two Bahá’u’lláh eight-and-throne hits are nearby uses of the two words in BH00040 ¶98 and BH00115 ¶¶8–10.
- [BH00132 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original) contains the expression “twenty-eight letters.” [BH00283 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00283&paragraph=26&lang=original) discusses eight letters absent from an older language and names ṣād among them.
- The candidate name بهاء الله has eight written characters when the space is omitted and the hamza is counted. The seven-character spelling بها الله is tracked separately. Within 24 positions of the indexed spans, the name appears in two Bahá’u’lláh two-fours passages. BH00009 ¶96 mentions four people summoned to the throne and blesses one by name. BH02253 ¶6 enumerates four individuals and includes a blessing. Neither passage identifies the eight bearers.
- The sequence Noah, Abraham, Moses, Jesus, Muḥammad, ‘Alí, Ḥasan and Ḥusayn appears in SK078 ¶41, SK074 ¶20 and SA005 ¶176. SK074 ¶20 places the list immediately after quoting Qur’an 69:17 and glosses the throne as religion. SK062 ¶55 links the verse and its eight bearers with a discussion of alifs and the mīm. Qur’an 69:17 supplies the direct lexical control, with its alif written above the line in the sampled text and the normalized number indexed as ثمنية.

The proximity screen does not disambiguate personal names from homographs such as علي used as a preposition. Read the passages before using the cue counts to infer identities.

## Five-token graphic screen

Written alifs include ا and the normalized forms of hamzated alif. The count ignores vowel marks, superscript alifs and other combining signs. The fourth token begins with بال in the penultimate filter. “One late lām” counts the last two words. In the sole surviving window the first three words also contain no lām. The length condition uses the ordered lengths 3, 3, 3, 11 and 4.

| Corpus or condition | Windows | Seven alifs | Four then three | One late lām | Fourth starts بال | Repeated opening |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All Bahá’u’lláh | 3,979,405 | 76,186 | 32,970 | 12,778 | 89 | 1 |
| Bahá’u’lláh with matching lengths | 3 | 1 | 1 | 1 | 1 | 1 |
| Bahá’u’lláh with بال in fourth position | 17,201 | 957 | 284 | 89 | 89 | 1 |
| Bahá’u’lláh with both conditions | 1 | 1 | 1 | 1 | 1 | 1 |
| The Báb | 1,502,251 | 28,041 | 11,143 | 3,954 | 55 | 0 |
| ‘Abdu’l-Bahá | 1,940,256 | 24,666 | 10,452 | 3,880 | 45 | 0 |
| Shaykh Aḥmad | 1,918,811 | 87,928 | 32,515 | 12,935 | 245 | 0 |
| Siyyid Káẓim | 2,378,254 | 123,534 | 45,345 | 16,517 | 220 | 0 |
| Qur’an | 53,322 | 1,299 | 596 | 215 | 1 | 0 |

Bahá’u’lláh’s sole full-chain hit is BH00335 ¶10, token 127. The pattern was specified after this passage was seen. These are descriptive frequencies of correlated filters.

| Bahá’u’lláh anchor | Tokens after anchor | Windows | Seven alifs |
| --- | ---: | ---: | ---: |
| وهو | 4 | 33 | 1 |
| وهو | 5 | 28 | 2 |
| و هو | 4 | 1,409 | 22 |
| و هو | 5 | 1,303 | 79 |

The tokenization of the PI text places the focal hit after و هو. Anchored windows stay within a paragraph. The only exact doubled انه انه انا is the focal hit. The seven single انه انا matches include its nested suffix. Of the six independent-position single matches, BH03539 has استقام 22 positions before the end of the pronoun string and BH05117 has الموعود 25 positions after it. Those two diagnostics have no later number or geometry cue in 100 words. In the focal hit ميعادا falls five positions before the end of the pronoun string and بالمستقيمات follows one position after. Focal geometry follows in ¶11 at +41 to +45 and الثمانية at +57. The PI paragraph text does not supply a sentence delimiter for this transition.

The exact upright plural occurs eight times in Bahá’u’lláh and once in Shaykh Aḥmad. In the seven other Bahá’u’lláh instances the local wording refers to upright women, servants or believers. The index also records other screened forms of استقام near graphic, letter or number terms. Coverage depends on the listed spellings and source punctuation.

## Transcribed readings and values

| Reading | Interior words | Alifs per word | Lāms | Normalized abjad |
| --- | --- | --- | ---: | ---: |
| MAS4 print | انه انا بالمستغاث اقضى | 1, 2, 2, 1 | 1 | 3053 |
| Reference Library | انه انه انا بالمستقيمات اقضى | 1, 1, 2, 2, 1 | 1 | 2159 |
| Short hypothetical with upright plural | انه انا بالمستقيمات اقضى | 1, 2, 2, 1 | 1 | 2103 |
| Long hypothetical with the printed noun | انه انه انا بالمستغاث اقضى | 1, 1, 2, 2, 1 | 1 | 3109 |
| PI | انه انه انا بالمستقیمات اقصی | 1, 1, 2, 2, 1 | 1 | 1449 |

The five-word versions have seven alifs, and the four-word versions have six. Each has one lām and zero ṭā, ẓā and kāf in the stated interior. The readings retain the written endings ى and ی. The shared value convention folds both to ي and enters a value of ten for that letter. The two actual decree forms differ by 710 under that convention, from ḍād and ṣād. The totals also show what changes if the written article or preposition is omitted, the adjacent token on either side is included, or any one interior token is dropped. These boundary forms are sensitivity checks. The only written number word matched in BH00335 ¶¶9–12 is الثمانية in ¶11. The graphic count and these arithmetic totals carry no independent evidence for a date.
