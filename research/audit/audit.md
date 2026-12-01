# What the earlier notebook establishes

## A positive control directly verified against the published text

In paragraph 20 of the *Kitáb-i-Aqdas*, Bahá’u’lláh recounts the Báb’s inheritance scale, then amends it. The Arabic names letters or words under an explicit instruction to take their number. The authorized English gives the resulting integers. The following comparison uses the initial scale in the order in which the author gives it. [Arabic ¶20](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/6#155557124) · [English ¶20](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/5#673024498)

| Heir | Arabic sign for parts | English parts | Arabic signs for shares | English shares |
|---|---|---:|---|---:|
| Children | ط | 9 | مقت = 40 + 100 + 400 | 540 |
| Wife | ح | 8 | ت + ف = 400 + 80 | 480 |
| Father | ز | 7 | ت + ك = 400 + 20 | 420 |
| Mother | و | 6 | رفيع = 200 + 80 + 10 + 70 | 360 |
| Brothers | ه | 5 | ش = 300 | 300 |
| Sisters | د | 4 | ر + م = 200 + 40 | 240 |
| Teachers | ج | 3 | ق + ف = 100 + 80 | 180 |

The opening also specifies seven categories by naming zāʾ (ز = 7). Read a letter name as the sign it names. For example, the written names of tāʾ and fāʾ specify ت and ف. The two lexical terms *maqt* (مقت) and *rafīʿ* (رفيع) instead supply their full letter sums. The grammatical definite article and the conjunction between named signs are excluded. All seven part counts and all seven share counts agree with English. Each part is worth 60 shares. The total is 60 × (9 + 8 + 7 + 6 + 5 + 4 + 3) = 2,520. In his own explanatory answer Bahá’u’lláh identifies 2,520 as the least common multiple of the integers one through nine. He separately explains the adjustment, which adds 540 shares to the children and subtracts 90 from each of the six other allocations. [Bahá’u’lláh, Questions and Answers 5](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/9#859838773)

The published annotation to ¶29 explains that the original represents nine by ṭāʾ and relates it to Bahá, بهاء = 2 + 5 + 1 + 1 = 9. The English ¶29 gives the number directly. The English ¶30 leaves the reader the clue “the number of Bahá.” Thus two different treatments of a numerical allusion occur in consecutive passages. [English ¶29](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/5#305550369) · [English ¶30](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/5#034890132) · [Official notes 48 and 50](https://www.bahai.org/library/authoritative-texts/bahaullah/kitab-i-aqdas/13)

The paragraph was chosen because it explicitly cues a numerical reading. This checks what a genuine encoding and its translation look like. Its seven entries are linked by one rule and provide no estimate of how frequent hidden patterns are elsewhere.

### Reproducing the check

With Python 3.9 or later, run `python3 aqdas_control.py` from this directory with internet access. The script fetches each official edition page, identifies the paragraph anchor, parses every Arabic expression and every English allocation separately, and compares them in order. It also checks the seven-category cue and the total against Questions and Answers 5. Passing the three downloaded HTML pages in the order Arabic, English, Questions and Answers also works offline. SHA-256 of the paragraph texts after collapsing whitespace on this run:

| Paragraph | SHA-256 |
|---|---|
| Arabic ¶20 | `924992dbfee3676233f1f6c6f07b2cb1d0e2876e0962ea83be2ed825f85f3ae8` |
| English ¶20 | `b4ba621fdc60ce242a10b08962de38718953629769247edf59149118c4bbc03f` |
| English answer 5 | `d62ca3e482ff833e7b4442ab08e7c9ebc40b79e005a7bf49ab0f076f3adbe7da` |

## Reading the attached notebook

Cell references below use the saved Jupyter execution count, displayed as `In[n]`. The attachment includes the four modules and an executed notebook. Its corpus JSON, source documents, `src` package tree, and Qualia session for the saved table writes were absent from the supplied directory. The corpus figures below refer to the notebook’s saved outputs unless identified as independently checked. Neither loader back-translates English into Arabic.

| Finding | Evidence and interpretation |
|---|---|
| Paired translations | In[6–7] compares the *Aqdas*, Arabic *Hidden Words* and Persian *Hidden Words* against English. Spearman rank correlations of raw sums are .926, .829 and .852. Letter-count correlations are .962, .898 and .896. Using separate sums per letter yields .052, −.062 and .033 (nominal p = .47, .61 and .77). This is consistent with length driving much of the raw correlation. In[6] includes 191, 72 and 83 records. Later cells filter out the extra unnumbered record per work and use 190, 71 and 82. In the notebook the Báb’s selection rows have no aligned English. |
| Sparse residue tables | In[7] uses the asymptotic chi-square test from `abjad_utils.py` lines 124–142 for the cross-language residues. Nineteen by nineteen possible residue pairs give 361 cells, against only 72 Arabic *Hidden Words* records. Sparse tables can give high normalized mutual information even with random alignments. A permutation that respects lengths is a better calibration. |
| Letter-skip searches and passage totals | In[14,17], five named targets over three corpora, skips 2–100, gave a minimum adjusted p of .960 for enrichment relative to word-order shuffles. In[9] no Bahá’í passage-level test crossed the reported false-discovery threshold of .10. These results address the prespecified strings, units, counting rules and alternatives only. |
| Qayyúmu’l-Asmáʾ scan | Of the 73 rows highlighted in In[28], 68 came from this work’s star-delimited segments. In[30] retained segments of at least five words containing no `بسم`, leaving 4,370, then 4,342 distinct strings. For both filtered sets, zero of the 71 moduli passed the two reported within-series false-discovery screens at .10. The filter changes both short passages and formulae, so it cannot isolate a single cause. |
| Kitáb-i-Asmáʾ openings | In[24] found 240 of 264 four-word openings had 19 written letters. The first four words often follow a three-letter opening, four-letter divine name, and a repeated six-letter epithet (3 + 4 + 6 + 6). In[33] found 55 four-section runs with exactly the same third token. The 264 occurrences represent 88 distinct third tokens. Counting all occurrences weights repeated formulae. In[53] includes two excerpts of a longer opening truncated to four words. `load_intact_corpora.py` lines 87–109 show the extraction. |
| Kitáb-i-Asmáʾ modulus 70 | In[32] reports a small nominal p for uneven residues after searching 71 moduli across eight corpus/encoding choices. In[40] the statistic changes from 146.5 to 90.2 (Monte Carlo p = .0532) when the verse-mode heading at the end of a section is stripped. The four commonest last words in In[41], accounting for 258 of 264 sections, are ordinals. In[35] alternate scoring conventions give p = .6975 and .8032 for the raw sections. Removing the four opening words likewise changes the signal. This lead depends on edition boundaries and scoring. |
| Distinct words with equal sums | The Kitáb-i-Asmáʾ shows a 2.4% excess over a global token shuffle, p = .0099, adjusted q = .0594 in In[25]. The notebook’s own decomposition in In[27] gives an anagram ratio of 1.660 and a non-anagram ratio of .987. Rearrangements necessarily have identical sums in any additive alphabet. Global token shuffling also breaks grammatical and thematic structure. See `deep_patterns.py` lines 90–129. |
| Hand-entered equations | In[51] explicitly substitutes 3 × 30 + 5 for the string لِلّٰه. The attachment’s standard written-letter table applied directly to that string returns **65**. Counting the doubled lām marked by shadda gives **95**. The numeral 95 is present in other passages, but these two conventions must be distinguished. In[47,52] labels four Persian matches as “202 years.” Their displayed contexts refer to 202 **thousand** years, 202 mithqáls, 202 years, and 202 repetitions. Only the third supports the proposed 202-year duration. |
| Text provenance | `load_corpora.py` lines 47–69 take Arabic/Persian and English from pre-existing JSON columns. Lines 73–98 decode a legacy Word document as UTF-16LE bytes and guess Arabic versus Persian paragraph language by character and particle thresholds. `load_intact_corpora.py` lines 18–29 use analogous byte decoding. Lines 49–58 infer verse and opening-letter boundaries; lines 123–148 infer Bayán chapters from a pattern. These are operational boundaries of the transcription. The notebook supplies no edition collation or training/evaluation of the language classifier. |

Applying the attached numerical table independently confirms واحد = 19, كل شيء = 361, قيوم = يوسف = 156, and البيان = 94 for the exact written forms. In the absence of a passage explaining the relationship, an arithmetic identity alone supplies no historical attribution. The *Aqdas* example above supplies both the instruction and a check on its interpretation.
