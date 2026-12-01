# Can the endings of the Arabic Hidden Words yield a second message?

We tried reading one letter from the end of each of Bahá’u’lláh’s 71 Arabic *Hidden Words*, in sequence. We also tried two reversible substitutions, including one keyed by a word in the title of the Báb’s commentary on Joseph. **None yielded a reproducible reading in connected Arabic.** The key from the Báb produced the most interesting comparison with shuffled endings. Its score remained below that of every ordinary Arabic passage in the positive control. [Arabic Hidden Words](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/2) · [Rules and pre-scoring amendments](protocol.md)

### Three possible readings

1. **Unchanged.** Take the last written letter from the body of each numbered passage.
2. **Reversed alphabet.** Exchange the first and last letters in the Eastern abjad order, then the second and penultimate letters, and so on. Free hamza and tāʾ marbūṭa pass through unchanged.
3. **The Báb’s word as key.** Repeat قيوم (*Qayyúm*) over the endings, starting with qāf at passage 1. Subtract the zero-based position of each key letter in the 28-letter Eastern abjad order. The shifts are **18, 9, 5, 12**, repeated modulo 28. The two extra symbols pass through, and the key advances on every source position. The word is historically attested in the Báb’s title. The cipher, phase and direction are experimental choices. [Evidence for the title and spelling](../bab/README.md)

### Did the output resemble unspaced Arabic?

A first-order letter model trained on Arabic *Kitáb-i-Aqdas* paragraphs 1–150 scored the probability of each letter following its predecessor. Training covered 32,286 transitions, including those across original word spaces. All spaces were removed. Higher scores (closer to zero) indicate a better fit. Each route was compared with 9,999 shuffles of the extracted source letters. For the periodic key, every shuffled sequence was decoded at the same starting phase, preserving the periodic operation. [Aqdas Arabic edition](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas)

| Route | Observed mean log₂ probability | Middle 95% of shuffled scores | Shuffles scoring at least as high | Raw p | Holm-adjusted p |
|---|---:|---:|---:|---:|---:|
| Unchanged | −4.862 | −5.051 to −4.536 | 7,031 | .7032 | 1.000 |
| Reversed alphabet | −7.390 | −7.599 to −7.114 | 5,739 | .5740 | 1.000 |
| Qayyúm key | −5.796 | −6.521 to −5.744 | 435 | .0436 | .1308 |

The Qayyúm route crossed .05 for the one-sided, unadjusted comparison. Accounting for the three attempted readings gives .1308. Its output also fit ordinary Arabic less closely than the unchanged endings did. The two facts can coexist because each route has its own shuffled comparison. The reported 95% ranges are central, with 2.5% in each tail.

**A positive control recognized ordinary prose.** Of *Aqdas* paragraphs 151–190, 39 contained at least 71 letters. The first 71 letters in every one scored higher than expected against shuffles of the same letters at p < .05. Their scores ranged from −4.173 to −3.270, with median −3.701. Artificially encrypting the first eligible excerpt with the Qayyúm key, then using the fixed decryption, restored all 71 original letters. The round trip verifies implementation only. The 39 prose comparisons assess the ordering score on held-out material. The held-out excerpts come from the same book as the training text and do not measure sensitivity to every Arabic or Persian style.

### Read the complete outputs

Each cell contains up to ten consecutive letters in Arabic reading order. Continue down the column. Row breaks supply position markers only. The [machine-readable outputs](results.json) include the three uninterrupted strings, every control score and the source hashes.

| Source positions | Unchanged | Reversed alphabet | Qayyúm key |
|---|---|---|---|
| 1–10 | اكيكدياءكا | غصقصذقغءصغ | كبهظناخءشر |
| 11–20 | ةااياهاايي | ةغغقغخغغقق | ةفكاخشكرهض |
| 21–30 | يهبرديكيهي | قخظطذقصقخق | رخذحناوضسا |
| 31–40 | كهدلاييييا | صخذفغققققغ | وشنجخضراهف |
| 41–50 | ماياةدديةي | عغقغةذذقةق | ثرهفةثظضةا |
| 51–60 | هتنةدكيهيا | خزسةذصقخقغ | غيخةظظرخهف |
| 61–70 | للبديييعيي | ففظذقققمقق | تجذرراهدرا |
| 71 | د | ذ | ظ |

The unchanged stream contains only 14 different normalized symbols. Yāʾ alone accounts for 23 positions and alif for 13. Recurrent grammatical endings or rhyme can concentrate these letters. A shuffle of the same letters addresses that concentration but also disrupts the ordering of any literary patterns. The model sees adjacent letter pairs, with no word segmentation or test of meaning. A claim of additional guidance would need a grammatical reading that accounts for the complete stream and can be independently translated. The archive has no such reading from this extraction.

### Reproduce

Run `python3 test_endings.py` from this directory with internet access to fetch the two official XHTML texts, or provide their saved copies with `python3 test_endings.py --aqdas AQDAS.xhtml --hidden-words HIDDEN-WORDS.xhtml`. The script uses the existing edition parsers in the archive, checks both hashes and writes `results.json`. The earlier notebook inspected the endings of this same work. This is an exploratory test of a particular route and two possible keys. [Analysis script](test_endings.py) · [Fixed protocol](protocol.md)
