# Six letter openings in the Báb’s Qayyúmu’l-Asmá’

**Later result, 12 December 2026.** Two blind readers of the photographs give «الميس» (141) in chapter 21 of INBA 3, not «الميص» (171), and Princeton 41 has «المعر» (341) in chapters 17 and 105. Only المق is a multiple of 171 in both manuscripts. The page below is the earlier count, kept as it was. [All openings in INBA 3 and twelve in Princeton 41](letter-openings/README.md)

Six chapters in INBA 3 have opening letter strings whose Eastern abjad values are divisible by 19. All six values are also divisible by **171**, or 9 × 19. Three distinct strings account for the six occurrences. Each begins with **الم**, the letters alif, lām and mīm, worth 1 + 30 + 40 = 71. A fresh count from the Afnan Library transcription reproduces the earlier notebook’s observation. The corresponding letter groups are visible in the manuscript copy. [Afnan Library catalogue](https://afnanlibrary.org/qayyum-al-asma/) · [Downloadable transcription](https://www.datocms-assets.com/74307/1662988390-inba-typed-bwc-003.doc)

| Transcribed string | Arithmetic | Chapters | Manuscript pages and scan links |
|---|---|---|---|
| المق | 71 + 100 = **171** | 16, 27, 65 | [26](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=30), [45](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=49), [129](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=133) |
| الميص | 71 + 10 + 90 = **171** | 21 | [34](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=38) |
| المعرآ | 71 + 70 + 200 + 1 = **342** | 17, 105 | [28](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=32), [216](https://www.datocms-assets.com/74307/1659043985-inba_v003.pdf#page=220) |

The last sum counts final آ as one alif. Counting it as two would give 343 and remove two occurrences. The script counts written base letters and ignores overmarks. These scan checks substantiate six readings in one witness. Whether the Báb selected the three strings for their sums remains open.

## What was counted

The notebook’s detector checks the first six nonempty asterisk-delimited segments after each chapter heading. It accepts the first segment containing a single Arabic token of at most ten letters after removing parenthetical material and excluding the basmala. In 111 chapters it returns **106 candidates**, with no candidate in chapters 1, 52, 64, 67 or 74. The extraction found **54 distinct spellings** and **52 distinct normalized strings**. Two pairs differ only in whether the final alif bears a madda. Of the 52 strings, **25** begin with الم and include at least one more letter. A text copy and its facsimile represent the same witness. The library cautions that most of its transcriptions have yet to be proofread. [Afnan Library transcription notice](https://afnanlibrary.org/inba/)

## How unusual is the result?

The number compared with the null models is **three distinct normalized strings divisible by 171**. The probability of all six mod-19 occurrences also being divisible by 171 is a different question. Repeated occurrences of the same string give the same abjad sum.

| Random-letter model | Observed | Expected distinct hits | Exact one-sided probability | Notebook simulation |
|---|---:|---:|---:|---:|
| Preserve each string’s length and draw from the pooled letters of all 52 forms | 3 of 52 | 0.471 | 0.01168 | 0.0100 |
| Keep الم, preserve each suffix’s length and draw from the pooled suffix letters of the 25 forms | 3 of 25 | 0.854 | 0.05213 | 0.0582 |

Each model draws letter positions without replacement within a string, then restores the pool for the next string. Replaying the notebook’s 5,000 simulations per model with the newly extracted strings and seed 42 reproduced both reported probabilities. Respectively 49 and 290 simulations reached three hits, with one added to numerator and denominator. The exact calculation counts the possible selections of positions for each length and combines their probabilities. Preserving the recurring prefix makes three hits less surprising. Both models treat the remaining letter positions as exchangeable. Neither accounts for the historical conventions governing these openings or adjusts for the choice of modulus after exploration. This result provides a specific question about composition. It gives no reading rule or decoded message.

## Reproduce the count

Download the library’s Word transcription linked above. Starting from the repository root, run these commands on a Mac. The Python script uses only the standard library.

```sh
textutil -convert txt -encoding UTF-8 -stdout 1662988390-inba-typed-bwc-003.doc > inba003.txt
python3 research/header_review.py inba003.txt
```

The source Word file has SHA-256 `6c1e08fa3c45b97abddaaa579fd436a2c64e524cb789ebd9e18a9309228f4cd3`. The PDF has SHA-256 `cd363a697ec647c79d4e969ebdc9bfba997af8f95efcafe5ea1c52fda0a19357`. [Counting code](https://github.com/empyrien/wordofgod/blob/main/research/header_review.py)

## Scope of the handoff

The four new handoff files comprise a 13-experiment JSON register, a guide, a pitfalls checklist and a list of proposed issues. For EXP-05, the earlier supplied notebook contains the header calculation at `In[32]`. The notebook has 44 code cells, with a highest saved execution count of 54. The supplied Python modules cover abjad utilities, pattern analysis and corpus loading. A search of the supplied research folder and available project files located neither the extended notebook cited for `In[55–92]` nor `src/phase4_obfuscation.py` nor the original Phase 4 data and output tables. Reconstructing this older header experiment from INBA 3 establishes its counts and its two stated null models. The later experiments require their own data and code to reproduce their reported statistics. [Audit of the earlier notebook](audit/audit.md)
