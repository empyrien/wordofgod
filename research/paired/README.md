# What survives translation in the Arabic Hidden Words?

This comparison uses the Arabic part of Bahá’u’lláh’s *Hidden Words*, numbered 1–71, and the corresponding English translation by Shoghi Effendi. Both texts are editions of the Bahá’í Reference Library. The original is available through the Library’s Persian-language interface. The parser uses the Arabic part heading and the published passage numbers, checks for missing sections and requires a salutation and a body for every section. It excludes introductory matter and the Persian part. [Arabic text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2) · [English translation](https://www.bahai.org/library/authoritative-texts/bahaullah/hidden-words/2) · [Publication details](https://www.bahai.org/library/authoritative-texts/bahaullah/hidden-words)

| Measure | Result for actual translations | Mean after shuffled pairing | Central 95% of shuffled values | Holm-adjusted p |
|---|---:|---:|---:|---:|
| Correlation of mean letter value | −0.043 | −0.007 | −0.235 to 0.222 | 0.619 |
| Passages with matching remainders modulo 19 | 5 of 71 | 2.63 of 71 | 0 to 6 | 0.230 |

The two numerical hypotheses were fixed before scoring. Both predicted an increase with correct pairing. Whole English passages were shuffled among sections of similar Arabic letter length. Seven bands, ordered by Arabic letter count and then section number, contained 10, 10, 10, 10, 10, 10, and 11 passages. The analysis used 49,999 Monte Carlo permutations with seed 191871, included the observed pairing in the p-value calculation, and applied Holm correction across these two tests. The reference intervals in the table describe shuffled pairings. The statistics use Pearson correlation. Other measures below are descriptive.

Section lengths are closely related across languages (*r* = 0.948). The raw letter-value sums also correlate (*r* = 0.902). Dividing each sum by its own letter count reveals little association. Exact remainder matches depend on how letters are counted. Giving free hamza a value of zero reduced the five matches to two. Giving tāʾ marbūṭa a value of 400, with all other rules held fixed, also produced two.

The translated salutations preserve a recoverable pattern. The literal singular opening *yā ibn* coincides with “O Son of” in all 68 cases, and both are absent from the remaining three. All 574 pairs of sections with identical normalized Arabic salutations have identical normalized English salutations. The English merges two different Arabic formulas in 116 further pairs. For example, Arabic sections 3 and 7 use *yā ibn al-insān* and *yā ibn al-bashar* respectively, both rendered “O Son of Man!” There are 14 distinct normalized Arabic salutations and 13 English ones. These pair counts enumerate the text and do not represent independent observations.

### Counting

The Arabic sum uses Eastern abjad (alif = 1 through ghayn = 1000). Free hamza = 1, tāʾ marbūṭa = 5, alif with hamza or madda = 1, hamza on wāw = 6, and hamza on yāʾ = 10. Persian kāf and yāʾ are normalized to their Arabic counterparts. An alif followed by the high hamza sign is counted as one alif. Written base letters are counted once, including those carrying a shadda. Vowel and other diacritics, punctuation, spacing and passage numbers are omitted. NFC normalization precedes Arabic scoring. English uses A = 1 to Z = 26, with diacritics ignored. The alphabetic English scale is an experimental proxy. No historical evidence for the translator using it was assumed. In both orthographic sensitivity checks the written-letter denominator is held fixed.

### Reproduction

Run `python3 hidden_words.py` in this directory to reproduce `results.json` from `metrics.csv` using the Python standard library. To reproduce the metrics from source as well, use `python3 hidden_words.py --download` with internet access. The script checks both source SHA-256 digests. To use local copies, save the official downloads as `abjad-hw-ar.xhtml` and `abjad-hw-en.xhtml` and pass `--source-dir DIRECTORY`. The CSV contains counts, sums and salutation group IDs. A group ID is the section number of the first occurrence of that normalized salutation.

The experiment concerns one work, one translation, one proposed English scoring system and two passage-level statistics. The length bands approximate a comparison among equally long passages. The procedure leaves other sources of dependence, such as recurring salutations and topics, within the text. A proposed cipher that uses a different unit, feature or mapping needs its own stated prediction.
