# Two ways to read the Báb’s numbers

## A number preserved by a translation note

In the Báb’s Arabic epistle to Muḥammad Sháh, the same written word حين occurs in the expressions for “at all times” and “after Ḥín.” The English translation transliterates the second occurrence. The attached editorial note supplies a value of 68 and relates it to the year 1268 AH. The Arabic letters give ḥāʾ (8) + yāʾ (10) + nūn (50) = **68**. The note supplies the century and historical interpretation. The word alone gives the last two digits. [Arabic passage](https://www.bahai.org/fa/library/authoritative-texts/the-bab/selections-writings-bab/2#865414004) · [English passage](https://www.bahai.org/library/authoritative-texts/the-bab/selections-writings-bab/2#398198519) · [English edition’s note](https://www.bahai.org/library/authoritative-texts/the-bab/selections-writings-bab/10#361945581)

For the Báb’s commentary on the Qur’anic chapter of Joseph, the word Qayyúm in its title and the name Yúsuf both sum to **156**. In written-letter abjad, قيّوم gives 100 + 10 + 6 + 40, and يوسف gives 10 + 6 + 60 + 80. Counting the phonetic doubling marked by the shadda would give 166 for the first word. The numerical reading of the title is historically documented. [Browne’s account of a manuscript, p. 12 of scan](https://bahai-library.com/pdf/b/browne_1892_baron_rosen_27_babi_manuscripts.pdf#page=12) · [Todd Lawson’s discussion](https://www.mdpi.com/2077-1444/14/6/762)

## What survives in 58 translated excerpts?

The two official editions contain 58 corresponding excerpts from the Qayyúmu’l-Asmá’, including 117 corresponding paragraphs from 47 distinct chapters. The numbers of paragraphs agree within every excerpt. The sample is the entire selection from this work in the anthology. Its editorial excerpts, sometimes ending in ellipses, are portions of chapters. These conclusions apply to these selected texts. [Original Arabic on the library’s Persian-language site](https://www.bahai.org/fa/library/authoritative-texts/the-bab/selections-writings-bab/3) · [Authorized English translation](https://www.bahai.org/library/authoritative-texts/the-bab/selections-writings-bab/3)

**Visible structure.** In 112 of 117 Arabic paragraphs, the final written letter is alif (ا). If a single word is sampled uniformly in each paragraph, the average chance that its last letter is alif is 18.1%. The English paragraph endings have 13 different final letters. The most common is s (28 of 117). Arabic cadence, grammatical endings and editorial terminal choices are all relevant. This descriptive comparison measures orthographic endings. It makes no claim to measure spoken rhyme in either language.

**Modular preservation.** The test asks whether ordinary English letter sums reproduce Arabic abjad sums modulo 19 more often than translations paired at random within four original-length bands. For each source chapter, sum all its included excerpts. Apply written-letter Eastern abjad to Arabic and A = 1 through Z = 26 to English, folding accents to base letters. The calculation excludes headings, chapter labels, footnote markers, bracketed English editorial glosses and the unpaired opening basmala heading. Arabic base weights count independent hamza as 1, tāʾ marbūṭa as 5, undotted final yāʾ as 10, and hamza carriers by the underlying letter. Combining marks have no weight.

| Unit and convention | Matches | Expected under shuffling | One-sided p |
| --- | ---: | ---: | ---: |
| 47 chapters’ selected material, base | 3 | 2.29 | 0.405 |
| Same, independent hamza as zero | 1 | 2.20 | 0.905 |
| Same, tāʾ marbūṭa as 400 | 5 | 2.52 | 0.084 |
| 58 excerpts considered separately, base | 1 | 2.32 | 0.916 |

Rank units by Arabic letter count and split the ordered units into four nearly equal groups. Shuffle English labels **within each group**, preserving their residue counts. The expected matches are exact under this shuffle. P-values come from 19,999 randomizations, seed 687432, with one added to numerator and denominator. The alternative is excess exact matches. Secondary rows show sensitivity to two Arabic conventions and to counting excerpts separately. The limited number of sampled chapters gives modest power. The result does not support the specific transfer rule tested. Different prose units, codes, translators, and editions were outside this comparison.

## Reproduce

Run `python3 test_bab.py` in this directory to use the saved per-paragraph measurements. To rebuild them, save the linked original and English HTML reader pages to local files and run `python3 test_bab.py --rebuild arabic.html english.html`. The parser checks each excerpt for the expected chapter citation and corresponding paragraph counts. The CSV includes each paragraph’s library reference ID for spot checks.
