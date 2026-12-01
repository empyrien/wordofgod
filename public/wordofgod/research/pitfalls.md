# Eight checks for a proposed numerical reading

Start with the exact Arabic or Persian spelling, the edition or shelfmark, and the unit you counted. Use a transliteration such as *Váḥid* to identify the word, then score its recorded letters واحد. For a proposed date or quantity, retain the author’s unit and the surrounding sentence. A match to 202 years makes a different prediction from a match to 202 mithqáls.

The examples below identify which checks the archive reproduced, which survive as saved notebook outputs, and which were reported by a contributor whose later code and source files were unavailable. A statistically unusual count concerns the particular comparison being made. An intentional code needs a reading rule that predicts something else.

### 1. Common words can drive a modular result

In Arabic, من (*min*) and في (*fī*) both sum to 90. In the saved notebook, 13.83% of 16,982 word occurrences in the Báb’s Arabic selections had sums divisible by nine (nominal p = 9.7 × 10⁻²⁸ against a uniform distribution). The Qur’án control gave 14.70%. Counting each distinct source spelling once gave 10.91% across 5,005 forms in the selections, close to the uniform reference of 11.11% (two-sided binomial p = .67). Report frequent contributors, occurrences and distinct forms. Compare with prose in the same language and document differences in genre, vocalization and tokenization. [Notebook audit](audit/audit.md)

### 2. Longer translations usually have larger sums

The archive aligned all 71 numbered Arabic *Hidden Words* with English. Their raw sums correlated at .902 and their letter counts at .948. Dividing each sum by its own letter count gave a correlation of −.043. Compare translations of similar length, specify the English cipher as an experimental choice, and report both raw and normalized results. The archive used 49,999 length-banded permutations. [Method and results](paired/README.md)

### 3. Repeated refrains multiply the apparent evidence

The saved notebook flagged 68 modulus tests on star-delimited segments in the *Qayyúmu’l-Asmáʾ*. After excluding segments under five words and those containing بسم, none of 71 moduli passed the reported false-discovery threshold of .10, even before exact duplicates were removed. The deduplicated count was 4,342 segments. For a phrase search, list each distinct matched phrase and its frequency. The contributor’s later chronogram scan reports zero of 35 corpus–target comparisons significant after deduplication against its Qur’án control. Those 35 comparisons used seven candidate values. [Notebook audit](audit/audit.md)

### 4. Headings and orthography change what a section contains

In saved notebook output for INBA 29, stripping a trailing grade heading changed the modulo-70 chi-square statistic from 146.5 to 90.2 (Monte Carlo p = .0532). A separate pairing test on the cleaned sections gave p = .0385. The statistics answer different questions. Record a section’s opening and closing words, the treatment of headings and the edition’s numbering. State the values for hamza and tāʾ marbūṭa, and whether shadda doubles a consonant. The printed *Persian Bayán* VI.7 gives an instructive check. Written ل ل ه sums to 65, and expanding the marked doubled lām gives the author’s stated 95. [Boundary audit](audit/audit.md) · [Printed-page check](persian-bayan-vi-7.md)

### 5. Rearranging letters preserves their sum

Sort the normalized letters of each matched word pair, retaining repeated letters. Report pairs with identical letter multisets separately. In the notebook’s *Kitáb-i-Asmáʾ* sections, equal sums initially showed a 2.4% excess (q = .059, below .10 and above .05). Against the notebook’s shuffled comparison, anagram pairs had z = +28.26 and other equal-sum pairs had z = −2.24. The former measures clustering of rearranged letters. A claim about distinct-letter numerical correspondences depends on the latter group. [Saved notebook results, In[25] and In[27]](audit/audit.md)

### 6. Overlapping windows can count the same clue twice

For a search after a cue such as عدد (“number”), print the cue, the particular word being scored and its location. In عدد واحد, the 19 is the value of واحد alone. Specify how to handle overlapping windows and compare against shifted cue positions within the same work, preserving the text order. The contributor reports an initial q = .0033 in one *Arabic Bayán* test and zero of 25 corrected tests passing after imposing non-overlap and using 200 shifts. Reproduction needs the cue list, window coordinates and shift rules.

### 7. Accurate translation preserves everyday associations

When comparing symbolic words with their proposed referents, repeat the same calculation using ordinary nouns matched for frequency and coverage. On the *Hidden Words*, the contributor reports a cross-language correlation of .80 for symbolic associations and .83 for ordinary nouns. These estimates share passages and referents. To test their difference, resample matched passages together and recompute both correlations for each draw. Record literal translations and retained transliterations separately.

### 8. A discovered path or a changed spelling needs another check

**Grids.** In the *Aqdas* ¶94, letters 49, 57, 65 and 73 spell بهاء. Across the 177 eligible 9 × 9 openings, the three specified names occurred three times, against 4.52 expected at alternative word starts. Record every eligible opening, path, size, direction and target searched. Test a rule found during inspection on a fresh passage or witness. [Grid protocol](geometry/protocol.md) · [Results](geometry/grids.json)

**Quotation differences.** Keep the unaltered quotation alongside the exact Qur’anic edition. Compare ʿUthmānī spellings with modern spellings before classifying substitutions. Record orthographic alifs, spacing, marks and changed words separately. The contributor classifies 35 of 37 candidate differences as orthographic or spacing differences and two as substantive rewordings involving Qur’án 17:42 and 48:23. A reader can check that classification from the two passages with exact locations. Establishing a numerical motive for a changed word would require a further prediction.
